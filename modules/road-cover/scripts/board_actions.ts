// Lift, fling, year-end and shrine actions.

function finishCareer(early: boolean, yearsServed: number, reunited: number, made: number): void {
    const failures = Number(read("vars.failures"));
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
        return "already carrying " + carriedDescription(b.attached) + "; fling them first.";
    }
    const pickable = b.objects.filter((o) => isLiftable(o, b.party.x, b.party.y));
    if (pickable.length === 0) {
        return "nothing adjacent to lift.";
    }
    for (const piece of pickable) {
        op({ op: "attach_object", id: piece.id });
    }
    applyWeatherEnergy(String(read("vars.weather")), true);
    say("Lifted " + String(pickable.length) + " piece(s): " + pickable.map((p) => p.name).join(", ") + ".");
    return;
});

command("fling", (words, _state) => {
    const b = slice("board");
    if (!b || b.attached.length === 0) {
        return "carrying nothing to fling.";
    }
    const args = words.map((word) => word.toLowerCase());
    if (args[0] === "fling") args.shift();
    const names: Record<string, "north" | "east" | "south" | "west"> = {
        north: "north", n: "north", east: "east", e: "east",
        south: "south", s: "south", west: "west", w: "west"
    };
    let typed: "north" | "east" | "south" | "west" | null = null;
    if (args.length > 0) {
        const first = args[0] ?? "";
        typed = names[first] ?? null;
        if (!typed) {
            return "fling [north|east|south|west] — already carrying " + carriedDescription(b.attached) + ".";
        }
    }
    for (const attached of b.attached) {
        const dx = attached.dx ?? 0;
        const dy = attached.dy ?? 0;
        let direction: "north" | "east" | "south" | "west" = "north";
        if (dx > 0) direction = "east";
        else if (dx < 0) direction = "west";
        else if (dy > 0) direction = "south";
        else if (dy < 0) direction = "north";
        if (typed) direction = typed;
        op({ op: "slide_object", id: attached.id, direction, max_distance: 999 });
    }
    applyWeatherEnergy(String(read("vars.weather")), false);
    say("Flung all carried pieces" + (typed ? " " + typed : "") + ".");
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
    const currentWeather = String(read("vars.weather"));
    const carrying = b.attached.length > 0;
    const year = Number(read("vars.year"));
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
    if (Number(read("vars.bond_marlow")) >= 1) {
        op({ op: "run_event", event: "road-cover:marlow_yearly" });
    }
    if (Number(read("vars.bond_tansy")) >= 1) {
        op({ op: "run_event", event: "road-cover:tansy_yearly" });
    }
    if (Number(read("vars.bond_bram")) >= 1) {
        op({ op: "run_event", event: "road-cover:bram_yearly" });
    }
    if (Number(read("vars.bond_elowen")) >= 1) {
        op({ op: "run_event", event: "road-cover:elowen_yearly" });
    }
    if (Number(read("vars.bond_rowan")) >= 1) {
        op({ op: "run_event", event: "road-cover:rowan_yearly" });
    }
    if (Number(read("vars.bond_juniper")) >= 1) {
        op({ op: "run_event", event: "road-cover:juniper_yearly" });
    }
    const currentTerrain = String(read("vars.terrain_family"));
    const effectEnergy = applyEffects(state, year, currentTerrain, currentWeather, careerReunited, careerMade);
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
    const newYearEnergy = START_ENERGY + carriedEnergy + effectEnergy;
    setWanderlight(newYearEnergy);
    let energyLine = "The new year begins with " + String(newYearEnergy) + " Wanderlight: the village's " + String(START_ENERGY) + "-point reserve plus half of your unspent " + String(carriedEnergy) + ".";
    if (effectEnergy > 0) {
        energyLine += " The year's weather effects add " + String(effectEnergy) + " more.";
    }
    say(energyLine);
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
        value: read("vars.year")
    });
    op({
        op: "set_variable",
        variable: "road-cover:checkpoint_year",
        value: read("vars.year")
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
    say("This shrine is your checkpoint for Year " + String(read("vars.year")) + ".");
    if (state.charm_granted < 1) {
        const gained = grantCharm("road-rules:hearth_charm");
        if (gained) {
            const count = Number(read("vars.charms_owned")) + 1;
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
        say("The shrine remembers Year " + String(read("vars.year")) + " and warms your Wanderlight.");
    }
    return;
});

