#!/usr/bin/env python3
"""Generate the 3x3 Hearthwood content-world generator from the room plans."""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OBJECTS = json.loads((HERE / "objects.json").read_text())["objects"]
ROOMS_DOC = json.loads((HERE / "rooms.json").read_text())
ROOMS = ROOMS_DOC["rooms"]
KEY_OBJECT = ROOMS_DOC["key_object"]
OUT = ROOT / "modules" / "road-cover" / "generators" / "hearthwood_3x3.json"

# Year-one safe objects that the content-world pool can scatter into the
# room-plan optional cells. Formula ingredients are added on top so a
# generated area can actually feed the M3.8 formula engine.
POOL_DECOR = [
    "m38_moon_tendril", "m38_rose_hip_tea", "m38_berry_bundle",
    "m38_high_hollow", "m38_oak_crock", "m38_sweeping_barrel",
    "m38_bramble_sugar", "m38_linen_mat",
]
POOL_FORMULAS = [
    ("m38_dawn_pod", 1, 2, 1, "1"),
    ("m38_rain_box", 1, 1, 1, "1"),
    ("m38_briar_lattice", 0, 1, 3, "if gen.param.year >= 2 then 1 else 0"),
]

ROOM_AT = [(1 + 7 * c, 1 + 9 * r) for r in range(3) for c in range(3)]


def object_definition(entry: dict) -> dict:
    definition = {
        "kind": entry["id"],
        "name": entry["name"],
        "blocking": entry["blocking"],
        "movable": entry["movable"],
        "description": entry["description"],
        "tags": entry["tags"],
        "sprite": entry["sprite"],
    }
    footprint = entry["spawn"]["footprint"]
    if footprint != [1, 1]:
        definition["footprint"] = footprint
    return definition


def optional_cells_where() -> str:
    return (
        "cell.reachable.entry == 1 and cell.region > 0 and "
        "((cell.x % 7 == 2 or cell.x % 7 == 3 or cell.x % 7 == 5) and "
        "(cell.y % 9 == 2 or cell.y % 9 == 3 or cell.y % 9 == 4 or cell.y % 9 == 6 or cell.y % 9 == 7))"
    )


def main() -> None:
    by_id = {entry["id"]: entry for entry in OBJECTS}
    feature_ids = {KEY_OBJECT}
    for room in ROOMS:
        feature_ids.update(room["features"].values())
    feature_ids.update(POOL_DECOR)
    for feature, *_rest in POOL_FORMULAS:
        feature_ids.add(feature)

    fragments = [
        {
            "fragment": room["id"],
            "weight": "1" if room["min_year"] <= 1 else f"if gen.param.year >= {room['min_year']} then 1 else 0",
        }
        for room in ROOMS
    ]

    layers: list[dict] = [
        {
            "id": "grid",
            "step": "room_grid",
            "cols": "3",
            "rows": "3",
            "room_width": 6,
            "room_height": 8,
            "terrain": "floor",
            "wall": "wall",
            "start": "corner",
            "loops": "0.2",
            "locked_doors": "1",
            "locked_door_fields": "{" + '"locked": true, "open_when": "has_group(\'' + KEY_OBJECT + '\', 3)"' + "}",
        }
    ]
    # The layer schema needs a JSON value, not a Python string containing one.
    layers[0]["locked_door_fields"] = {"locked": True, "open_when": f"has_group('{KEY_OBJECT}', 3)"}

    for index, (x, y) in enumerate(ROOM_AT):
        layers.append({
            "id": f"room_{index // 3}_{index % 3}",
            "step": "stamp",
            "fragments": fragments,
            "at": [x, y],
            "region": False,
        })

    optional_where = optional_cells_where()
    layers.append({
        "id": "keys",
        "step": "populate",
        "budget": "24",
        "max_per_region": 1,
        "pool": [{
            "feature": KEY_OBJECT,
            "min": "3",
            "max": "4",
            "cost": "1",
            "weight": "1",
            "max_per_region": 1,
            "where": optional_where,
        }],
    })
    pieces: list[dict] = []
    for feature in POOL_DECOR:
        pieces.append({
            "feature": feature,
            "min": "0",
            "max": "2",
            "cost": "1",
            "weight": "1",
            "max_per_region": 1,
            "where": optional_where,
        })
    for feature, minimum, maximum, cost, weight in POOL_FORMULAS:
        entry = {
            "feature": feature,
            "min": str(minimum),
            "max": str(maximum),
            "cost": str(cost),
            "weight": weight,
            "max_per_region": 1,
            "where": optional_where,
        }
        if by_id[feature]["spawn"]["footprint"] != [1, 1]:
            entry["footprint"] = by_id[feature]["spawn"]["footprint"]
        pieces.append(entry)
    layers.append({
        "id": "pieces",
        "step": "populate",
        "budget": "28 + gen.param.year * 4",
        "max_per_region": 5,
        "max_types_per_region": 3,
        "avoid_adjacent": True,
        "pool": pieces,
    })

    emit_objects = {
        feature: object_definition(by_id[feature])
        for feature in sorted(feature_ids)
    }
    generator = {
        "type": "generator",
        "id": "hearthwood_3x3",
        "name": "Hearthwood Wide",
        "size": [22, 28],
        "terrain": {
            "floor": {"glyph": "f"},
            "wall": {"glyph": "#", "solid": True},
            "path": {"glyph": "p"},
            "stream": {"glyph": "w", "solid": True},
        },
        "params": {"year": 1},
        "attempts": 48,
        "layers": layers,
        "require": [
            {
                "key_group": KEY_OBJECT,
                "count": 3,
                "from": "entry",
                "to": "exit",
                "behind_lock": True,
                "spread_regions": 2,
                "message": "3 key objects must be reachable before the locked gate across at least 2 rooms",
            },
            {"holds": "gen.count.room == 9", "message": "expected a 3x3 world of 9 connected rooms"},
            {"connected": ["entry", "exit"], "message": "entry and exit must be connected"},
        ],
        "emit": {
            "view": "overhead",
            "id": "content_world",
            "tileset": "deep_forest_terrain",
            "door": "g",
            "area": {
                "name": "Hearthwood Wide",
                "turn_mode": "per_action",
                "board": {"objects_block": True, "carry_across_areas": True},
                "atmosphere": {"ambient": {"sound": "road-art:terrain_ambience", "volume": 0.4, "pitch": 1.0}},
            },
            "entries": {"entry": "entry", "exit": "exit"},
            "cells": {"exit": {"event": "return_to_clearing"}},
            "objects": emit_objects,
        },
    }
    OUT.write_text(json.dumps(generator, indent=2, ensure_ascii=False) + "\n")
    print(f"wrote {OUT} with {len(ROOMS)} room fragments, {len(emit_objects)} feature objects")


if __name__ == "__main__":
    main()
