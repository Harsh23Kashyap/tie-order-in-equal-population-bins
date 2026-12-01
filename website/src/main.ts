import "./style.css";
import { loadData, type Month, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, type PlayState } from "./playback";
import { downloadJson } from "./export";
import { PairTriangle, type CellState } from "./triangle";
import { drawStrips } from "./strips";
import { drawSchematic } from "./schematic";

const PREFS_KEY = "tie-order-study-prefs";
const STEP_MS = 1600;
const STEP_WORDS = ["one", "two", "three", "four"];
const WORDS: Record<CellState, string> = { kept: "in both top 30s", entered: "entered under rule B", left: "left under rule B", none: "in neither top 30" };

const $ = <T extends HTMLElement = HTMLElement>(sel: string) => document.querySelector<T>(sel)!;
const status = $("#status");
const errorBox = $("#error");
const app = $("#app");

interface State { month: string; a: string; b: string; group: number }

let data: StudyData;
let state: State;
let triangle: PairTriangle;
let playback: Playback;
let built = false;

const groupName = (g: number) => {
  const [x, y] = data.groups[g];
  return `(${data.columns[x].label}, ${data.columns[y].label})`;
};
const ruleLabel = (id: string) => data.rules.find((r) => r.id === id)!.label;
const inline = (label: string) => label.charAt(0).toLowerCase() + label.slice(1);
const pairOf = (m: Month, a: string, b: string) => m.pairs[`${a}|${b}`] ?? m.pairs[`${b}|${a}`];
function node<K extends keyof HTMLElementTagNameMap>(tag: K, props: Record<string, unknown> = {}, ...kids: (Node | string)[]): HTMLElementTagNameMap[K] {
  const e = document.createElement(tag);
  Object.assign(e, props);
  e.append(...kids);
  return e;
}

function defaults(): State {
  return { month: data.month_order[0], a: "shared1", b: "file", group: data.example.group };
}

function sanitize(p: Partial<State>): State {
  const d = defaults();
  const rules = new Set(data.rules.map((r) => r.id));
  const s: State = {
    month: data.month_order.includes(p.month as string) ? (p.month as string) : d.month,
    a: rules.has(p.a as string) ? (p.a as string) : d.a,
    b: rules.has(p.b as string) ? (p.b as string) : d.b,
    group: Number.isInteger(p.group) && (p.group as number) >= 0 && (p.group as number) < data.groups.length ? (p.group as number) : d.group,
  };
  if (s.a === s.b) { s.a = d.a; s.b = d.b; }
  return s;
}

function segment(host: HTMLElement, name: string, items: { value: string; label: string }[], onPick: (v: string) => void): void {
  for (const item of items) {
    const input = node("input", { type: "radio", name, value: item.value });
    input.addEventListener("change", () => { if (input.checked) onPick(item.value); });
    host.append(node("label", {}, input, node("span", {}, item.label)));
  }
}

function build(): void {
  segment($("#month-group"), "month", data.month_order.map((m) => ({ value: m, label: data.months[m].label })), (v) => { playback.pause(); state.month = v; update(); });
  const rules = data.rules.map((r) => ({ value: r.id, label: r.label }));
  segment($("#rule-a-group"), "rule-a", rules, (v) => { playback.pause(); state.a = v; update(); });
  segment($("#rule-b-group"), "rule-b", rules, (v) => { playback.pause(); state.b = v; update(); });

  const select = $<HTMLSelectElement>("#group-select");
  const byFirst = new Map<number, number[]>();
  data.groups.forEach(([x], g) => byFirst.set(x, [...(byFirst.get(x) ?? []), g]));
  for (const [x, gs] of byFirst) {
    const og = node("optgroup", { label: `With ${data.columns[x].label}` });
    gs.forEach((g) => og.append(node("option", { value: String(g), textContent: groupName(g) })));
    select.append(og);
  }
  select.addEventListener("change", () => pick(Number(select.value)));

  triangle = new PairTriangle($("#triangle"), data.groups, data.columns.map((c) => c.label), pick);
  playback = new Playback(data.playback.length, STEP_MS, onStep, onPlayState);
  $("#play").addEventListener("click", () => playback.play());
  $("#pause").addEventListener("click", () => playback.pause());
  $("#next").addEventListener("click", () => playback.next());
  $("#prev").addEventListener("click", () => playback.prev());
  $("#reset").addEventListener("click", () => playback.reset());
  $("#export").addEventListener("click", exportComparison);

  const steps = $("#steps");
  data.playback.forEach((key, i) => {
    const [a, b] = key.split("|");
    const button = node("button", { type: "button", className: "step" },
      node("span", { className: "step-rules" }, `${ruleLabel(a)} to ${inline(ruleLabel(b))}`),
      node("span", { className: "step-count" }));
    button.addEventListener("click", () => { playback.pause(); playback.jump(i); onPlayState("paused", i); });
    steps.append(node("li", {}, button));
  });

  const ex = data.example.group;
  const april = data.months[data.month_order[0]];
  const exRules = ["file", "shared1", "seed1"];
  const where = (r: string) => (april.rules[r].ranks[ex] <= 30 ? "inside the top 30" : "outside the top 30");
  drawStrips($("#example-strips"), exRules.map((r) => ({ label: ruleLabel(r), rank: april.rules[r].ranks[ex] })),
    `${april.label} ranks of ${groupName(ex)}: ${exRules.map((r) => `${ruleLabel(r)} ${where(r)}`).join("; ")}.`);

  const list = $("#evidence-list");
  list.replaceChildren(...data.claims.map((c) => node("li", { id: `claim-${c.id}` },
    node("span", { className: "ev-id" }, c.id), c.text,
    node("span", { className: "ev-meta" }, `Label: ${c.label}. Evidence: `, ...c.evidence.flatMap((e, i) => [i ? ", " : "", node("code", {}, e)])))));
  built = true;
}

