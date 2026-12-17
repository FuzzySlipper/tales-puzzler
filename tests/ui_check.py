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
    print("ok bespoke board UI: full-bleed layout, hidden party/hotbar/controls, center board HUD, weather tile and bottom energy meter")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
