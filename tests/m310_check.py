#!/usr/bin/env python3
"""Static and transcript checks for M3.10 neighbour progression."""
from __future__ import annotations

import json
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODULE = ROOT / "modules" / "road-cover"
CONTENT = MODULE / "source" / "content"

EXPECTED = {
    "marlow": ("Hearthkeeper Marlow", "Hearthkeeper", "hearthkeeper"),
    "tansy": ("Tansy", "Baker", "tansy"),
    "bram": ("Bram", "Cooper", "bram"),
    "elowen": ("Elowen", "Weaver", "elowen"),
    "rowan": ("Rowan", "Seedkeeper", "rowan"),
    "juniper": ("Juniper", "Herbalist", "juniper"),
}
STATE_FIELDS = {"reunited", "planted", "wood_bundles", "berry_baskets"}
BALANCE_FIELDS = {"hearth_mark", "timber", "berries", "herbs"}


AREA_DOCS = {
    doc["id"]: doc
    for doc in (json.loads(path.read_text()) for path in sorted((MODULE / "areas").glob("*.json")))
}


def area_doc(area: str) -> dict:
    return AREA_DOCS[area]


def reachable(area: dict, target: tuple[int, int]) -> bool:
    rows = area["tilemap"]["layers"][0]
    blocked = set()
    for obj in area.get("objects", []):
        for dx, dy in obj.get("cells", [[0, 0]]):
            x = obj["at"][0] + dx
            y = obj["at"][1] + dy
            blocked.add((x, y))
    starts = [(entry["at"][0], entry["at"][1]) for entry in area.get("entries", {}).values()]
    queue = deque(starts)
    seen = set(starts)
    while queue:
        x, y = queue.popleft()
        if (x, y) == target:
            return True
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if nx < 0 or ny < 0 or ny >= len(rows) or nx >= len(rows[0]):
                continue
            if rows[ny][nx] == "#" or (nx, ny) in seen or (nx, ny) in blocked:
                continue
            seen.add((nx, ny))
            queue.append((nx, ny))
    return False


