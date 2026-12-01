import { el } from "./svg";

export type CellState = "kept" | "entered" | "left" | "none";

const WIDE = { pitch: 30, cell: 24, pad: 8, labelRoom: 168 };
// The wide layout is 664 units across with 13 px names; scaled into a box under 614 px its names drop below 12 px.
const NARROW_BELOW = 614;
const SIDE = 2;
const END = 3;
const BRACKET = 8;
// Name sizes for the narrow layout, largest first, each with the smallest cell pitch it may use.
const FONTS: [number, number][] = [[13, 14], [12, 12], [11, 11]];

interface Cell { main: SVGRectElement; ring: SVGRectElement; dot: SVGCircleElement; frame: SVGRectElement; title: SVGTitleElement }
interface Shown { states: CellState[]; names: string[]; words: Record<CellState, string>; selected: number; description: string }

// Largest pitch at which every name, right-aligned on its diagonal cell with room for a bracket before it, fits
// between the chart's left edge and its row's cells. The minimum pitch keeps names on neighbouring rows apart.
function fitNarrow(lens: number[], width: number, minPitch: number): { pitch: number; left: number; fits: boolean } {
  const leftAt = (pitch: number) => SIDE + Math.max(0, ...lens.map((len, k) => len + END + BRACKET - (k + 1) * pitch));
  for (let pitch = WIDE.pitch; pitch >= minPitch; pitch--) {
    const left = leftAt(pitch);
    if (left + lens.length * pitch + SIDE <= width) return { pitch, left, fits: true };
  }
  return { pitch: minPitch, left: leftAt(minPitch), fits: false };
}

// The 120 column pairs with each column named on the diagonal. A wide box gets the lower triangle, scaled; a narrow
// one its mirror image in real pixels, names left of the diagonal, because the longest names belong to the last columns.
export class PairTriangle {
  private cells: Cell[] = [];
  private labels: { text: SVGTextElement; bracket: SVGPathElement }[] = [];
  private heavy = new Set<number>();
  private shown?: Shown;
  private drawnFor = "";

  constructor(private host: HTMLElement, private groups: [number, number][], private columns: string[], onPick: (g: number) => void) {
    host.addEventListener("click", (e) => {
      const node = (e.target as Element).closest("[data-g]");
      if (node) onPick(Number(node.getAttribute("data-g")));
    });
    new ResizeObserver(() => this.layout()).observe(host);
    // The narrow layout is sized from measured names, so it is measured again once the web fonts are in.
    document.fonts?.ready.then(() => this.layout(true));
    this.layout();
  }

  setHeavy(heavy: Set<number>): void {
    this.heavy = heavy;
    this.paintHeavy();
  }

  update(states: CellState[], names: string[], words: Record<CellState, string>, selected: number, description: string): void {
    this.shown = { states, names, words, selected, description };
    if (!this.layout()) this.paint(this.shown);
  }

  // Redraws when the layout or the narrow width changes and returns whether it did.
  private layout(remeasure = false): boolean {
    const width = Math.floor(this.host.clientWidth);
    const narrow = width > 0 && width < NARROW_BELOW;
    const key = narrow ? `narrow ${width}` : "wide";
    if (key === this.drawnFor && !(remeasure && narrow)) return false;
    this.drawnFor = key;
    if (narrow) this.drawNarrow(width);
    else this.drawWide();
    this.paintHeavy();
    if (this.shown) this.paint(this.shown);
    return true;
  }

  private start(layout: string): SVGSVGElement {
    const svg = el("svg", { class: layout, role: "img", "aria-labelledby": "tri-title tri-desc" });
    svg.append(el("title", { id: "tri-title" }, "Pair triangle of the 120 groups"), el("desc", { id: "tri-desc" }, ""));
    this.labels = [];
    return svg;
  }

  private drawWide(): void {
    const { pitch: p, cell, pad, labelRoom } = WIDE;
    const n = this.columns.length;
    const svg = this.start("wide");
    svg.setAttribute("viewBox", `0 0 ${pad * 2 + n * p + labelRoom} ${pad * 2 + n * p}`);
    this.columns.forEach((label, k) => {
      const x = pad + k * p;
      const y = pad + k * p + p / 2;
      const bracket = el("path", { class: "tri-bracket", d: `M${x + 7} ${y - 7} H${x + 3} V${y + 7} H${x + 7}` });
      const text = el("text", { class: "tri-label", x: x + 12, y: y + 4.5 }, label);
      svg.append(bracket, text);
      this.labels.push({ text, bracket });
    });
    this.addCells(svg, p, cell, (a, b) => [pad + a * p, pad + b * p]);
    this.host.replaceChildren(svg);
  }

