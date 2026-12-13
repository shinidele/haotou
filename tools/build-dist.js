const fs = require("fs");
const path = require("path");

const root = path.resolve(__dirname, "..");
const dist = path.join(root, "dist");

fs.rmSync(dist, { recursive: true, force: true });
fs.mkdirSync(dist, { recursive: true });

const files = [
  "index.html",
  "privacy.html",
  "sources.html",
  "feedback.html",
  "404.html",
  "favicon.svg",
  "robots.txt",
  "sitemap.xml",
  "_headers"
];

for (const file of files) {
  fs.copyFileSync(path.join(root, file), path.join(dist, file));
}

fs.mkdirSync(path.join(dist, "assets"), { recursive: true });
for (const file of fs.readdirSync(path.join(root, "assets"))) {
  const source = path.join(root, "assets", file);
  if (fs.statSync(source).isFile()) {
    fs.copyFileSync(source, path.join(dist, "assets", file));
  }
}

const count = fs.readdirSync(dist, { recursive: true }).filter((entry) => {
  const full = path.join(dist, entry);
  return fs.statSync(full).isFile();
}).length;

console.log(`dist built: ${count} files`);
