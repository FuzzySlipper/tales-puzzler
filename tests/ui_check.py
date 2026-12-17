#!/usr/bin/env python3
"""Check the bespoke Hearthwood board UI layout and HUD panel."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load(path: str):
    return json.loads((ROOT / path).read_text())


def main() -> int:
    skin = load("modules/road-art/skin_board.json")
    layout = skin.get("layout", {})
    expected = {
        "preset": "widescreen_bar",
        "right_stack": "status_bottom",
        "right_map_side": "right",
        "show_controls": False,
        "show_hotbar": False,
        "show_portraits": False,
    }
    for key, value in expected.items():
        if layout.get(key) != value:
            print(f"ui check: board skin layout {key} is {layout.get(key)!r}, expected {value!r}", file=sys.stderr)
            return 1

    campaign = load("modules/road-cover/campaign.json")
    if campaign.get("skin") != "road-art:hearthwood_board":
        print("ui check: campaign does not use the board skin", file=sys.stderr)
        return 1
    turns = [entry for entry in campaign.get("hud", []) if entry.get("id") == "turns"]
    if len(turns) != 1 or turns[0].get("slot") != "top":
        print("ui check: the turn counter should be the only top HUD readout", file=sys.stderr)
        return 1
    if any(entry.get("slot") == "top" for entry in campaign.get("hud", []) if entry.get("id") != "turns"):
        print("ui check: another HUD readout is still on the status strip", file=sys.stderr)
        return 1

    panels = load("modules/road-cover/panels.json")
    panel = next((entry for entry in panels if entry.get("id") == "wayfinder_board_hud"), None)
    if not panel:
        print("ui check: wayfinder_board_hud panel is missing", file=sys.stderr)
        return 1
    if panel.get("source") != "scripts" or panel.get("placement") != "hud" or panel.get("dock") != "center_hud":
        print("ui check: wayfinder_board_hud is not the scripts-driven center HUD panel", file=sys.stderr)
        return 1
    actions = [
        action
        for control in panel.get("body", [])
        for action in control.get("actions", [])
        if isinstance(action, dict)
    ]
    labels = {action.get("label") for action in actions}
    required = {"Lift", "Fling", "Survey", "Friends", "Charms", "Trophies", "Awards", "Weather"}
    if not required.issubset(labels):
        print(f"ui check: board HUD is missing actions: {sorted(required - labels)}", file=sys.stderr)
        return 1
    awards = next((action for action in actions if action.get("command") == "awards"), None)
    if not awards or awards.get("label") != "Awards":
        print("ui check: the HUD has no Awards inspection action", file=sys.stderr)
        return 1
    weather = next((action for action in actions if action.get("command") == "weather"), None)
    if not weather or weather.get("icon") != "{ui_weather_icon}":
        print("ui check: weather action does not bind the dynamic weather icon", file=sys.stderr)
        return 1
    notes = [
        entry.get("text")
        for control in panel.get("body", [])
        for entry in control.get("body", [])
        if isinstance(entry, dict) and entry.get("kind") == "text"
    ]
    if "Carrying {$scripts.road-cover.ui_carrying}" not in notes:
        print("ui check: board HUD has no Carrying readout", file=sys.stderr)
        return 1
    campaign = load("modules/road-cover/campaign.json")
    carrying = next((entry for entry in campaign.get("hud", []) if entry.get("id") == "carrying"), None)
    if not carrying or "ui_carrying" not in carrying.get("value", ""):
        print("ui check: campaign HUD does not mirror the carrying script state", file=sys.stderr)
        return 1
    module = load("modules/road-cover/module.json")
    if module.get("scripts", {}).get("state", {}).get("ui_carrying") != "nothing":
        print("ui check: carrying HUD state is not initialized", file=sys.stderr)
        return 1
    if module.get("scripts", {}).get("state", {}).get("ui_weather_icon") != "road-art:weather_cold_snap":
        print("ui check: weather HUD icon state is not initialized", file=sys.stderr)
        return 1
    if module.get("scripts", {}).get("state", {}).get("ui_awards") != 6:
        print("ui check: awards HUD count is not initialized", file=sys.stderr)
        return 1
    vitality = next((entry for entry in panels if entry.get("id") == "wayfinder_vitality_hud"), None)
    if not vitality or vitality.get("source") != "party" or vitality.get("dock") != "bottom_hotbar":
        print("ui check: wayfinder_vitality_hud is not a party-driven bottom-hotbar meter", file=sys.stderr)
        return 1
    if not any(
        control.get("kind") == "meter"
        and control.get("value") == "0.tracks.0.current"
        and control.get("max") == "0.tracks.0.max"
        for control in vitality.get("body", [])
    ):
        print("ui check: center HUD does not show the Wanderlight meter", file=sys.stderr)
        return 1

    commands = {action.get("command") for action in actions}
    required_commands = {
        "west",
        "north",
        "south",
        "east",
        "wand",
        "lift",
        "fling",
        "fling north",
        "fling east",
        "fling south",
        "fling west",
        "here",
        "gift-near",
        "guide",
        "year-end",
    }
    if not required_commands.issubset(commands):
        print(f"ui check: board HUD is missing digital control commands: {sorted(required_commands - commands)}", file=sys.stderr)
        return 1

    almanac = next((entry for entry in panels if entry.get("id") == "wayfinder_almanac_overlay"), None)
    if not almanac or almanac.get("source") != "board" or almanac.get("placement") != "overlay" or almanac.get("key") != "Z":
        print("ui check: wayfinder_almanac_overlay (Z) board-sourced overlay panel is missing", file=sys.stderr)
        return 1
    tabs = next((c.get("tabs", []) for c in almanac.get("body", []) if c.get("kind") == "tabs"), [])
    if len(tabs) < 3:
        print("ui check: wayfinder_almanac_overlay should expose instructions, live board inspector and career tabs", file=sys.stderr)
        return 1

    controls_cfg = campaign.get("controls", {})
    extra_ids = {entry.get("id"): entry for entry in controls_cfg.get("extra", []) if isinstance(entry, dict)}
    for ctrl_id in (
        "wand_toggle",
        "wand_lift",
        "wand_fling",
        "fling_north",
        "fling_east",
        "fling_south",
        "fling_west",
        "context_act",
        "gift_adjacent",
        "field_guide",
    ):
        if ctrl_id not in extra_ids:
            print(f"ui check: campaign.controls.extra is missing {ctrl_id!r}", file=sys.stderr)
            return 1

    camp_cam = campaign.get("camera", {})
    if camp_cam.get("preset") != "overhead" or (camp_cam.get("follow") != "room" and not (7.0 <= float(camp_cam.get("ortho_size", 0)) <= 11.5)):
        print(f"ui check: campaign.camera should use overhead single-room framing, got {camp_cam!r}", file=sys.stderr)
        return 1
    for area_file in (
        "modules/road-cover/areas/m1_clearing.json",
        "modules/road-cover/areas/hearthwood_village.json",
        "modules/road-cover/areas/wayfinder_home.json",
        "modules/road-cover/areas/hearthwood_graveyard.json",
    ):
        if "camera" in load(area_file):
            print(f"ui check: {area_file} still has a manual camera override instead of inheriting campaign camera + upstream safe_area_bottom", file=sys.stderr)
            return 1

    assets = load("modules/road-art/assets.json")
    asset_entries = assets if isinstance(assets, list) else assets.get("sprites", [])
    non_directional = [
        entry.get("id")
        for entry in asset_entries
        if isinstance(entry, dict)
        and str(entry.get("id", "")).endswith("_stills")
        and entry.get("figure", {}).get("kind") != "directional_stills"
    ]
    if non_directional:
        print(f"ui check: character sheets should use directional_stills (upright via #11862): {non_directional}", file=sys.stderr)
        return 1

    print("ok bespoke board UI: upstream follow='room' + safe_area_bottom framing, directional_stills (#11862), digital step/wand/fling controls, Z Almanac overlay, center HUD and Wanderlight meter")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
