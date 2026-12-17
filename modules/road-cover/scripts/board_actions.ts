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

function doLift(): string | void {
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
}

function doFling(words: readonly string[]): string | void {
    const b = slice("board");
    if (!b || b.attached.length === 0) {
        return "carrying nothing to fling.";
    }
    const args = words.map((word) => word.toLowerCase());
    if (args[0] === "fling" || args[0] === "wand" || args[0] === "toss") {
        args.shift();
    }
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
}

command("lift", (_words, _state) => doLift());

command("fling", (words, _state) => doFling(words));
command("toss", (words, _state) => doFling(words), { hidden: true });

command("wand", (words, _state) => {
    const b = slice("board");
    if (!b) {
        return "there is no board here.";
    }
    if (b.attached.length > 0) {
        return doFling(words);
    }
    return doLift();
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

function doShrine(state: State): string | void {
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
}

command("shrine", (_words, state) => doShrine(state));

function compassSide(fromX: number, fromY: number, toX: number, toY: number): string {
    const dx = toX - fromX;
    const dy = toY - fromY;
    if (dx === 0 && dy < 0) return "N";
    if (dx > 0 && dy === 0) return "E";
    if (dx === 0 && dy > 0) return "S";
    if (dx < 0 && dy === 0) return "W";
    return "here";
}

command("here", (_words, state) => {
    const b = slice("board");
    if (!b) {
        return "there is no board here.";
    }
    const nearShrine = b.objects.some((o) =>
        o.kind === "shrine" && Math.abs(o.x - b.party.x) + Math.abs(o.y - b.party.y) === 1);
    if (nearShrine) {
        return doShrine(state);
    }
    const nearNpc = NEIGHBOURS.find((candidate) => {
        const actor = b.actors.find((a) => a.name === candidate.name);
        return actor !== undefined && Math.abs(actor.x - b.party.x) + Math.abs(actor.y - b.party.y) === 1;
    });
    if (nearNpc) {
        op({ op: "run_event", event: ("road-cover:" + nearNpc.key + "_talk") as Ids["event"] });
        return;
    }
    const nearHome = b.objects.some((o) =>
        o.id === "wayfinder_cottage" && Math.abs(o.x - b.party.x) + Math.abs(o.y - b.party.y) === 1);
    if (nearHome) {
        op({ op: "run_event", event: "road-cover:enter_home" });
        return;
    }
    if (b.area.indexOf("wayfinder_home") >= 0) {
        return doHomeUpgrade();
    }
    const nearGrave = b.objects.some((o) =>
        o.id === "graveyard_gate" && Math.abs(o.x - b.party.x) + Math.abs(o.y - b.party.y) === 1);
    if (nearGrave) {
        op({ op: "run_event", event: "road-cover:enter_graveyard" });
        return;
    }
    if (b.area.indexOf("hearthwood_graveyard") >= 0) {
        doGraveyard();
        return;
    }
    const adjacentObjects = b.objects.filter((o) =>
        !o.attached && Math.abs(o.x - b.party.x) + Math.abs(o.y - b.party.y) <= 1);
    if (adjacentObjects.length > 0) {
        const parts = adjacentObjects.map((o) => {
            const side = compassSide(b.party.x, b.party.y, o.x, o.y);
            const role = isLiftable(o, b.party.x, b.party.y) ? "liftable" : (o.blocking ? "fixed" : "floor");
            return o.name + " (" + side + ", " + role + ")";
        });
        say("Nearby pieces — " + parts.join(" · ") + ". Press Space or E to lift loose adjacent pieces, or Z for the Almanac & Board Map.");
        return;
    }
    say("Nothing adjacent to interact with here. Move next to a piece with WASD/Arrows, or press Z for the Almanac & Board Map.");
    return;
});

command("guide", (_words, state) => {
    const b = slice("board");
    const year = Number(read("vars.year"));
    const weather = String(read("vars.weather"));
    const info = WEATHER_INFO[weather] ?? FALLBACK_WEATHER;
    const made = state.planted + state.wood_bundles + state.berry_baskets;
    say("=== Road We Took — Quick Field Guide (press Z for the visual Almanac & Board Map) ===");
    say("Controls: WASD / Arrows (or ← ↑ ↓ →) move 1 square · Space (Wand) or E/F Lifts & Flings · 1/2/3/4 Fling N/E/S/W · R interacts nearby · G gifts neighbour · I opens Pack.");
    if (b) {
        const lostLeft = b.objects.filter((o) => o.kind === "lost_folk").length;
        const searchers = b.objects.filter((o) => o.kind === "searcher").length;
        const adjacent = b.objects.filter((o) => !o.attached && Math.abs(o.x - b.party.x) + Math.abs(o.y - b.party.y) === 1);
        const adjSummary = adjacent.length > 0
            ? adjacent.map((o) => o.name + " (" + compassSide(b.party.x, b.party.y, o.x, o.y) + (isLiftable(o, b.party.x, b.party.y) ? ", liftable" : "") + ")").join(", ")
            : "none";
        if (b.area.indexOf("clearing") >= 0) {
            say("Current Board (One Clearing): Lift & Fling 3 Acorns together to root a Sapling, carry Lost Folk beside the Searcher (" + String(lostLeft) + " lost left here), then step East [9,4] → Deep Forest (or West [0,4] → Village).");
        } else if (b.area.indexOf("deep_forest") >= 0) {
            say("Current Board (Deep Forest, Year " + String(year) + "): " + String(lostLeft) + " Lost Folk & " + String(searchers) + " Searchers remaining. Match 3 Forest Blossoms to open the locked room; press R beside a Forest Shrine for checkpoint & Wanderlight.");
        } else if (b.area.indexOf("hearthwood_village") >= 0) {
            say("Current Board (Hearthwood Village): Walk beside neighbours and press R to Talk or G to Gift, press R beside your Cottage [2,1] to enter, or walk East [9,4] toward the forest.");
        } else if (b.area.indexOf("wayfinder_home") >= 0) {
            say("Current Board (Wayfinder's Cottage): Press R (or home-upgrade) to spend Hearth Marks on cottage improvements, or step South [4,7] to the village green.");
        }
        say("Adjacent to you [" + String(b.party.x) + ", " + String(b.party.y) + "]: " + adjSummary + " · Carrying: " + (b.attached.length > 0 ? carriedDescription(b.attached) : "nothing") + ".");
    }
    say("Recipes: 3 Acorns → Sapling · 3 Blossoms → Unlock Forest Gate · 2 Branches → Wood Bundle · 2 Berry Bushes → Berry Basket · Lost Folk + Searcher → Reunited (+15 Wanderlight)."
        + (made >= 1 ? " Ready to End Year when you wish (" + String(made) + " crafted this year)." : " Craft at least 1 piece before ending the year."));
    say("Weather (" + weather + "): " + info.note);
    return;
});

hook("board.cell_clicked", (event, state) => {
    if (event.distance !== 1) {
        return false;
    }
    const b = slice("board");
    if (!b) {
        return false;
    }
    if (event.actor_id) {
        const clickedActor = b.actors.find((a) => a.id === event.actor_id);
        const nearNpc = clickedActor ? NEIGHBOURS.find((candidate) => candidate.name === clickedActor.name) : undefined;
        if (nearNpc) {
            op({ op: "run_event", event: ("road-cover:" + nearNpc.key + "_talk") as Ids["event"] });
            return true;
        }
    }
    if (event.object_id) {
        const clickedObj = b.objects.find((o) => o.id === event.object_id);
        if (clickedObj?.kind === "shrine") {
            doShrine(state);
            return true;
        }
        if (event.object_id === "wayfinder_cottage") {
            op({ op: "run_event", event: "road-cover:enter_home" });
            return true;
        }
        if (event.object_id === "graveyard_gate") {
            op({ op: "run_event", event: "road-cover:enter_graveyard" });
            return true;
        }
    }
    return false;
});


