#!/usr/bin/env python3
"""Generate the original M3.8 Hearthwood object catalog source.

The output is a data-first JSON catalog consumed by the M3.8 content generator,
the art batch generator and tests. All names, descriptions, tags and spawn
constraints are original to this repository; no reference payloads are used.
"""
from __future__ import annotations

import json
import random
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "objects.json"
TARGETS = {
    "flora": 24,
    "fauna": 20,
    "lost_folk": 14,
    "village_home": 24,
    "food_forage": 18,
    "crafted_tools": 20,
    "charms_trophies": 16,
    "terrain_weather": 16,
    "secrets_curios": 45,
    "expansion_curios": 21,
}
TERRAINS = ["Hearthwood", "Amberfall", "Duskwood", "Frostmere", "Icehollow", "Weaver"]

# Existing Hearthwood objects keep their current engine kinds and sprites.
BASE = [
    # id, name, family, sprite, description, tags, blocking, movable, placements
    ("flower", "Forest Blossom", "flora", "road-art:prop_flower", "A pale blossom that hums faintly when its kin are near.", ["flower", "plant", "liftable", "key"], True, True, ["forest"]),
    ("acorn", "Acorn", "flora", "road-art:prop_acorn", "A fat acorn with a cap of textured scales.", ["seed", "acorn", "liftable"], True, True, ["forest"]),
    ("sapling", "Sapling", "flora", "road-art:prop_sapling", "A young Hearthwood tree. Its roots are still finding the soil.", ["plant", "wood", "liftable", "sapling"], True, True, ["forest"]),
    ("berry_bush", "Berry Bush", "flora", "road-art:prop_berry_bush", "Bright berries hide among the leaves.", ["plant", "berry", "liftable"], True, True, ["forest"]),
    ("fallen_branch", "Fallen Branch", "flora", "road-art:prop_fallen_branch", "A dry branch, light enough to carry.", ["wood", "liftable"], False, True, ["forest"]),
    ("mushroom", "Forest Mushroom", "flora", "road-art:prop_mushroom", "A mushroom with a cap as broad as a thumbprint.", ["plant", "mushroom", "food"], True, True, ["forest"]),
    ("critter", "Mossling", "fauna", "road-art:critter_stills", "A shy mossling that hops away when the Wayfinder comes near.", ["critter", "mossling", "wild"], True, True, ["forest"]),
    ("lost_folk", "Lost Folk", "lost_folk", "road-art:lost_folk_stills", "Someone who took a wrong turn when the light was low.", ["person", "lost", "liftable"], True, True, ["forest"]),
    ("searcher", "Searcher", "lost_folk", "road-art:searcher_stills", "A neighbour who knows these paths by heart.", ["person", "searcher"], True, False, ["forest"]),
    ("lantern", "Lantern", "village_home", "road-art:prop_lantern", "A warm little lantern, waiting to be carried.", ["light", "lantern"], False, True, ["forest", "village", "home"]),
    ("signpost", "Hearthwood Signpost", "village_home", "road-art:prop_signpost", "A fingerpost that points toward village, forest and road.", ["sign", "village"], True, False, ["forest", "village"]),
    ("cottage", "Wayfinder's Cottage", "village_home", "road-art:prop_cottage", "A small stone-and-timber cottage with a warm window.", ["building", "home", "village"], True, False, ["village", "home"]),
    ("well", "Hearthwood Well", "village_home", "road-art:prop_well", "A stone well that has heard every promise made on the green.", ["water", "village"], True, False, ["village"]),
    ("bench", "Green Bench", "village_home", "road-art:prop_bench", "A plain bench where neighbours stop to trade news.", ["seat", "village"], True, False, ["village"]),
    ("bed", "Wayfinder's Cot", "village_home", "road-art:prop_bed", "A narrow cot with a quilt folded at the foot.", ["furniture", "bed", "home"], True, True, ["home"]),
    ("table", "Kitchen Table", "village_home", "road-art:prop_table", "A scarred table that holds a lantern, a map and supper.", ["furniture", "table", "home"], True, True, ["home"]),
    ("hearth", "Hearth", "village_home", "road-art:prop_hearth", "The cottage hearth, banked with embers for the night.", ["furniture", "hearth", "light", "home"], True, False, ["home"]),
    ("shelf", "Hearthwood Shelf", "village_home", "road-art:prop_shelf", "A shelf of jars, seed packets and folded cloth.", ["furniture", "shelf", "home"], True, True, ["home"]),
    ("boulder", "Boulder", "terrain_weather", "road-art:prop_boulder", "A round grey stone with a cap of moss.", ["stone", "heavy"], True, False, ["forest"]),
    ("waystone", "Waystone", "terrain_weather", "road-art:prop_waystone", "An old waystone carved with a shallow map.", ["stone", "landmark"], True, False, ["forest", "village"]),
    ("shrine", "Forest Shrine", "terrain_weather", "road-art:prop_waystone", "An old waystone where a traveller might leave an offering.", ["shrine", "stone"], True, False, ["forest"]),
    ("graveyard_gate", "Graveyard Path", "terrain_weather", "road-art:prop_waystone", "The narrow waystone path toward the Hearthwood Graveyard.", ["gate", "stone", "village"], True, False, ["village"]),
    ("wood_bundle", "Wood Bundle", "crafted_tools", "road-art:prop_wood_bundle", "Two fallen branches bound tightly for the winter store.", ["wood", "bundle", "liftable"], True, True, ["forest", "village"]),
    ("berry_basket", "Berry Basket", "food_forage", "road-art:prop_berry_basket", "A basket of forest berries gathered along the path.", ["berry", "basket", "food", "liftable"], True, True, ["forest", "village"]),
]

