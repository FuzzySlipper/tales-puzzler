#!/usr/bin/env python3
"""Prove the four weather states, carrying energy math, weather cues and shrine reserve."""
from __future__ import annotations

import copy
import json
import os
import shlex
import struct
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

WEATHER_CASES = {
    "Cold Snap": {
        "conditions": ["road-rules:cold_snap"],
        "line": "wanderlight 59/400, Cold Snap, Laden)",
        "message": "Weather — Cold Snap — The usual Hearthwood chill; walking is free, carrying costs 1.",
    },
    "Still Air": {
        "conditions": ["road-rules:still_air"],
        "line": "wanderlight 60/400, Still Air)",
        "message": "Weather — Still Air — A windless warm spell; even carrying is free.",
    },
    "Deep Snow": {
        "conditions": ["road-rules:deep_snow"],
        "line": "wanderlight 58/400, Deep Snow, Laden, Heavy Load)",
        "message": "Weather — Deep Snow — Snow drags at every load; carrying costs 2.",
    },
    "Blizzard": {
        "conditions": ["road-rules:blizzard", "road-rules:blizzard_step"],
        "line": "wanderlight 56/400, Blizzard, Laden, Heavy Load)",
        "message": "Weather — Blizzard — The special blizzard; walking costs 1, carrying costs 2.",
    },
}

ICON_KEYS = ["cold_snap", "still_air", "deep_snow", "blizzard"]


def cli_command() -> list[str]:
    override = os.environ.get("TALES_CLI")
    if override:
        return shlex.split(override)
    sibling = ROOT.parent / "rusty-tales" / "src" / "RustyTales.Cli"
    if (ROOT.parent / "rusty-tales").is_dir():
        return ["dotnet", "run", "--no-build", "--project", str(sibling), "--"]
    return ["node", str(ROOT / "tales.mjs"), "tales"]


