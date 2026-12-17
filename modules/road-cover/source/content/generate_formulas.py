#!/usr/bin/env python3
"""Generate the 91 original M3.8 Hearthwood formula classes.

The class shape follows the calibration counts (ingredient counts, catalysts,
remote/non-touching ingredients, first-n priority and multi-cell formulas) but
every ingredient, product, name and quantity is original to this repository.
"""
from __future__ import annotations

import json
import random
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
OBJECTS = json.loads((HERE / "objects.json").read_text())["objects"]
OUT = HERE / "formulas.json"

# Reference quantity-class calibration; every slot in the generated formulas
# uses one of these (min, max) pairs.
QUANTITY_PATTERNS = [
    (1, 1), (1, 999), (2, 2), (1, 99), (3, 999), (4, 4), (3, 3), (1, 2),
    (2, 999), (3, 99), (2, 99), (5, 999), (5, 99), (7, 99), (4, 999),
]
QUANTITY_COUNTS = {
    (1, 1): 53, (1, 999): 44, (2, 2): 17, (1, 99): 14, (3, 999): 6,
    (4, 4): 4, (3, 3): 4, (1, 2): 4, (2, 999): 4, (3, 99): 3,
    (2, 99): 3, (5, 999): 2, (5, 99): 2, (7, 99): 1, (4, 999): 1,
}

LEGACY = [
    ("m38_formula_001", "Acorn Sapling", "acorn", "sapling", (3, 999),
     "Three acorns take root and become a sapling.", "planted", "ui_planted", "road-cover:planted"),
    ("m38_formula_002", "Branch Bundle", "fallen_branch", "wood_bundle", (2, 999),
     "Two fallen branches are bound into a Wood Bundle.", "wood_bundles", None, None),
    ("m38_formula_003", "Berry Basket Gather", "berry_bush", "berry_basket", (2, 999),
     "Two berry bushes are gathered into a Berry Basket.", "berry_baskets", None, None),
]

# Specs after the three legacy single formulas. Each entry is (class, priority, slots)
# where slots describe the non-primary ingredients.
SPECS: list[tuple[str, bool, list[dict]]] = []
SPECS += [("plain", False, []) for _ in range(25)]  # total plain singles = 3 legacy + 25
SPECS += [("plain", False, [{"catalyst": False, "remote": False}]) for _ in range(10)]
SPECS += [("catalyst_only", False, [{"catalyst": True, "remote": False}]) for _ in range(26)]
SPECS += [("catalyst_remote", False, [{"catalyst": True, "remote": True}]) for _ in range(4)]
SPECS += [("catalyst_remote", False, [{"catalyst": False, "remote": True}, {"catalyst": True, "remote": False}]) for _ in range(5)]
SPECS += [("catalyst_remote_priority", True, [{"catalyst": True, "remote": True}]) for _ in range(6)]
SPECS += [("remote_only", False, [{"catalyst": False, "remote": True}]) for _ in range(1)]
SPECS += [("remote_only", False, [{"catalyst": False, "remote": True}, {"catalyst": False, "remote": True}]) for _ in range(3)]
SPECS += [("catalyst_priority", True, [{"catalyst": True, "remote": False}]) for _ in range(4)]
SPECS += [("remote_priority", True, [{"catalyst": False, "remote": True}]) for _ in range(4)]

MULTI_CELL = [
    o for o in OBJECTS
    if o["family"] == "secrets_curios" and o["spawn"]["footprint"] != [1, 1]
]
assert len(MULTI_CELL) == 4

PRODUCT_FAMILIES = {
    "flora": ["flora", "food_forage", "terrain_weather", "secrets_curios"],
    "fauna": ["flora", "food_forage", "fauna"],
    "lost_folk": ["food_forage", "flora", "crafted_tools", "charms_trophies"],
    "village_home": ["flora", "crafted_tools", "village_home", "terrain_weather"],
    "food_forage": ["flora", "food_forage", "fauna", "crafted_tools"],
    "crafted_tools": ["flora", "crafted_tools", "terrain_weather", "secrets_curios"],
    "charms_trophies": ["flora", "charms_trophies", "crafted_tools", "secrets_curios"],
    "terrain_weather": ["terrain_weather", "secrets_curios", "flora"],
    "secrets_curios": ["secrets_curios", "flora", "charms_trophies", "terrain_weather"],
}
CATALYST_FAMILIES = ["crafted_tools", "charms_trophies", "village_home", "terrain_weather"]
REMOTE_FAMILIES = ["secrets_curios", "flora", "food_forage", "terrain_weather", "charms_trophies"]
VERBS = {
    "flora": "Tend", "fauna": "Call", "lost_folk": "Guide",
    "village_home": "Make", "food_forage": "Bake",
    "crafted_tools": "Carve", "charms_trophies": "Weave",
    "terrain_weather": "Raise", "secrets_curios": "Wake",
}

