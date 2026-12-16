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
    labels = {
        action.get("label")
        for control in panel.get("body", [])
        for action in control.get("actions", [])
        if isinstance(action, dict)
    }
    required = {"Lift", "Fling", "Survey", "Friends", "Charms", "Trophies"}
    if not required.issubset(labels):
        print(f"ui check: board HUD is missing actions: {sorted(required - labels)}", file=sys.stderr)
        return 1
    print("ok bespoke board UI: full-bleed layout, hidden party/hotbar/controls, center board HUD")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
