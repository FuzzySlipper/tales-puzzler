#!/usr/bin/env python3
"""Generate the fixed 29-behavior garden from the behavior contract."""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OBJECTS = {entry["id"]: entry for entry in json.loads((HERE / "objects.json").read_text())["objects"]}
CONTRACT = json.loads((HERE / "behaviors.json").read_text())["flags"]
OUT = ROOT / "modules" / "road-cover" / "generators" / "behavior_garden.json"

MUTATION_FLAGS = {"MutateIf", "MutateWhenPushed", "MutateAfter"}
SPAWNED_TARGET_FLAGS: set[str] = set()
WIDTH, HEIGHT = 20, 17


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


def place_layer(layer_id: str, feature: str, x: int, y: int) -> dict:
    return {
        "id": layer_id,
        "step": "place",
        "feature": feature,
        "count": "1",
        "pick": "best",
        "weight": f"if cell.x == {x} and cell.y == {y} then 1 else 0",
    }


def main() -> None:
    placed: list[tuple[int, int, str]] = [(1, 1, "entry")]
    # Put the grab-blocked Grave exemplar next to the entry; it is the lift
    # fixture's only adjacent piece.
    grave = next(spec for spec in CONTRACT if spec["flag"] == "Grave")
    placed.append((2, 1, grave["exemplar"]))
    cluster = 1
    for spec in CONTRACT:
        if spec["flag"] == "Grave":
            continue
        exemplar = spec["exemplar"]
        if exemplar not in OBJECTS:
            raise RuntimeError(f"missing behavior exemplar {exemplar}")
        column = cluster % 4
        row = cluster // 4
        if row > 7:
            raise RuntimeError("behavior garden layout ran out of rows")
        x = 2 + 5 * column
        y = 1 + 2 * row
        placed.append((x, y, exemplar))
        target = spec["target"]
        if target and spec["flag"] not in MUTATION_FLAGS | SPAWNED_TARGET_FLAGS:
            if target not in OBJECTS:
                raise RuntimeError(f"missing behavior helper {target}")
            placed.append((x + 1, y, target))
        cluster += 1
    if len(placed) > 64:
        raise RuntimeError("behavior garden layout ran out of cells")
    if len({(x, y) for x, y, _kind in placed}) != len(placed):
        raise RuntimeError("two behavior garden objects collide")

    # The entry's only adjacent object is the grab-blocked Grave exemplar at
    # [2, 1]; [1, 2] is left clear for the lift-fixture refusal.
    assert (2, 1) in {(x, y) for x, y, _kind in placed}
    assert (1, 2) not in {(x, y) for x, y, _kind in placed}

    layers = [
        {"id": "walls", "step": "fill", "terrain": "wall"},
        {
            "id": "floor", "step": "fill", "terrain": "floor",
            "where": f"cell.x >= 1 and cell.x <= {WIDTH - 2} and cell.y >= 1 and cell.y <= {HEIGHT - 2}",
        },
    ]
    for index, (_x, _y, kind) in enumerate(placed):
        x, y = placed[index][0], placed[index][1]
        layers.append(place_layer("place_" + kind, kind, x, y))

    kinds = {kind for _x, _y, kind in placed if kind != "entry"}
    emit_objects = {kind: object_definition(OBJECTS[kind]) for kind in sorted(kinds)}
    generator = {
        "type": "generator",
        "id": "behavior_garden",
        "name": "Behavior Garden",
        "size": [WIDTH, HEIGHT],
        "terrain": {
            "wall": {"glyph": "#", "solid": True},
            "floor": {"glyph": "f"},
        },
        "attempts": 1,
        "layers": layers,
        "emit": {
            "view": "overhead",
            "id": "behavior_garden",
            "tileset": "deep_forest_terrain",
            "door": "g",
            "area": {
                "name": "Behavior Garden",
                "turn_mode": "per_action",
                "board": {"objects_block": True, "carry_across_areas": True},
                "atmosphere": {"ambient": {"sound": "road-art:terrain_ambience", "volume": 0.4, "pitch": 1.0}},
            },
            "entries": {"entry": "entry"},
            "objects": emit_objects,
        },
    }
    OUT.write_text(json.dumps(generator, indent=2, ensure_ascii=False) + "\n")
    print(f"wrote {OUT} with {len(CONTRACT)} exemplars and {len(placed) - 1 - len(CONTRACT)} helpers at {WIDTH}x{HEIGHT}")


if __name__ == "__main__":
    main()
