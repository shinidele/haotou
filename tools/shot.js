/* Minimal CDP screenshot helper for local visual QA. */
const fs = require("fs");

const args = process.argv.slice(2);
const url = args[0] || "http://127.0.0.1:8765/";
const out = args[1] || "shot.png";
const width = Number(args[2] || 1440);
const height = Number(args[3] || 1200);
const scrollY = Number(args[4] || 0);
const isMobile = args[5] === "mobile";
const script = args[6] || "";
const cdpPort = process.env.CDP_PORT || "9222";

async function main() {
  const target = await fetch(`http://127.0.0.1:${cdpPort}/json/new?about:blank`, { method: "PUT" }).then((res) => res.json());
  const ws = new WebSocket(target.webSocketDebuggerUrl);
  const pending = new Map();
  let id = 0;
  const consoleErrors = [];

  ws.addEventListener("message", (event) => {
    const message = JSON.parse(event.data);
    if (message.id && pending.has(message.id)) {
      const { resolve, reject } = pending.get(message.id);
      pending.delete(message.id);
      if (message.error) reject(new Error(JSON.stringify(message.error)));
      else resolve(message.result);
      return;
    }
    if (message.method === "Runtime.exceptionThrown") {
      consoleErrors.push(message.params.exceptionDetails.text || "exception");
    }
    if (message.method === "Log.entryAdded" && message.params.entry.level === "error") {
      consoleErrors.push(message.params.entry.text);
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
  await send("Runtime.enable");
  await send("Log.enable");
  await send("Network.enable");
  await send("Network.setCacheDisabled", { cacheDisabled: true });
  await send("Emulation.setDeviceMetricsOverride", {
    width,
    height,
    deviceScaleFactor: 1,
    mobile: isMobile
  });
  if (isMobile) {
    await send("Emulation.setUserAgentOverride", {
      userAgent: "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1",
      platform: "iPhone"
    });
    await send("Emulation.setTouchEmulationEnabled", { enabled: true, maxTouchPoints: 5 });
  }

  await send("Page.navigate", { url });
  await new Promise((resolve) => setTimeout(resolve, 1400));

  if (scrollY > 0) {
    await send("Runtime.evaluate", {
      expression: `window.scrollTo({ top: ${scrollY}, behavior: "instant" });`,
      awaitPromise: true
    });
    await new Promise((resolve) => setTimeout(resolve, 400));
  }

  if (script) {
    const result = await send("Runtime.evaluate", {
      expression: script,
      awaitPromise: true,
      returnByValue: true
    });
    if (result.result && result.result.value !== undefined) {
      console.log("SCRIPT:", JSON.stringify(result.result.value));
    }
    await new Promise((resolve) => setTimeout(resolve, 600));
  }

  const metrics = await send("Runtime.evaluate", {
    expression: `JSON.stringify({
      scrollY: window.scrollY,
      height: document.documentElement.scrollHeight,
      width: document.documentElement.scrollWidth,
      title: document.title,
      companies: document.querySelectorAll(".company-card").length,
      groups: document.querySelectorAll(".industry-group").length,
      visibleCards: [...document.querySelectorAll(".company-card")].filter(el => el.offsetParent !== null).length
    })`,
    returnByValue: true
  });

  const shot = await send("Page.captureScreenshot", {
    format: "png",
    fromSurface: true,
    captureBeyondViewport: false
  });
  fs.writeFileSync(out, Buffer.from(shot.data, "base64"));

  console.log(metrics.result.value);
  if (consoleErrors.length) {
    console.log("CONSOLE ERRORS:", JSON.stringify(consoleErrors));
  }
  ws.close();
  await fetch(`http://127.0.0.1:${cdpPort}/json/close/${target.id}`);
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});
