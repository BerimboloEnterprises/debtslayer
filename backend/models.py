"""API contract. Mirrored by frontend/src/types.ts."""
from typing import Literal, Optional

from pydantic import BaseModel, Field

Archetype = Literal["hydra", "necromancer", "guardian"]


class Finding(BaseModel):
    id: str
    category: str
    title: str
    measurement: str  # headline, human-readable ("47 markers")
    value: Optional[float] = None  # numeric where meaningful; None = unavailable
    available: bool = True
    explanation: str
    evidence: list[str] = Field(default_factory=list)  # e.g. "src/app.py (12 markers)"
    method: str
    limitations: str
    concern: bool = False


class Scope(BaseModel):
    repository: str
    default_branch: str
    ref: Optional[str] = None
    total_files: int
    source_files_in_tree: int
    files_inspected: int
    bytes_inspected: int
    commits_sampled: int
    tree_truncated: bool
    exclusions: list[str]
    limitations: list[str]


class Threat(BaseModel):
    label: str
    level: int  # 0..5
    factors: list[str]
    note: str = "Playful heuristic derived from the findings above. Not an industry-standard quality or security score."


class OracleQuestIn(BaseModel):
    """What Ergo is allowed to author for a quest."""
    title: str
    flavour: str
    objective: str
    finding_ids: list[str]
    priority: Literal["high", "medium", "low"]
    effort: Literal["small", "medium", "large"]
    steps: list[str]
    victory: str
    snippet: Optional[str] = None


class ErgoOutput(BaseModel):
    monster_name: str
    subtitle: str
    lore: str
    personality: str
    oracle_intro: str
    oracle_commentary: str
    quests: list[OracleQuestIn]


class Quest(BaseModel):
    id: str
    title: str
    flavour: str
    objective: str
    finding_ids: list[str]
    evidence: list[str]  # taken from verified findings, never from the model
    priority: str
    effort: str
    steps: list[str]
    victory: str
    snippet: Optional[str] = None
    issue_title: str
    issue_markdown: str
    issue_url: str


class Monster(BaseModel):
    name: str
    subtitle: str
    archetype: Archetype
    archetype_label: str
    artwork: str  # static asset id
    lore: str
    personality: str
    oracle_intro: str
    oracle_commentary: str
    source: Literal["ergo", "fallback"]


class Telemetry(BaseModel):
    model_id: Optional[str] = None
    latency_ms: Optional[int] = None
    input_tokens: Optional[int] = None
    output_tokens: Optional[int] = None
    total_tokens: Optional[int] = None
    attempts: int = 0
    note: Optional[str] = None


class SummonResult(BaseModel):
    repository: str
    repository_url: str
    scope: Scope
    findings: list[Finding]
    threat: Threat
    monster: Monster
    quests: list[Quest]
    telemetry: Telemetry
    analysed_at: str