FAMILY_SPAWN = {
    "flora": {"terrains": TERRAINS, "min_year": 1, "max_year": 15, "weight": 2, "max_per_region": 2, "blocking": True, "movable": True},
    "fauna": {"terrains": TERRAINS, "min_year": 2, "max_year": 15, "weight": 1, "max_per_region": 1, "blocking": True, "movable": True},
    "lost_folk": {"terrains": TERRAINS, "min_year": 1, "max_year": 15, "weight": 1, "max_per_region": 1, "blocking": True, "movable": True},
    "village_home": {"terrains": [], "min_year": 1, "max_year": 15, "weight": 1, "max_per_region": 1, "blocking": True, "movable": True},
    "food_forage": {"terrains": TERRAINS, "min_year": 1, "max_year": 15, "weight": 2, "max_per_region": 2, "blocking": True, "movable": True},
    "crafted_tools": {"terrains": TERRAINS, "min_year": 2, "max_year": 15, "weight": 1, "max_per_region": 1, "blocking": True, "movable": True},
    "charms_trophies": {"terrains": [], "min_year": 1, "max_year": 15, "weight": 1, "max_per_region": 1, "blocking": False, "movable": True},
    "terrain_weather": {"terrains": TERRAINS, "min_year": 1, "max_year": 15, "weight": 1, "max_per_region": 1, "blocking": True, "movable": False},
    "secrets_curios": {"terrains": TERRAINS, "min_year": 2, "max_year": 15, "weight": 1, "max_per_region": 1, "blocking": True, "movable": True},
    "expansion_curios": {"terrains": [], "min_year": 0, "max_year": 0, "weight": 0, "max_per_region": 0, "blocking": False, "movable": False},
}

