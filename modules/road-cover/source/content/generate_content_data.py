#!/usr/bin/env python3
"""Generate the typed campaign content view from the M3.8 source catalogs."""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUT = ROOT / "modules" / "road-cover" / "scripts" / "content_data.ts"


def object_record(entry: dict) -> str:
    spawn = entry["spawn"]
    tags = json.dumps(entry["tags"], ensure_ascii=False)
    terrains = json.dumps(spawn["terrains"], ensure_ascii=False)
    placements = json.dumps(spawn["placements"], ensure_ascii=False)
    footprint = json.dumps(spawn["footprint"], ensure_ascii=False)
    traits = entry["traits"]
    weather = json.dumps(traits["weather"], ensure_ascii=False)
    behaviors = json.dumps(traits["behaviors"], ensure_ascii=False)
    return (
        "    {\n"
        f'        id: {json.dumps(entry["id"])},\n'
        f'        name: {json.dumps(entry["name"], ensure_ascii=False)},\n'
        f'        family: {json.dumps(entry["family"])},\n'
        f'        description: {json.dumps(entry["description"], ensure_ascii=False)},\n'
        f"        tags: {tags},\n"
        f'        sprite: {json.dumps(entry["sprite"])},\n'
        f'        artSource: {json.dumps(entry["art_source"])},\n'
        f'        secret: {str(entry["secret"]).lower()},\n'
        f'        placeholder: {str(entry["placeholder"]).lower()},\n'
        f'        blocking: {str(entry["blocking"]).lower()},\n'
        f'        movable: {str(entry["movable"]).lower()},\n'
        f'        spawn: {{ terrains: {terrains}, placements: {placements}, minYear: {spawn["min_year"]}, maxYear: {spawn["max_year"]}, weight: {spawn["weight"]}, maxPerRegion: {spawn["max_per_region"]}, footprint: {footprint} }},\n'
        f'        traits: {{ grab: {str(traits["grab"]).lower()}, carry: {str(traits["carry"]).lower()}, stepEnergy: {traits["stepEnergy"]}, weather: {weather}, behaviors: {behaviors}, behaviorTarget: {json.dumps(traits["behaviorTarget"])}, behaviorProduct: {json.dumps(traits["behaviorProduct"])}, behaviorAmount: {traits["behaviorAmount"]}, behaviorCondition: {json.dumps(traits["behaviorCondition"])} }}\n'
        "    }"
    )


def formula_record(entry: dict) -> str:
    ingredients = ",\n".join(
        "            { "
        f'kind: {json.dumps(ingredient["kind"])}, min: {ingredient["min"]}, max: {ingredient["max"]}, '
        f'catalyst: {str(ingredient["catalyst"]).lower()}, remote: {str(ingredient["remote"]).lower()} '
        "}"
        for ingredient in entry["ingredients"]
    )
    return (
        "    {\n"
        f'        id: {json.dumps(entry["id"])},\n'
        f'        name: {json.dumps(entry["name"], ensure_ascii=False)},\n'
        f'        product: {json.dumps(entry["product"])},\n'
        "        ingredients: [\n" + ingredients + "\n        ],\n"
        f'        priority: {str(entry["priority"]).lower()},\n'
        f'        class: {json.dumps(entry["class"])},\n'
        f'        ingredientCount: {entry["ingredient_count"]},\n'
        f'        message: {json.dumps(entry["message"], ensure_ascii=False)},\n'
        f'        counter: {json.dumps(entry["counter"])},\n'
        f'        uiField: {json.dumps(entry["ui_field"])},\n'
        f'        campaignVariable: {json.dumps(entry["campaign_variable"])},\n'
        f'        multiCell: {str(entry["multi_cell"]).lower()},\n'
        f'        order: {entry["order"]}\n'
        "    }"
    )


