// Hearthwood meta commands: home, relationships, collections and legacy.

function doHomeUpgrade(): string | void {
    const b = slice("board");
    if (!b || b.area.indexOf("wayfinder_home") < 0) {
        return "You can only improve the cottage from inside.";
    }
    const level = Number(read("vars.home_level"));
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
}

command("home-upgrade", (_words, _state) => doHomeUpgrade());

function doGift(words: readonly string[], state: State): string | void {
    const b = slice("board");
    if (!b) {
        return "there is no board here.";
    }
    let args = words.map((word) => word.toLowerCase());
    if (args[0] === "gift" || args[0] === "gift-near") {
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
    const year = Number(read("vars.year"));
    const usedGifts = npcUsedGifts(npc.key);
    if (usedGifts >= npcGiftLimit(npc.key)) {
        return npc.name + " has already accepted a gift this year.";
    }
    const bond = Number(readVar("bond_" + npc.key));
    if (bond >= npcMaxBond()) {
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
    const next = Math.min(bond + gain, npcMaxBond());
    const giftVar = ("road-cover:gift_" + npc.key) as Ids["variable"];
    const giftCountVar = ("road-cover:gift_count_" + npc.key) as Ids["variable"];
    const bondVar = ("road-cover:bond_" + npc.key) as Ids["variable"];
    op({ op: "set_variable", variable: giftVar, value: year });
    op({ op: "set_variable", variable: giftCountVar, value: usedGifts + 1 });
    op({ op: "set_variable", variable: bondVar, value: next });
    refreshAwardHud(state, undefined, { [npc.key]: next });
    if (resource === "mark" && markFree) {
        say("You give " + npc.name + " a gift of time and share a moment. Bond " + String(next) + ".");
    } else if (resource === "mark") {
        say("You give " + npc.name + " a Hearth Mark and share a moment. Bond " + String(next) + ".");
    } else {
        say("You give " + npc.name + " some " + resourceLabel(resource) + " and share a moment. Bond " + String(next) + ".");
    }
    grantBondRewards(npc, bond, next);
    return;
}

command("gift", (words, state) => doGift(words, state));

command("gift-near", (words, state) => {
    const b = slice("board");
    if (!b) {
        return "there is no board here.";
    }
    const adjacent = NEIGHBOURS.find((candidate) => {
        const actor = b.actors.find((a) => a.name === candidate.name);
        return actor !== undefined && Math.abs(actor.x - b.party.x) + Math.abs(actor.y - b.party.y) === 1;
    });
    if (!adjacent) {
        return "Stand next to a Hearthwood neighbour to share a gift (or use gift <neighbour> [timber|berries|herbs]).";
    }
    const extra = words.slice(1);
    return doGift(["gift", adjacent.key].concat(extra), state);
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
        label + " " + String(readVar("bond_" + key)));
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
    pruneBannedForestObjects();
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
    const year = Number(read("vars.year"));
    const cpYear = Number(read("vars.checkpoint_year"));
    const failures = Number(read("vars.failures"));
    if (cpYear === year) {
        say("Checkpoint — the last warmed shrine (Year " + String(cpYear) + "); falls: " + String(failures) + ".");
    } else if (cpYear > 0) {
        say("Checkpoint — Hearthwood Village (the last shrine was Year " + String(cpYear) + "); falls: " + String(failures) + ".");
    } else {
        say("Checkpoint — Hearthwood Village (no shrine warmed yet); falls: " + String(failures) + ".");
    }
    return;
});

function doGraveyard(): void {
    const record = String(read("vars.graveyard"));
    if (record.length > 0) {
        say("Hearthwood Graveyard — " + record);
        return;
    }
    const year = Number(read("vars.year"));
    const served = year > 1 ? year - 1 : 0;
    const reunited = Number(read("vars.career_reunited"));
    const made = Number(read("vars.career_made"));
    const failures = Number(read("vars.failures"));
    say("Hearthwood Graveyard — the newest stone is still blank. It would read: "
        + String(served) + " year(s), " + String(reunited) + " neighbour(s) home, "
        + String(made) + " piece(s) made, " + String(failures) + " fall(s).");
}

command("graveyard", (_words, _state) => {
    doGraveyard();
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
    if (Number(read("vars.retired")) > 0) {
        return "The Wayfinder has already retired.";
    }
    const year = Number(read("vars.year"));
    if (year < 2) {
        return "Serve at least one year before retiring.";
    }
    const reunited = Number(read("vars.career_reunited"));
    const made = Number(read("vars.career_made"));
    finishCareer(true, year - 1, reunited, made);
    return;
});

command("terrain", (_words, _state) => {
    const family = String(read("vars.terrain_family"));
    say("Terrain — " + family + " — " + (TERRAIN_NOTES[family] ?? "unknown forest face") + ".");
    return;
});

command("weather", (_words, _state) => {
    const weather = String(read("vars.weather"));
    const info = WEATHER_INFO[weather] ?? FALLBACK_WEATHER;
    const year = Number(read("vars.year"));
    const next = year < 15 ? weatherForYear(year + 1) : null;
    let line = "Weather — " + weather + " — " + info.note;
    if (next && next !== weather) {
        line += " Next year: " + next + ".";
    }
    say(line);
    return;
});

