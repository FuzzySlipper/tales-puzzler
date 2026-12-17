// Weather states, terrain progression and Wanderlight bookkeeping.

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
    op({
        op: "apply",
        operations: [{
            op: "set_track",
            track: "road-rules:wanderlight",
            value: String(target),
            to: "self"
        }]
    });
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

function carriedTraitStepDrain(weather: string, action: string): void {
    if (action !== "move") {
        return;
    }
    const b = slice("board");
    if (!b) {
        return;
    }
    let drain = 0;
    for (const attached of b.attached) {
        const entry = M38_OBJECT_INDEX[attached.kind];
        if (!entry) {
            continue;
        }
        drain += entry.traits.stepEnergy;
        drain += entry.traits.weather[weather] ?? 0;
    }
    if (drain <= 0) {
        return;
    }
    setWanderlight(Math.max(0, wanderlightNow() - drain));
    say("Carried object traits draw " + String(drain) + " Wanderlight.");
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

