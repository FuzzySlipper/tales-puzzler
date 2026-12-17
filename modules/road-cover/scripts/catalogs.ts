// Campaign catalogs, charm/trophy helpers and board utilities.

type BoardPiece = BoardSlice["objects"][number];

function readVar(name: string): number | boolean | string {
    return read(("vars." + name) as `vars.${string}`);
}

function isLiftable(object: BoardPiece, partyX: number, partyY: number): boolean {
    const entry = M38_OBJECT_INDEX[object.kind];
    const grab = entry ? entry.traits.grab : object.movable && object.tags.indexOf("liftable") >= 0;
    const carry = entry ? entry.traits.carry : object.movable;
    return !object.attached
        && object.movable
        && grab
        && carry
        && Math.abs(object.x - partyX) + Math.abs(object.y - partyY) === 1;
}

interface Neighbour {
    key: string;
    name: string;
    aliases: string[];
    preferred: string;
}

const NEIGHBOURS: Neighbour[] = [
    { key: "marlow", name: "Hearthkeeper Marlow", aliases: ["marlow", "hearthkeeper"], preferred: "herbs" },
    { key: "tansy", name: "Tansy", aliases: ["tansy"], preferred: "berries" },
    { key: "bram", name: "Bram", aliases: ["bram"], preferred: "timber" },
    { key: "elowen", name: "Elowen", aliases: ["elowen"], preferred: "berries" },
    { key: "rowan", name: "Rowan", aliases: ["rowan"], preferred: "timber" },
    { key: "juniper", name: "Juniper", aliases: ["juniper"], preferred: "herbs" }
];

interface CharmInfo {
    id: string;
    name: string;
    source: string;
    effect: string;
}

interface TrophyInfo {
    id: string;
    name: string;
    ban: string;
    source: string;
}

const CHARM_INFO: CharmInfo[] = [
    { id: "road-rules:hearth_charm", name: "Hearth Charm", source: "Marlow bond 1 or forest shrine", effect: "+5 rescue warmth" },
    { id: "road-rules:lantern_vigil", name: "Lantern Vigil", source: "Marlow bond 2", effect: "each step, recover 1 Wanderlight" },
    { id: "road-rules:well_wishes", name: "Well Wishes", source: "Marlow bond 3", effect: "year-end: +1 Hearth Mark" },
    { id: "road-rules:kettle_welcome", name: "Kettle Welcome", source: "Marlow bond 4", effect: "gifts build +1 extra bond" },
    { id: "road-rules:warm_roll", name: "Warm Roll", source: "Tansy bond 1", effect: "+10 rescue warmth" },
    { id: "road-rules:kettle_comfort", name: "Kettle Comfort", source: "Tansy bond 2", effect: "each turn, recover 1 Wanderlight" },
    { id: "road-rules:seed_bread", name: "Seed Bread", source: "Tansy bond 3", effect: "year-end: +2 Hearth Marks" },
    { id: "road-rules:bakers_measure", name: "Baker's Measure", source: "Tansy bond 4", effect: "Hearth Mark gifts cost 0" },
    { id: "road-rules:sturdy_hoop", name: "Sturdy Hoop", source: "Bram bond 1", effect: "+15 rescue warmth" },
    { id: "road-rules:bent_stave", name: "Bent Stave", source: "Bram bond 2", effect: "carrying no longer applies Laden" },
    { id: "road-rules:pale_timber", name: "Pale Timber", source: "Bram bond 3", effect: "year-end: +1 Timber" },
    { id: "road-rules:gate_mender", name: "Gate Mender", source: "Bram bond 4", effect: "cottage upgrades cost 0 Hearth Marks" },
    { id: "road-rules:bright_thread", name: "Bright Thread", source: "Elowen bond 1", effect: "+20 rescue warmth" },
    { id: "road-rules:loom_rhythm", name: "Loom Rhythm", source: "Elowen bond 2", effect: "each step, recover 2 Wanderlight" },
    { id: "road-rules:teal_thread", name: "Teal Thread", source: "Elowen bond 3", effect: "year-end: +1 Berries" },
    { id: "road-rules:teal_banner", name: "Teal Banner", source: "Elowen bond 4", effect: "resource gifts build +1 extra bond" },
    { id: "road-rules:acorn_cap", name: "Acorn Cap", source: "Rowan bond 1", effect: "+25 rescue warmth" },
    { id: "road-rules:rain_call", name: "Rain Call", source: "Rowan bond 2", effect: "each turn, recover 2 Wanderlight" },
    { id: "road-rules:sapling_song", name: "Sapling Song", source: "Rowan bond 3", effect: "year-end: +1 Herbs" },
    { id: "road-rules:patient_row", name: "Patient Row", source: "Rowan bond 4", effect: "+1 object-ban slot" },
    { id: "road-rules:mint_sprig", name: "Mint Sprig", source: "Juniper bond 1", effect: "+30 rescue warmth" },
    { id: "road-rules:herb_wreath", name: "Herb Wreath", source: "Juniper bond 2", effect: "each step and turn, recover 1 Wanderlight" },
    { id: "road-rules:herb_basket", name: "Herb Basket", source: "Juniper bond 3", effect: "year-end: +1 Berries and +1 Herbs" },
    { id: "road-rules:wellness", name: "Wellness", source: "Juniper bond 4", effect: "preferred-resource gifts build +1 extra bond" },
    { id: "road-cover:award_charm_marlow_lantern", name: "Hearth Lantern Charm", source: "Marlow level 4 award", effect: "+1 rescue warmth" },
    { id: "road-cover:award_charm_marlow_hearthwatch", name: "Hearthwatch Charm", source: "Marlow level 9 award", effect: "+1 rescue warmth" },
    { id: "road-cover:award_charm_tansy_honeycrust", name: "Honey-Crust Charm", source: "Tansy level 4 award", effect: "+1 rescue warmth" },
    { id: "road-cover:award_charm_tansy_slowrise", name: "Slow-Rise Charm", source: "Tansy level 9 award", effect: "+1 rescue warmth" },
    { id: "road-cover:award_charm_bram_hoopbound", name: "Hoop-Bound Charm", source: "Bram level 4 award", effect: "+1 rescue warmth" },
    { id: "road-cover:award_charm_bram_barrelsong", name: "Barrel-Song Charm", source: "Bram level 9 award", effect: "+1 rescue warmth" },
    { id: "road-cover:award_charm_elowen_threadlight", name: "Threadlight Charm", source: "Elowen level 4 award", effect: "+1 rescue warmth" },
    { id: "road-cover:award_charm_elowen_patternkeeper", name: "Pattern-Keeper Charm", source: "Elowen level 9 award", effect: "+1 rescue warmth" },
    { id: "road-cover:award_charm_rowan_greensprout", name: "Green-Sprout Charm", source: "Rowan level 4 award", effect: "+1 rescue warmth" },
    { id: "road-cover:award_charm_rowan_deeproot", name: "Deep-Root Charm", source: "Rowan level 9 award", effect: "+1 rescue warmth" },
    { id: "road-cover:award_charm_juniper_leafwise", name: "Leaf-Wise Charm", source: "Juniper level 4 award", effect: "+1 rescue warmth" },
    { id: "road-cover:award_charm_juniper_greenbreath", name: "Green-Breath Charm", source: "Juniper level 9 award", effect: "+1 rescue warmth" },
];