NAME_BANKS = {
    "flora": (
        ["Hearth", "Dawn", "Dusk", "Mist", "Amber", "Frost", "Pale", "Sweet", "Wild", "Quiet", "Bright", "Mossy", "Honey", "Copper", "Silver", "Star", "Moon", "Sun", "Rain", "Snow", "Ember", "Tidal", "Bramble", "Clover"],
        ["Bell", "Clover", "Fern", "Moss", "Thistle", "Reed", "Bloom", "Briar", "Cap", "Pod", "Sprig", "Root", "Leaf", "Petal", "Frond", "Vine", "Lichen", "Blossom", "Seed", "Cup", "Tuft", "Stalk", "Bulb", "Tendril"],
        "A small Hearthwood plant that holds the forest's quiet light.",
    ),
    "fauna": (
        ["Mossback", "Briar", "Dusk", "Frost", "Honey", "Copper", "Quiet", "Hollow", "Star", "Reed", "Mist", "Amber", "Ember", "Clover", "Silver", "Tidal"],
        ["Wren", "Hare", "Fox", "Moth", "Badger", "Heron", "Vole", "Finch", "Otter", "Beetle", "Lark", "Squirrel", "Thrush", "Newt", "Shrew", "Owl"],
        "A shy Hearthwood creature whose tracks fade in the soft moss.",
    ),
    "lost_folk": (
        ["Lost", "Wayfaring", "Moss-Coat", "Dusk", "Hearth", "Amber", "Quiet", "Frost", "Briar", "Honey", "Pale", "Wandering"],
        ["Baker", "Woodcutter", "Herbalist", "Weaver", "Cooper", "Gardener", "Potter", "Spinner", "Forager", "Fisher", "Carter", "Keeper"],
        "Someone who lost the path when the lanterns guttered; they still remember the way home.",
    ),
    "village_home": (
        ["Copper", "Herb", "Bread", "Oak", "Linen", "Clay", "Woven", "Candle", "Garden", "Rain", "Pantry", "Door", "Hearth", "Sweeping", "Carved", "Timber"],
        ["Kettle", "Rack", "Oven", "Stool", "Press", "Jug", "Mat", "Box", "Stand", "Fork", "Barrel", "Crock", "Wreath", "Rug", "Broom", "Stool"],
        "A familiar piece of Hearthwood cottage life.",
    ),
    "food_forage": (
        ["Honey", "Berry", "Mushroom", "Seed", "Apple", "Herb", "Pine", "Chestnut", "Oat", "Rose Hip", "Bramble", "Mint", "Wild Garlic", "Cress", "Dried Apple", "Hazelnut", "Maple"],
        ["Loaf", "Tart", "Stew", "Cake", "Press", "Bundle", "Tea", "Pot", "Cake", "Jam", "Pie", "Drops", "Pesto", "Salad", "Ring", "Bag", "Sugar"],
        "Foraged along the forest edge and shared at the village table.",
    ),
    "crafted_tools": (
        ["Carved", "Mending", "Rope", "Woven", "Kindling", "Garden", "Hedge", "Seed", "Whet", "Pitch", "Apple", "Door", "Candle", "Honey", "Brass", "Cord", "Herb", "Pattern", "Needle", "Lock"],
        ["Ladle", "Kit", "Coil", "Basket", "Bundle", "Shears", "Hook", "Pouch", "Stone", "Fork", "Pick", "Latch", "Mold", "Dipper", "Tokens", "Spool", "Press", "Board", "Case", "Plate"],
        "A simple Hearthwood tool made to last many seasons.",
    ),
    "charms_trophies": (
        ["Hearth", "Moss", "Copper", "Woven", "Seed", "Kettle", "Lantern", "Briar", "Stag", "Owl", "Rain", "Clover", "Honey", "Acorn", "Quiet", "Wayfinder's"],
        ["Token", "Medallion", "Star", "Knot", "Pearl", "Pin", "Seal", "Badge", "Button", "Feather", "Bead", "Coin", "Drop", "Mark", "Stone", "Thread"],
        "A small keepsake carried by Hearthwood folk who remember the road.",
    ),
    "terrain_weather": (
        ["Mossy", "Wind", "Snow", "Rain", "Shale", "Sunken", "Dusk", "Frost", "Mist", "Amber", "Reed", "High", "Pale", "Copper"],
        ["Cairn", "Vane", "Drift", "Pool", "Shelf", "Log", "Marker", "Post", "Hollow", "Stone", "Bank", "Root", "Ledge", "Barrow"],
        "A landmark that marks the forest's changing face and the weather that follows it.",
    ),
    "secrets_curios": (
        ["Whispering", "Hidden", "Painted", "Carved", "Hearth", "Star", "Moon", "Dusk", "Dawn", "Old", "Little", "Runed", "Mossy", "Amber", "Frost", "Sweet", "Quiet", "Copper", "Silver", "Ember", "Tidal", "Bramble", "Clover", "Hollow", "Bright"],
        ["Shell", "Key", "Pebble", "Rune", "Token", "Box", "Bell", "Ring", "Feather", "Leaf", "Mask", "Cup", "Knot", "Stone", "Whistle", "Thread", "Locket", "Mirror", "Seed", "Cap", "Scroll", "Bottle", "Spoon", "Comb", "Button", "Pin", "Lamp", "Shard", "Nest"],
        "It waits in the quiet corners of Hearthwood for a careful Wayfinder.",
    ),
}

