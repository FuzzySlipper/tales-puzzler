#!/usr/bin/env python3
"""Check the M3.8 content coverage ledger and (as batches land) the breadth catalogs."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "modules" / "road-cover" / "source" / "content"
COVERAGE = CONTENT / "coverage.json"


def main() -> int:
    if not COVERAGE.exists():
        print("m38 check: coverage ledger is missing", file=sys.stderr)
        return 1
    coverage = json.loads(COVERAGE.read_text())
    calibration = coverage.get("calibration", {})
    hearthwood = coverage.get("hearthwood", {})

    expected = {
        "object_types": 218,
        "placeholder_equivalents": 21,
        "formula_classes": 91,
        "room_equivalents": 60,
        "secrets": 122,
        "effects": 42,
        "world_grid": [3, 3],
    }
    for key, value in expected.items():
        if calibration.get(key) != value:
            print(f"m38 check: calibration {key} is {calibration.get(key)!r}, expected {value!r}", file=sys.stderr)
            return 1

    objects = hearthwood.get("objects", {})
    families = objects.get("families", {})
    if sum(families.values()) != 218 or objects.get("total") != 218:
        print("m38 check: object family counts do not sum to 218", file=sys.stderr)
        return 1
    if objects.get("placeholder_equivalents") != 21:
        print("m38 check: object placeholder-equivalent target must be 21", file=sys.stderr)
        return 1
    if families.get("placeholder_equivalents") != 21:
        print("m38 check: placeholder-equivalents must have their own object family", file=sys.stderr)
        return 1
    if objects.get("secret_entries") != 122:
        print("m38 check: object secret-entry target must be 122", file=sys.stderr)
        return 1
    non_placeholder = 218 - 21
    if objects["secret_entries"] > non_placeholder:
        print("m38 check: secret entries must come from authored (non-placeholder) object entries", file=sys.stderr)
        return 1

    formulas = hearthwood.get("formulas", {})
    ingredient_counts = formulas.get("ingredient_counts", {})
    if sum(ingredient_counts.values()) != 91 or formulas.get("total") != 91:
        print("m38 check: formula ingredient-count classes do not sum to 91", file=sys.stderr)
        return 1
    slots = ingredient_counts.get("single", 0) + 2 * ingredient_counts.get("pair", 0) + 3 * ingredient_counts.get("triple", 0)
    if slots != 162 or formulas.get("ingredient_slots") != 162:
        print("m38 check: formula ingredient slots must sum to 162", file=sys.stderr)
        return 1
    combinations = formulas.get("combination_classes", {})
    if sum(combinations.values()) != 91:
        print("m38 check: formula combination classes do not sum to 91", file=sys.stderr)
        return 1
    catalysts = sum(combinations.get(key, 0) for key in ("catalyst_only", "catalyst_remote", "catalyst_remote_priority", "catalyst_priority"))
    remotes = sum(combinations.get(key, 0) for key in ("catalyst_remote", "catalyst_remote_priority", "remote_only", "remote_priority"))
    priorities = sum(combinations.get(key, 0) for key in ("catalyst_remote_priority", "catalyst_priority", "remote_priority"))
    if catalysts != 45 or formulas.get("catalyst_ingredients") != 45:
        print("m38 check: catalyst class total must be 45", file=sys.stderr)
        return 1
    if remotes != 23 or formulas.get("remote_or_non_touching_ingredients") != 26:
        print("m38 check: remote formula/ingredient class totals are inconsistent", file=sys.stderr)
        return 1
    if priorities != 14 or formulas.get("priority_formulas") != 14:
        print("m38 check: priority formula total must be 14", file=sys.stderr)
        return 1
    if formulas.get("multi_cell_formulas") != 4:
        print("m38 check: multi-cell formula target must be 4", file=sys.stderr)
        return 1

    rooms = hearthwood.get("rooms", {})
    if sum(rooms.get("families", {}).values()) != 60 or rooms.get("total") != 60:
        print("m38 check: room family counts do not sum to 60", file=sys.stderr)
        return 1
    if rooms.get("grid") != [6, 8]:
        print("m38 check: room grid target must be 6x8", file=sys.stderr)
        return 1
    if sum(rooms.get("max_placements_in_career", {}).values()) != 60:
        print("m38 check: room career-placement classes do not sum to 60", file=sys.stderr)
        return 1
    if rooms.get("lockless") != 3 or rooms.get("no_weather") != 8 or rooms.get("dont_teleport_objects_in") != 7:
        print("m38 check: room special-class counts are off", file=sys.stderr)
        return 1

    if hearthwood.get("secrets") != 122 or hearthwood.get("effects") != 42:
        print("m38 check: secret/effect totals must be 122/42", file=sys.stderr)
        return 1
    if sum(hearthwood.get("effect_families", {}).values()) != 42:
        print("m38 check: effect family counts do not sum to 42", file=sys.stderr)
        return 1
    if hearthwood.get("world_grid") != [3, 3]:
        print("m38 check: generated world target must be 3x3", file=sys.stderr)
        return 1

    print("ok m38 coverage ledger: 218 objects, 91 formula classes, 60 rooms, 122 secrets, 42 effects, 3x3 world")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
