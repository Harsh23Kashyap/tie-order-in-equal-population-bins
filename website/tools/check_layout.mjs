// Render the built page from 320 to 1440 px wide, and at the QA runner's enlarged text sizes, with the
// paper disclosure open, and check every SVG figure (the pair triangle, both rank strips and the binning
// schematic): its box does not scroll, the drawing stays inside the box, every text is whole, inside the
// drawing, at 11 px or more and clear of the marks and of the other texts, and triangle cells sit 9 px or
// more apart. Also checks that the export description gets about 30 characters per line, or the full line
// where the column is narrower. The QA runner skips named scroll regions in its overflow check and does not
// check the rendered size of text inside a scaled drawing, so this covers both.
// Usage: node website/tools/check_layout.mjs <path to a node_modules that has playwright> [--dist <dir>] [--out <file>]
// Checks website/dist and writes qa/layout-check.json by default; exits 1 if any case fails.
import { createRequire } from "node:module";
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const pkg = path.resolve(here, "..", "..");
const modules = process.argv[2];
if (!modules) { console.log("usage: node website/tools/check_layout.mjs <node_modules with playwright> [--dist <dir>] [--out <file>]"); process.exit(2); }
const option = (name, fallback) => { const i = process.argv.indexOf(name); return path.resolve(pkg, i > 0 ? process.argv[i + 1] : fallback); };
const dist = option("--dist", "website/dist");
const out = option("--out", "qa/layout-check.json");
const { chromium } = createRequire(path.join(path.resolve(modules), "x.js"))("playwright");

const CASES = [
  ...[320, 360, 390, 430, 600, 768, 1024, 1440].map((width) => ({ width, scale: 100 })),
  { width: 768, scale: 200 },
  { width: 390, scale: 250 },
];
const MIN_LABEL_PX = 11;
const MIN_CELL_PX = 9;
const MIN_EXPORT_EM = 15;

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

const FIGURES = [
  { name: "pair triangle", box: ".triangle-region", svg: "#triangle svg", marks: ".cell, .cell-frame, .tri-bracket" },
  { name: "example strips", box: "#example-strips", svg: "#example-strips svg", marks: ".strip-band, .strip-cut, .strip-mark, .strip-line" },
  { name: "group strips", box: "#group-strips", svg: "#group-strips svg", marks: ".strip-band, .strip-cut, .strip-mark, .strip-line" },
  { name: "binning schematic", box: "#schematic", svg: "#schematic svg", marks: "rect, .sch-bracket" },
];

