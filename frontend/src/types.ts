// Mirrors backend/models.py
export interface Finding {
  id: string; category: string; title: string; measurement: string; value: number | null; available: boolean;
  explanation: string; evidence: string[]; method: string; limitations: string; concern: boolean;
}
export interface Scope {
  repository: string; default_branch: string; ref: string | null; total_files: number; source_files_in_tree: number;
  files_inspected: number; bytes_inspected: number; commits_sampled: number; tree_truncated: boolean;
  exclusions: string[]; limitations: string[];
}
export interface Threat { label: string; level: number; factors: string[]; note: string }
export interface Monster {
  name: string; subtitle: string; archetype: "hydra" | "necromancer" | "guardian"; archetype_label: string; artwork: string;
  lore: string; personality: string; oracle_intro: string; oracle_commentary: string; source: "ergo" | "fallback";
}
export interface Quest {
  id: string; title: string; flavour: string; objective: string; finding_ids: string[]; evidence: string[];
  priority: string; effort: string; steps: string[]; victory: string; snippet: string | null;
  issue_title: string; issue_markdown: string; issue_url: string;
}
export interface Telemetry {
  model_id: string | null; latency_ms: number | null; input_tokens: number | null; output_tokens: number | null;
  total_tokens: number | null; attempts: number; note: string | null;
}
export interface SummonResult {
  repository: string; repository_url: string; scope: Scope; findings: Finding[]; threat: Threat; monster: Monster;
  quests: Quest[]; telemetry: Telemetry; analysed_at: string;
}
export interface ProgressEvent { stage: string; status: "active" | "done"; message: string; discovery: string | null }