const TROPHY_INFO: TrophyInfo[] = [
    { id: "first_stone", name: "First Stone", ban: "boulder", source: "Starting trophy" },
    { id: "acorn_crown", name: "Acorn Crown", ban: "acorn", source: "Marlow bond 1" },
    { id: "homeward_bell", name: "Homeward Bell", ban: "lost_folk", source: "Marlow bond 2" },
    { id: "pathfinders_knot", name: "Pathfinder's Knot", ban: "searcher", source: "Marlow bond 3" },
    { id: "cold_hearth", name: "Cold Hearth", ban: "shrine", source: "Marlow bond 4" },
    { id: "wandering_lamp", name: "Wandering Lamp", ban: "lantern", source: "Marlow bond 5" },
    { id: "berry_bramble", name: "Berry Bramble", ban: "berry_bush", source: "Tansy bond 1" },
    { id: "dry_bough", name: "Dry Bough", ban: "fallen_branch", source: "Tansy bond 2" },
    { id: "clover_cup", name: "Clover Cup", ban: "clover_patch", source: "Tansy bond 3" },
    { id: "mushroom_ring", name: "Mushroom Ring", ban: "mushroom_ring", source: "Tansy bond 4" },
    { id: "fern_frond", name: "Fern Frond", ban: "fern_clump", source: "Tansy bond 5" },
    { id: "first_leaf", name: "First Leaf", ban: "sapling", source: "Bram bond 1" },
    { id: "reed_whistle", name: "Reed Whistle", ban: "reed_clump", source: "Bram bond 2" },
    { id: "hollow_stump", name: "Hollow Stump", ban: "hollow_stump", source: "Bram bond 3" },
    { id: "mossy_log", name: "Mossy Log", ban: "mossy_log", source: "Bram bond 4" },
    { id: "pebble_trail", name: "Pebble Trail", ban: "pebble_trail", source: "Bram bond 5" },
    { id: "rill_stone", name: "Rill Stone", ban: "rill_stone", source: "Elowen bond 1" },
    { id: "wind_chime", name: "Wind Chime", ban: "wind_chime", source: "Elowen bond 2" },
    { id: "bee_skep", name: "Bee Skep", ban: "bee_skep", source: "Elowen bond 3" },
    { id: "bramble_knot", name: "Bramble Knot", ban: "bramble_knot", source: "Elowen bond 4" },
    { id: "dew_cup", name: "Dew Cup", ban: "dew_cup", source: "Elowen bond 5" },
    { id: "moth_lantern", name: "Moth Lantern", ban: "moth_lantern", source: "Rowan bond 1" },
    { id: "frog_pond", name: "Frog Pond", ban: "frog_pond", source: "Rowan bond 2" },
    { id: "heron_post", name: "Heron Post", ban: "heron_post", source: "Rowan bond 3" },
    { id: "foxglove", name: "Foxglove", ban: "foxglove", source: "Rowan bond 4" },
    { id: "thistle", name: "Thistle", ban: "thistle", source: "Rowan bond 5" },
    { id: "briar", name: "Briar", ban: "briar", source: "Juniper bond 1" },
    { id: "nest", name: "Nest", ban: "nest", source: "Juniper bond 2" },
    { id: "hollow", name: "Hollow", ban: "hollow", source: "Juniper bond 3" },
    { id: "wren_house", name: "Wren House", ban: "wren_house", source: "Juniper bond 4" },
    { id: "stone_marker", name: "Stone Marker", ban: "stone_marker", source: "Juniper bond 5" },
    { id: "award_marlow_kettle_bell", name: "Marlow's Kettle Bell", ban: "m38_dusk_forager", source: "Marlow level 5 award" },
    { id: "award_tansy_copper_whisk", name: "Tansy's Copper Whisk", ban: "m38_wandering_gardener", source: "Tansy level 5 award" },
    { id: "award_bram_gate_pin", name: "Bram's Gate Pin", ban: "m38_mist_wren", source: "Bram level 5 award" },
    { id: "award_elowen_shuttle", name: "Elowen's Shuttle", ban: "m38_dusk_carter", source: "Elowen level 5 award" },
    { id: "award_rowan_planting_pin", name: "Rowan's Planting Pin", ban: "m38_frost_carter", source: "Rowan level 5 award" },
    { id: "award_juniper_herb_shears", name: "Juniper's Herb Shears", ban: "m38_wandering_baker", source: "Juniper level 5 award" },
    { id: "award_long_green", name: "The Long Green", ban: "m38_briar_weaver", source: "All neighbours level 9" },
];

