#!/usr/bin/env python3
"""Generate the 122 M3.8 secret/discovery entries from the flagged catalog."""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
OBJECTS = json.loads((HERE / "objects.json").read_text())["objects"]
OUT = HERE / "secrets.json"


def condition_for(entry: dict) -> str:
    if entry["family"] == "secrets_curios" and entry["movable"]:
        return "carry"
    if entry["blocking"]:
        return "adjacent"
    return "area"


def main() -> None:
    highlighted = [entry for entry in OBJECTS if entry.get("secret")]
    assert len(highlighted) == 122
    secrets = []
    for index, entry in enumerate(highlighted, 1):
        secrets.append({
            "id": f"m38_secret_{index:03d}",
            "object": entry["id"],
            "name": entry["name"],
            "family": entry["family"],
            "condition": condition_for(entry),
            "yearly_cap": 1,
            "career_cap": 1,
            "text": entry["description"],
        })
    assert len({entry["object"] for entry in secrets}) == 122
    conditions = Counter(entry["condition"] for entry in secrets)
    assert set(conditions).issubset({"area", "adjacent", "carry"})
    document = {
        "schema": "road-m38-secrets-v1",
        "counts": {
            "total": 122,
            "conditions": dict(conditions),
            "families": dict(Counter(entry["family"] for entry in secrets)),
        },
        "secrets": secrets,
    }
    OUT.write_text(json.dumps(document, indent=2, ensure_ascii=False) + "\n")
    print(f"wrote {OUT} with {len(secrets)} secrets ({dict(conditions)})")


if __name__ == "__main__":
    main()
