import { el } from "./svg";

const LAST = 120;
const CUT = 30;
const AXIS = 28;
const compactQuery = window.matchMedia("(max-width: 599px)");

interface StripArgs { rows: { label: string; rank: number }[]; label: string }
const drawn = new Map<HTMLElement, StripArgs>();
const observer = new ResizeObserver((entries) => entries.forEach((e) => {
  const args = drawn.get(e.target as HTMLElement);
  if (args) render(e.target as HTMLElement, args);
}));

// One row per rule, rank 1 to rank 120 with the top 30 shaded. Ranks are drawn, never printed, and
// the viewBox follows the box width so labels keep their real size.
export function drawStrips(host: HTMLElement, rows: StripArgs["rows"], label: string): void {
  if (!drawn.has(host)) observer.observe(host);
  drawn.set(host, { rows, label });
  render(host, { rows, label });
}

function render(host: HTMLElement, { rows, label }: StripArgs): void {
  const compact = compactQuery.matches;
  const width = Math.max(260, Math.round(host.clientWidth || 560));
  if (host.dataset.width === String(width) && host.dataset.key === label + compact) return;
  host.dataset.width = String(width);
  host.dataset.key = label + compact;
  const row = compact ? 56 : 44;
  const x0 = compact ? 8 : 184;
  const x1 = width - 12;
  const xOf = (rank: number) => x0 + ((rank - 1) / (LAST - 1)) * (x1 - x0);
  const h = rows.length * row + AXIS;
  const svg = el("svg", { viewBox: `0 0 ${width} ${h}`, width, height: h, role: "img", "aria-label": label });
  const cx = xOf(CUT + 0.5);
  // On phones the label sits above its line, so the top-30 band and the cut are drawn per row.
  if (!compact) svg.append(el("rect", { class: "strip-band", x: x0 - 6, y: 4, width: cx - x0 + 6, height: rows.length * row - 8, rx: 4 }));
  rows.forEach((r, i) => {
    const y = i * row + (compact ? row - 16 : row / 2);
    if (compact) svg.append(el("rect", { class: "strip-band", x: x0 - 6, y: y - 12, width: cx - x0 + 6, height: 24, rx: 4 }), el("line", { class: "strip-cut", x1: cx, x2: cx, y1: y - 12, y2: y + 12 }));
    svg.append(
      el("text", { class: "strip-label", x: compact ? x0 : 0, y: compact ? y - 20 : y + 5 }, r.label),
      el("line", { class: "strip-line", x1: x0, x2: x1, y1: y, y2: y }),
      el("circle", { class: r.rank <= CUT ? "strip-mark inside" : "strip-mark", cx: xOf(r.rank), cy: y, r: 6.5 }),
    );
  });
  if (!compact) svg.append(el("line", { class: "strip-cut", x1: cx, x2: cx, y1: 4, y2: rows.length * row - 4 }));
  svg.append(
    el("text", { class: "strip-axis", x: x0, y: h - 8, "text-anchor": "start" }, "rank 1"),
    el("text", { class: "strip-axis", x: cx + 4, y: h - 8, "text-anchor": "start" }, "top 30"),
    el("text", { class: "strip-axis", x: x1, y: h - 8, "text-anchor": "end" }, "rank 120"),
  );
  host.replaceChildren(svg);
}
