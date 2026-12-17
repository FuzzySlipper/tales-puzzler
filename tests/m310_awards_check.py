#!/usr/bin/env python3
"""Validate the 57-award M3.10.2 pool, its rewards and its claim transcript."""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODULE = ROOT / "modules" / "road-cover"
CONTENT = MODULE / "source" / "content"

OWNERS = ["marlow", "tansy", "bram", "elowen", "rowan", "juniper"]
TYPES = {
    "item": 7, "resource": 13, "charm": 12,
    "trophy": 7, "relationship": 12, "house": 6,
}
CURRENCIES = {"hearth_mark", "timber", "berries", "herbs"}


def main() -> int:
    awards = json.loads((CONTENT / "awards.json").read_text())["awards"]
    items = json.loads((MODULE / "items.json").read_text())
    item_by_id = {item["id"]: item for item in items}
    if len(awards) != 57:
        print(f"m310 awards check: expected 57 awards, found {len(awards)}", file=sys.stderr)
        return 1
    if len({award["id"] for award in awards}) != 57:
        print("m310 awards check: award ids are not unique", file=sys.stderr)
        return 1
    if len({award["name"] for award in awards}) != 57:
        print("m310 awards check: award names are not unique", file=sys.stderr)
        return 1
    if Counter(award["type"] for award in awards) != Counter(TYPES):
        print("m310 awards check: award type counts are wrong", file=sys.stderr)
        return 1
    levels = [(award["owner"], award["level"], award["bit"])
              for award in awards if award["owner"] != "all"]
    if sorted(levels) != sorted((owner, level, level - 1) for owner in OWNERS for level in range(1, 10)):
        print("m310 awards check: the 54 neighbour awards must cover six neighbours x nine levels", file=sys.stderr)
        return 1
    globals_ = [(award["level"], award["bit"]) for award in awards if award["owner"] == "all"]
    if sorted(globals_) != [(3, 0), (6, 1), (9, 2)]:
        print("m310 awards check: global awards must unlock at levels 3, 6 and 9", file=sys.stderr)
        return 1
    for award in awards:
        if not award.get("description") or award["type"] not in TYPES:
            print(f"m310 awards check: {award['id']} is incomplete", file=sys.stderr)
            return 1
        reward = award["reward"]
        if reward.get("kind") != award["type"]:
            print(f"m310 awards check: {award['id']} reward kind disagrees with type", file=sys.stderr)
            return 1
        if reward["kind"] == "relationship":
            if reward.get("npc") not in OWNERS or int(reward.get("amount", 0)) < 1:
                print(f"m310 awards check: {award['id']} has an invalid relationship reward", file=sys.stderr)
                return 1
        elif reward["kind"] == "resource":
            if reward.get("currency") not in CURRENCIES or int(reward.get("amount", 0)) < 1:
                print(f"m310 awards check: {award['id']} has an invalid resource reward", file=sys.stderr)
                return 1
        elif reward["kind"] == "item":
            local = str(reward.get("item", "")).split(":", 1)[-1]
            if local not in item_by_id or item_by_id[local].get("kind") != "keepsake":
                print(f"m310 awards check: {award['id']} lacks its keepsake item", file=sys.stderr)
                return 1
        elif reward["kind"] == "charm":
            local = str(reward.get("item", "")).split(":", 1)[-1]
            if local not in item_by_id or item_by_id[local].get("kind") != "charm":
                print(f"m310 awards check: {award['id']} lacks its charm item", file=sys.stderr)
                return 1
        elif reward["kind"] == "trophy":
            trophy = str(reward.get("trophy", ""))
            variables = {entry["id"] for entry in json.loads((MODULE / "variables.json").read_text())}
            if "trophy_" + trophy not in variables:
                print(f"m310 awards check: {award['id']} lacks its trophy variable", file=sys.stderr)
                return 1
        elif reward["kind"] == "house":
            if int(reward.get("levels", 0)) < 1:
                print(f"m310 awards check: {award['id']} has an invalid house reward", file=sys.stderr)
                return 1
    if Counter(item.get("kind") for item in items) != Counter({"keepsake": 7, "charm": 12}):
        print("m310 awards check: expected 7 keepsakes and 12 award charms", file=sys.stderr)
        return 1
    catalog = (MODULE / "scripts" / "catalogs.ts").read_text()
    charm_block = catalog[catalog.index("const CHARM_INFO"):catalog.index("const TROPHY_INFO")]
    trophy_block = catalog[catalog.index("const TROPHY_INFO"):catalog.index("const CHARM_GRANTS")]
    charm_ids = set(re.findall(r'id: "([^"]+)"', charm_block))
    trophy_ids = set(re.findall(r'id: "([^"]+)"', trophy_block))
    for award in awards:
        reward = award["reward"]
        if reward["kind"] == "charm" and reward["item"] not in charm_ids:
            print(f"m310 awards check: {award['id']} charm is absent from CHARM_INFO", file=sys.stderr)
            return 1
        if reward["kind"] == "trophy" and reward["trophy"] not in trophy_ids:
            print(f"m310 awards check: {award['id']} trophy is absent from TROPHY_INFO", file=sys.stderr)
            return 1
    if len(charm_ids) != 36 or len(trophy_ids) != 38:
        print(f"m310 awards check: charm/trophy catalogs should be 36/38, found {len(charm_ids)}/{len(trophy_ids)}", file=sys.stderr)
        return 1
    module = json.loads((MODULE / "module.json").read_text())
    files = module["scripts"]["files"]
    if "scripts/awards.ts" not in files or "scripts/npc_progression.ts" not in files:
        print("m310 awards check: award scripts are not wired", file=sys.stderr)
        return 1
    if files.index("scripts/npc_progression.ts") > files.index("scripts/awards.ts"):
        print("m310 awards check: award data helpers must load before awards.ts", file=sys.stderr)
        return 1
    state = module["scripts"]["state"]
    for owner in OWNERS + ["all"]:
        if "awards_" + owner not in state:
            print(f"m310 awards check: missing award ledger state awards_{owner}", file=sys.stderr)
            return 1
    if state.get("ui_awards") != 6:
        print("m310 awards check: ui_awards should start at 6 available level-1 awards", file=sys.stderr)
        return 1
    content_ts = (MODULE / "scripts" / "content_data.ts").read_text()
    if "const M310_AWARDS" not in content_ts or "award_marlow_l1_wellside_welcome" not in content_ts:
        print("m310 awards check: content_data.ts lacks the 57-award ledger", file=sys.stderr)
        return 1
    panels = json.loads((MODULE / "panels.json").read_text())
    panel = next(entry for entry in panels if entry["id"] == "wayfinder_board_hud")
    controls = [control for control in panel["body"] if control.get("kind") in ("section", "actions")]
    texts = [entry.get("text", "") for control in controls for entry in control.get("body", [])
             if isinstance(entry, dict)]
    actions = [entry.get("command") for control in controls for entry in control.get("actions", [])
               if isinstance(entry, dict)]
    if "Awards {$scripts.road-cover.ui_awards}" not in texts or "awards" not in actions:
        print("m310 awards check: the HUD lacks the Awards readout or action", file=sys.stderr)
        return 1
    golden = (ROOT / "tests" / "golden" / "m310-awards.txt").read_text()
    expected = [
        "Awards — 57 total · 0 claimed · 6 available.",
        "Award claimed: Wellside Welcome — bond with Hearthkeeper Marlow +1.",
        "Awards — 57 total · 57 claimed · 0 available.",
        "Charms 13/36 — equipped: none.",
        "Trophies 9/38 — object bans 0/1.",
    ]
    for needle in expected:
        if needle not in golden:
            print(f"m310 awards check: claim transcript lacks {needle!r}", file=sys.stderr)
            return 1
    if golden.count("Award claimed:") != 57:
        print("m310 awards check: the claim transcript does not claim all 57 awards", file=sys.stderr)
        return 1
    print("ok m310 awards: 57 awards (7 keepsake, 13 resource, 12 charm, 7 trophy, 12 relationship, 6 house), 36 charms/38 trophies and a 57/57 claim transcript")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