const measure = ({ figures, minLabel, minCell, minExportEm }) => {
  const box = (el) => el.getBoundingClientRect();
  const overlap = (a, b) => Math.max(0, Math.min(a.right, b.right) - Math.max(a.left, b.left)) * Math.max(0, Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top));
  const shown = (el) => getComputedStyle(el).display !== "none" && !el.classList.contains("gone");
  const ctx = document.createElement("canvas").getContext("2d");
  const problems = [];
  const report = {};
  for (const f of figures) {
    const host = document.querySelector(f.box);
    const svg = document.querySelector(f.svg);
    const hs = getComputedStyle(host);
    const h = box(host);
    const inner = { left: h.left + parseFloat(hs.borderLeftWidth) + parseFloat(hs.paddingLeft), right: h.right - parseFloat(hs.borderRightWidth) - parseFloat(hs.paddingRight) };
    if (host.scrollWidth > host.clientWidth + 0.5) problems.push(`${f.name}: box scrolls, scrollWidth ${host.scrollWidth} > clientWidth ${host.clientWidth}`);
    const s = box(svg);
    if (s.left < inner.left - 0.5 || s.right > inner.right + 0.5) problems.push(`${f.name}: drawn from ${Math.round(s.left)} to ${Math.round(s.right)}, outside its box ${Math.round(inner.left)} to ${Math.round(inner.right)}`);
    const vb = svg.viewBox.baseVal;
    const scale = vb && vb.width ? s.width / vb.width : 1;
    const marks = [...svg.querySelectorAll(f.marks)].filter(shown).map(box);
    // A text's box for overlap is its ink (canvas metrics around the baseline), not its taller em box.
    const texts = [...svg.querySelectorAll("text")].map((t) => {
      const st = getComputedStyle(t);
      const px = parseFloat(st.fontSize) * scale;
      ctx.font = `${st.fontWeight} ${px}px ${st.fontFamily}`;
      const m = ctx.measureText(t.textContent);
      const r = box(t);
      const base = s.top + t.y.baseVal[0].value * scale;
      return { name: t.textContent, r, ink: { left: r.left, right: r.right, top: base - m.actualBoundingBoxAscent, bottom: base + m.actualBoundingBoxDescent }, px, len: t.getComputedTextLength() * scale };
    });
    for (const t of texts) {
      if (t.r.left < s.left - 0.5 || t.r.right > s.right + 0.5 || t.r.top < s.top - 0.5 || t.r.bottom > s.bottom + 0.5) problems.push(`${f.name}: "${t.name}" reaches outside the drawing`);
      if (t.r.width + 0.5 < t.len) problems.push(`${f.name}: "${t.name}" drawn ${t.r.width.toFixed(1)} px wide, needs ${t.len.toFixed(1)}`);
      if (t.px < minLabel - 0.05) problems.push(`${f.name}: "${t.name}" renders at ${t.px.toFixed(1)} px`);
      if (marks.some((m) => overlap(t.ink, m) > 1)) problems.push(`${f.name}: "${t.name}" touches a mark`);
    }
    for (let i = 0; i < texts.length; i++) for (let j = i + 1; j < texts.length; j++) {
      if (overlap(texts[i].ink, texts[j].ink) > 1) problems.push(`${f.name}: "${texts[i].name}" touches "${texts[j].name}"`);
    }
    report[f.name] = { layout: svg.getAttribute("class") || host.dataset.layout?.split(" ")[0] || "", box_width: Math.round(inner.right - inner.left), drawn_width: Math.round(s.width * 10) / 10, text_px_min: Math.round(Math.min(...texts.map((t) => t.px)) * 10) / 10 };
  }
  const tri = document.querySelector("#triangle svg");
  const cells = [...tri.querySelectorAll(".cell")].filter(shown).map(box);
  for (const b of [...tri.querySelectorAll(".tri-bracket")].filter(shown).map(box)) if (cells.some((c) => overlap(b, c) > 1)) problems.push("pair triangle: a bracket touches a cell");
  const pitch = box(tri.querySelector(".tri-hit")).width;
  if (pitch < minCell - 0.05) problems.push(`pair triangle: cells ${pitch.toFixed(1)} px apart`);
  report["pair triangle"].cell_pitch_px = Math.round(pitch * 10) / 10;
  const ex = document.querySelector(".export p");
  const exFont = parseFloat(getComputedStyle(ex).fontSize);
  const exEm = box(ex).width / exFont;
  const ps = getComputedStyle(ex.parentElement);
  const line = ex.parentElement.clientWidth - parseFloat(ps.paddingLeft) - parseFloat(ps.paddingRight);
  if (box(ex).width + 1 < Math.min(minExportEm * exFont, line)) problems.push(`export description ${exEm.toFixed(1)} em wide in a ${(line / exFont).toFixed(1)} em line`);
  return { figures: report, export_em: Math.round(exEm * 10) / 10, problems };
};

const results = [];
try {
  for (const k of CASES) {
    const page = await browser.newPage({ viewport: { width: k.width, height: 900 } });
    await page.goto(`http://127.0.0.1:${server.address().port}/`);
    await page.waitForSelector("#app[data-ready]", { state: "attached" });
    await page.evaluate(() => document.fonts.ready);
    await page.evaluate(() => { document.querySelector("#paper").open = true; });
    if (k.scale !== 100) await page.evaluate((v) => { document.documentElement.style.fontSize = v + "%"; }, k.scale);
    await page.waitForTimeout(300);
    const r = await page.evaluate(measure, { figures: FIGURES, minLabel: MIN_LABEL_PX, minCell: MIN_CELL_PX, minExportEm: MIN_EXPORT_EM });
    results.push({ width: k.width, text_scale: k.scale, ...r });
    const t = r.figures["pair triangle"];
    const smallest = Math.min(...Object.values(r.figures).map((x) => x.text_px_min));
    console.log(`${r.problems.length ? "FAIL" : "ok  "} ${k.width} px, ${k.scale}% text: triangle ${t.layout} in ${t.box_width} px, cells ${t.cell_pitch_px} px apart; schematic ${r.figures["binning schematic"].layout}; smallest figure text ${smallest} px; export ${r.export_em} em${r.problems.length ? "; " + r.problems.slice(0, 4).join("; ") : ""}`);
    await page.close();
  }
} finally {
  await browser.close();
  server.close();
}
const failed = results.filter((r) => r.problems.length).length;
fs.mkdirSync(path.dirname(out), { recursive: true });
fs.writeFileSync(out, JSON.stringify({ tool: "website/tools/check_layout.mjs", dist: dist.startsWith(pkg + path.sep) ? path.relative(pkg, dist) : path.basename(dist), passed: failed === 0, cases: results }, null, 1) + "\n");
console.log(failed ? `FAIL: ${failed} of ${results.length} cases` : `PASS: ${results.length} of ${results.length} cases`);
process.exit(failed ? 1 : 0);