def main() -> int:
    npc_doc = json.loads((CONTENT / "npcs.json").read_text())
    npcs = npc_doc["npcs"]
    levels = npc_doc["level_curve"]
    if set(npc_doc.get("npcs", [])[0].keys()) < {"key", "name", "archetype", "mission", "presence"}:
        print("m310 check: npc records are incomplete", file=sys.stderr)
        return 1
    if [entry["level"] for entry in levels] != list(range(1, 10)):
        print("m310 check: level curve must cover levels 1-9", file=sys.stderr)
        return 1
    if [entry["min_bond"] for entry in levels] != list(range(0, 9)):
        print("m310 check: level thresholds must run from bond 0 to 8", file=sys.stderr)
        return 1
    if [entry["gift_limit"] for entry in levels] != [1, 1, 1, 2, 2, 2, 3, 3, 3]:
        print("m310 check: gift limit curve is wrong", file=sys.stderr)
        return 1
    if [entry["mission_limit"] for entry in levels] != [1, 1, 1, 2, 2, 2, 3, 3, 3]:
        print("m310 check: mission limit curve is wrong", file=sys.stderr)
        return 1
    if len({entry["title"] for entry in levels}) != 9:
        print("m310 check: level titles must be unique", file=sys.stderr)
        return 1
    if len(npcs) != 6 or set(EXPECTED) != {npc["key"] for npc in npcs}:
        print("m310 check: expected six named neighbour archetypes", file=sys.stderr)
        return 1
    variables = {entry["id"]: entry for entry in json.loads((MODULE / "variables.json").read_text())}
    village = area_doc("hearthwood_village")
    actors = {actor["id"]: actor for actor in village["actors"]}
    level_by_number = {entry["level"]: entry for entry in levels}
    for npc in npcs:
        name, archetype, actor_id = EXPECTED[npc["key"]]
        if npc["name"] != name or npc["archetype"] != archetype:
            print(f"m310 check: {npc['key']} has the wrong name or archetype", file=sys.stderr)
            return 1
        mission = npc["mission"]
        if mission["kind"] == "state" and mission["field"] not in STATE_FIELDS:
            print(f"m310 check: {npc['key']} mission has an unknown state field", file=sys.stderr)
            return 1
        if mission["kind"] == "balance" and mission["field"] not in BALANCE_FIELDS:
            print(f"m310 check: {npc['key']} mission has an unknown balance field", file=sys.stderr)
            return 1
        if mission["kind"] not in ("state", "balance") or mission["min"] < 1 or mission["bond_gain"] < 1:
            print(f"m310 check: {npc['key']} mission is invalid", file=sys.stderr)
            return 1
        presence = npc["presence"]
        covered = set()
        for slot in presence:
            covered.update(range(slot["min_level"], slot["max_level"] + 1))
            area = area_doc(slot["area"])
            rows = area["tilemap"]["layers"][0]
            x, y = slot["at"]
            if y < 0 or y >= len(rows) or x < 0 or x >= len(rows[0]):
                print(f"m310 check: {npc['key']} presence is outside {slot['area']}", file=sys.stderr)
                return 1
            if rows[y][x] == "#":
                print(f"m310 check: {npc['key']} presence is inside a wall in {slot['area']}", file=sys.stderr)
                return 1
            for obj in area.get("objects", []):
                if obj["at"] == [x, y]:
                    print(f"m310 check: {npc['key']} presence overlaps {obj['id']}", file=sys.stderr)
                    return 1
            if not reachable(area, (x, y)):
                print(f"m310 check: {npc['key']} presence cannot be reached in {slot['area']}", file=sys.stderr)
                return 1
        if covered != set(range(1, 10)):
            print(f"m310 check: {npc['key']} presence does not cover levels 1-9", file=sys.stderr)
            return 1
        for prefix in ("bond_", "gift_", "gift_count_", "mission_", "mission_count_"):
            if prefix + npc["key"] not in variables:
                print(f"m310 check: {npc['key']} is missing variable {prefix}{npc['key']}", file=sys.stderr)
                return 1
        actor = actors.get(actor_id)
        if not actor:
            print(f"m310 check: {npc['key']} has no village actor", file=sys.stderr)
            return 1
        low = next(slot for slot in presence if slot["min_level"] == 1)
        if actor["at"] != low["at"] or low["area"] != "hearthwood_village":
            print(f"m310 check: {npc['key']} base placement disagrees with low-level presence", file=sys.stderr)
            return 1
        high = next(slot for slot in presence if slot["min_level"] > 1)
        high_min_bond = level_by_number[high["min_level"]]["min_bond"]
        expected_schedule = {
            "when": f"campaign.var.bond_{npc['key']} >= {high_min_bond}",
            "area": high["area"],
            "at": high["at"],
            "movement": "still",
        }
        if actor.get("schedule") != [expected_schedule]:
            print(f"m310 check: {npc['key']} village schedule does not match the presence rule", file=sys.stderr)
            return 1
    content_ts = (MODULE / "scripts" / "content_data.ts").read_text()
    for needle in ("interface M310NpcLevel", "const M310_NPC_LEVELS", "interface M310NpcMission", "const M310_NPCS"):
        if needle not in content_ts:
            print(f"m310 check: content_data.ts lacks {needle}", file=sys.stderr)
            return 1
    module = json.loads((MODULE / "module.json").read_text())
    files = module["scripts"]["files"]
    if "scripts/npc_progression.ts" not in files or files.index("scripts/npc_progression.ts") > files.index("scripts/village_meta.ts"):
        print("m310 check: npc_progression must load before village_meta", file=sys.stderr)
        return 1
    progression = (ROOT / "tests" / "golden" / "m310-npcs.txt").read_text()
    expected_lines = [
        "Hearthwood neighbours — 6 archetypes, 9 levels, bond 8",
        "Hearthkeeper Marlow — Hearthkeeper · L1 New Neighbour",
        "Tansy — Baker · L4 Hearthbound",
        "Errand complete for Tansy: Bring a handful of berries to the market this year. Bond 4.",
        "Level 6 (Road Companion) · bond 5/8 · gifts 0/2 · missions 2/2",
        "Presence levels 6-9: Cottage — kitchen (wayfinder_home) at [4, 1].",
        "The party is in Wayfinder's Cottage at [4, 6], facing north.",
        "Level 9 (Hearthwood Legend) · bond 8/8 · gifts 2/3 · missions 3/3",
    ]
    for needle in expected_lines:
        if needle not in progression:
            print(f"m310 check: progression golden lacks {needle!r}", file=sys.stderr)
            return 1
    refusal = (ROOT / "tests" / "golden" / "m310-npcs-refusal.txt").read_text()
    for needle in (
        "Tansy has already accepted a gift this year.",
        "Tansy has no more errands for you this year.",
    ):
        if needle not in refusal:
            print(f"m310 check: limit-refusal golden lacks {needle!r}", file=sys.stderr)
            return 1
    print("ok m310 neighbours: 6 archetypes, 9 levels, 18 presence slots, gift/mission limits, save-ready variables and a rising-then-refused transcript")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