def secret_record(entry: dict) -> str:
    return (
        "    {\n"
        f'        id: {json.dumps(entry["id"])},\n'
        f'        object: {json.dumps(entry["object"])},\n'
        f'        name: {json.dumps(entry["name"], ensure_ascii=False)},\n'
        f'        family: {json.dumps(entry["family"])},\n'
        f'        condition: {json.dumps(entry["condition"])},\n'
        f'        yearlyCap: {entry["yearly_cap"]},\n'
        f'        careerCap: {entry["career_cap"]},\n'
        f'        text: {json.dumps(entry["text"], ensure_ascii=False)}\n'
        "    }"
    )


def effect_condition_record(condition: dict) -> str:
    parts = []
    for source, target in (
        ("min_year", "minYear"), ("max_year", "maxYear"),
        ("terrain", "terrain"), ("weather", "weather"),
        ("min_bonds", "minBonds"), ("min_charms", "minCharms"),
        ("min_career_reunited", "minCareerReunited"), ("min_career_made", "minCareerMade"),
        ("target_bond_below", "targetBondBelow"), ("missing_charm", "missingCharm"),
        ("missing_trophy", "missingTrophy"), ("missing_secret", "missingSecret"),
    ):
        if source in condition:
            parts.append(target + ": " + json.dumps(condition[source], ensure_ascii=False))
    return "{ " + ", ".join(parts) + " }"


def effect_action_record(action: dict) -> str:
    parts = [f'kind: {json.dumps(action["kind"])}']
    for key in ("npc", "amount", "currency", "item", "trophy", "secret"):
        if key in action:
            parts.append(key + ": " + json.dumps(action[key], ensure_ascii=False))
    return "{ " + ", ".join(parts) + " }"


def effect_record(entry: dict) -> str:
    return (
        "    {\n"
        f'        id: {json.dumps(entry["id"])},\n'
        f'        name: {json.dumps(entry["name"], ensure_ascii=False)},\n'
        f'        family: {json.dumps(entry["family"])},\n'
        f'        text: {json.dumps(entry["text"], ensure_ascii=False)},\n'
        f'        condition: {effect_condition_record(entry["condition"])},\n'
        f'        yearlyCap: {entry["yearly_cap"]},\n'
        f'        careerCap: {entry["career_cap"]},\n'
        f'        action: {effect_action_record(entry["action"])}\n'
        "    }"
    )


def behavior_record(entry: dict) -> str:
    return (
        "    {\n"
        f'        flag: {json.dumps(entry["flag"])},\n'
        f'        family: {json.dumps(entry["family"])},\n'
        f'        exemplar: {json.dumps(entry["exemplar"])},\n'
        f'        summary: {json.dumps(entry["summary"], ensure_ascii=False)},\n'
        f'        target: {json.dumps(entry["target"])},\n'
        f'        product: {json.dumps(entry["product"])},\n'
        f'        amount: {entry["amount"]},\n'
        f'        condition: {json.dumps(entry["condition"])},\n'
        f'        proof: {json.dumps(entry["proof"])}\n'
        "    }"
    )


def npc_level_record(entry: dict) -> str:
    return (
        f'    {{ level: {entry["level"]}, title: {json.dumps(entry["title"])}, minBond: {entry["min_bond"]}, '
        f'giftLimit: {entry["gift_limit"]}, missionLimit: {entry["mission_limit"]} }}'
    )


def npc_record(entry: dict) -> str:
    mission = entry["mission"]
    presence = ",\n".join(
        f'            {{ minLevel: {p["min_level"]}, maxLevel: {p["max_level"]}, area: {json.dumps(p["area"])}, '
        f'room: {json.dumps(p["room"], ensure_ascii=False)}, at: {json.dumps(p["at"])} }}'
        for p in entry["presence"]
    )
    return (
        "    {\n"
        f'        key: {json.dumps(entry["key"])},\n'
        f'        id: {json.dumps(entry["id"])},\n'
        f'        name: {json.dumps(entry["name"], ensure_ascii=False)},\n'
        f'        archetype: {json.dumps(entry["archetype"])},\n'
        f'        role: {json.dumps(entry["role"], ensure_ascii=False)},\n'
        f'        mission: {{ summary: {json.dumps(mission["summary"], ensure_ascii=False)}, kind: {json.dumps(mission["kind"])}, '
        f'field: {json.dumps(mission["field"])}, min: {mission["min"]}, bondGain: {mission["bond_gain"]} }},\n'
        "        presence: [\n" + presence + "\n        ]\n"
        "    }"
    )


