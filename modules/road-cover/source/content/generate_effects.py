#!/usr/bin/env python3
"""Generate the 42 original M3.8 Hearthwood year-handoff effects."""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
SECRETS = json.loads((HERE / "secrets.json").read_text())["secrets"]
OUT = HERE / "effects.json"

CHARM_IDS = {"road-rules:warm_roll", "road-rules:sturdy_hoop", "road-rules:bright_thread",
             "road-rules:acorn_cap", "road-rules:mint_sprig", "road-rules:lantern_vigil"}
TROPHY_IDS = {"homeward_bell", "pathfinders_knot", "wandering_lamp", "cold_hearth",
              "mossy_log", "stone_marker"}
CURRENCIES = {"hearth_mark", "timber", "berries", "herbs"}
SECRET_IDS = {entry["id"] for entry in SECRETS}
TERRAINS = {"Hearthwood", "Amberfall", "Duskwood", "Frostmere", "Icehollow", "Weaver"}
WEATHERS = {"Cold Snap", "Still Air", "Deep Snow", "Blizzard"}


def effect(name: str, family: str, text: str, condition: dict, yearly_cap: int,
           career_cap: int, action: dict) -> dict:
    return {
        "name": name, "family": family, "text": text,
        "condition": condition, "yearly_cap": yearly_cap,
        "career_cap": career_cap, "action": action,
    }