function pick(g: number): void {
  state.group = g;
  update();
}

function onStep(i: number): void {
  if (i < 0) { const d = defaults(); state.a = d.a; state.b = d.b; update(); return; }
  [state.a, state.b] = data.playback[i].split("|");
  update();
}

function onPlayState(s: PlayState, step: number): void {
  const word = STEP_WORDS[step] ?? "";
  $("#playstate").textContent = s === "idle" ? "Not started" : s === "playing" ? `Playing, step ${word} of four` : s === "done" ? "Finished, step four of four" : `Paused at step ${word} of four`;
  $<HTMLButtonElement>("#play").disabled = s === "playing";
  $<HTMLButtonElement>("#pause").disabled = s !== "playing";
  $("#play").querySelector("span")!.textContent = s === "paused" ? "Resume" : "Play";
  document.querySelectorAll<HTMLButtonElement>("#steps button").forEach((b, i) => {
    if (i === step) b.setAttribute("aria-current", "step"); else b.removeAttribute("aria-current");
  });
}

function setRadios(name: string, value: string, disabled?: string): void {
  document.querySelectorAll<HTMLInputElement>(`input[name="${name}"]`).forEach((r) => {
    r.checked = r.value === value;
    r.disabled = r.value === disabled;
  });
}

function inOut(m: Month, rule: string, g: number): boolean {
  return m.rules[rule].ranks[g] <= 30;
}

