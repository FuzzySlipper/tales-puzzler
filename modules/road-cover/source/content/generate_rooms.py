#!/usr/bin/env python3
"""Generate the 60 original M3.8 Hearthwood room plans and their fragments."""
from __future__ import annotations

import json
import random
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OBJECTS = json.loads((HERE / "objects.json").read_text())["objects"]
FORMULAS = json.loads((HERE / "formulas.json").read_text())["formulas"]
OUT = HERE / "rooms.json"
FRAGMENTS = ROOT / "modules" / "road-cover" / "fragments" / "m38_rooms.json"

FAMILIES = ["Hearthwood", "Amberfall", "Duskwood", "Frostmere", "Icehollow", "Weaver"]
KEY_OBJECT = "m38_mist_bloom"
ADJECTIVES = ["Mossy", "Quiet", "Bright", "Copper", "Ember", "Frost", "Tidal", "Woven", "High", "Soft"]
NOUNS = ["Nook", "Path", "Hollow", "Glade", "Rookery", "Larder", "Reach", "Dell", "Cellar", "Priory"]
OPTIONAL_CELLS = [(x, y) for y in (1, 2, 3, 5, 6) for x in (1, 2, 4)]
SIDE_GROUPS = [
    [(1, 1), (1, 2), (1, 3)],
    [(2, 1), (2, 2), (2, 3)],
    [(4, 1), (4, 2), (4, 3)],
    [(1, 5), (1, 6), (2, 5), (2, 6)],
    [(4, 5), (4, 6)],
]
# Terrain families also carry a small original layout flavor.
FAMILY_OBSTACLE = {
    "Hearthwood": "#", "Amberfall": "#", "Duskwood": "w",
    "Frostmere": "w", "Icehollow": "#", "Weaver": "w",
}

INGREDIENTS = {i["kind"] for formula in FORMULAS for i in formula["ingredients"]}
KEY_OBJECT_OBJ = next(entry for entry in OBJECTS if entry["id"] == KEY_OBJECT)


def room_plan_candidates() -> list[dict]:
    generated = []
    for entry in OBJECTS:
        if entry["art_source"] != "generated" or entry["placeholder"]:
            continue
        if entry["id"] in INGREDIENTS or entry["id"] == KEY_OBJECT:
            continue
        if "forest" not in entry["spawn"]["placements"] or entry["spawn"]["footprint"] != [1, 1]:
            continue
        if entry["family"] == "lost_folk":
            continue
        generated.append(entry)
    existing_ids = {"flower", "mushroom", "sapling", "boulder", "lantern", "berry_basket", "wood_bundle"}
    existing = [
        entry for entry in OBJECTS
        if entry["id"] in existing_ids and entry["id"] not in INGREDIENTS and entry["id"] != KEY_OBJECT
    ]
    return sorted(generated + existing, key=lambda entry: entry["id"])


