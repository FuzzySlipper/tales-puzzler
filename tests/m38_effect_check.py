#!/usr/bin/env python3
"""Check that the full-career transcript exercises all 42 effects within caps."""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GOLDEN = ROOT / "tests" / "golden" / "m3-full-career.txt"
EFFECTS = ROOT / "modules" / "road-cover" / "source" / "content" / "effects.json"
SECRET_GOLDEN = ROOT / "tests" / "golden" / "m38-secrets.txt"


def main() -> int:
    effects = json.loads(EFFECTS.read_text())["effects"]
    golden = GOLDEN.read_text().splitlines()
    lines = [line for line in golden if "effect_career is now " in line]
    if not lines:
        print("m38 effect check: full-career transcript has no effect career counters", file=__import__("sys").stderr)
        return 1
    raw = lines[-1].split("effect_career is now ", 1)[1].rstrip(".")
    counts: dict[str, int] = {}
    for part in raw.split("|"):
        if not part:
            continue
        name, number = part.split(":")
        counts[name] = int(number)
    missing = [entry["id"] for entry in effects if counts.get(entry["id"], 0) < 1]
    over = [entry["id"] for entry in effects if counts.get(entry["id"], 0) > entry["career_cap"]]
    if missing or over:
        print(f"m38 effect check: missing={missing} over_cap={over}", file=__import__("sys").stderr)
        return 1
    families = Counter(entry["family"] for entry in effects)
    if families != Counter({"bond": 10, "weather": 6, "resource": 8, "charm": 6, "curiosity": 6, "legacy": 6}):
        print(f"m38 effect check: families are {dict(families)}", file=__import__("sys").stderr)
        return 1
    secret_golden = SECRET_GOLDEN.read_text()
    for needle in ("Secret found — Fallen Branch", "Secret found — Lost Folk", "History (2):", "The Secret Almanac", "Effects — 42 in the year-handoff pool."):
        if needle not in secret_golden:
            print(f"m38 effect check: secrets/effects transcript lacks {needle!r}", file=__import__("sys").stderr)
            return 1
    print(f"ok m38 effects: full-career transcript exercises all {len(effects)} effects within career caps; secrets/effects text commands proved")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