SPECIAL_MULTI_CELL = [
    ("Twin-Bole Gate", "secrets_curios", [2, 2]),
    ("Long Root Bridge", "secrets_curios", [1, 2]),
    ("Mossy Standing Stone", "secrets_curios", [2, 2]),
    ("Briar Lattice", "secrets_curios", [1, 2]),
]


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")


def reserved_names() -> set[str]:
    names: set[str] = set()
    rules = json.loads((HERE.parents[2] / "road-rules" / "items.json").read_text())
    for entry in rules:
        if entry.get("type") in ("item", "currency") and entry.get("name"):
            names.add(entry["name"])
    catalog = (HERE.parents[1] / "scripts" / "catalogs.ts").read_text()
    for match in re.finditer(r'\{ id: "(?:road-rules:)?(?:charm|trophy)[^"]*", name: "([^"]+)"', catalog):
        names.add(match.group(1))
    return names


def generated_names(family: str, count: int, used: set[str]) -> list[str]:
    adjs, nouns, _ = NAME_BANKS[family]
    candidates = [f"{adj} {noun}" for adj in adjs for noun in nouns if f"{adj} {noun}" not in used]
    random.Random(f"hearthwood-{family}-m38").shuffle(candidates)
    names: list[str] = []
    for name in candidates:
        if name in used:
            continue
        used.add(name)
        names.append(name)
        if len(names) == count:
            return names
    raise RuntimeError(f"name bank exhausted for {family}")


def spawn_for(family: str, base: dict, footprint: list[int], placements: list[str]) -> dict:
    s = dict(FAMILY_SPAWN[family])
    s["terrains"] = list(base.get("terrains", s["terrains"]))
    s["blocking"] = base.get("blocking", s["blocking"])
    s["movable"] = base.get("movable", s["movable"])
    s["footprint"] = footprint
    s["placements"] = placements
    return s


EXPANSION_CURIOS = [
    ("Hearthlight Compass", "A brass compass that always finds the warmest window.", ["expansion", "crafted", "keepsake"], False, False),
    ("Wayfarer's Kettle", "A dented kettle that has boiled water over three hundred small fires.", ["expansion", "home", "prop"], False, False),
    ("Seed-Swap Box", "A little box of envelopes, each holding a promise of next spring.", ["expansion", "garden", "seed"], False, False),
    ("Moss-Covered Bell", "A small bell with moss in its throat, so it rings soft and low.", ["expansion", "charm", "keepsake"], False, False),
    ("Rain-Catching Cup", "A clay cup left on the sill to measure how much the sky gave.", ["expansion", "home", "rain"], False, False),
    ("Pinecone Garland", "A string of pinecones and red thread for the cottage door.", ["expansion", "home", "winter"], False, False),
    ("Clover Pin", "A four-leaf clover pressed under a pale bead.", ["expansion", "keepsake", "luck"], False, False),
    ("Ember Whistle", "A whistle that carries a little warmth in its note.", ["expansion", "crafted", "charm"], False, False),
    ("Pebble Rune", "A river pebble scratched with a mark only the road understands.", ["expansion", "curio", "mystery"], False, False),
    ("Mothwing Charm", "A charm of paper wings that trembles when lamps are lit.", ["expansion", "charm", "keepsake"], False, False),
    ("Hearth Loaf", "A small round loaf baked in the embers and shared while warm.", ["expansion", "food", "bread"], False, False),
    ("Winterberry Jam", "A jar of bright jam saved for the deepest snow.", ["expansion", "food", "berry"], False, False),
    ("Copper Dipper", "A long-handled dipper for the well, polished by years of use.", ["expansion", "crafted", "tool"], False, False),
    ("Linen Apron", "An apron with flour in the seams and a pocket for seed packets.", ["expansion", "home", "cloth"], False, False),
    ("Garden Trowel", "A small trowel with a handle worn to the shape of a hand.", ["expansion", "crafted", "garden"], False, False),
    ("Quiet Windchime", "A chime of shell and bone that only speaks in still air.", ["expansion", "home", "wind"], False, False),
    ("Briar Basket", "A basket woven from briars, strong enough for a winter's kindling.", ["expansion", "crafted", "basket"], False, False),
    ("Star-Seed Pouch", "A velvet pouch of dark seeds that glimmer when shaken.", ["expansion", "garden", "seed"], False, False),
    ("Silver Thread", "A spool of silver thread that catches even firelight.", ["expansion", "crafted", "cloth"], False, False),
    ("Old Orchard Key", "A brass key from an orchard gate that no longer stands.", ["expansion", "curio", "memory"], False, False),
    ("Traveler's Map", "A folded map of small roads and one large question mark.", ["expansion", "curio", "road"], False, False),
]


