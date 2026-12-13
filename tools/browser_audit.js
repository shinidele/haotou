/* Browser-based second pass for review links. */
const fs = require("fs");
const path = require("path");

const DATA = path.resolve(__dirname, "..", "data");
const CDP_PORT = process.env.CDP_PORT || "9222";
const companies = JSON.parse(fs.readFileSync(path.join(DATA, "companies.json"), "utf8"));
const targets = companies.filter((row) => row.status === "review").map((row) => ({
  id: row.id,
  name: row.name,
  shortName: row.shortName,
  ownership: row.ownership,
  industry: row.industry,
  url: row.careersUrl || row.officialUrl || "",
  officialUrl: row.officialUrl || "",
  linkType: row.linkType || ""
}));

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

async function main() {
  const target = await fetch(`http://127.0.0.1:${CDP_PORT}/json/new?about:blank`, { method: "PUT" }).then((res) => res.json());
  const ws = new WebSocket(target.webSocketDebuggerUrl);
  const pending = new Map();
  let id = 0;
  let current = null;
  let documentStatus = null;
  let documentUrl = null;
  let loaded = false;

  ws.addEventListener("message", (event) => {
    const message = JSON.parse(event.data);
    if (message.id && pending.has(message.id)) {
      const { resolve, reject } = pending.get(message.id);
      pending.delete(message.id);
      if (message.error) reject(new Error(JSON.stringify(message.error)));
      else resolve(message.result);
      return;
    }
    if (message.method === "Network.responseReceived" && current) {
      const response = message.params.response;
      if (message.params.type === "Document") {
        documentStatus = response.status;
        documentUrl = response.url;
      }
    }
    if (message.method === "Page.loadEventFired" && current) {
      loaded = true;
    }
  });

  await new Promise((resolve, reject) => {
    ws.addEventListener("open", resolve, { once: true });
    ws.addEventListener("error", reject, { once: true });
  });

  const send = (method, params = {}) => new Promise((resolve, reject) => {
    const messageId = ++id;
    pending.set(messageId, { resolve, reject });
    ws.send(JSON.stringify({ id: messageId, method, params }));
  });

  await send("Page.enable");
  await send("Network.enable");
  await send("Runtime.enable");
  await send("Network.setCacheDisabled", { cacheDisabled: true });

  const output = [];
  for (let index = 0; index < targets.length; index += 1) {
    const row = targets[index];
    current = row.url;
    documentStatus = null;
    documentUrl = null;
    loaded = false;
    let error = "";
    try {
      const nav = await send("Page.navigate", { url: row.url });
      if (nav.errorText) error = nav.errorText;
    } catch (exc) {
      error = String(exc);
    }
    const deadline = Date.now() + 7000;
    while (!loaded && Date.now() < deadline) await sleep(150);
    await sleep(700);
    let page = {};
    try {
      const result = await send("Runtime.evaluate", {
        expression: `JSON.stringify({
          title: document.title || "",
          url: location.href,
          text: document.body ? document.body.innerText.slice(0, 1200) : "",
          ready: document.readyState
        })`,
        returnByValue: true
      });
      page = JSON.parse(result.result.value || "{}");
    } catch (exc) {
      error = error || String(exc);
    }
    const text = (page.text || "").replace(/\s+/g, " ");
    const title = (page.title || "").replace(/\s+/g, " ");
    const blocked = /just a moment|attention required|access denied|forbidden|403|安全验证|captcha|人机验证|访问受限|拒绝访问/i.test(title + " " + text.slice(0, 500));
    const privacy = /privacy error|您的连接不是私密连接|certificate|证书/i.test(title);
    output.push(Object.assign({}, row, {
      browser_status: documentStatus,
      browser_url: page.url || documentUrl || row.url,
      browser_title: title,
      browser_text: text.slice(0, 400),
      browser_blocked: blocked,
      browser_privacy: privacy,
      browser_error: error
    }));
    if (index % 10 === 0) {
      console.log("checked", index + 1, "/", targets.length, row.name);
    }
  }

  fs.writeFileSync(path.join(DATA, "review_browser_all.json"), JSON.stringify(output, null, 2), "utf8");
  console.log("written", path.join(DATA, "review_browser_all.json"));
  ws.close();
  await fetch(`http://127.0.0.1:${CDP_PORT}/json/close/${target.id}`);
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});
