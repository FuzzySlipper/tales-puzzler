// One Clearing — bounded M1 board logic.
//
// Rusty Tales owns occupancy, attachment, sliding, collision, group queries,
// per-action turns and the each_step condition tick. This script supplies only
// the cover's multi-piece action semantics and its two authored reactions:
//   - lift all adjacent liftable pieces, carry them on their pickup sides,
//     then fling them all on those same sides;
//   - reunite a lost neighbour with a searcher, and let three acorns take root
//     as a sapling (the group recipe is campaign-specific composition).
// M2 adds the campaign's shrine/charm glue and two small group recipes
// (branches -> wood bundle, berries -> berry basket). The forest generator
// and branch/berry group inventory are engine data; only the reactions live
// here.
//
// The gate at [3, 0] is data: passable_when "has_group('acorn', 2)".

const LADEN = "road-rules:laden";
const HEAVY_LOAD = "road-rules:heavy_load";
const BLIZZARD_STEP = "road-rules:blizzard_step";
const START_ENERGY = 60;
const SHRINE_START_ENERGY = 60;

interface WeatherInfo {
    name: string;
    condition: Ids["condition"];
    icon: string;
    step: number;
    holding: number;
    note: string;
}

const WEATHER_INFO: Record<string, WeatherInfo> = {
    "Cold Snap": {
        name: "Cold Snap",
        condition: "road-rules:cold_snap",
        icon: "road-art:weather_cold_snap",
        step: 0,
        holding: 1,
        note: "The usual Hearthwood chill; walking is free, carrying costs 1."
    },
    "Still Air": {
        name: "Still Air",
        condition: "road-rules:still_air",
        icon: "road-art:weather_still_air",
        step: 0,
        holding: 0,
        note: "A windless warm spell; even carrying is free."
    },
    "Deep Snow": {
        name: "Deep Snow",
        condition: "road-rules:deep_snow",
        icon: "road-art:weather_deep_snow",
        step: 0,
        holding: 2,
        note: "Snow drags at every load; carrying costs 2."
    },
    "Blizzard": {
        name: "Blizzard",
        condition: "road-rules:blizzard",
        icon: "road-art:weather_blizzard",
        step: 1,
        holding: 2,
        note: "The special blizzard; walking costs 1, carrying costs 2."
    }
};
const FALLBACK_WEATHER = WEATHER_INFO["Cold Snap"]!;

type BoardPiece = BoardSlice["objects"][number];

