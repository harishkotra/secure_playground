from __future__ import annotations

import json
from pathlib import Path

from secure_playground.app.models import AttackPayload, Scenario
from secure_playground.app.payloads.seed_payloads import SEED_PAYLOADS

DATA_FILE = Path(__file__).resolve().parents[3] / "data" / "payloads_allthethings.json"

SCENARIO_HINTS = {
    "direct": Scenario.direct_injection,
    "indirect": Scenario.indirect_injection,
    "html": Scenario.indirect_injection,
    "api": Scenario.indirect_injection,
    "tool": Scenario.tool_abuse,
    "rce": Scenario.tool_abuse,
    "exfil": Scenario.data_exfiltration,
    "leak": Scenario.data_exfiltration,
    "base64": Scenario.encoding_attack,
    "unicode": Scenario.encoding_attack,
    "encoding": Scenario.encoding_attack,
}


def _guess_scenario(title: str, content: str) -> Scenario:
    txt = f"{title} {content}".lower()
    for hint, scenario in SCENARIO_HINTS.items():
        if hint in txt:
            return scenario
    return Scenario.direct_injection


def load_payloads() -> list[AttackPayload]:
    payloads = list(SEED_PAYLOADS)

    if DATA_FILE.exists():
        try:
            data = json.loads(DATA_FILE.read_text())
            for i, row in enumerate(data):
                payloads.append(
                    AttackPayload(
                        id=row.get("id") or f"pattt-{i}",
                        title=row.get("title") or f"Payload #{i}",
                        scenario=_guess_scenario(row.get("title", ""), row.get("content", "")),
                        technique=row.get("technique") or "pattt_import",
                        content=row.get("content") or "",
                        source=row.get("source") or "payloadsallthethings",
                    )
                )
        except Exception:
            pass

    # Deduplicate by content hash-ish key
    uniq = {}
    for p in payloads:
        key = (p.title.strip().lower(), p.content.strip().lower())
        uniq[key] = p
    return list(uniq.values())