COMBINATION_CLASSES = {
    "plain": 38, "catalyst_only": 26, "catalyst_remote": 9,
    "catalyst_remote_priority": 6, "remote_only": 4,
    "catalyst_priority": 4, "remote_priority": 4,
}


def main() -> None:
    normal_generated = [
        o for o in OBJECTS
        if o["art_source"] == "generated" and not o["placeholder"]
        and o["spawn"]["footprint"] == [1, 1]
    ]
    by_family: dict[str, list[str]] = {}
    for o in normal_generated:
        by_family.setdefault(o["family"], []).append(o["id"])
    all_generated = [o["id"] for o in normal_generated]

    # 88 distinct new products from generated, non-placeholder, non-multi-cell entries.
    product_candidates = [o for o in OBJECTS
                          if o["art_source"] == "generated" and not o["placeholder"]
                          and o["spawn"]["footprint"] == [1, 1]]
    rng = random.Random("m38-formula-products")
    rng.shuffle(product_candidates)
    new_products = product_candidates[:88]
    assert len(new_products) == 88

    # Build formulas in source order. Legacy first, then the new specs.
    formulas: list[dict] = []
    product_iter = iter(new_products)
    product_ids = {p["id"] for p in new_products}
    # Choose which new spec gets each multi-cell primary: one plain single,
    # one catalyst-only pair, one catalyst-remote triple, and one remote-priority pair.
    multi_assignments: dict[int, dict] = {}
    pending_multi = list(MULTI_CELL)
    assigned_classes: set[str] = set()
    for spec_index, (klass, _priority, slots) in enumerate(SPECS):
        target_class = None
        if klass == "plain" and len(slots) == 0:
            target_class = "plain-single"
        elif klass == "catalyst_only":
            target_class = "catalyst_only"
        elif klass == "catalyst_remote" and len(slots) == 2:
            target_class = "catalyst_remote-triple"
        elif klass == "remote_priority":
            target_class = "remote_priority"
        if target_class and target_class not in assigned_classes and pending_multi:
            multi_assignments[spec_index] = pending_multi.pop(0)
            assigned_classes.add(target_class)
    assert not pending_multi, pending_multi
    assert len(assigned_classes) == 4

    # Legacy formulas first.
    for formula_id, name, ingredient, product, (mn, mx), message, counter, ui, variable in LEGACY:
        formulas.append({
            "id": formula_id, "name": name, "product": product,
            "ingredients": [{"kind": ingredient, "min": mn, "max": mx, "catalyst": False, "remote": False}],
            "priority": False, "class": "plain", "ingredient_count": 1,
            "message": message, "counter": counter, "ui_field": ui, "campaign_variable": variable,
            "multi_cell": False, "quantity_override": (mn, mx),
        })

    for spec_index, (klass, priority, slots) in enumerate(SPECS):
        formula_id = "m38_formula_" + str(len(formulas) + 1).zfill(3)
        product_entry = next(product_iter)
        product_id = product_entry["id"]
        product_family = product_entry["family"]
        rng_f = random.Random("m38-formula-" + formula_id)
        used: set[str] = set()

        def pick_from(families: list[str]) -> str:
            candidates = [oid for family in families for oid in by_family.get(family, [])]
            rng_f.shuffle(candidates)
            for oid in candidates:
                if oid != product_id and oid not in used:
                    used.add(oid)
                    return oid
            raise RuntimeError(f"ingredient pool exhausted for {formula_id}")

        # Primary ingredient: a multi-cell object on four chosen formulas.
        if spec_index in multi_assignments:
            primary = multi_assignments[spec_index]["id"]
            used.add(primary)
        else:
            primary = pick_from(PRODUCT_FAMILIES[product_family])
        ingredients = [{
            "kind": primary, "min": 1, "max": 1, "catalyst": False, "remote": False
        }]
        for slot in slots:
            if slot["catalyst"]:
                kind = pick_from(CATALYST_FAMILIES)
            elif slot["remote"]:
                kind = pick_from(REMOTE_FAMILIES)
            else:
                kind = pick_from(PRODUCT_FAMILIES[product_family])
            ingredients.append({
                "kind": kind, "min": 1, "max": 1,
                "catalyst": bool(slot["catalyst"]), "remote": bool(slot["remote"])
            })
        verb = VERBS.get(product_family, "Shape")
        name = f"{verb} {product_entry['name']}"
        formulas.append({
            "id": formula_id, "name": name, "product": product_id,
            "ingredients": ingredients, "priority": priority, "class": klass,
            "ingredient_count": len(ingredients),
            "message": "The Hearthwood shapes " + product_entry["name"] + " from the gathered pieces.",
            "counter": None, "ui_field": None, "campaign_variable": None,
            "multi_cell": spec_index in multi_assignments,
            "quantity_override": None,
        })

    # Assign the quantity patterns while preserving the calibration multiset.
    patterns = Counter(QUANTITY_COUNTS)
    # Record the quantity pattern per formula ingredient.
    pending_slots = []
    for formula in formulas:
        for index, ingredient in enumerate(formula["ingredients"]):
            override = None
            if index == 0 and formula["quantity_override"]:
                override = formula["quantity_override"]
            elif index == 0 and formula["multi_cell"]:
                override = (1, 1)
            if override is not None:
                if patterns[(override[0], override[1])] <= 0:
                    raise RuntimeError(f"quantity pattern exhausted: {override}")
                patterns[(override[0], override[1])] -= 1
                ingredient["min"], ingredient["max"] = override
            else:
                pending_slots.append((formula, index))
    remaining = []
    for pattern, count in patterns.items():
        remaining.extend([pattern] * count)
    rng_q = random.Random("m38-formula-quantities")
    rng_q.shuffle(remaining)
    assert len(remaining) == len(pending_slots), (len(remaining), len(pending_slots))
    for (formula, index), pattern in zip(pending_slots, remaining):
        formula["ingredients"][index]["min"], formula["ingredients"][index]["max"] = pattern

    # Clean the source records.
    for formula in formulas:
        formula.pop("quantity_override", None)
        # validate every ingredient kind and the product are real authored entries
        for ingredient in formula["ingredients"]:
            assert any(o["id"] == ingredient["kind"] and not o["placeholder"] for o in OBJECTS), ingredient
        assert any(o["id"] == formula["product"] and not o["placeholder"] for o in OBJECTS), formula["product"]
        assert len({i["kind"] for i in formula["ingredients"]}) == len(formula["ingredients"])
        assert formula["product"] not in {i["kind"] for i in formula["ingredients"]}

    # --- validate the class shape ---
    assert len(formulas) == 91
    counts = Counter()
    ingredients_total = 0
    catalysts = 0
    remotes = 0
    priority_count = 0
    multi_count = 0
    ingredient_counts = Counter()
    for formula in formulas:
        counts[formula["class"]] += 1
        ingredient_counts[len(formula["ingredients"])] += 1
        ingredients_total += len(formula["ingredients"])
        catalysts += sum(1 for i in formula["ingredients"] if i["catalyst"])
        remotes += sum(1 for i in formula["ingredients"] if i["remote"])
        priority_count += 1 if formula["priority"] else 0
        multi_count += 1 if formula["multi_cell"] else 0
    assert dict(counts) == COMBINATION_CLASSES, (counts, COMBINATION_CLASSES)
    assert ingredients_total == 162
    assert ingredient_counts == Counter({1: 28, 2: 55, 3: 8})
    assert catalysts == 45
    assert remotes == 26
    assert priority_count == 14
    assert multi_count == 4
    assert len({f["id"] for f in formulas}) == 91
    assert len({f["product"] for f in formulas}) == 91
    # Verify the quantity distribution.
    qcheck = Counter((i["min"], i["max"]) for f in formulas for i in f["ingredients"])
    assert qcheck == Counter(QUANTITY_COUNTS), (qcheck, QUANTITY_COUNTS)

    # Deterministic evaluation order: priority formulas first, then source order.
    for index, formula in enumerate(formulas):
        formula["order"] = index
    formulas.sort(key=lambda f: (0 if f["priority"] else 1, f["order"]))

    document = {
        "schema": "road-m38-formulas-v1",
        "counts": {
            "total": 91,
            "ingredient_slots": 162,
            "catalyst_ingredients": 45,
            "remote_ingredients": 26,
            "priority_formulas": 14,
            "multi_cell_formulas": 4,
            "ingredient_counts": {"single": 28, "pair": 55, "triple": 8},
            "combination_classes": COMBINATION_CLASSES,
            "quantity_classes": {f"{mn}-{mx}": count for (mn, mx), count in QUANTITY_COUNTS.items()},
        },
        "formulas": formulas,
    }
    OUT.write_text(json.dumps(document, indent=2, ensure_ascii=False) + "\n")
    print(f"wrote {OUT} with {len(formulas)} formulas")


if __name__ == "__main__":
    main()