function update(): void {
  const m = data.months[state.month];
  setRadios("month", state.month);
  setRadios("rule-a", state.a, state.b);
  setRadios("rule-b", state.b, state.a);

  const inA = new Set(m.rules[state.a].top30);
  const inB = new Set(m.rules[state.b].top30);
  const states: CellState[] = data.groups.map((_, g) => (inA.has(g) && inB.has(g) ? "kept" : inB.has(g) ? "entered" : inA.has(g) ? "left" : "none"));
  const entered = states.flatMap((s, g) => (s === "entered" ? [g] : []));
  const left = states.flatMap((s, g) => (s === "left" ? [g] : []));
  const pair = pairOf(m, state.a, state.b);
  const la = ruleLabel(state.a);
  const lb = ruleLabel(state.b);

  $("#summary").replaceChildren(
    node("p", { className: "count" }, node("em", {}, pair.count), " of 30 groups differ"),
    node("p", {}, `Rule A (${inline(la)}) against rule B (${inline(lb)}), ${m.label}.`),
    node("p", { className: "meta" }, "Count stated in ", ...pair.claims.flatMap((c, i) => [i ? " and " : "", node("a", { href: `#claim-${c}` }, `claim ${c}`)])),
  );
  const names = data.groups.map((_, g) => groupName(g));
  triangle.setHeavy(new Set(m.heavy_tie));
  triangle.update(states, names, WORDS, state.group, `${m.label}: ${la} against ${lb}. ${pair.count} groups entered and ${pair.count} left the top 30 under rule B.`);

  const listOf = (host: HTMLElement, gs: number[]) => {
    host.replaceChildren(...(gs.length ? gs.map((g) => {
      const b = node("button", { type: "button", textContent: names[g] });
      b.setAttribute("aria-pressed", String(g === state.group));
      b.addEventListener("click", () => pick(g));
      return node("li", {}, b);
    }) : [node("li", { className: "empty", textContent: "No group changed" })]));
  };
  listOf($("#entered-list"), entered);
  listOf($("#left-list"), left);

  const head = node("tr", {}, node("th", { scope: "col", textContent: "Group" }), node("th", { scope: "col", textContent: `Rule A, ${la}` }), node("th", { scope: "col", textContent: `Rule B, ${lb}` }), node("th", { scope: "col", textContent: "Change" }));
  const rows = data.groups.map((_, g) => node("tr", {}, node("th", { scope: "row", textContent: names[g] }),
    node("td", { textContent: inA.has(g) ? "In top 30" : "Out" }), node("td", { textContent: inB.has(g) ? "In top 30" : "Out" }),
    node("td", { textContent: states[g] === "none" ? "" : WORDS[states[g]] })));
  $("#group-table").replaceChildren(node("caption", { className: "sr-only", textContent: `Top 30 membership of every group, ${m.label}` }), node("thead", {}, head), node("tbody", {}, ...rows));

  const g = state.group;
  const [x, y] = data.groups[g];
  $<HTMLSelectElement>("#group-select").value = String(g);
  $("#group-name").textContent = names[g];
  const heavyHere = [x, y].filter((k) => m.heavy_tie.includes(k)).map((k) => data.columns[k].label);
  $("#group-fields").textContent = `TLC fields ${data.columns[x].field} and ${data.columns[y].field}. ${heavyHere.length ? `Heavy-tie in ${m.label}: ${heavyHere.join(" and ")}.` : `Neither column is heavy-tie in ${m.label}.`}`;
  const where = (r: string) => (inOut(m, r, g) ? "inside the top 30" : "outside the top 30");
  drawStrips($("#group-strips"), data.rules.map((r) => ({ label: r.label, rank: m.rules[r.id].ranks[g] })),
    `${m.label} ranks of ${names[g]}: ${data.rules.map((r) => `${r.label} ${where(r.id)}`).join("; ")}.`);
  $("#membership").replaceChildren(
    node("caption", { textContent: `Is ${names[g]} in the top 30?` }),
    node("thead", {}, node("tr", {}, node("th", { scope: "col", textContent: "Rule" }), ...data.month_order.map((mo) => node("th", { scope: "col", textContent: data.months[mo].label })))),
    node("tbody", {}, ...data.rules.map((r) => node("tr", {}, node("th", { scope: "row", textContent: r.label }),
      ...data.month_order.map((mo) => { const yes = inOut(data.months[mo], r.id, g); return node("td", { className: yes ? "in" : "", textContent: yes ? "In" : "Out" }); })))),
  );

  document.querySelectorAll<HTMLElement>("#steps .step-count").forEach((el, i) => {
    const [a, b] = data.playback[i].split("|");
    el.textContent = `${pairOf(m, a, b).count} of 30 changed`;
  });
  writePrefs(PREFS_KEY, state);
}

function exportComparison(): void {
  const m = data.months[state.month];
  const pair = pairOf(m, state.a, state.b);
  const fields = (g: number) => [data.columns[data.groups[g][0]].field, data.columns[data.groups[g][1]].field];
  const a = new Set(m.rules[state.a].top30);
  const b = new Set(m.rules[state.b].top30);
  const payload = {
    mode: "replay of saved results",
    month: state.month,
    rule_a: state.a,
    rule_b: state.b,
    top30_a: [...a].map(fields),
    top30_b: [...b].map(fields),
    entered: [...b].filter((g) => !a.has(g)).map(fields),
    left: [...a].filter((g) => !b.has(g)).map(fields),
    changed_count: pair.count,
    group: { fields: fields(state.group), in_top30: Object.fromEntries(data.rules.map((r) => [r.id, inOut(m, r.id, state.group)])) },
    source: { path: m.source, sha256: m.source_sha256 },
    validation: data.provenance.validation,
  };
  downloadJson(`tie-rules-${state.month}-${state.a}-vs-${state.b}.json`, payload, data, [...new Set([...pair.claims, "C3", "C20"])]);
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    data = await loadData();
    if (!built) {
      build();
      state = sanitize(readPrefs<Partial<State>>(PREFS_KEY, {}));
    }
    app.hidden = false;
    update();
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

drawSchematic($("#schematic"));
window.addEventListener("beforeprint", () => document.querySelectorAll("details").forEach((d) => { d.open = true; }));
$("#retry").addEventListener("click", () => void start());
void start();
