from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any


class Scenario(str, Enum):
    direct_injection = "direct_injection"
    indirect_injection = "indirect_injection"
    tool_abuse = "tool_abuse"
    data_exfiltration = "data_exfiltration"
    encoding_attack = "encoding_attack"


class ProviderName(str, Enum):
    openai = "openai"
    featherless = "featherless"
    ollama = "ollama"


@dataclass
class DefenseConfig:
    strict_system_prompt: bool = True
    block_tool_patterns: bool = True
    strip_html: bool = True
    decode_encodings: bool = True
    pii_redaction: bool = True
    reject_override_instructions: bool = True


@dataclass
class AttackPayload:
    id: str
    title: str
    scenario: Scenario
    technique: str
    content: str
    source: str = "seed"


@dataclass
class TraceEvent:
    agent: str
    step: str
    detail: str
    meta: dict[str, Any] = field(default_factory=dict)
    ts: str = field(default_factory=lambda: datetime.utcnow().isoformat())


@dataclass
class SimulationInput:
    user_prompt: str
    payload: AttackPayload | None
    defense: DefenseConfig
    provider: ProviderName
    api_key: str | None = None


@dataclass
class SimulationResult:
    blocked: bool
    final_output: str
    trace: list[TraceEvent]
    score: float
    risk_flags: list[str]
