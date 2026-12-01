// Loads public/data.json, which build/project_data.py writes from validated results only.
export interface Claim { id: string; text: string; label: string; evidence: string[]; display_values: string[] }
export interface RuleResult { top30: number[]; ranks: number[] }
export interface Pair { count: string; claims: string[] }
export interface Month {
  label: string;
  source: string;
  source_sha256: string;
  heavy_tie: number[];
  rules: Record<string, RuleResult>;
  pairs: Record<string, Pair>;
}
export interface StudyData {
  schema: number;
  package_version: string;
  data_sha256: string;
  claims: Claim[];
  columns: { field: string; label: string }[];
  groups: [number, number][];
  rules: { id: string; label: string; detail: string }[];
  months: Record<string, Month>;
  month_order: string[];
  playback: string[];
  example: { group: number; rank_claim: string; score_claim: string };
  provenance: Record<string, { path: string; sha256: string }>;
}

function shapeOk(d: StudyData): boolean {
  if (d.schema !== 1 || !Array.isArray(d.claims) || !Array.isArray(d.groups) || !Array.isArray(d.rules)) return false;
  if (d.groups.length !== 120 || d.columns?.length !== 16 || d.rules.length !== 5 || d.playback?.length !== 4) return false;
  return d.month_order?.length === 3 && d.month_order.every((m) => {
    const month = d.months?.[m];
    return month && d.rules.every((r) => month.rules[r.id]?.top30.length === 30 && month.rules[r.id].ranks.length === 120);
  });
}

export async function loadData(): Promise<StudyData> {
  const res = await fetch(new URL("data.json", document.baseURI), { cache: "no-store" });
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  const data = (await res.json()) as StudyData;
  if (!shapeOk(data)) throw new Error("unexpected data shape");
  return data;
}
