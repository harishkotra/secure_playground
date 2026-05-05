from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

LEADERBOARD_FILE = Path(__file__).resolve().parents[3] / "data" / "leaderboard.json"


def load_leaderboard() -> list[dict]:
    if not LEADERBOARD_FILE.exists():
        return []
    try:
        return json.loads(LEADERBOARD_FILE.read_text())
    except Exception:
        return []


def save_score(entry: dict) -> None:
    rows = load_leaderboard()
    rows.append(entry)
    rows = sorted(rows, key=lambda x: x.get("score", 0), reverse=True)[:200]
    LEADERBOARD_FILE.parent.mkdir(parents=True, exist_ok=True)
    LEADERBOARD_FILE.write_text(json.dumps(rows, indent=2))