  private drawNarrow(width: number): void {
    const n = this.columns.length;
    const svg = this.start("narrow");
    // Measured at the heavy weight, the wider of the two, so a bracket never touches its name.
    const texts = this.columns.map((label) => el("text", { class: "tri-label heavy", "text-anchor": "end" }, label));
    svg.append(...texts);
    this.host.replaceChildren(svg);
    let font = 0;
    let lens: number[] = [];
    let fit = { pitch: 0, left: 0, fits: false };
    for (const [size, minPitch] of FONTS) {
      font = size;
      svg.style.setProperty("--tri-font", `${size}px`);
      lens = texts.map((t) => t.getComputedTextLength());
      fit = fitNarrow(lens, width, minPitch);
      if (fit.fits) break;
    }
    const { pitch: p, left } = fit;
    const chart = left + n * p + SIDE;
    // A box narrower than the smallest fit (about 244 px with 11 px names) gets a viewBox that scales it down.
    const boxWidth = Math.max(width, chart);
    const x0 = Math.floor((boxWidth - chart) / 2) + left;
    svg.setAttribute("viewBox", `0 0 ${boxWidth} ${SIDE * 2 + n * p}`);
    texts.forEach((text, k) => {
      const end = x0 + k * p + p - END;
      const mid = SIDE + k * p + p / 2;
      text.setAttribute("x", String(end));
      text.setAttribute("y", String(mid + font * 0.33));
      const b = end - lens[k] - BRACKET + 1;
      const half = font / 2;
      const bracket = el("path", { class: "tri-bracket", d: `M${b + 4} ${mid - half} H${b} V${mid + half} H${b + 4}` });
      svg.append(bracket);
      this.labels.push({ text, bracket });
    });
    this.addCells(svg, p, Math.round(p * 0.8), (a, b) => [x0 + b * p, SIDE + a * p]);
  }

  private addCells(svg: SVGSVGElement, p: number, size: number, at: (a: number, b: number) => [number, number]): void {
    const inset = (p - size) / 2;
    const ring = Math.round(size / 4);
    this.cells = this.groups.map(([a, b], g) => {
      const [x, y] = at(a, b);
      const node = el("g", { "data-g": g });
      const title = el("title", {}, "");
      const hit = el("rect", { class: "tri-hit", x, y, width: p, height: p });
      const main = el("rect", { class: "cell gone", x: x + inset, y: y + inset, width: size, height: size, rx: p / 10 });
      const ringRect = el("rect", { class: "cell gone", x: x + inset + ring, y: y + inset + ring, width: size - 2 * ring, height: size - 2 * ring, rx: p / 15 });
      const dot = el("circle", { class: "cell gone", cx: x + p / 2, cy: y + p / 2, r: Math.max(2, p / 10) });
      const frame = el("rect", { class: "cell gone", x: x + 1, y: y + 1, width: p - 2, height: p - 2, rx: p / 7.5 });
      node.append(title, hit, main, ringRect, dot, frame);
      svg.append(node);
      return { main, ring: ringRect, dot, frame, title };
    });
  }

  private paintHeavy(): void {
    this.labels.forEach(({ text, bracket }, k) => {
      text.setAttribute("class", this.heavy.has(k) ? "tri-label heavy" : "tri-label");
      bracket.style.display = this.heavy.has(k) ? "" : "none";
    });
  }

  private paint({ states, names, words, selected, description }: Shown): void {
    states.forEach((s, g) => {
      const c = this.cells[g];
      c.main.setAttribute("class", s === "none" ? "cell gone" : `cell ${s}`);
      c.ring.setAttribute("class", s === "entered" ? "cell entered-ring" : "cell gone");
      c.dot.setAttribute("class", s === "none" ? "cell none" : "cell gone");
      c.frame.setAttribute("class", g === selected ? "cell-frame" : "cell gone");
      c.title.textContent = `${names[g]}: ${words[s]}`;
    });
    this.host.querySelector("desc")!.textContent = description;
  }
}
