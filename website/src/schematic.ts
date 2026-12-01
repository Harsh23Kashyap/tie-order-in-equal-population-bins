import { el } from "./svg";

const BINS = 128;
const BLOCK = 40; // January 2019: $0 tips are the majority value of 40 of 128 tip bins (claim C21)
// The wide drawing is 640 units across with 13 px labels; scaled into a box under 560 px they drop below 11.4 px.
const NARROW_BELOW = 560;
const ROWS = [{ label: "File order", ordered: true }, { label: "Random order", ordered: false }];
const BLOCK_NOTE = "$0 tips: 40 of 128 bins";
const REST_NOTE = "larger tips fill the other bins";
const SHADE_NOTE = ["lighter: earlier rows,", "darker: later rows"];
const LABEL = "Schematic: the 128 tip bins twice, with the 40-bin block of $0 tips. In file order the block's bins run from early to late rows; in a random order every bin in the block holds rows from the whole month.";

// Two copies of the tip column's 128 bins. Inside the $0 block the shade stands for the time of the
// rows a bin holds: a narrow, moving stretch in file order, the whole month in a random order.
export function drawSchematic(host: HTMLElement): void {
  new ResizeObserver(() => render(host)).observe(host);
  // The narrow layout places two notes by their measured length, so it is drawn again once the web fonts are in.
  document.fonts?.ready.then(() => {
    delete host.dataset.layout;
    render(host);
  });
  render(host);
}

function render(host: HTMLElement): void {
  const cs = getComputedStyle(host);
  const width = Math.floor(host.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight));
  const narrow = width > 0 && width < NARROW_BELOW;
  const key = narrow ? `narrow ${width}` : "wide";
  if (host.dataset.layout === key) return;
  host.dataset.layout = key;
  host.classList.toggle("narrow", narrow);
  const svg = el("svg", { role: "img", "aria-label": LABEL });
  host.replaceChildren(svg);
  if (narrow) drawNarrow(svg, width);
  else drawWide(svg);
}

function bins(svg: SVGSVGElement, x0: number, bw: number, y: number, height: number, ordered: boolean): void {
  for (let b = 0; b < BINS; b++) {
    const inBlock = b < BLOCK;
    const share = ordered ? b / (BLOCK - 1) : 0.5;
    const node = el("rect", { x: x0 + b * bw, y, width: Math.max(bw - 0.8, 0.6), height, class: inBlock ? "" : "sch-bin" });
    if (inBlock) {
      node.style.fill = "var(--blue)";
      node.style.fillOpacity = String(0.18 + 0.72 * share);
    }
    svg.append(node);
  }
}

// Row labels left of the bins and the notes above and below them, in a 640-unit viewBox scaled to the box.
function drawWide(svg: SVGSVGElement): void {
  const W = 640;
  const H = 164;
  const x0 = 120;
  const bw = (W - x0 - 8) / BINS;
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  ROWS.forEach((row, i) => {
    const y = 36 + i * 60;
    svg.append(el("text", { class: "sch-label", x: 0, y: y + 17 }, row.label));
    bins(svg, x0, bw, y, 26, row.ordered);
  });
  // The study's tie bracket, drawn over the tied block of both rows.
  const bx1 = x0 + BLOCK * bw - 0.8;
  svg.append(el("path", { class: "sch-bracket", d: `M${x0} ${30} V${26} H${bx1} V${30}` }));
  svg.append(
    el("text", { class: "sch-label", x: x0, y: 18 }, BLOCK_NOTE),
    el("text", { class: "sch-label", x: x0 + BLOCK * bw + 12, y: 18 }, REST_NOTE),
    el("text", { class: "sch-label", x: x0, y: H - 14 }, SHADE_NOTE.join(" ")),
  );
}

// In real pixels across the box: each row label above its bins, the tie bracket under the block of both
// rows and the notes under it, the shading note on two lines when one does not fit.
function drawNarrow(svg: SVGSVGElement, W: number): void {
  const bw = W / BINS;
  const bx1 = BLOCK * bw - 0.8;
  ROWS.forEach((row, i) => {
    const y = 19 + i * 48;
    svg.append(el("text", { class: "sch-label", x: 0, y: y - 6 }, row.label));
    bins(svg, 0, bw, y, 22, row.ordered);
  });
  svg.append(el("path", { class: "sch-bracket", d: `M0 93 V97 H${bx1} V93` }), el("text", { class: "sch-label", x: 0, y: 114 }, BLOCK_NOTE));
  const rest = el("text", { class: "sch-label", y: 133 }, REST_NOTE);
  svg.append(rest);
  rest.setAttribute("x", String(Math.max(0, Math.min(bx1 + 6, W - rest.getComputedTextLength()))));
  const shade = el("text", { class: "sch-label", x: 0, y: 155 }, SHADE_NOTE.join(" "));
  svg.append(shade);
  let bottom = 155;
  if (shade.getComputedTextLength() > W) {
    shade.textContent = SHADE_NOTE[0];
    bottom = 173;
    svg.append(el("text", { class: "sch-label", x: 0, y: bottom }, SHADE_NOTE[1]));
  }
  svg.setAttribute("viewBox", `0 0 ${W} ${bottom + 6}`);
}