def main() -> None:
    entries: list[dict] = []
    # Bond family: the six neighbours in the early years, then four late visits.
    bond_rows = [
        ("Marlow's Lantern", "Marlow leaves a lantern where the lane bends, and the year feels lighter.",
         {"min_year": 2, "max_year": 8, "terrain": ["Hearthwood"], "target_bond_below": 5},
         {"kind": "bond", "npc": "marlow", "amount": 1}, 1, 2),
        ("Tansy's Seed Ring", "Tansy sets a warm seed-ring on the sill. The kitchen smells of rain and bread.",
         {"min_year": 3, "max_year": 8, "weather": ["Still Air"], "target_bond_below": 5},
         {"kind": "bond", "npc": "tansy", "amount": 1}, 1, 2),
        ("Bram's Mended Hoop", "Bram has mended the old hoop. He leaves it by the gate for the road ahead.",
         {"min_year": 4, "max_year": 8, "terrain": ["Amberfall"], "target_bond_below": 5},
         {"kind": "bond", "npc": "bram", "amount": 1}, 1, 2),
        ("Elowen's Teal Thread", "Elowen winds a teal thread around a spool and presses it into your hand.",
         {"min_year": 5, "max_year": 8, "target_bond_below": 5},
         {"kind": "bond", "npc": "elowen", "amount": 1}, 1, 2),
        ("Rowan's Quiet Song", "Rowan hums the old walking song, and the path home seems shorter.",
         {"min_year": 6, "max_year": 8, "target_bond_below": 5},
         {"kind": "bond", "npc": "rowan", "amount": 1}, 1, 2),
        ("Juniper's Herb Wreath", "Juniper hangs a herb wreath on your door. The whole lane smells of green.",
         {"min_year": 7, "max_year": 8, "target_bond_below": 5},
         {"kind": "bond", "npc": "juniper", "amount": 1}, 1, 2),
        ("A Seat by Marlow's Hearth", "Marlow keeps a chair by the fire for you. You talk until the last ember.",
         {"min_year": 9, "terrain": ["Frostmere"], "target_bond_below": 5},
         {"kind": "bond", "npc": "marlow", "amount": 1}, 1, 2),
        ("Tansy's Winter Loaf", "Tansy's winter loaf comes out dark and sweet. She saves you the end piece.",
         {"min_year": 10, "weather": ["Deep Snow"], "target_bond_below": 5},
         {"kind": "bond", "npc": "tansy", "amount": 1}, 1, 2),
        ("Bram's Long Workshop", "Bram shows you the long shelf he built for the tools he never thought he'd use.",
         {"min_year": 11, "terrain": ["Icehollow"], "target_bond_below": 5},
         {"kind": "bond", "npc": "bram", "amount": 1}, 1, 2),
        ("Elowen's Loom at Dusk", "Elowen's loom clicks into dusk. She leaves room on the bench for you.",
         {"min_year": 12, "terrain": ["Weaver"], "target_bond_below": 5},
         {"kind": "bond", "npc": "elowen", "amount": 1}, 1, 2),
    ]
    for name, text, condition, action, ycap, ccap in bond_rows:
        entries.append(effect(name, "bond", text, condition, ycap, ccap, action))
    # Weather family: a reserve of Wanderlight carried into the next year.
    weather_rows = [
        ("Cold Snap Kindling", "The Cold Snap leaves dry kindling stacked by the door. Some warmth stays for the year ahead.",
         {"weather": ["Cold Snap"]}, 4, 3),
        ("Still Air Embers", "Still Air keeps the embers steady. You bank them carefully for the next morning.",
         {"weather": ["Still Air"]}, 3, 3),
        ("Deep Snow Store", "Deep Snow packs the roots tight. The storehouse keeps its heat through the night.",
         {"weather": ["Deep Snow"]}, 6, 3),
        ("Blizzard Banked Fire", "The Blizzard howls outside, but the banked fire holds. Its warmth follows you into the new year.",
         {"weather": ["Blizzard"]}, 8, 2),
        ("Meltwater Promise", "Frostmere's meltwater runs clear. Its cold promise lingers as a bright reserve.",
         {"min_year": 9, "terrain": ["Frostmere"]}, 5, 2),
        ("Weaver's Hush", "The Weaver's hush settles over the lane. For one long moment, the whole wood breathes with you.",
         {"min_year": 15, "terrain": ["Weaver"]}, 10, 1),
    ]
    for name, text, condition, amount, ccap in weather_rows:
        entries.append(effect(name, "weather", text, condition, 1, ccap,
                              {"kind": "energy", "amount": amount}))
    # Resource family.
    resource_rows = [
        ("Timber Tally", "The woodpile is counted twice. A few sound lengths go into the storehouse.",
         {"min_year": 2}, {"kind": "resource", "currency": "timber", "amount": 1}, 1, 4),
        ("Berry Windfall", "Amberfall shakes loose a late crop. The baskets fill faster than expected.",
         {"min_year": 3, "terrain": ["Amberfall"]}, {"kind": "resource", "currency": "berries", "amount": 2}, 1, 3),
        ("Herb Garden", "A tidy patch of herbs comes up beside the lane, enough to share.",
         {"min_year": 4, "terrain": ["Amberfall"]}, {"kind": "resource", "currency": "herbs", "amount": 2}, 1, 3),
        ("Hearth Mark Gift", "A neighbour leaves a Hearth Mark on the sill with no note at all.",
         {"min_year": 5, "min_bonds": 2}, {"kind": "resource", "currency": "hearth_mark", "amount": 2}, 1, 4),
        ("Frostmere Stores", "Frostmere's cold cellar keeps the winter timber dry and honest.",
         {"min_year": 9, "terrain": ["Frostmere"]}, {"kind": "resource", "currency": "timber", "amount": 2}, 1, 2),
        ("Icehollow Cache", "Ishollow's blue ice yields a cache of berries, still bright from the summer before.",
         {"min_year": 12, "terrain": ["Icehollow"]}, {"kind": "resource", "currency": "berries", "amount": 2}, 1, 2),
        ("Weaver's Gift", "The Weaver's gift is a bundle of herbs tied in violet thread.",
         {"min_year": 14, "terrain": ["Weaver"]}, {"kind": "resource", "currency": "herbs", "amount": 3}, 1, 1),
        ("Late Harvest", "A late harvest is carried in before the first hard frost. The green pays its thanks.",
         {"min_year": 10}, {"kind": "resource", "currency": "hearth_mark", "amount": 3}, 1, 3),
    ]
    for name, text, condition, action, ycap, ccap in resource_rows:
        entries.append(effect(name, "resource", text, condition, ycap, ccap, action))
    # Charm family: a missing charm can be found at the year handoff.
    charm_rows = [
        ("A Warm Roll", "A warm roll, still wrapped in cloth, waits in the pack. It carries the feel of Tansy's kitchen.",
         {"min_year": 2}, "road-rules:warm_roll", "Warm Roll"),
        ("A Sturdy Hoop", "Bram's spare hoop has found its way into your things, sturdy and true.",
         {"min_year": 3}, "road-rules:sturdy_hoop", "Sturdy Hoop"),
        ("Bright Thread", "Elowen leaves a spool of bright thread where you will see it.",
         {"min_year": 4}, "road-rules:bright_thread", "Bright Thread"),
        ("Acorn Cap", "A little acorn cap, hard and glossy, finds a pocket in your pack.",
         {"min_year": 5}, "road-rules:acorn_cap", "Acorn Cap"),
        ("Mint Sprig", "Juniper tucks a mint sprig into your collar. The scent follows you all day.",
         {"min_year": 6}, "road-rules:mint_sprig", "Mint Sprig"),
        ("Lantern Vigil", "Marlow shows you how to keep a lantern burning low and steady through the night.",
         {"min_year": 7}, "road-rules:lantern_vigil", "Lantern Vigil"),
    ]
    for name, text, condition, item, charm_name in charm_rows:
        condition = dict(condition)
        condition["missing_charm"] = item
        entries.append(effect(name, "charm", text, condition, 1, 1,
                              {"kind": "charm", "item": item}))
    # Curiosity family: reveal a few specially chosen secret entries.
    curiosity_rows = [
        ("Whisper of Amber Thistle", "The Almanac opens by itself to the Amber Thistle. A note appears in the margin.",
         {"min_year": 2}, "m38_secret_002"),
        ("Briar Finch's Secret", "A Briar Finch's call repeats the shape of a forgotten hedge row.",
         {"min_year": 3}, "m38_secret_025"),
        ("The Dusk Carter's Road", "The Dusk Carter's route is drawn out in the Almanac's quiet ink.",
         {"min_year": 4}, "m38_secret_046"),
        ("The Candle Dipper's Craft", "A hidden page explains how the Candle Dipper keeps its flame.",
         {"min_year": 5}, "m38_secret_059"),
        ("Frost Vane's Message", "The frost on the vane spells a direction you had not noticed before.",
         {"min_year": 6}, "m38_secret_066"),
        ("The Amber Bell's Sound", "One clear note from the Amber Bell writes a new line in the Almanac.",
         {"min_year": 7}, "m38_secret_078"),
    ]
    for name, text, condition, secret in curiosity_rows:
        condition = dict(condition)
        condition["missing_secret"] = secret
        entries.append(effect(name, "curiosity", text, condition, 1, 1,
                              {"kind": "secret", "secret": secret}))
    # Legacy family: one missing trophy becomes part of the year's legacy.
    legacy_rows = [
        ("Homeward Bell", "A quiet bell rings back down the lane. The Homeward Bell is yours to keep.",
         {"min_year": 3}, "homeward_bell"),
        ("Pathfinder's Knot", "You tie the Pathfinder's Knot from the year's own walking. It holds.",
         {"min_year": 4}, "pathfinders_knot"),
        ("Wandering Lamp", "A wandering lamp is left burning at the edge of the green.",
         {"min_year": 6}, "wandering_lamp"),
        ("Cold Hearth", "The cold hearth is swept clean and named in the Almanac's margin.",
         {"min_year": 8}, "cold_hearth"),
        ("Mossy Log", "A mossy log from the old clearing is named as part of your road.",
         {"min_year": 10}, "mossy_log"),
        ("Stone Marker", "A stone marker is set at the lane's edge with your year cut into it.",
         {"min_year": 12}, "stone_marker"),
    ]
    for name, text, condition, trophy in legacy_rows:
        condition = dict(condition)
        condition["missing_trophy"] = trophy
        entries.append(effect(name, "legacy", text, condition, 1, 1,
                              {"kind": "trophy", "trophy": trophy}))

    for number, entry in enumerate(entries, 1):
        entry["id"] = f"m38_effect_{number:03d}"
    # Validate every family and action reference before writing.
    assert Counter(entry["family"] for entry in entries) == Counter({
        "bond": 10, "weather": 6, "resource": 8, "charm": 6,
        "curiosity": 6, "legacy": 6,
    })
    assert len(entries) == 42
    assert len({entry["id"] for entry in entries}) == 42
    for entry in entries:
        condition = entry["condition"]
        action = entry["action"]
        assert entry["yearly_cap"] >= 1 and entry["career_cap"] >= 1
        for terrain in condition.get("terrain", []):
            assert terrain in TERRAINS
        for weather in condition.get("weather", []):
            assert weather in WEATHERS
        if "missing_charm" in condition:
            assert condition["missing_charm"] in CHARM_IDS
        if "missing_trophy" in condition:
            assert condition["missing_trophy"] in TROPHY_IDS
        if "missing_secret" in condition:
            assert condition["missing_secret"] in SECRET_IDS
        kind = action["kind"]
        if kind == "bond":
            assert action["npc"] in {"marlow", "tansy", "bram", "elowen", "rowan", "juniper"}
            assert condition.get("target_bond_below", 5) >= 1
        elif kind == "energy":
            assert action["amount"] >= 1
        elif kind == "resource":
            assert action["currency"] in CURRENCIES and action["amount"] >= 1
        elif kind == "charm":
            assert action["item"] in CHARM_IDS
        elif kind == "trophy":
            assert action["trophy"] in TROPHY_IDS
        elif kind == "secret":
            assert action["secret"] in SECRET_IDS
        else:
            raise AssertionError(kind)

    def terrain_of(year: int) -> str:
        if year <= 2: return "Hearthwood"
        if year <= 5: return "Amberfall"
        if year <= 8: return "Duskwood"
        if year <= 11: return "Frostmere"
        if year <= 14: return "Icehollow"
        return "Weaver"

    def weather_of(year: int) -> str:
        if year <= 2: return "Cold Snap"
        if year <= 5: return "Still Air"
        if year <= 8: return "Deep Snow"
        if year <= 11: return "Blizzard"
        if year <= 14: return "Deep Snow"
        return "Blizzard"

    for entry in entries:
        condition = entry["condition"]
        low = condition.get("min_year", 1)
        high = condition.get("max_year", 15)
        possible = False
        for year in range(low, high + 1):
            if condition.get("terrain") and terrain_of(year) not in condition["terrain"]:
                continue
            if condition.get("weather") and weather_of(year) not in condition["weather"]:
                continue
            possible = True
            break
        assert possible, f"effect {entry['id']} ({entry['name']}) can never trigger"

    document = {
        "schema": "road-m38-effects-v1",
        "counts": {
            "total": 42,
            "families": dict(Counter(entry["family"] for entry in entries)),
            "actions": dict(Counter(entry["action"]["kind"] for entry in entries)),
            "yearly_caps": dict(Counter(entry["yearly_cap"] for entry in entries)),
            "career_caps": dict(Counter(entry["career_cap"] for entry in entries)),
        },
        "effects": entries,
    }
    OUT.write_text(json.dumps(document, indent=2, ensure_ascii=False) + "\n")
    print(f"wrote {OUT} with {len(entries)} effects ({dict(Counter(entry['family'] for entry in entries))})")


if __name__ == "__main__":
    main()
