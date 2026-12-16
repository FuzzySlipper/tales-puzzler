#!/usr/bin/env python3
"""Check the six P4 terrain families and their original ambient audio."""
from __future__ import annotations

import json
import struct
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FAMILIES = ["Hearthwood", "Amberfall", "Duskwood", "Frostmere", "Icehollow", "Weaver"]
AUDIO = ["hearthwood", "amberfall", "duskwood", "frostmere", "icehollow", "weaver"]


def load(path: str):
    return json.loads((ROOT / path).read_text())


def main() -> int:
    assets = {entry["id"]: entry for entry in load("modules/road-art/assets.json") if entry.get("type") == "asset"}
    tiles = assets.get("road_tiles_p4")
    if not tiles or tiles.get("frame_count") != 96 or tiles.get("frame_size") != [32, 32]:
        print("terrain check: road_tiles_p4 must be a 96-frame 32x32 sheet", file=__import__("sys").stderr)
        return 1
    sheet = ROOT / "modules/road-art" / tiles["file"]
    if not sheet.exists() or sheet.stat().st_size < 1000:
        print("terrain check: road_tiles_p4 image missing", file=__import__("sys").stderr)
        return 1

    tileset = load("modules/road-cover/tileset_terrain.json")
    if tileset.get("sheet") != "road-art:road_tiles_p4":
        print("terrain check: deep_forest_terrain does not use road_tiles_p4", file=__import__("sys").stderr)
        return 1
    for glyph in (".", "f", "p", "w", "#", "g"):
        entry = tileset["tiles"][glyph]
        conditions = [rule["when"] for rule in entry.get("tile_when", [])]
        for family in FAMILIES[1:]:
            expected = f"campaign.var.terrain_family == '{family}'"
            if expected not in conditions:
                print(f"terrain check: {glyph} has no {family} override", file=__import__("sys").stderr)
                return 1
        for rule in entry.get("tile_when", []):
            if not (0 <= rule["tile"] < 96):
                print(f"terrain check: {glyph} override {rule['tile']} is outside the sheet", file=__import__("sys").stderr)
                return 1

    generator = load("modules/road-cover/generators/forest_world.json")
    emit = generator["emit"]
    if emit.get("tileset") != "deep_forest_terrain":
        print("terrain check: forest_world does not emit deep_forest_terrain", file=__import__("sys").stderr)
        return 1
    ambient = emit.get("area", {}).get("atmosphere", {}).get("ambient", {}).get("sound")
    if ambient != "road-art:terrain_ambience":
        print("terrain check: forest_world does not use the terrain ambience bank", file=__import__("sys").stderr)
        return 1

    bank = next(entry for entry in load("modules/road-art/audio.json") if entry.get("id") == "terrain_ambience")
    expected_clips = [f"amb_{name}" for name in AUDIO]
    if bank.get("clips") != expected_clips:
        print("terrain check: terrain_ambience must contain all six family clips", file=__import__("sys").stderr)
        return 1
    for name in AUDIO:
        asset = assets.get(f"amb_{name}")
        if not asset or asset.get("media") != "audio":
            print(f"terrain check: missing audio asset amb_{name}", file=__import__("sys").stderr)
            return 1
        path = ROOT / "modules/road-art" / asset["file"]
        if not path.exists():
            print(f"terrain check: {path.name} missing", file=__import__("sys").stderr)
            return 1
        with wave.open(str(path), "rb") as handle:
            if handle.getnchannels() != 1 or handle.getsampwidth() != 2 or handle.getframerate() != 16000:
                print(f"terrain check: {path.name} is not mono 16-bit 16 kHz", file=__import__("sys").stderr)
                return 1
            if handle.getnframes() != 4 * 16000:
                print(f"terrain check: {path.name} is not a four-second loop", file=__import__("sys").stderr)
                return 1
    print("ok six terrain families have original tile art, audio loops and forest wiring")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