def run(base: list[str], script: Path, *extra: str) -> str:
    command = base + [
        "play",
        "--campaign",
        "modules/road-cover",
        "--modules",
        "modules",
        "--script",
        str(script),
        "--fail-on-refusal",
        *extra,
    ]
    result = subprocess.run(
        command,
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    if result.returncode != 0:
        print(result.stdout, file=sys.stderr)
        raise SystemExit(f"tales play exited {result.returncode} for {script.name}")
    return result.stdout.replace("\r\n", "\n")


def edit_party(save: dict, *, conditions: list[str], energy: int, weather: str) -> None:
    campaign = save["sections"]["variables"]["state"]["campaign"]
    campaign["weather"] = weather
    member = save["sections"]["party"]["state"]["members"][0]
    member["conditions"] = conditions
    member["tracks"]["wanderlight"]["current"] = energy
    member["tracks"]["wanderlight"]["max"] = 400


def check_static_assets() -> None:
    assets = {
        entry["id"]: entry
        for entry in json.loads((ROOT / "modules/road-art/assets.json").read_text())
        if entry.get("type") == "asset"
    }
    for key in ICON_KEYS:
        icon = assets.get(f"weather_{key}")
        if not icon or icon.get("media") != "image":
            raise SystemExit(f"weather check: missing weather icon asset weather_{key}")
        path = ROOT / "modules/road-art" / icon["file"]
        if not path.exists():
            raise SystemExit(f"weather check: weather icon file missing: {path.name}")
        header = path.read_bytes()[:24]
        if header[:8] != b"\x89PNG\r\n\x1a\n":
            raise SystemExit(f"weather check: {path.name} is not a PNG")
        width, height = struct.unpack(">II", header[16:24])
        if (width, height) != (32, 32):
            raise SystemExit(f"weather check: {path.name} is {width}x{height}, expected 32x32")

        audio = assets.get(f"sfx_weather_{key}")
        if not audio or audio.get("media") != "audio":
            raise SystemExit(f"weather check: missing weather cue asset sfx_weather_{key}")
        wav = ROOT / "modules/road-art" / audio["file"]
        with wave.open(str(wav), "rb") as handle:
            if handle.getnchannels() != 1 or handle.getsampwidth() != 2 or handle.getframerate() != 16000:
                raise SystemExit(f"weather check: {wav.name} is not mono 16-bit 16 kHz")
            if handle.getnframes() != int(0.9 * 16000):
                raise SystemExit(f"weather check: {wav.name} is not a 0.9 second cue")

    cues = json.loads((ROOT / "modules/road-cover/weather_audio.json").read_text())
    by_condition = {entry.get("condition"): entry for entry in cues if entry.get("type") == "sound_cue"}
    for key in ICON_KEYS:
        condition = f"road-rules:{key}"
        cue = by_condition.get(condition)
        if not cue or cue.get("apply") != f"road-art:sfx_weather_{key}":
            raise SystemExit(f"weather check: no sound cue binds {condition} to its weather cue")
    module = json.loads((ROOT / "modules/road-cover/module.json").read_text())
    if module.get("scripts", {}).get("state", {}).get("ui_weather_icon") != "road-art:weather_cold_snap":
        raise SystemExit("weather check: campaign does not initialize the dynamic weather HUD icon")

    rules = json.loads((ROOT / "modules/road-rules/core.json").read_text())
    if not any(entry.get("type") == "derived" and entry.get("id") == "rescue_warmth" for entry in rules):
        raise SystemExit("weather check: ruleset has no rescue_warmth derived stat")
    items = json.loads((ROOT / "modules/road-rules/items.json").read_text())
    expected_warmth = {
        "hearth_charm": "5",
        "warm_roll": "10",
        "sturdy_hoop": "15",
        "bright_thread": "20",
        "acorn_cap": "25",
        "mint_sprig": "30",
    }
    by_id = {entry.get("id"): entry for entry in items if entry.get("type") == "item"}
    for charm, value in expected_warmth.items():
        modifiers = by_id.get(charm, {}).get("modifiers", [])
        if modifiers != [{"stat": "rescue_warmth", "value": value}]:
            raise SystemExit(f"weather check: {charm} no longer adds {value} rescue warmth instead of raising the 400 cap")


def main() -> int:
    check_static_assets()
    base = cli_command()
    with tempfile.TemporaryDirectory(prefix="road-weather-") as scratch:
        work = Path(scratch)
        initial = work / "initial.script"
        initial.write_text("journal\n")
        base_save = work / "base.save.json"
        run(base, initial, "--seed", "1", "--save", str(base_save))
        template = json.loads(base_save.read_text())

        probe = work / "probe.script"
        probe.write_text("weather\neast\nwest\nlift\neast\njournal\n")
        for weather, case in WEATHER_CASES.items():
            save = copy.deepcopy(template)
            edit_party(
                save,
                conditions=case["conditions"],
                energy=60,
                weather=weather,
            )
            path = work / f"{weather.replace(' ', '-').lower()}.save.json"
            path.write_text(json.dumps(save, indent=2))
            output = run(base, probe, "--load", str(path))
            for expected in (case["message"], case["line"]):
                if expected not in output:
                    print(output, file=sys.stderr)
                    raise SystemExit(f"weather check: {weather} missing expected output: {expected}")

        shrine_path = work / "to-shrine.script"
        shrine_path.write_text(
            "north\nnorth\nnorth\neast\neast\neast\nsouth\neast\neast\nwest\nwest\nwest\nnorth\n"
        )
        shrine_save = work / "shrine.save.json"
        run(base, shrine_path, "--seed", "1", "--save", str(shrine_save))
        save = json.loads(shrine_save.read_text())
        edit_party(save, conditions=["road-rules:cold_snap"], energy=20, weather="Cold Snap")
        low_save = work / "low-shrine.save.json"
        low_save.write_text(json.dumps(save, indent=2))
        shrine_probe = work / "shrine.script"
        shrine_probe.write_text("shrine\njournal\n")
        output = run(base, shrine_probe, "--load", str(low_save))
        for expected in (
            "Wayfinder regains 40 wanderlight (60).",
            "wanderlight 60/400, Cold Snap)",
        ):
            if expected not in output:
                print(output, file=sys.stderr)
                raise SystemExit(f"weather check: shrine restore missing expected output: {expected}")

        freeze_save = copy.deepcopy(template)
        edit_party(
            freeze_save,
            conditions=["road-rules:blizzard", "road-rules:blizzard_step"],
            energy=1,
            weather="Blizzard",
        )
        freeze_path = work / "blizzard-freeze.save.json"
        freeze_path.write_text(json.dumps(freeze_save, indent=2))
        freeze_probe = work / "freeze.script"
        freeze_probe.write_text("east\njournal\n")
        output = run(base, freeze_probe, "--load", str(freeze_path))
        for expected in (
            "You wake on the green in Hearthwood Village.",
            "wanderlight 60/400, Blizzard, Blizzard Bite)",
            "Falls=1",
        ):
            if expected not in output:
                print(output, file=sys.stderr)
                raise SystemExit(f"weather check: Blizzard freeze/restore missing expected output: {expected}")

    print("ok weather/energy: four weather states, carrying math, cues, save/load, shrine reserve and post-respawn restore")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