def main() -> None:
    entries: list[dict] = []
    used_names: set[str] = reserved_names()
    base_by_family: dict[str, int] = {family: 0 for family in TARGETS}

    for (object_id, name, family, sprite, description, tags, blocking, movable, placements) in BASE:
        used_names.add(name)
        base_by_family[family] += 1
        s = spawn_for(family, {"blocking": blocking, "movable": movable}, [1, 1], placements)
        entries.append({
            "id": object_id,
            "name": name,
            "family": family,
            "description": description,
            "tags": tags,
            "sprite": sprite,
            "art_source": "existing",
            "secret": False,
            "placeholder": False,
            "blocking": blocking,
            "movable": movable,
            "spawn": s,
        })

    multi_cell_ids: set[str] = set()
    for name, family, footprint in SPECIAL_MULTI_CELL:
        used_names.add(name)
        object_id = "m38_" + slug(name)
        multi_cell_ids.add(object_id)
        entries.append({
            "id": object_id,
            "name": name,
            "family": family,
            "description": "A wide Hearthwood landmark that occupies more than one cell.",
            "tags": ["curio", "secret", "landmark", "liftable"],
            "sprite": "road-art:m38_prop_" + slug(name),
            "art_source": "generated",
            "secret": True,
            "placeholder": False,
            "blocking": True,
            "movable": True,
            "spawn": spawn_for(family, {"blocking": True, "movable": True}, footprint, ["forest"]),
        })
        base_by_family[family] += 1

    for family, target in TARGETS.items():
        if family == "expansion_curios":
            continue
        need = target - base_by_family[family]
        if need < 0:
            raise RuntimeError(f"too many base entries for {family}")
        if need == 0:
            continue
        title_names = generated_names(family, need, used_names)
        _, _, description_template = NAME_BANKS[family]
        for name in title_names:
            object_id = "m38_" + slug(name)
            footprint = [1, 1]
            s = spawn_for(family, {}, footprint, ["forest"] if family not in ("charms_trophies",) else ["village", "home"])
            entries.append({
                "id": object_id,
                "name": name,
                "family": family,
                "description": description_template,
                "tags": family_default_tags(family),
                "sprite": "road-art:m38_prop_" + slug(name),
                "art_source": "generated",
                "secret": False,
                "placeholder": False,
                "blocking": s["blocking"],
                "movable": s["movable"],
                "spawn": s,
            })

    for name, description, tags, blocking, movable in EXPANSION_CURIOS:
        used_names.add(name)
        family = "expansion_curios"
        base_by_family[family] += 1
        entries.append({
            "id": "m38_" + slug(name),
            "name": name,
            "family": family,
            "description": description,
            "tags": tags,
            "sprite": "road-art:m38_prop_" + slug(name),
            "art_source": "generated",
            "secret": False,
            "placeholder": False,
            "blocking": blocking,
            "movable": movable,
            "spawn": spawn_for(family, {"blocking": blocking, "movable": movable}, [1, 1], []),
        })

    # Secrets: all flora/fauna/lost-folk/terrain/secrets plus three crafted tools.
    secret_families = {"flora", "fauna", "lost_folk", "terrain_weather", "secrets_curios"}
    crafted_seen = 0
    for entry in entries:
        if entry["family"] in secret_families:
            entry["secret"] = True
        elif entry["family"] == "crafted_tools" and crafted_seen < 3:
            entry["secret"] = True
            crafted_seen += 1
    # The multi-cell landmarks are already in secrets_curios and marked above.

    # Data-first object traits. Every object carries grab/carry, step-energy and
    # per-weather step values; behavior exemplars add one literal reference flag
    # and its parameters from the behavior contract.
    behavior_contract = json.loads((HERE / "behaviors.json").read_text())["flags"]
    weather_names = ("Cold Snap", "Still Air", "Deep Snow", "Blizzard")
    for entry in entries:
        entry["traits"] = {
            "grab": entry["movable"] and "liftable" in entry["tags"],
            "carry": entry["movable"],
            "stepEnergy": 0,
            "weather": {name: 0 for name in weather_names},
            "behaviors": [],
            "behaviorTarget": None,
            "behaviorProduct": None,
            "behaviorAmount": 0,
            "behaviorCondition": None,
        }
    by_id = {entry["id"]: entry for entry in entries}
    assert len(behavior_contract) == 29
    flagged: set[str] = set()
    for spec in behavior_contract:
        entry = by_id.get(spec["exemplar"])
        assert entry is not None, spec["exemplar"]
        assert spec["flag"] not in flagged, spec["flag"]
        flagged.add(spec["flag"])
        traits = entry["traits"]
        traits["behaviors"] = [spec["flag"]]
        traits["behaviorTarget"] = spec["target"] or None
        traits["behaviorProduct"] = spec["product"] or None
        traits["behaviorAmount"] = spec["amount"]
        traits["behaviorCondition"] = spec["condition"] or None
        for key, value in spec.get("trait_overrides", {}).items():
            assert key in traits, key
            traits[key] = value
    assert len(flagged) == 29

    # --- validate the generated catalog ---
    from collections import Counter
    counts = Counter(entry["family"] for entry in entries)
    assert dict(counts) == TARGETS, (counts, TARGETS)
    assert len(entries) == 218
    assert len({entry["id"] for entry in entries}) == 218
    assert len({entry["name"] for entry in entries}) == 218
    assert sum(1 for entry in entries if entry["placeholder"]) == 0
    assert sum(1 for entry in entries if entry["family"] == "expansion_curios") == 21
    assert sum(1 for entry in entries if entry["secret"]) == 122, sum(1 for entry in entries if entry["secret"])
    assert sum(1 for entry in entries if entry["spawn"]["footprint"] != [1, 1]) == 4
    assert all(entry["art_source"] in ("existing", "generated") for entry in entries)

    entries.sort(key=lambda entry: (list(TARGETS).index(entry["family"]), entry["name"].lower(), entry["id"]))
    document = {
        "schema": "road-m38-objects-v1",
        "targets": TARGETS,
        "counts": {
            "total": len(entries),
            "placeholder_equivalents": sum(1 for e in entries if e["placeholder"]),
            "expansion_entries": sum(1 for e in entries if e["family"] == "expansion_curios"),
            "secret_entries": sum(1 for e in entries if e["secret"]),
            "generated_art": sum(1 for e in entries if e["art_source"] == "generated"),
            "existing_art": sum(1 for e in entries if e["art_source"] == "existing"),
            "multi_cell": sum(1 for e in entries if e["spawn"]["footprint"] != [1, 1]),
            "behavior_exemplars": sum(1 for e in entries if e["traits"]["behaviors"]),
        },
        "objects": entries,
    }
    OUT.write_text(json.dumps(document, indent=2, ensure_ascii=False) + "\n")
    print(f"wrote {OUT} with {len(entries)} objects: {document['counts']}")


def family_default_tags(family: str) -> list[str]:
    return {
        "flora": ["plant", "liftable"],
        "fauna": ["creature", "wild", "liftable"],
        "lost_folk": ["person", "lost", "liftable"],
        "village_home": ["village", "home", "prop"],
        "food_forage": ["food", "forage", "liftable"],
        "crafted_tools": ["crafted", "tool", "liftable"],
        "charms_trophies": ["keepsake", "charm", "trophy"],
        "terrain_weather": ["terrain", "landmark"],
        "secrets_curios": ["curio", "secret", "liftable"],
        "expansion_curios": ["expansion", "curio"],
    }[family]


if __name__ == "__main__":
    main()