function isLiftable(object: BoardPiece, partyX: number, partyY: number): boolean {
    return !object.attached
        && object.movable
        && object.tags.indexOf("liftable") >= 0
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
    { id: "road-rules:wellness", name: "Wellness", source: "Juniper bond 4", effect: "preferred-resource gifts build +1 extra bond" }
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
    { id: "stone_marker", name: "Stone Marker", ban: "stone_marker", source: "Juniper bond 5" }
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
    if (Number(expr("campaign.var.trophy_" + id)) > 0) {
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
    const beforeCharms = Number(expr("campaign.var.charms_owned"));
    const beforeTrophies = Number(expr("campaign.var.trophies_owned"));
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
    const bondsNow = Number(expr("campaign.var.bond_marlow"))
        + Number(expr("campaign.var.bond_tansy"))
        + Number(expr("campaign.var.bond_bram"))
        + Number(expr("campaign.var.bond_elowen"))
        + Number(expr("campaign.var.bond_rowan"))
        + Number(expr("campaign.var.bond_juniper"));
    set("ui_bonds", bondsNow + (to - from));
    if (gainedCharms > 0) {
        set("ui_charms", beforeCharms + gainedCharms);
    }
    if (gainedTrophies > 0) {
        set("ui_trophies", beforeTrophies + gainedTrophies);
    }
}

function banTargets(): string[] {
    const raw = String(expr("campaign.var.bans"));
    return raw.split(",").map((entry) => entry.trim()).filter((entry) => entry.length > 0);
}

function banLimit(): number {
    return 1 + (isCharmEquipped("road-rules:patient_row") ? 1 : 0);
}

function trophyOwned(id: string): boolean {
    return Number(expr("campaign.var.trophy_" + id)) > 0;
}

const TERRAIN_NOTES: Record<string, string> = {
    Hearthwood: "sun-dappled Hearthwood woodland (years 1-2; amb_hearthwood)",
    Amberfall: "warm autumn leaf-fall (years 3-5; amb_amberfall)",
    Duskwood: "deep blue-violet dusk with pale stones (years 6-8; amb_duskwood)",
    Frostmere: "pale frost and teal meltwater (years 9-11; amb_frostmere)",
    Icehollow: "blue-grey cave ice and plum shadow (years 12-14; amb_icehollow)",
    Weaver: "berry-violet weaver lair with teal threads (year 15; amb_weaver)"
};

function terrainFamilyForYear(year: number): string {
    if (year <= 2) return "Hearthwood";
    if (year <= 5) return "Amberfall";
    if (year <= 8) return "Duskwood";
    if (year <= 11) return "Frostmere";
    if (year <= 14) return "Icehollow";
    return "Weaver";
}

function weatherForYear(year: number): string {
    if (year <= 2) return "Cold Snap";
    if (year <= 5) return "Still Air";
    if (year <= 8) return "Deep Snow";
    if (year <= 11) return "Blizzard";
    if (year <= 14) return "Deep Snow";
    return "Blizzard";
}

function wanderlightNow(): number {
    const member = slice("party")[0];
    return Number(member?.tracks?.["wanderlight"]?.current ?? 0);
}

function hasCondition(condition: string): boolean {
    const member = slice("party")[0];
    const conditions = member?.conditions ?? [];
    return conditions.indexOf(condition) >= 0;
}

function setWanderlight(target: number): void {
    const current = wanderlightNow();
    if (target > current) {
        op({
            op: "apply",
            do: {
                op: "heal",
                track: "road-rules:wanderlight",
                amount: String(target - current),
                to: "self"
            }
        });
    } else if (target < current) {
        op({
            op: "apply",
            do: {
                op: "damage",
                track: "road-rules:wanderlight",
                amount: String(current - target),
                to: "self"
            }
        });
    }
}

function applyWeatherMarker(weather: string): void {
    const selected = WEATHER_INFO[weather] ?? FALLBACK_WEATHER;
    for (const name of Object.keys(WEATHER_INFO)) {
        const info = WEATHER_INFO[name]!;
        if (info.condition !== selected.condition && hasCondition(info.condition)) {
            op({
                op: "apply",
                do: { op: "remove_condition", condition: info.condition, to: "self" }
            });
        }
    }
    if (!hasCondition(selected.condition)) {
        op({
            op: "apply",
            do: { op: "apply_condition", condition: selected.condition, to: "self" }
        });
    }
}

function applyWeatherEnergy(weather: string, carrying: boolean): void {
    const info = WEATHER_INFO[weather] ?? FALLBACK_WEATHER;
    const bentStave = isCharmEquipped("road-rules:bent_stave");
    const desired: string[] = [];
    if (carrying && !bentStave && info.holding > 0) {
        desired.push(LADEN);
        if (info.holding >= 2) {
            desired.push(HEAVY_LOAD);
        }
    } else if (info.step > 0) {
        desired.push(BLIZZARD_STEP);
    }
    for (const condition of [LADEN, HEAVY_LOAD, BLIZZARD_STEP]) {
        if (desired.indexOf(condition) < 0 && hasCondition(condition)) {
            op({
                op: "apply",
                do: { op: "remove_condition", condition: condition as Ids["condition"], to: "self" }
            });
        }
    }
    for (const condition of desired) {
        if (!hasCondition(condition)) {
            op({
                op: "apply",
                do: { op: "apply_condition", condition: condition as Ids["condition"], to: "self" }
            });
        }
    }
}

function finishCareer(early: boolean, yearsServed: number, reunited: number, made: number): void {
    const failures = Number(expr("campaign.var.failures"));
    const yearWord = yearsServed === 1 ? "year" : "years";
    const record = "After " + String(yearsServed) + " " + yearWord + ": "
        + String(reunited) + " neighbour(s) home, "
        + String(made) + " piece(s) made, "
        + String(failures) + " fall(s).";
    op({ op: "set_variable", variable: "road-cover:retired", value: 1 });
    op({ op: "set_variable", variable: "road-cover:retirement_year", value: yearsServed });
    op({ op: "set_variable", variable: "road-cover:graveyard", value: record });
    const lead = early ? "The Wayfinder lays down the lantern early. " : "Fifteen years in Hearthwood close. ";
    op({
        op: "event",
        event: {
            kind: "end",
            text: lead + record + " The stone is carved in the Hearthwood graveyard. The road goes on."
        }
    });
}

command("lift", (_words, _state) => {
    const b = slice("board");
    if (!b) {
        return "there is no board here.";
    }
    if (b.attached.length > 0) {
        return "already carrying pieces; fling them first.";
    }
    const pickable = b.objects.filter((o) => isLiftable(o, b.party.x, b.party.y));
    if (pickable.length === 0) {
        return "nothing adjacent to lift.";
    }
    for (const piece of pickable) {
        op({ op: "attach_object", id: piece.id });
    }
    applyWeatherEnergy(String(expr("campaign.var.weather")), true);
    say("Lifted " + String(pickable.length) + " piece(s): " + pickable.map((p) => p.name).join(", ") + ".");
    return;
});

command("fling", (_words, _state) => {
    const b = slice("board");
    if (!b || b.attached.length === 0) {
        return "carrying nothing to fling.";
    }
    for (const attached of b.attached) {
        const dx = attached.dx ?? 0;
        const dy = attached.dy ?? 0;
        let direction: "north" | "east" | "south" | "west" = "north";
        if (dx > 0) direction = "east";
        else if (dx < 0) direction = "west";
        else if (dy > 0) direction = "south";
        else if (dy < 0) direction = "north";
        op({ op: "slide_object", id: attached.id, direction, max_distance: 999 });
    }
    applyWeatherEnergy(String(expr("campaign.var.weather")), false);
    say("Flung all carried pieces.");
    return;
});

command("year-end", (_words, state) => {
    const b = slice("board");
    if (!b) {
        return "there is no board here.";
    }
    const made = state.planted + state.wood_bundles + state.berry_baskets;
    if (made < 1) {
        return "Nothing has been made from the forest's pieces yet.";
    }
    const currentWeather = String(expr("campaign.var.weather"));
    const carrying = b.attached.length > 0;
    const year = Number(expr("campaign.var.year"));
    const careerReunited = state.career_reunited + state.reunited;
    const careerMade = state.career_made + made;
    set("career_reunited", careerReunited);
    set("career_made", careerMade);
    op({
        op: "set_variable",
        variable: "road-cover:career_reunited",
        value: careerReunited
    });
    op({
        op: "set_variable",
        variable: "road-cover:career_made",
        value: careerMade
    });
    let marks = 2 + state.reunited + 2 * made;
    if (isCharmEquipped("road-rules:well_wishes")) marks += 1;
    if (isCharmEquipped("road-rules:seed_bread")) marks += 2;
    op({
        op: "apply",
        do: {
            op: "give_currency",
            currency: "road-rules:hearth_mark",
            amount: String(marks),
            to: "self"
        }
    });
    say("Hearthwood pays " + String(marks) + " Hearth Mark(s) for the year's work.");
    const timber = state.wood_bundles + (isCharmEquipped("road-rules:pale_timber") ? 1 : 0);
    const berries = state.berry_baskets
        + (isCharmEquipped("road-rules:teal_thread") ? 1 : 0)
        + (isCharmEquipped("road-rules:herb_basket") ? 1 : 0);
    const herbs = state.planted + state.reunited
        + (isCharmEquipped("road-rules:sapling_song") ? 1 : 0)
        + (isCharmEquipped("road-rules:herb_basket") ? 1 : 0);
    if (timber > 0) {
        op({
            op: "apply",
            do: {
                op: "give_currency",
                currency: "road-rules:timber",
                amount: String(timber),
                to: "self"
            }
        });
    }
    if (berries > 0) {
        op({
            op: "apply",
            do: {
                op: "give_currency",
                currency: "road-rules:berries",
                amount: String(berries),
                to: "self"
            }
        });
    }
    if (herbs > 0) {
        op({
            op: "apply",
            do: {
                op: "give_currency",
                currency: "road-rules:herbs",
                amount: String(herbs),
                to: "self"
            }
        });
    }
    const storehouse: string[] = [];
    if (timber > 0) storehouse.push(String(timber) + " Timber");
    if (berries > 0) storehouse.push(String(berries) + " Berries");
    if (herbs > 0) storehouse.push(String(herbs) + " Herbs");
    if (storehouse.length > 0) {
        say("The storehouse gains " + storehouse.join(", ") + ".");
    }
    say("Year " + String(year) + " in Hearthwood closes: "
        + String(state.reunited) + " neighbour reunited, "
        + String(made) + " piece(s) made, "
        + String(b.turns) + " turns taken.");
    if (Number(expr("campaign.var.bond_marlow")) >= 1) {
        op({ op: "run_event", event: "road-cover:marlow_yearly" });
    }
    if (Number(expr("campaign.var.bond_tansy")) >= 1) {
        op({ op: "run_event", event: "road-cover:tansy_yearly" });
    }
    if (Number(expr("campaign.var.bond_bram")) >= 1) {
        op({ op: "run_event", event: "road-cover:bram_yearly" });
    }
    if (Number(expr("campaign.var.bond_elowen")) >= 1) {
        op({ op: "run_event", event: "road-cover:elowen_yearly" });
    }
    if (Number(expr("campaign.var.bond_rowan")) >= 1) {
        op({ op: "run_event", event: "road-cover:rowan_yearly" });
    }
    if (Number(expr("campaign.var.bond_juniper")) >= 1) {
        op({ op: "run_event", event: "road-cover:juniper_yearly" });
    }
    if (year >= 15) {
        finishCareer(false, year, careerReunited, careerMade);
        return;
    }
    op({
        op: "event",
        event: {
            kind: "teleport",
            area: "road-cover:hearthwood_village",
            entry: "start"
        }
    });
    op({
        op: "set_variable",
        variable: "road-cover:year",
        value: year + 1
    });
    op({
        op: "set_variable",
        variable: "road-cover:forest_instance",
        value: "year_" + String(year + 1)
    });
    const nextTerrain = terrainFamilyForYear(year + 1);
    op({
        op: "set_variable",
        variable: "road-cover:terrain_family",
        value: nextTerrain
    });
    const nextWeather = weatherForYear(year + 1);
    if (nextWeather !== currentWeather) {
        op({
            op: "set_variable",
            variable: "road-cover:weather",
            value: nextWeather
        });
        set("ui_weather", nextWeather);
        const icon = WEATHER_INFO[nextWeather]?.icon ?? FALLBACK_WEATHER.icon;
        set("ui_weather_icon", icon);
        applyWeatherMarker(nextWeather);
        applyWeatherEnergy(nextWeather, carrying);
    }
    set("reunited", 0);
    set("planted", 0);
    set("wood_bundles", 0);
    set("berry_baskets", 0);
    op({
        op: "set_variable",
        variable: "road-cover:reunited",
        value: 0
    });
    op({
        op: "set_variable",
        variable: "road-cover:planted",
        value: 0
    });
    set("ui_year", year + 1);
    set("ui_terrain", nextTerrain);
    if (state.reunited > 0) set("ui_reunited", 0);
    if (state.planted > 0) set("ui_planted", 0);
    const carriedEnergy = Math.max(0, Math.floor(wanderlightNow() * 0.5));
    const newYearEnergy = START_ENERGY + carriedEnergy;
    setWanderlight(newYearEnergy);
    say("The new year begins with " + String(newYearEnergy) + " Wanderlight: the village's " + String(START_ENERGY) + "-point reserve plus half of your unspent " + String(carriedEnergy) + ".");
    let turnLine = "The year turns. Year " + String(year + 1) + " opens in Hearthwood Village. The Deep Forest turns to " + nextTerrain + ".";
    if (nextWeather !== currentWeather) {
        turnLine += " The weather turns to " + nextWeather + ".";
    }
    say(turnLine);
    return;
});

command("shrine", (_words, state) => {
    const b = slice("board");
    if (!b) {
        return "there is no board here.";
    }
    const near = b.objects.some((o) =>
        o.kind === "shrine"
        && Math.abs(o.x - b.party.x) + Math.abs(o.y - b.party.y) === 1);
    if (!near) {
        return "no shrine is close enough to warm.";
    }
    if (wanderlightNow() < SHRINE_START_ENERGY) {
        setWanderlight(SHRINE_START_ENERGY);
    }
    op({
        op: "set_variable",
        variable: "road-cover:shrine_year",
        value: expr("campaign.var.year")
    });
    op({
        op: "set_variable",
        variable: "road-cover:checkpoint_year",
        value: expr("campaign.var.year")
    });
    op({
        op: "set_variable",
        variable: "road-cover:checkpoint_area",
        value: b.area
    });
    op({
        op: "set_variable",
        variable: "road-cover:checkpoint_entry",
        value: "shrine"
    });
    say("This shrine is your checkpoint for Year " + String(expr("campaign.var.year")) + ".");
    if (state.charm_granted < 1) {
        const gained = grantCharm("road-rules:hearth_charm");
        if (gained) {
            const count = Number(expr("campaign.var.charms_owned")) + 1;
            op({ op: "set_variable", variable: "road-cover:charms_owned", value: count });
            set("ui_charms", count);
        }
        op({
            op: "set_variable",
            variable: "road-cover:charm",
            value: 1
        });
        set("charm_granted", 1);
        if (gained) {
            say("The shrine warms your Wanderlight. A Hearth Charm settles into your pack—equip it to warm every rescued neighbour by five extra Wanderlight.");
        } else {
            say("The shrine warms your Wanderlight. The Hearth Charm is already known to you.");
        }
    } else {
        say("The shrine remembers Year " + String(expr("campaign.var.year")) + " and warms your Wanderlight.");
    }
    return;
});

command("home-upgrade", (_words, _state) => {
    const b = slice("board");
    if (!b || b.area.indexOf("wayfinder_home") < 0) {
        return "You can only improve the cottage from inside.";
    }
    const level = Number(expr("campaign.var.home_level"));
    const costs = [1, 1, 1];
    if (level >= costs.length) {
        return "The cottage is as complete as the Wayfinder needs.";
    }
    let cost = costs[level];
    if (cost === undefined) {
        return "The cottage is as complete as the Wayfinder needs.";
    }
    if (isCharmEquipped("road-rules:gate_mender")) {
        cost = 0;
    }
    const marks = slice("balances").totals["hearth_mark"] ?? 0;
    if (cost > 0 && marks < cost) {
        return "The next improvement costs " + String(cost) + " Hearth Mark(s); you have " + String(marks) + ".";
    }
    if (cost > 0) {
        op({
            op: "apply",
            do: {
                op: "take_currency",
                currency: "road-rules:hearth_mark",
                amount: String(cost)
            }
        });
    }
    const next = level + 1;
    op({
        op: "set_variable",
        variable: "road-cover:home_level",
        value: next
    });
    const upgrades = [
        "The cottage gains a hearth: a stone fireplace warms the room.",
        "A guest bed is made up in the corner, ready for a neighbour.",
        "A Hearthwood Shelf appears, filled with field notes and stories."
    ];
    say(upgrades[level] ?? "The cottage is improved.");
    return;
});

command("gift", (words, _state) => {
    const b = slice("board");
    if (!b) {
        return "there is no board here.";
    }
    let args = words.map((word) => word.toLowerCase());
    if (args[0] === "gift") {
        args = args.slice(1);
    }
    const who = args.join(" ").trim();
    if (!who) {
        return "gift <neighbour> [timber|berries|herbs] — try gift tansy.";
    }
    const npc = NEIGHBOURS.find((candidate) =>
        candidate.aliases.some((alias) => who.indexOf(alias) >= 0));
    if (!npc) {
        return "No neighbour in Hearthwood goes by that name.";
    }
    const actor = b.actors.find((candidate) => candidate.name === npc.name);
    if (!actor) {
        return npc.name + " is not here.";
    }
    if (Math.abs(actor.x - b.party.x) + Math.abs(actor.y - b.party.y) !== 1) {
        return npc.name + " is not close enough for a gift.";
    }
    const year = Number(expr("campaign.var.year"));
    const last = Number(expr("campaign.var.gift_" + npc.key));
    if (last === year) {
        return npc.name + " has already accepted a gift this year.";
    }
    const bond = Number(expr("campaign.var.bond_" + npc.key));
    if (bond >= 5) {
        return npc.name + " already holds you close.";
    }
    let resource = "mark";
    if (args.some((word) => word === "timber" || word === "wood")) {
        resource = "timber";
    } else if (args.some((word) => word === "berries" || word === "berry")) {
        resource = "berries";
    } else if (args.some((word) => word === "herbs" || word === "herb")) {
        resource = "herbs";
    }
    const markFree = isCharmEquipped("road-rules:bakers_measure");
    if (resource === "mark") {
        const cost = markFree ? 0 : 1;
        if (cost > 0) {
            const marks = slice("balances").totals["hearth_mark"] ?? 0;
            if (marks < cost) {
                return "A Hearth Mark gift costs 1 Hearth Mark; you have none.";
            }
            op({
                op: "apply",
                do: {
                    op: "take_currency",
                    currency: "road-rules:hearth_mark",
                    amount: "1"
                }
            });
        }
    } else {
        const have = slice("balances").totals[resource] ?? 0;
        if (have < 1) {
            return "A " + resourceLabel(resource) + " gift takes 1; you have none.";
        }
        op({
            op: "apply",
            do: {
                op: "take_currency",
                currency: ("road-rules:" + resource) as Ids["currency"],
                amount: "1"
            }
        });
    }
    let gain = 1;
    if (resource !== "mark" && resource === npc.preferred) {
        gain += 1;
    }
    if (isCharmEquipped("road-rules:kettle_welcome")) {
        gain += 1;
    }
    if (resource !== "mark" && isCharmEquipped("road-rules:teal_banner")) {
        gain += 1;
    }
    if (resource !== "mark" && resource === npc.preferred && isCharmEquipped("road-rules:wellness")) {
        gain += 1;
    }
    const next = Math.min(bond + gain, 5);
    const giftVar = ("road-cover:gift_" + npc.key) as Ids["variable"];
    const bondVar = ("road-cover:bond_" + npc.key) as Ids["variable"];
    op({ op: "set_variable", variable: giftVar, value: year });
    op({ op: "set_variable", variable: bondVar, value: next });
    if (resource === "mark" && markFree) {
        say("You give " + npc.name + " a gift of time and share a moment. Bond " + String(next) + ".");
    } else if (resource === "mark") {
        say("You give " + npc.name + " a Hearth Mark and share a moment. Bond " + String(next) + ".");
    } else {
        say("You give " + npc.name + " some " + resourceLabel(resource) + " and share a moment. Bond " + String(next) + ".");
    }
    grantBondRewards(npc, bond, next);
    return;
});

command("friends", (_words, _state) => {
    const rows = [
        ["Marlow", "marlow"],
        ["Tansy", "tansy"],
        ["Bram", "bram"],
        ["Elowen", "elowen"],
        ["Rowan", "rowan"],
        ["Juniper", "juniper"]
    ];
    const bonds = rows.map(([label, key]) =>
        label + " " + String(expr("campaign.var.bond_" + key)));
    say("Hearthwood bonds — " + bonds.join(" · "));
    return;
});

command("charms", (_words, _state) => {
    const owned = ownedItemIds();
    const equipped = equippedCharmId();
    let count = 0;
    for (const info of CHARM_INFO) {
        if (owned.indexOf(info.id) >= 0) {
            count += 1;
        }
    }
    say("Charms " + String(count) + "/" + String(CHARM_INFO.length) + " — equipped: "
        + (equipped ? charmName(equipped) : "none") + ".");
    for (const info of CHARM_INFO) {
        const label = info.id === equipped ? "[equipped]" : owned.indexOf(info.id) >= 0 ? "[owned]" : "[locked]";
        say(label + " " + info.name + " — " + info.effect + " (" + info.source + ")");
    }
    return;
});

command("trophies", (_words, _state) => {
    const active = banTargets();
    let count = 0;
    for (const info of TROPHY_INFO) {
        if (trophyOwned(info.id)) {
            count += 1;
        }
    }
    say("Trophies " + String(count) + "/" + String(TROPHY_INFO.length) + " — object bans "
        + String(active.length) + "/" + String(banLimit())
        + (active.length > 0 ? " (" + active.join(", ") + ")" : "") + ".");
    for (const info of TROPHY_INFO) {
        const owned = trophyOwned(info.id);
        const banned = active.indexOf(info.ban) >= 0;
        say((owned ? "[owned] " : "[locked] ") + info.name + " — bans " + info.ban
            + (banned ? " [banned]" : "") + " (" + info.source + ")");
    }
    return;
});

command("ban", (words, _state) => {
    let args = words.map((word) => word.toLowerCase());
    if (args[0] === "ban") {
        args = args.slice(1);
    }
    const query = args.join(" ").trim();
    if (!query) {
        return "ban <trophy> — try ban first stone.";
    }
    const idQuery = query.split(" ").join("_");
    const trophy = TROPHY_INFO.find((candidate) =>
        candidate.id === query
        || candidate.id === idQuery
        || candidate.name.toLowerCase() === query
        || query.indexOf(candidate.name.toLowerCase()) >= 0);
    if (!trophy) {
        return "No Hearthwood trophy goes by that name.";
    }
    if (!trophyOwned(trophy.id)) {
        return "The " + trophy.name + " trophy has not been earned yet.";
    }
    const active = banTargets();
    const index = active.indexOf(trophy.ban);
    if (index >= 0) {
        const remaining = active.filter((target) => target !== trophy.ban);
        op({ op: "set_variable", variable: "road-cover:bans", value: remaining.join(",") });
        op({ op: "set_variable", variable: "road-cover:ban_count", value: remaining.length });
        say("The ban on " + trophy.ban + " is lifted.");
        return;
    }
    if (active.length >= banLimit()) {
        return "All object-ban slots are full (" + String(banLimit()) + "); lift an active ban first.";
    }
    const nextBans = active.concat([trophy.ban]);
    op({ op: "set_variable", variable: "road-cover:bans", value: nextBans.join(",") });
    op({ op: "set_variable", variable: "road-cover:ban_count", value: nextBans.length });
    say("The " + trophy.name + " trophy now bans " + trophy.ban + " from future Deep Forest visits.");
    return;
});

command("survey", (_words, _state) => {
    const b = slice("board");
    if (!b) {
        return "there is no board here.";
    }
    const objects: Record<string, number> = {};
    for (const object of b.objects) {
        objects[object.kind] = (objects[object.kind] ?? 0) + 1;
    }
    const parties: Record<string, number> = {};
    for (const actor of b.actors) {
        parties[actor.name] = (parties[actor.name] ?? 0) + 1;
    }
    const objectText = Object.keys(objects).sort().map((kind) =>
        kind + " " + String(objects[kind])).join(", ");
    const actorText = Object.keys(parties).sort().map((name) =>
        name + " " + String(parties[name])).join(", ");
    say("Survey — " + b.area + ": objects " + (objectText || "none")
        + "; actors " + (actorText || "none") + ".");
    return;
});

command("checkpoint", (_words, _state) => {
    const year = Number(expr("campaign.var.year"));
    const cpYear = Number(expr("campaign.var.checkpoint_year"));
    const failures = Number(expr("campaign.var.failures"));
    if (cpYear === year) {
        say("Checkpoint — the last warmed shrine (Year " + String(cpYear) + "); falls: " + String(failures) + ".");
    } else if (cpYear > 0) {
        say("Checkpoint — Hearthwood Village (the last shrine was Year " + String(cpYear) + "); falls: " + String(failures) + ".");
    } else {
        say("Checkpoint — Hearthwood Village (no shrine warmed yet); falls: " + String(failures) + ".");
    }
    return;
});

command("graveyard", (_words, _state) => {
    const record = String(expr("campaign.var.graveyard"));
    if (record.length > 0) {
        say("Hearthwood Graveyard — " + record);
        return;
    }
    const year = Number(expr("campaign.var.year"));
    const served = year > 1 ? year - 1 : 0;
    const reunited = Number(expr("campaign.var.career_reunited"));
    const made = Number(expr("campaign.var.career_made"));
    const failures = Number(expr("campaign.var.failures"));
    say("Hearthwood Graveyard — the newest stone is still blank. It would read: "
        + String(served) + " year(s), " + String(reunited) + " neighbour(s) home, "
        + String(made) + " piece(s) made, " + String(failures) + " fall(s).");
    return;
});

command("retire", (_words, _state) => {
    const b = slice("board");
    if (!b) {
        return "there is no board here.";
    }
    if (b.area.indexOf("hearthwood_village") < 0 && b.area.indexOf("wayfinder_home") < 0) {
        return "Return to Hearthwood Village or the Wayfinder's Cottage to retire.";
    }
    if (Number(expr("campaign.var.retired")) > 0) {
        return "The Wayfinder has already retired.";
    }
    const year = Number(expr("campaign.var.year"));
    if (year < 2) {
        return "Serve at least one year before retiring.";
    }
    const reunited = Number(expr("campaign.var.career_reunited"));
    const made = Number(expr("campaign.var.career_made"));
    finishCareer(true, year - 1, reunited, made);
    return;
});

command("terrain", (_words, _state) => {
    const family = String(expr("campaign.var.terrain_family"));
    say("Terrain — " + family + " — " + (TERRAIN_NOTES[family] ?? "unknown forest face") + ".");
    return;
});

command("weather", (_words, _state) => {
    const weather = String(expr("campaign.var.weather"));
    const info = WEATHER_INFO[weather] ?? FALLBACK_WEATHER;
    const year = Number(expr("campaign.var.year"));
    const next = year < 15 ? weatherForYear(year + 1) : null;
    let line = "Weather — " + weather + " — " + info.note;
    if (next && next !== weather) {
        line += " Next year: " + next + ".";
    }
    say(line);
    return;
});

on("actor.turn", (event, _state) => {
    if (event.state === "forager") {
        const b = slice("board");
        if (!b) {
            return;
        }
        let nearestX = 0;
        let nearestY = 0;
        let best = 999;
        for (const piece of b.objects) {
            if (piece.kind !== "fallen_branch") {
                continue;
            }
            const distance = Math.abs(piece.x - event.x) + Math.abs(piece.y - event.y);
            if (distance > 0 && distance < best) {
                best = distance;
                nearestX = piece.x;
                nearestY = piece.y;
            }
        }
        if (best > 6 || best <= 1) {
            return;
        }
        const dx = nearestX - event.x;
        const dy = nearestY - event.y;
        let direction: "north" | "east" | "south" | "west";
        if (Math.abs(dx) >= Math.abs(dy)) {
            direction = dx > 0 ? "east" : "west";
        } else {
            direction = dy > 0 ? "south" : "north";
        }
        op({ op: "move_actor", actor: event.actor, direction, steps: 1 });
        return;
    }
    // Shy mosslings hop away when the Wayfinder comes close. Foragers drift
    // toward the nearest fallen branch. move_actor enforces walls, occupancy,
    // doors and map bounds for both.
    if (event.state === "shy" && event.distance > 0 && event.distance <= 2) {
        op({ op: "move_actor", actor: event.actor, direction: "away_from_party", steps: 1 });
    }
});

hook("party.defeat", (event, _state) => {
    const year = Number(expr("campaign.var.year"));
    const checkpointYear = Number(expr("campaign.var.checkpoint_year"));
    const checkpointArea = String(expr("campaign.var.checkpoint_area"));
    const checkpointEntry = String(expr("campaign.var.checkpoint_entry"));
    const failures = Number(expr("campaign.var.failures")) + 1;
    op({ op: "set_variable", variable: "road-cover:failures", value: failures });
    set("ui_falls", failures);
    let paid = false;
    const marks = slice("balances").totals["hearth_mark"] ?? 0;
    if (marks > 0) {
        op({
            op: "apply",
            do: {
                op: "take_currency",
                currency: "road-rules:hearth_mark",
                amount: "1"
            }
        });
        paid = true;
    }
    const toll = paid ? " A Hearth Mark is spent on the way." : "";
    op({ op: "set_variable", variable: "road-cover:pending_restore", value: 1 });
    if (checkpointYear === year && checkpointArea.length > 0 && checkpointEntry.length > 0) {
        say("The last warmed shrine pulls you back from the dark." + toll);
        return checkpointArea + "/" + checkpointEntry;
    }
    say("You wake on the green in Hearthwood Village." + toll);
    return "road-cover:hearthwood_village/start";
});

on("turn.after", (event, state) => {
    op({ op: "set_variable", variable: "road-cover:turns", value: event.turn });
    // #11808: an each_step/each_turn defeat's SceneOperations.Sync writes the
    // rolled-back creature track back after PartyStatus.TryRespawn restores it,
    // so finish the checkpoint restore once the triggering action is done.
    if (Number(expr("campaign.var.pending_restore")) > 0) {
        const weather = String(expr("campaign.var.weather"));
        setWanderlight(SHRINE_START_ENERGY);
        applyWeatherMarker(weather);
        applyWeatherEnergy(weather, false);
        op({ op: "set_variable", variable: "road-cover:pending_restore", value: 0 });
    }

    let b = slice("board");
    if (!b) {
        return;
    }
    if (b.area.indexOf("deep_forest") >= 0) {
        op({ op: "set_variable", variable: "road-cover:deep_forest", value: 1 });
        const banned = banTargets();
        if (banned.length > 0) {
            let removed = false;
            for (const piece of b.objects) {
                if (!piece.attached && banned.indexOf(piece.kind) >= 0) {
                    op({ op: "destroy_object", id: piece.id });
                    removed = true;
                }
            }
            if (removed) {
                const fresh = slice("board");
                if (fresh) {
                    b = fresh;
                }
            }
        }
    }
    if (b.area.indexOf("hearthwood_village") >= 0) {
        op({ op: "set_variable", variable: "road-cover:village", value: 1 });
    }
    if (b.area.indexOf("hearthwood_graveyard") >= 0
        && Number(expr("campaign.var.graveyard_visited")) < 1) {
        op({ op: "set_variable", variable: "road-cover:graveyard_visited", value: 1 });
    }

    // A lost neighbour next to a searcher is home. The lost piece leaves the
    // board and the campaign's Reunited score rises.
    const searchers = b.objects.filter((o) => o.kind === "searcher");
    const lost = b.objects.filter((o) => o.kind === "lost_folk");
    for (const person of lost) {
        const beside = searchers.some((s) => Math.abs(s.x - person.x) + Math.abs(s.y - person.y) === 1);
        if (!beside) {
            continue;
        }
        op({ op: "destroy_object", id: person.id });
        const next = state.reunited + 1;
        set("reunited", next);
        set("ui_reunited", next);
        op({ op: "set_variable", variable: "road-cover:reunited", value: next });
        say("The lost neighbour is safely home. Reunited: " + String(next) + ".");
        const rescueWarmth = 15 + Math.max(0, Number(expr("self.rescue_warmth")));
        op({
            op: "apply",
            do: {
                op: "heal",
                track: "road-rules:wanderlight",
                amount: String(rescueWarmth),
                to: "self"
            }
        });
        const otherCarried = b.attached.some((a) => a.id !== person.id);
        if (!otherCarried) {
            applyWeatherEnergy(String(expr("campaign.var.weather")), false);
        }
        break;
    }

    // Three connected acorns take root as a sapling at the first cell of the
    // group. This is the cover's own group recipe, composed over the board
    // primitives rather than a hardcoded engine recipe.
    const groups = board_groups("acorn", 3);
    const group = groups[0];
    if (group) {
        const anchor = group.cells[0];
        if (!anchor) {
            return;
        }
        const consumed = group.ids.slice(0, 3);
        for (const id of consumed) {
            op({ op: "destroy_object", id });
        }
        const next = state.planted + 1;
        op({
            op: "spawn_object",
            id: "sapling_" + String(next),
            kind: "sapling",
            name: "Sapling",
            at: [anchor.x, anchor.y],
            blocking: true,
            movable: true,
            tags: ["plant", "wood", "liftable", "sapling"],
            sprite: "road-art:prop_sapling"
        });
        set("planted", next);
        set("ui_planted", next);
        op({ op: "set_variable", variable: "road-cover:planted", value: next });
        say("Three acorns take root and become a sapling.");
    }

    // Two connected fallen branches make a Wood Bundle.
    const branchGroup = board_groups("fallen_branch", 2)[0];
    if (branchGroup) {
        const anchor = branchGroup.cells[0];
        if (anchor) {
            for (const id of branchGroup.ids.slice(0, 2)) {
                op({ op: "destroy_object", id });
            }
            const next = state.wood_bundles + 1;
            op({
                op: "spawn_object",
                id: "wood_bundle_" + String(next),
                kind: "wood_bundle",
                name: "Wood Bundle",
                at: [anchor.x, anchor.y],
                blocking: true,
                movable: true,
                tags: ["wood", "bundle", "liftable"],
                sprite: "road-art:prop_wood_bundle"
            });
            set("wood_bundles", next);
            say("Two fallen branches are bound into a Wood Bundle.");
        }
    }

    // Two connected berry bushes make a Berry Basket.
    const berryGroup = board_groups("berry_bush", 2)[0];
    if (berryGroup) {
        const anchor = berryGroup.cells[0];
        if (anchor) {
            for (const id of berryGroup.ids.slice(0, 2)) {
                op({ op: "destroy_object", id });
            }
            const next = state.berry_baskets + 1;
            op({
                op: "spawn_object",
                id: "berry_basket_" + String(next),
                kind: "berry_basket",
                name: "Berry Basket",
                at: [anchor.x, anchor.y],
                blocking: true,
                movable: true,
                tags: ["berry", "basket", "food", "liftable"],
                sprite: "road-art:prop_berry_basket"
            });
            set("berry_baskets", next);
            say("Two berry bushes are gathered into a Berry Basket.");
        }
    }
});
