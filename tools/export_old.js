const fs = require("fs");
const vm = require("vm");

const code = fs.readFileSync("assets/data.js", "utf8");
const sandbox = { window: {} };
vm.runInNewContext(code, sandbox);
const companies = sandbox.window.HAOTOU_DATA.companies.map((c) => ({
  id: c.id,
  name: c.name,
  en: c.en,
  url: c.url,
  linkType: c.linkType
}));
fs.writeFileSync("data/raw/old_companies.json", JSON.stringify(companies, null, 2), "utf8");
console.log(companies.length);
