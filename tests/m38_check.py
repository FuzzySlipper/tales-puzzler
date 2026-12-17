#!/usr/bin/env python3
"""Check the M3.8 content coverage ledger and (as batches land) the breadth catalogs."""
from __future__ import annotations

import json
import struct
import sys
from collections import Counter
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
    if objects.get("placeholder_equivalents") != 0:
        print("m38 check: all placeholder-equivalents must be replaced by the M4.4 expansion", file=sys.stderr)
        return 1
    if families.get("expansion_curios") != 21 or objects.get("expansion_entries") != 21:
        print("m38 check: expansion_curios must contain 21 original entries", file=sys.stderr)
        return 1
    if objects.get("secret_entries") != 122:
        print("m38 check: object secret-entry target must be 122", file=sys.stderr)
        return 1
    if objects["secret_entries"] > 218:
        print("m38 check: secret entries must come from the object catalog", file=sys.stderr)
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
    if sum(1 for entry in objects if entry.get("placeholder")) != 0:
        print("m38 check: object catalog must contain no placeholder-equivalents after M4.4", file=sys.stderr)
        return 1
    if sum(1 for entry in objects if entry.get("family") == "expansion_curios") != 21:
        print("m38 check: object catalog must contain 21 M4.4 expansion entries", file=sys.stderr)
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
        allowed_media = {"sheet"}
        if not asset or asset.get("media") not in allowed_media:
            print(f"m38 check: object {oid} sprite {sprite_ref} is not a declared sheet asset", file=sys.stderr)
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
            if asset.get("frame_size") != [32, 32] or asset.get("frame_count") != 1:
                print(f"m38 check: generated object sheet {asset['id']} needs one 32x32 frame", file=sys.stderr)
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
        if entry["family"] == "expansion_curios":
            if spawn.get("weight") != 0 or spawn.get("placements") or entry.get("secret"):
                print(f"m38 check: expansion entry {oid} must be catalog-only, non-secret and weightless", file=sys.stderr)
                return 1
        elif entry["placeholder"]:
            print(f"m38 check: placeholder {oid} should have been replaced in M4.4", file=sys.stderr)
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

    formulas_path = CONTENT / "formulas.json"
    if not formulas_path.exists():
        print("m38 check: formula catalog source is missing", file=sys.stderr)
        return 1
    formula_document = json.loads(formulas_path.read_text())
    formulas = formula_document.get("formulas", [])
    if len(formulas) != 91:
        print(f"m38 check: formula catalog has {len(formulas)} entries, expected 91", file=sys.stderr)
        return 1
    object_ids = set(ids)
    ingredient_slots = 0
    catalyst_slots = 0
    remote_slots = 0
    priority_formulas = 0
    multi_cell_formulas = 0
    ingredient_count_classes = {}
    combination_classes = {}
    quantity_classes = {}
    product_ids = []
    formula_ids = []
    for formula in formulas:
        fid = formula.get("id")
        formula_ids.append(fid)
        product_ids.append(formula.get("product"))
        combination_classes[formula.get("class")] = combination_classes.get(formula.get("class"), 0) + 1
        ingredients = formula.get("ingredients", [])
        ingredient_count_classes[len(ingredients)] = ingredient_count_classes.get(len(ingredients), 0) + 1
        ingredient_slots += len(ingredients)
        if formula.get("priority"):
            priority_formulas += 1
        if formula.get("multi_cell"):
            multi_cell_formulas += 1
        if formula.get("product") not in object_ids:
            print(f"m38 check: formula {fid} product is not in the object catalog", file=sys.stderr)
            return 1
        product_entry = next(entry for entry in objects if entry["id"] == formula["product"])
        if product_entry.get("placeholder"):
            print(f"m38 check: formula {fid} uses a placeholder product", file=sys.stderr)
            return 1
        if len({entry.get("kind") for entry in ingredients}) != len(ingredients):
            print(f"m38 check: formula {fid} repeats an ingredient kind", file=sys.stderr)
            return 1
        for ingredient in ingredients:
            kind = ingredient.get("kind")
            if kind not in object_ids:
                print(f"m38 check: formula {fid} ingredient {kind} is not in the object catalog", file=sys.stderr)
                return 1
            entry = next(entry for entry in objects if entry["id"] == kind)
            if entry.get("placeholder"):
                print(f"m38 check: formula {fid} uses a placeholder ingredient", file=sys.stderr)
                return 1
            if ingredient.get("min", 0) < 1 or ingredient.get("max", 0) < ingredient.get("min", 0):
                print(f"m38 check: formula {fid} has invalid min/max", file=sys.stderr)
                return 1
            if ingredient.get("catalyst"):
                catalyst_slots += 1
            if ingredient.get("remote"):
                remote_slots += 1
            key = f"{ingredient['min']}-{ingredient['max']}"
            quantity_classes[key] = quantity_classes.get(key, 0) + 1
            if ingredient.get("remote") and not ingredient.get("catalyst"):
                pass
        if formula.get("multi_cell") and any(
            next(entry for entry in objects if entry["id"] == ingredient["kind"])["spawn"]["footprint"] == [1, 1]
            for ingredient in ingredients if ingredient.get("kind") == ingredients[0].get("kind")
        ):
            print(f"m38 check: formula {fid} is marked multi-cell but its primary is 1x1", file=sys.stderr)
            return 1

    if len(set(formula_ids)) != 91 or len(set(product_ids)) != 91:
        print("m38 check: formula ids and products must be unique", file=sys.stderr)
        return 1
    if ingredient_slots != 162 or catalyst_slots != 45 or remote_slots != 26:
        print("m38 check: formula ingredient slot/flags totals are wrong", file=sys.stderr)
        return 1
    if priority_formulas != 14 or multi_cell_formulas != 4:
        print("m38 check: formula priority/multi-cell totals are wrong", file=sys.stderr)
        return 1
    expected_ingredient_counts = {1: 28, 2: 55, 3: 8}
    if ingredient_count_classes != expected_ingredient_counts:
        print(f"m38 check: ingredient-count classes are {ingredient_count_classes}", file=sys.stderr)
        return 1
    expected_combinations = {
        "plain": 38, "catalyst_only": 26, "catalyst_remote": 9,
        "catalyst_remote_priority": 6, "remote_only": 4,
        "catalyst_priority": 4, "remote_priority": 4,
    }
    if combination_classes != expected_combinations:
        print(f"m38 check: formula combination classes are {combination_classes}", file=sys.stderr)
        return 1
    expected_quantities = {
        "1-1": 53, "1-999": 44, "2-2": 17, "1-99": 14, "3-999": 6,
        "4-4": 4, "3-3": 4, "1-2": 4, "2-999": 4, "3-99": 3,
        "2-99": 3, "5-999": 2, "5-99": 2, "7-99": 1, "4-999": 1,
    }
    if quantity_classes != expected_quantities:
        print(f"m38 check: formula quantity classes are {quantity_classes}", file=sys.stderr)
        return 1
    if "const M38_FORMULAS" not in content_ts:
        print("m38 check: generated campaign content_data.ts has no M38_FORMULAS", file=sys.stderr)
        return 1

    rooms_path = CONTENT / "rooms.json"
    if not rooms_path.exists():
        print("m38 check: room plan source is missing", file=sys.stderr)
        return 1
    room_document = json.loads(rooms_path.read_text())
    rooms = room_document.get("rooms", [])
    if len(rooms) != 60 or room_document.get("grid") != [6, 8]:
        print("m38 check: room catalog must contain 60 plans on a 6x8 grid", file=sys.stderr)
        return 1
    formula_ingredients = {ingredient["kind"] for formula in formulas for ingredient in formula["ingredients"]}
    room_family_counts = Counter()
    room_caps = Counter()
    room_flags = Counter()
    room_ids = []
    room_feature_ids = set()
    for room in rooms:
        rid = room.get("id")
        room_ids.append(rid)
        room_family_counts[room.get("family")] += 1
        room_caps[str(room.get("max_placements"))] += 1
        for flag in ("lockless", "no_weather", "dont_teleport_objects_in", "closed_side"):
            room_flags[flag] += 1 if room.get("flags", {}).get(flag) else 0
        grid = room.get("grid", [])
        if len(grid) != 8 or any(len(row) != 6 for row in grid):
            print(f"m38 check: room {rid} is not 6x8", file=sys.stderr)
            return 1
        legend = room.get("legend", {})
        features = room.get("features", {})
        if not isinstance(legend, dict) or not isinstance(features, dict):
            print(f"m38 check: room {rid} needs legend and feature maps", file=sys.stderr)
            return 1
        used = {glyph for row in grid for glyph in row}
        if not used.issubset(set(legend)):
            print(f"m38 check: room {rid} uses a glyph outside its legend", file=sys.stderr)
            return 1
        for glyph, feature in features.items():
            if feature not in object_ids:
                print(f"m38 check: room {rid} feature {feature} is not in the object catalog", file=sys.stderr)
                return 1
            entry = next(entry for entry in objects if entry["id"] == feature)
            if entry.get("placeholder") or entry.get("family") == "expansion_curios" or feature in formula_ingredients:
                print(f"m38 check: room {rid} feature {feature} must not be a placeholder, expansion entry or formula ingredient", file=sys.stderr)
                return 1
            room_feature_ids.add(feature)
        if (room.get("lock_legend") is None) != bool(room["flags"]["lockless"]):
            print(f"m38 check: room {rid} lock legend and lockless flag disagree", file=sys.stderr)
            return 1
    if Counter(room_family_counts.values()) != Counter({10: 6}):
        print(f"m38 check: room family counts are {dict(room_family_counts)}", file=sys.stderr)
        return 1
    if room_flags != Counter({"closed_side": 43, "no_weather": 8, "dont_teleport_objects_in": 7, "lockless": 3}):
        print(f"m38 check: room flags are {dict(room_flags)}", file=sys.stderr)
        return 1
    if room_caps != Counter({"1": 52, "2": 3, "unlimited": 3, "3": 1, "10": 1}):
        print(f"m38 check: room career placement caps are {dict(room_caps)}", file=sys.stderr)
        return 1
    if len(set(room_ids)) != 60:
        print("m38 check: room ids must be unique", file=sys.stderr)
        return 1
    if sum(1 for room in rooms if room.get("min_year") == 1) < 30:
        print("m38 check: too few year-one room plans", file=sys.stderr)
        return 1

    fragments_path = ROOT / "modules" / "road-cover" / "fragments" / "m38_rooms.json"
    if not fragments_path.exists():
        print("m38 check: generated room fragments are missing", file=sys.stderr)
        return 1
    fragment_defs = json.loads(fragments_path.read_text())
    if len(fragment_defs) != 60 or {entry.get("id") for entry in fragment_defs} != set(room_ids):
        print("m38 check: fragment pool does not match the room catalog", file=sys.stderr)
        return 1
    for fragment, room in zip(fragment_defs, rooms):
        if fragment.get("rows") != room["grid"] or fragment.get("legend") != room["legend"] or fragment.get("features") != room["features"]:
            print(f"m38 check: fragment {fragment.get('id')} diverged from its room plan", file=sys.stderr)
            return 1

    generator_path = ROOT / "modules" / "road-cover" / "generators" / "hearthwood_3x3.json"
    if not generator_path.exists():
        print("m38 check: 3x3 content-world generator is missing", file=sys.stderr)
        return 1
    generator = json.loads(generator_path.read_text())
    if generator.get("id") != "hearthwood_3x3" or generator.get("emit", {}).get("id") != "content_world":
        print("m38 check: 3x3 generator id/emitted area id is wrong", file=sys.stderr)
        return 1
    layers = generator.get("layers", [])
    grid_layer = next((layer for layer in layers if layer.get("step") == "room_grid"), None)
    if not grid_layer or grid_layer.get("cols") != "3" or grid_layer.get("rows") != "3" or grid_layer.get("room_width") != 6 or grid_layer.get("room_height") != 8:
        print("m38 check: 3x3 generator grid layer is wrong", file=sys.stderr)
        return 1
    stamp_layers = [layer for layer in layers if layer.get("step") == "stamp"]
    if len(stamp_layers) != 9 or any(len(layer.get("fragments", [])) != 60 for layer in stamp_layers):
        print("m38 check: 3x3 generator must stamp nine room interiors from the 60-plan pool", file=sys.stderr)
        return 1
    stamp_ids = {entry.get("fragment") for layer in stamp_layers for entry in layer.get("fragments", [])}
    if stamp_ids != set(room_ids):
        print("m38 check: 3x3 generator stamp pool does not cover the room catalog", file=sys.stderr)
        return 1
    key_object = room_document.get("key_object")
    emitted_features = set(generator.get("emit", {}).get("objects", {}))
    if key_object not in emitted_features or not room_feature_ids.issubset(emitted_features):
        print("m38 check: 3x3 generator is missing emitted feature objects", file=sys.stderr)
        return 1
    requirements = generator.get("require", [])
    if not any(req.get("key_group") == key_object and req.get("count") == 3 and req.get("behind_lock") for req in requirements):
        print("m38 check: 3x3 generator is missing the reachable key-group requirement", file=sys.stderr)
        return 1
    if not any(req.get("holds") == "gen.count.room == 9" for req in requirements):
        print("m38 check: 3x3 generator is missing the nine-room requirement", file=sys.stderr)
        return 1

    secrets_path = CONTENT / "secrets.json"
    effects_path = CONTENT / "effects.json"
    if not secrets_path.exists() or not effects_path.exists():
        print("m38 check: secret or effect source is missing", file=sys.stderr)
        return 1
    secret_document = json.loads(secrets_path.read_text())
    secret_entries = secret_document.get("secrets", [])
    if len(secret_entries) != 122:
        print("m38 check: secret catalog must contain 122 entries", file=sys.stderr)
        return 1
    flagged = {entry["id"] for entry in objects if entry.get("secret")}
    if {entry.get("object") for entry in secret_entries} != flagged:
        print("m38 check: secret entries do not match the flagged object catalog", file=sys.stderr)
        return 1
    if len({entry.get("id") for entry in secret_entries}) != 122 or len({entry.get("object") for entry in secret_entries}) != 122:
        print("m38 check: secret ids and objects must be unique", file=sys.stderr)
        return 1
    for entry in secret_entries:
        object_entry = next(o for o in objects if o["id"] == entry["object"])
        if entry.get("condition") not in {"area", "adjacent", "carry"}:
            print(f"m38 check: secret {entry.get('id')} has an unknown condition", file=sys.stderr)
            return 1
        if entry.get("yearly_cap", 0) < 1 or entry.get("career_cap", 0) < 1 or not entry.get("text"):
            print(f"m38 check: secret {entry.get('id')} needs caps and a text readout", file=sys.stderr)
            return 1
        if entry.get("name") != object_entry["name"] or entry.get("family") != object_entry["family"]:
            print(f"m38 check: secret {entry.get('id')} drifted from its object", file=sys.stderr)
            return 1

    effect_document = json.loads(effects_path.read_text())
    effect_entries = effect_document.get("effects", [])
    if len(effect_entries) != 42:
        print("m38 check: effect pool must contain 42 entries", file=sys.stderr)
        return 1
    expected_effect_families = {
        "bond": 10, "weather": 6, "resource": 8, "charm": 6,
        "curiosity": 6, "legacy": 6,
    }
    effect_families = Counter(entry.get("family") for entry in effect_entries)
    if dict(effect_families) != expected_effect_families:
        print(f"m38 check: effect families are {dict(effect_families)}", file=sys.stderr)
        return 1
    if len({entry.get("id") for entry in effect_entries}) != 42 or len({entry.get("name") for entry in effect_entries}) != 42:
        print("m38 check: effect ids and names must be unique", file=sys.stderr)
        return 1
    rules_items = json.loads((ROOT / "modules" / "road-rules" / "items.json").read_text())
    charm_ids = {item["id"] for item in rules_items if item.get("type") == "item" and item.get("kind") == "charm"}
    cover_variables = json.loads((ROOT / "modules" / "road-cover" / "variables.json").read_text())
    trophy_ids = {entry["id"].removeprefix("trophy_") for entry in cover_variables if entry["id"].startswith("trophy_")}
    valid_weathers = {"Cold Snap", "Still Air", "Deep Snow", "Blizzard"}
    secret_ids = {entry["id"] for entry in secret_entries}
    valid_currencies = {"hearth_mark", "timber", "berries", "herbs"}
    effect_action_counts = Counter()
    for entry in effect_entries:
        condition = entry.get("condition", {})
        action = entry.get("action", {})
        if entry.get("yearly_cap", 0) < 1 or entry.get("career_cap", 0) < 1 or not entry.get("text"):
            print(f"m38 check: effect {entry.get('id')} needs caps and narrative text", file=sys.stderr)
            return 1
        if condition.get("min_year", 1) < 1 or condition.get("max_year", 15) > 15:
            print(f"m38 check: effect {entry.get('id')} has an invalid year range", file=sys.stderr)
            return 1
        if not set(condition.get("terrain", [])).issubset(valid_terrains):
            print(f"m38 check: effect {entry.get('id')} has an unknown terrain condition", file=sys.stderr)
            return 1
        if not set(condition.get("weather", [])).issubset(valid_weathers):
            print(f"m38 check: effect {entry.get('id')} has an unknown weather condition", file=sys.stderr)
            return 1
        if "missing_charm" in condition and condition["missing_charm"].removeprefix("road-rules:") not in charm_ids:
            print(f"m38 check: effect {entry.get('id')} references an unknown charm", file=sys.stderr)
            return 1
        if "missing_trophy" in condition and condition["missing_trophy"] not in trophy_ids:
            print(f"m38 check: effect {entry.get('id')} references an unknown trophy", file=sys.stderr)
            return 1
        if "missing_secret" in condition and condition["missing_secret"] not in secret_ids:
            print(f"m38 check: effect {entry.get('id')} references an unknown secret", file=sys.stderr)
            return 1
        kind = action.get("kind")
        effect_action_counts[kind] += 1
        if kind == "bond":
            if action.get("npc") not in {"marlow", "tansy", "bram", "elowen", "rowan", "juniper"}:
                print(f"m38 check: effect {entry.get('id')} names an unknown neighbour", file=sys.stderr)
                return 1
        elif kind == "energy":
            if action.get("amount", 0) < 1:
                print(f"m38 check: effect {entry.get('id')} needs a positive energy amount", file=sys.stderr)
                return 1
        elif kind == "resource":
            if action.get("currency") not in valid_currencies or action.get("amount", 0) < 1:
                print(f"m38 check: effect {entry.get('id')} needs a valid resource", file=sys.stderr)
                return 1
        elif kind == "charm":
            if action.get("item", "").removeprefix("road-rules:") not in charm_ids:
                print(f"m38 check: effect {entry.get('id')} grants an unknown charm", file=sys.stderr)
                return 1
        elif kind == "trophy":
            if action.get("trophy") not in trophy_ids:
                print(f"m38 check: effect {entry.get('id')} grants an unknown trophy", file=sys.stderr)
                return 1
        elif kind == "secret":
            if action.get("secret") not in secret_ids:
                print(f"m38 check: effect {entry.get('id')} reveals an unknown secret", file=sys.stderr)
                return 1
        else:
            print(f"m38 check: effect {entry.get('id')} has unknown action {kind}", file=sys.stderr)
            return 1
    if dict(effect_action_counts) != {"bond": 10, "energy": 6, "resource": 8, "charm": 6, "trophy": 6, "secret": 6}:
        print(f"m38 check: effect action counts are {dict(effect_action_counts)}", file=sys.stderr)
        return 1
    if "const M38_SECRETS" not in content_ts or "const M38_EFFECTS" not in content_ts:
        print("m38 check: generated content_data.ts has no secret/effect arrays", file=sys.stderr)
        return 1

    print("ok m38 coverage ledger, catalogs and worlds: 218 objects, 0 placeholders, 21 expansion entries, 122 secrets, 194 new icons, 91 formulas, 60 rooms, 3x3 generator, 42 effects")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