def award_record(entry: dict) -> str:
    return (
        "    { id: " + json.dumps(entry["id"])
        + ", name: " + json.dumps(entry["name"], ensure_ascii=False)
        + ", owner: " + json.dumps(entry["owner"])
        + f', level: {entry["level"]}, bit: {entry["bit"]}'
        + ", type: " + json.dumps(entry["type"])
        + ", description: " + json.dumps(entry["description"], ensure_ascii=False)
        + ", reward: " + json.dumps(entry["reward"], ensure_ascii=False)
        + " }"
    )


def main() -> None:
    objects = json.loads((HERE / "objects.json").read_text())["objects"]
    assert len(objects) == 218
    lines = [
        "// Generated from modules/road-cover/source/content/objects.json by",
        "// modules/road-cover/source/content/generate_content_data.py. Do not edit by hand.",
        "",
        "interface M38Object {",
        "    id: string;",
        "    name: string;",
        "    family: string;",
        "    description: string;",
        "    tags: string[];",
        "    sprite: string;",
        "    artSource: string;",
        "    secret: boolean;",
        "    placeholder: boolean;",
        "    blocking: boolean;",
        "    movable: boolean;",
        "    spawn: {",
        "        terrains: string[];",
        "        placements: string[];",
        "        minYear: number;",
        "        maxYear: number;",
        "        weight: number;",
        "        maxPerRegion: number;",
        "        footprint: [number, number];",
        "    };",
        "    traits: {",
        "        grab: boolean;",
        "        carry: boolean;",
        "        stepEnergy: number;",
        "        weather: Record<string, number>;",
        "        behaviors: string[];",
        "        behaviorTarget: string | null;",
        "        behaviorProduct: string | null;",
        "        behaviorAmount: number;",
        "        behaviorCondition: string | null;",
        "    };",
        "}",
        "",
        "const M38_OBJECTS: M38Object[] = [",
        ",\n".join(object_record(entry) for entry in objects),
        "];",
        "",
        "const M38_OBJECT_FAMILIES: string[] = [",
        "    " + ", ".join(json.dumps(family) for family in [
            "flora", "fauna", "lost_folk", "village_home", "food_forage",
            "crafted_tools", "charms_trophies", "terrain_weather", "secrets_curios",
            "placeholder_equivalents"
        ]),
        "];",
        "",
    ]
    formulas = json.loads((HERE / "formulas.json").read_text())["formulas"]
    lines += [
        "",
        "interface M38Ingredient {",
        "    kind: string;",
        "    min: number;",
        "    max: number;",
        "    catalyst: boolean;",
        "    remote: boolean;",
        "}",
        "",
        "interface M38Formula {",
        "    id: string;",
        "    name: string;",
        "    product: string;",
        "    ingredients: M38Ingredient[];",
        "    priority: boolean;",
        "    class: string;",
        "    ingredientCount: number;",
        "    message: string;",
        "    counter: \"planted\" | \"wood_bundles\" | \"berry_baskets\" | null;",
        "    uiField: \"ui_planted\" | null;",
        "    campaignVariable: \"road-cover:planted\" | null;",
        "    multiCell: boolean;",
        "    order: number;",
        "}",
        "",
        "const M38_FORMULAS: M38Formula[] = [",
        ",\n".join(formula_record(entry) for entry in formulas),
        "];",
        "",
        "const M38_OBJECT_INDEX: Record<string, M38Object> = {};",
        "for (const entry of M38_OBJECTS) {",
        "    M38_OBJECT_INDEX[entry.id] = entry;",
        "}",
        "",
    ]
    secrets = json.loads((HERE / "secrets.json").read_text())["secrets"]
    effects = json.loads((HERE / "effects.json").read_text())["effects"]
    lines += [
        "interface M38Secret {",
        "    id: string;",
        "    object: string;",
        "    name: string;",
        "    family: string;",
        "    condition: string;",
        "    yearlyCap: number;",
        "    careerCap: number;",
        "    text: string;",
        "}",
        "",
        "const M38_SECRETS: M38Secret[] = [",
        ",\n".join(secret_record(entry) for entry in secrets),
        "];",
        "",
        "interface M38EffectCondition {",
        "    minYear?: number;",
        "    maxYear?: number;",
        "    terrain?: string[];",
        "    weather?: string[];",
        "    minBonds?: number;",
        "    minCharms?: number;",
        "    minCareerReunited?: number;",
        "    minCareerMade?: number;",
        "    targetBondBelow?: number;",
        "    missingCharm?: string;",
        "    missingTrophy?: string;",
        "    missingSecret?: string;",
        "}",
        "",
        "interface M38EffectAction {",
        "    kind: string;",
        "    npc?: string;",
        "    amount?: number;",
        "    currency?: string;",
        "    item?: string;",
        "    trophy?: string;",
        "    secret?: string;",
        "}",
        "",
        "interface M38Effect {",
        "    id: string;",
        "    name: string;",
        "    family: string;",
        "    text: string;",
        "    condition: M38EffectCondition;",
        "    yearlyCap: number;",
        "    careerCap: number;",
        "    action: M38EffectAction;",
        "}",
        "",
        "const M38_EFFECTS: M38Effect[] = [",
        ",\n".join(effect_record(entry) for entry in effects),
        "];",
        "",
    ]
    behaviors = json.loads((HERE / "behaviors.json").read_text())["flags"]
    lines += [
        "interface M39Behavior {",
        "    flag: string;",
        "    family: string;",
        "    exemplar: string;",
        "    summary: string;",
        "    target: string;",
        "    product: string;",
        "    amount: number;",
        "    condition: string;",
        "    proof: string;",
        "}",
        "",
        "const M39_BEHAVIORS: M39Behavior[] = [",
        ",\n".join(behavior_record(entry) for entry in behaviors),
        "];",
        "",
    ]
    npc_doc = json.loads((HERE / "npcs.json").read_text())
    lines += [
        "interface M310NpcLevel {",
        "    level: number;",
        "    title: string;",
        "    minBond: number;",
        "    giftLimit: number;",
        "    missionLimit: number;",
        "}",
        "",
        "const M310_NPC_LEVELS: M310NpcLevel[] = [",
        ",\n".join(npc_level_record(entry) for entry in npc_doc["level_curve"]),
        "];",
        "",
        "interface M310NpcPresence {",
        "    minLevel: number;",
        "    maxLevel: number;",
        "    area: string;",
        "    room: string;",
        "    at: [number, number];",
        "}",
        "",
        "interface M310NpcMission {",
        "    summary: string;",
        "    kind: string;",
        "    field: string;",
        "    min: number;",
        "    bondGain: number;",
        "}",
        "",
        "interface M310Npc {",
        "    key: string;",
        "    id: string;",
        "    name: string;",
        "    archetype: string;",
        "    role: string;",
        "    mission: M310NpcMission;",
        "    presence: M310NpcPresence[];",
        "}",
        "",
        "const M310_NPCS: M310Npc[] = [",
        ",\n".join(npc_record(entry) for entry in npc_doc["npcs"]),
        "];",
        "",
    ]
    awards_doc = json.loads((HERE / "awards.json").read_text())
    lines += [
        "interface M310AwardReward {",
        "    kind: string;",
        "    npc?: string;",
        "    amount?: number;",
        "    currency?: string;",
        "    item?: string;",
        "    trophy?: string;",
        "    levels?: number;",
        "}",
        "",
        "interface M310Award {",
        "    id: string;",
        "    name: string;",
        "    owner: string;",
        "    level: number;",
        "    bit: number;",
        "    type: string;",
        "    description: string;",
        "    reward: M310AwardReward;",
        "}",
        "",
        "const M310_AWARDS: M310Award[] = [",
        ",\n".join(award_record(entry) for entry in awards_doc["awards"]),
        "];",
        "",
    ]
    OUT.write_text("\n".join(lines))
    print(f"wrote {OUT} ({len(objects)} objects, {len(awards_doc['awards'])} awards, {OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