def main() -> None:
    candidates = room_plan_candidates()
    year1 = [entry for entry in candidates if entry["spawn"]["min_year"] <= 1]
    year2 = [entry for entry in candidates if entry["spawn"]["min_year"] > 1]
    if not year1 or not year2:
        raise RuntimeError("both year-one and later room decoration pools are required")

    # Deterministic career cap and flag assignment.
    rng = random.Random("m38-room-layout")
    order = list(range(60))
    rng.shuffle(order)
    caps = ["1"] * 52 + ["2"] * 3 + ["3"] + ["10"] + ["unlimited"] * 3
    assert len(caps) == 60
    cap_for = {index: cap for index, cap in zip(order, caps)}
    selected = list(range(60))
    rng.shuffle(selected)
    closed_side = set(selected[:43])
    selected = list(range(60))
    rng.shuffle(selected)
    no_weather = set(selected[:8])
    selected = list(range(60))
    rng.shuffle(selected)
    no_teleport = set(selected[:7])
    selected = list(range(60))
    rng.shuffle(selected)
    lockless = set(selected[:3])

    rooms = []
    fragments = []
    for index in range(60):
        number = index + 1
        family = FAMILIES[index // 10]
        room_id = f"m38_room_{number:02d}"
        rng_room = random.Random(f"m38-room-{room_id}")
        is_closed = index in closed_side
        feature_count = 2 + (index % 3)
        # 20 plans need a later-year object; the remaining 40 are year-one safe.
        wants_later = index % 3 == 2
        features: list[dict] = []
        if wants_later:
            features.append(rng_room.choice(year2))
            pool = year1
        else:
            pool = year1
        while len(features) < feature_count:
            choice = rng_room.choice(pool)
            if choice["id"] not in {entry["id"] for entry in features}:
                features.append(choice)
        min_year = max(entry["spawn"]["min_year"] for entry in features)
        max_year = min(entry["spawn"]["max_year"] for entry in features)

        # Reserve a closed-side obstacle group before placing object glyphs.
        obstacle_cells: list[tuple[int, int]] = []
        if is_closed:
            group = SIDE_GROUPS[index % len(SIDE_GROUPS)]
            obstacle_cells = list(group)
        obstacle_set = set(obstacle_cells)
        available = [cell for cell in OPTIONAL_CELLS if cell not in obstacle_set]
        rng_room.shuffle(available)
        feature_cells = available[:feature_count]

        # Base 6x8 interior: outer ring and centre cross stay passable.
        grid = [["f"] * 6 for _ in range(8)]
        for x, y in obstacle_cells:
            grid[y][x] = FAMILY_OBSTACLE[family]
        # A little path flavor in unused optional cells for two families.
        leftover = [cell for cell in available[feature_count:]]
        if family in ("Amberfall", "Weaver"):
            for x, y in leftover[:2]:
                grid[y][x] = "p"
        letters = "abcd"
        legend = {"f": "floor", "#": "wall", "p": "path", "w": "stream"}
        feature_legend: dict[str, str] = {}
        for position, entry in enumerate(features):
            letter = letters[position]
            x, y = feature_cells[position]
            grid[y][x] = letter
            legend[letter] = "floor"
            feature_legend[letter] = entry["id"]
        rows = ["".join(row) for row in grid]
        assert len(rows) == 8 and all(len(row) == 6 for row in rows)

        adjective = ADJECTIVES[(index + index // 10) % len(ADJECTIVES)]
        noun = NOUNS[(index * 3 + index // 10) % len(NOUNS)]
        name = f"{family} {adjective} {noun}"
        difficulty = 1 + min(4, len(obstacle_cells) + (len(features) + 1) // 2)
        room = {
            "id": room_id,
            "name": name,
            "family": family,
            "difficulty": difficulty,
            "min_year": min_year,
            "max_year": max_year,
            "grid": rows,
            "legend": legend,
            "features": feature_legend,
            "flags": {
                "lockless": index in lockless,
                "no_weather": index in no_weather,
                "dont_teleport_objects_in": index in no_teleport,
                "closed_side": is_closed,
            },
            "lock_legend": None if index in lockless else {
                "kind": "key_group", "key": KEY_OBJECT, "count": 1
            },
            "max_placements": cap_for[index],
        }
        rooms.append(room)
        fragments.append({
            "type": "fragment",
            "id": room_id,
            "name": name,
            "rows": rows,
            "legend": legend,
            "features": feature_legend,
        })

    counts = {
        "total": len(rooms),
        "families": dict(Counter(room["family"] for room in rooms)),
        "lockless": sum(1 for room in rooms if room["flags"]["lockless"]),
        "no_weather": sum(1 for room in rooms if room["flags"]["no_weather"]),
        "dont_teleport_objects_in": sum(1 for room in rooms if room["flags"]["dont_teleport_objects_in"]),
        "rooms_with_closed_side": sum(1 for room in rooms if room["flags"]["closed_side"]),
        "max_placements_in_career": dict(Counter(room["max_placements"] for room in rooms)),
        "feature_objects": sorted({entry["id"] for room in rooms for entry in [next(o for o in OBJECTS if o["id"] == feature) for feature in room["features"].values()]}),
    }
    assert counts["families"] == {family: 10 for family in FAMILIES}
    assert counts["lockless"] == 3
    assert counts["no_weather"] == 8
    assert counts["dont_teleport_objects_in"] == 7
    assert counts["rooms_with_closed_side"] == 43
    assert Counter(counts["max_placements_in_career"]) == Counter({"1": 52, "2": 3, "3": 1, "10": 1, "unlimited": 3})
    assert len({room["id"] for room in rooms}) == 60
    assert len({room["name"] for room in rooms}) == 60
    main_entries = [room for room in rooms if room["min_year"] == 1]
    assert len(main_entries) == 40

    document = {
        "schema": "road-m38-rooms-v1",
        "grid": [6, 8],
        "key_object": KEY_OBJECT,
        "counts": counts,
        "rooms": rooms,
    }
    OUT.write_text(json.dumps(document, indent=2, ensure_ascii=False) + "\n")
    FRAGMENTS.parent.mkdir(parents=True, exist_ok=True)
    FRAGMENTS.write_text(json.dumps(fragments, indent=2, ensure_ascii=False) + "\n")
    print(
        f"wrote {OUT} with {len(rooms)} rooms and {FRAGMENTS} with {len(fragments)} fragments; "
        f"{len(candidates)} safe feature objects ({len(year1)} year-one, {len(year2)} later); "
        f"{len(main_entries)} rooms usable in year one"
    )


if __name__ == "__main__":
    main()
