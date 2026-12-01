// Render the built page in every month and rule pair, select every group once, and check that each
// number in the visible text is a claims.json display value or on claims-allow.txt. Evidence pointers
// (file paths inside <code>) are identifiers from claims.json and are skipped.
// Usage: node website/tools/check_rendered_numbers.mjs <path to a node_modules that has playwright>
import { createRequire } from "node:module";
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const pkg = path.resolve(here, "..", "..");
const dist = path.join(pkg, "website", "dist");
const modules = process.argv[2];
if (!modules) { console.log("usage: node website/tools/check_rendered_numbers.mjs <node_modules with playwright>"); process.exit(2); }
const { chromium } = createRequire(path.join(path.resolve(modules), "x.js"))("playwright");

const NUMBER = /(?<![\w.#-])(\d{1,3}(?:,\d{3})+|\d+)(?:\.(\d+))?(%)?(?![\w-])/g;
const tokens = (t) => [...t.matchAll(NUMBER)].map((m) => m[1].replace(/,/g, "") + (m[2] ? `.${m[2]}` : ""));
const claims = JSON.parse(fs.readFileSync(path.join(pkg, "claims.json"), "utf8")).claims;
const backed = new Set(claims.flatMap((c) => c.display_values.flatMap(tokens)));
fs.readFileSync(path.join(pkg, "website", "claims-allow.txt"), "utf8").split("\n").map((l) => l.trim()).filter((l) => l && !l.startsWith("#")).forEach((l) => backed.add(l));

const types = { ".html": "text/html", ".js": "text/javascript", ".css": "text/css", ".json": "application/json", ".woff2": "font/woff2" };
const server = http.createServer((req, res) => {
  const rel = decodeURIComponent(new URL(req.url, "http://x").pathname).slice(1) || "index.html";
  const file = path.join(dist, rel);
  if (!file.startsWith(dist) || !fs.existsSync(file) || fs.statSync(file).isDirectory()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { "content-type": types[path.extname(file)] || "application/octet-stream" });
  res.end(fs.readFileSync(file));
});
await new Promise((r) => server.listen(0, "127.0.0.1", r));
const browser = await chromium.launch({ channel: "chrome", headless: true });
const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });
await page.goto(`http://127.0.0.1:${server.address().port}/`);
await page.waitForSelector("#app[data-ready]", { state: "attached" });
await page.evaluate(() => document.querySelectorAll("details").forEach((d) => { d.open = true; }));

const text = () => page.evaluate(() => {
  const clone = document.body.cloneNode(true);
  clone.querySelectorAll("script, style, code").forEach((n) => n.remove());
  clone.querySelectorAll("svg title, svg desc").forEach((n) => n.remove());
  return clone.innerText + " " + [...document.querySelectorAll("svg text")].map((t) => t.textContent).join(" ");
});
const unbacked = new Map();
let views = 0;
const scan = async (where) => { views++; for (const tok of tokens(await text())) if (!backed.has(tok)) unbacked.set(tok, where); };

const months = await page.$$eval("input[name='month']", (els) => els.map((e) => e.value));
const rules = await page.$$eval("input[name='rule-a']", (els) => els.map((e) => e.value));
// The page disables the rule already chosen on the other side, so each pair is reached in three clicks.
const current = async (name) => page.$eval(`input[name='${name}']:checked`, (e) => e.value);
for (const m of months) {
  await page.check(`input[name='month'][value='${m}']`);
  for (const a of rules) for (const b of rules) {
    if (a === b) continue;
    const nowA = await current("rule-a");
    const parking = rules.find((r) => r !== nowA && r !== a);
    await page.check(`input[name='rule-b'][value='${parking}']`);
    await page.check(`input[name='rule-a'][value='${a}']`);
    await page.check(`input[name='rule-b'][value='${b}']`);
    if ((await current("rule-a")) !== a || (await current("rule-b")) !== b) throw new Error(`could not reach ${a} against ${b}`);
    await scan(`${m} ${a} against ${b}`);
  }
}
const groups = await page.$$eval("#group-select option", (els) => els.map((e) => e.value));
for (const g of groups) { await page.selectOption("#group-select", g); await scan(`group ${g}`); }
await browser.close();
server.close();

for (const [tok, where] of unbacked) console.log(`FAIL number ${tok} first seen at ${where}`);
console.log(`rendered numbers ${unbacked.size ? "FAIL" : "PASS"} (${views} views, ${months.length} months, ${groups.length} groups)`);
process.exit(unbacked.size ? 1 : 0);
