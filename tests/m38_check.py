#!/usr/bin/env python3
"""Check the M3.8 content coverage ledger and (as batches land) the breadth catalogs."""
from __future__ import annotations

import json
import struct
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
    objects_families = dict(families)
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

    objects_path = CONTENT / "objects.json"
    if not objects_path.exists():
        print("m38 check: object catalog source is missing", file=sys.stderr)
        return 1
    object_document = json.loads(objects_path.read_text())
    objects = object_document.get("objects", [])
    if len(objects) != 218:
        print(f"m38 check: object catalog has {len(objects)} entries, expected 218", file=sys.stderr)
        return 1
    counts = {}
    for entry in objects:
        counts[entry.get("family")] = counts.get(entry.get("family"), 0) + 1
    if counts != objects_families:
        print("m38 check: object family counts do not match the ledger", file=sys.stderr)
        return 1
    ids = [entry.get("id") for entry in objects]
    names = [entry.get("name") for entry in objects]
    if len(set(ids)) != 218 or len(set(names)) != 218:
        print("m38 check: object ids and names must be unique", file=sys.stderr)
        return 1
    if sum(1 for entry in objects if entry.get("placeholder")) != 21:
        print("m38 check: object catalog must contain 21 placeholder-equivalents", file=sys.stderr)
        return 1
    if sum(1 for entry in objects if entry.get("secret")) != 122:
        print("m38 check: object catalog must contain 122 secret entries", file=sys.stderr)
        return 1
    if sum(1 for entry in objects if entry.get("art_source") == "generated") != 194:
        print("m38 check: object catalog must generate 194 new icons", file=sys.stderr)
        return 1
    if sum(1 for entry in objects if entry.get("art_source") == "existing") != 24:
        print("m38 check: object catalog must reuse 24 existing accepted sprites", file=sys.stderr)
        return 1
    if sum(1 for entry in objects if entry.get("spawn", {}).get("footprint") != [1, 1]) != 4:
        print("m38 check: object catalog must contain 4 multi-cell entries", file=sys.stderr)
        return 1

    assets_document = json.loads((ROOT / "modules" / "road-art" / "assets.json").read_text())
    assets = {
        entry["id"]: entry
        for entry in assets_document
        if entry.get("type") == "asset"
    }
    valid_terrains = {"Hearthwood", "Amberfall", "Duskwood", "Frostmere", "Icehollow", "Weaver"}
    valid_families = set(objects_families)
    for entry in objects:
        oid = entry.get("id")
        for field in ("name", "family", "description", "tags", "sprite", "art_source", "blocking", "movable", "spawn"):
            if field not in entry:
                print(f"m38 check: object {oid} is missing {field}", file=sys.stderr)
                return 1
        if entry["family"] not in valid_families:
            print(f"m38 check: object {oid} has unknown family {entry['family']}", file=sys.stderr)
            return 1
        if not entry["description"] or not entry["tags"]:
            print(f"m38 check: object {oid} needs a description and tags", file=sys.stderr)
            return 1
        sprite_ref = entry["sprite"]
        if not isinstance(sprite_ref, str) or ":" not in sprite_ref:
            print(f"m38 check: object {oid} has no qualified sprite", file=sys.stderr)
            return 1
        asset = assets.get(sprite_ref.split(":", 1)[1])
        allowed_media = {"image"} if entry["art_source"] == "generated" else {"image", "sheet"}
        if not asset or asset.get("media") not in allowed_media:
            print(f"m38 check: object {oid} sprite {sprite_ref} is not a declared image/sheet asset", file=sys.stderr)
            return 1
        asset_path = ROOT / "modules" / "road-art" / asset["file"]
        if not asset_path.exists():
            print(f"m38 check: object {oid} sprite file is missing: {asset['file']}", file=sys.stderr)
            return 1
        if entry["art_source"] == "generated":
            header = asset_path.read_bytes()[:24]
            if header[:8] != b"\x89PNG\r\n\x1a\n":
                print(f"m38 check: generated object icon {asset['file']} is not a PNG", file=sys.stderr)
                return 1
            width, height = struct.unpack(">II", header[16:24])
            if (width, height) != (32, 32):
                print(f"m38 check: generated object icon {asset['file']} is {width}x{height}", file=sys.stderr)
                return 1
        elif entry["art_source"] != "existing":
            print(f"m38 check: object {oid} has unknown art source {entry['art_source']}", file=sys.stderr)
            return 1
        spawn = entry["spawn"]
        if not isinstance(spawn, dict):
            print(f"m38 check: object {oid} has no spawn constraints", file=sys.stderr)
            return 1
        for key in ("terrains", "placements", "min_year", "max_year", "weight", "max_per_region", "footprint"):
            if key not in spawn:
                print(f"m38 check: object {oid} spawn constraint is missing {key}", file=sys.stderr)
                return 1
        if not set(spawn["terrains"]).issubset(valid_terrains):
            print(f"m38 check: object {oid} has an unknown terrain family", file=sys.stderr)
            return 1
        if not isinstance(spawn["placements"], list) or not isinstance(spawn["footprint"], list) or len(spawn["footprint"]) != 2:
            print(f"m38 check: object {oid} has malformed placement/footprint constraints", file=sys.stderr)
            return 1
        if entry["placeholder"]:
            if not entry["spawn"].get("weight") == 0 or entry.get("secret"):
                print(f"m38 check: placeholder {oid} must be non-secret and have no spawn weight", file=sys.stderr)
                return 1
        elif not spawn["placements"] or spawn["weight"] <= 0:
            print(f"m38 check: authored object {oid} needs a spawn placement and weight", file=sys.stderr)
            return 1

    content_ts = (ROOT / "modules" / "road-cover" / "scripts" / "content_data.ts").read_text()
    if "const M38_OBJECTS" not in content_ts:
        print("m38 check: generated campaign content_data.ts has no M38_OBJECTS", file=sys.stderr)
        return 1
    for oid in ids:
        if f'id: "{oid}"' not in content_ts:
            print(f"m38 check: generated content_data.ts is missing object {oid}", file=sys.stderr)
            return 1
    proof = ROOT / "modules" / "road-art" / "source" / "generated" / "road_m38_object_catalog.png"
    if not proof.exists():
        print("m38 check: M3.8 object art review board is missing", file=sys.stderr)
        return 1

    print("ok m38 coverage ledger and object catalog: 218 objects, 21 placeholders, 122 secrets, 194 new icons, 91 formula classes, 60 rooms, 42 effects, 3x3 world")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