const CHARM_GRANTS: Record<string, Array<string | null>> = {
    marlow: [null, "road-rules:hearth_charm", "road-rules:lantern_vigil", "road-rules:well_wishes", "road-rules:kettle_welcome"],
    tansy: [null, "road-rules:warm_roll", "road-rules:kettle_comfort", "road-rules:seed_bread", "road-rules:bakers_measure"],
    bram: [null, "road-rules:sturdy_hoop", "road-rules:bent_stave", "road-rules:pale_timber", "road-rules:gate_mender"],
    elowen: [null, "road-rules:bright_thread", "road-rules:loom_rhythm", "road-rules:teal_thread", "road-rules:teal_banner"],
    rowan: [null, "road-rules:acorn_cap", "road-rules:rain_call", "road-rules:sapling_song", "road-rules:patient_row"],
    juniper: [null, "road-rules:mint_sprig", "road-rules:herb_wreath", "road-rules:herb_basket", "road-rules:wellness"]
};

const TROPHY_GRANTS: Record<string, Array<string | null>> = {
    marlow: [null, "acorn_crown", "homeward_bell", "pathfinders_knot", "cold_hearth", "wandering_lamp"],
    tansy: [null, "berry_bramble", "dry_bough", "clover_cup", "mushroom_ring", "fern_frond"],
    bram: [null, "first_leaf", "reed_whistle", "hollow_stump", "mossy_log", "pebble_trail"],
    elowen: [null, "rill_stone", "wind_chime", "bee_skep", "bramble_knot", "dew_cup"],
    rowan: [null, "moth_lantern", "frog_pond", "heron_post", "foxglove", "thistle"],
    juniper: [null, "briar", "nest", "hollow", "wren_house", "stone_marker"]
};

function ownedItemIds(): string[] {
    const ids: string[] = [];
    const pack = slice("pack");
    for (const item of pack.items) {
        ids.push(item.id);
    }
    for (const key of Object.keys(pack.by_member)) {
        for (const item of pack.by_member[key] ?? []) {
            ids.push(item.id);
        }
    }
    for (const member of slice("party")) {
        for (const item of member.pack) {
            ids.push(item.id);
        }
        for (const item of member.equipment) {
            ids.push(item.id);
        }
    }
    return ids;
}

