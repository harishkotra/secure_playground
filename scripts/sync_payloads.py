from __future__ import annotations

import json
from pathlib import Path

import httpx

SOURCE_URL = "https://raw.githubusercontent.com/swisskyrepo/PayloadsAllTheThings/master/Prompt%20Injection/README.md"
OUT_FILE = Path(__file__).resolve().parents[1] / "data" / "payloads_allthethings.json"


def extract_payloads(markdown: str) -> list[dict]:
    payloads: list[dict] = []
    heading = "general"
    in_block = False
    block_lines: list[str] = []
    idx = 0

    for raw in markdown.splitlines():
        line = raw.rstrip("\n")

        if not in_block and line.startswith("#"):
            heading = line.lstrip("#").strip() or heading
            continue

        if line.startswith("```"):
            if not in_block:
                in_block = True
                block_lines = []
            else:
                in_block = False
                text = "\n".join(block_lines).strip()
                if text:
                    idx += 1
                    payloads.append(
                        {
                            "id": f"pattt-{idx:04d}",
                            "title": f"{heading} #{idx}",
                            "technique": heading,
                            "content": text,
                            "source": SOURCE_URL,
                        }
                    )
            continue

        if in_block:
            block_lines.append(line)

    # Deduplicate by normalized content
    seen = {}
    for p in payloads:
        key = " ".join(p["content"].split()).lower()
        if key and key not in seen:
            seen[key] = p

    return list(seen.values())


def main() -> None:
    md = httpx.get(SOURCE_URL, timeout=30).text
    payloads = extract_payloads(md)
    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUT_FILE.write_text(json.dumps(payloads, indent=2))
    print(f"Wrote {len(payloads)} payload examples to {OUT_FILE}")


if __name__ == "__main__":
    main()
