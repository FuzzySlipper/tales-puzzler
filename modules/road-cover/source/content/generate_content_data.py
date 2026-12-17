#!/usr/bin/env python3
"""Generate the typed campaign content view from the M3.8 source catalogs."""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUT = ROOT / "modules" / "road-cover" / "scripts" / "content_data.ts"


def object_record(entry: dict) -> str:
    spawn = entry["spawn"]
    tags = json.dumps(entry["tags"], ensure_ascii=False)
    terrains = json.dumps(spawn["terrains"], ensure_ascii=False)
    placements = json.dumps(spawn["placements"], ensure_ascii=False)
    footprint = json.dumps(spawn["footprint"], ensure_ascii=False)
    return (
        "    {\n"
        f'        id: {json.dumps(entry["id"])},\n'
        f'        name: {json.dumps(entry["name"], ensure_ascii=False)},\n'
        f'        family: {json.dumps(entry["family"])},\n'
        f'        description: {json.dumps(entry["description"], ensure_ascii=False)},\n'
        f"        tags: {tags},\n"
        f'        sprite: {json.dumps(entry["sprite"])},\n'
        f'        artSource: {json.dumps(entry["art_source"])},\n'
        f'        secret: {str(entry["secret"]).lower()},\n'
        f'        placeholder: {str(entry["placeholder"]).lower()},\n'
        f'        blocking: {str(entry["blocking"]).lower()},\n'
        f'        movable: {str(entry["movable"]).lower()},\n'
        f'        spawn: {{ terrains: {terrains}, placements: {placements}, minYear: {spawn["min_year"]}, maxYear: {spawn["max_year"]}, weight: {spawn["weight"]}, maxPerRegion: {spawn["max_per_region"]}, footprint: {footprint} }}\n'
        "    }"
    )


def main() -> None:
    objects = json.loads((HERE / "objects.json").read_text())["objects"]
    assert len(objects) == 218
    lines = [
        "// Generated from modules/road-cover/source/content/objects.json by",
        "// modules/road-cover/source/content/generate_content_data.py. Do not edit by hand.",
        "",
        "interface M38Object {",
        "    id: string;",
        "    name: string;",
        "    family: string;",
        "    description: string;",
        "    tags: string[];",
        "    sprite: string;",
        "    artSource: string;",
        "    secret: boolean;",
        "    placeholder: boolean;",
        "    blocking: boolean;",
        "    movable: boolean;",
        "    spawn: {",
        "        terrains: string[];",
        "        placements: string[];",
        "        minYear: number;",
        "        maxYear: number;",
        "        weight: number;",
        "        maxPerRegion: number;",
        "        footprint: [number, number];",
        "    };",
        "}",
        "",
        "const M38_OBJECTS: M38Object[] = [",
        ",\n".join(object_record(entry) for entry in objects),
        "];",
        "",
        "const M38_OBJECT_FAMILIES: string[] = [",
        "    " + ", ".join(json.dumps(family) for family in [
            "flora", "fauna", "lost_folk", "village_home", "food_forage",
            "crafted_tools", "charms_trophies", "terrain_weather", "secrets_curios",
            "placeholder_equivalents"
        ]),
        "];",
        "",
    ]
    OUT.write_text("\n".join(lines))
    print(f"wrote {OUT} ({len(objects)} objects, {OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