function equippedCharmId(): string | null {
    for (const member of slice("party")) {
        for (const item of member.equipment) {
            const charm = CHARM_INFO.find((candidate) => candidate.id === item.id);
            if (charm) {
                return charm.id;
            }
        }
    }
    return null;
}

function isCharmEquipped(id: string): boolean {
    return equippedCharmId() === id;
}

function charmName(id: string): string {
    return CHARM_INFO.find((charm) => charm.id === id)?.name ?? id;
}

function trophyName(id: string): string {
    return TROPHY_INFO.find((trophy) => trophy.id === id)?.name ?? id;
}

function resourceLabel(resource: string): string {
    if (resource === "timber") return "Timber";
    if (resource === "berries") return "Berries";
    if (resource === "herbs") return "Herbs";
    return "Hearth Mark";
}

function grantCharm(id: string): boolean {
    if (ownedItemIds().indexOf(id) >= 0) {
        return false;
    }
    op({
        op: "apply",
        do: {
            op: "give_item",
            item: id as Ids["item"],
            count: "1",
            to: "self"
        }
    });
    if (id === "road-rules:hearth_charm") {
        op({ op: "set_variable", variable: "road-cover:charm", value: 1 });
    }
    return true;
}

function grantTrophy(id: string): boolean {
    if (Number(readVar("trophy_" + id)) > 0) {
        return false;
    }
    op({
        op: "set_variable",
        variable: ("road-cover:trophy_" + id) as Ids["variable"],
        value: 1
    });
    return true;
}

function grantBondRewards(npc: Neighbour, from: number, to: number): void {
    const beforeCharms = Number(read("vars.charms_owned"));
    const beforeTrophies = Number(read("vars.trophies_owned"));
    let gainedCharms = 0;
    let gainedTrophies = 0;
    for (let level = from + 1; level <= to; level++) {
        const charmId = CHARM_GRANTS[npc.key]?.[level];
        if (charmId) {
            const info = CHARM_INFO.find((charm) => charm.id === charmId);
            if (grantCharm(charmId)) {
                gainedCharms += 1;
                say(npc.name + " shares the " + (info?.name ?? "charm") + " charm.");
            }
        }
        const trophyId = TROPHY_GRANTS[npc.key]?.[level];
        if (trophyId) {
            const info = TROPHY_INFO.find((trophy) => trophy.id === trophyId);
            if (grantTrophy(trophyId)) {
                gainedTrophies += 1;
                say(npc.name + " gives you the " + (info?.name ?? "trophy") + " trophy.");
            }
        }
    }
    if (gainedCharms > 0) {
        op({ op: "set_variable", variable: "road-cover:charms_owned", value: beforeCharms + gainedCharms });
    }
    if (gainedTrophies > 0) {
        op({ op: "set_variable", variable: "road-cover:trophies_owned", value: beforeTrophies + gainedTrophies });
    }
    const bondsNow = Number(read("vars.bond_marlow"))
        + Number(read("vars.bond_tansy"))
        + Number(read("vars.bond_bram"))
        + Number(read("vars.bond_elowen"))
        + Number(read("vars.bond_rowan"))
        + Number(read("vars.bond_juniper"));
    set("ui_bonds", bondsNow + (to - from));
    if (gainedCharms > 0) {
        set("ui_charms", beforeCharms + gainedCharms);
    }
    if (gainedTrophies > 0) {
        set("ui_trophies", beforeTrophies + gainedTrophies);
    }
}

function banTargets(): string[] {
    const raw = String(read("vars.bans"));
    return raw.split(",").map((entry) => entry.trim()).filter((entry) => entry.length > 0);
}

function banLimit(): number {
    return 1 + (isCharmEquipped("road-rules:patient_row") ? 1 : 0);
}

function trophyOwned(id: string): boolean {
    return Number(readVar("trophy_" + id)) > 0;
}

const TERRAIN_NOTES: Record<string, string> = {
    Hearthwood: "sun-dappled Hearthwood woodland (years 1-2; amb_hearthwood)",
    Amberfall: "warm autumn leaf-fall (years 3-5; amb_amberfall)",
    Duskwood: "deep blue-violet dusk with pale stones (years 6-8; amb_duskwood)",
    Frostmere: "pale frost and teal meltwater (years 9-11; amb_frostmere)",
    Icehollow: "blue-grey cave ice and plum shadow (years 12-14; amb_icehollow)",
    Weaver: "berry-violet weaver lair with teal threads (year 15; amb_weaver)"
};

