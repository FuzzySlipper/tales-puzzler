// M3.10 neighbour archetypes, per-room presence, 9-level progression and errands.

function npcByKey(key: string): M310Npc | null {
    return M310_NPCS.find((npc) => npc.key === key) ?? null;
}

function npcByQuery(query: string): M310Npc | null {
    const lower = query.toLowerCase();
    return M310_NPCS.find((npc) =>
        npc.key.toLowerCase() === lower
        || npc.id.toLowerCase() === lower
        || npc.name.toLowerCase() === lower
        || npc.archetype.toLowerCase() === lower)
        ?? M310_NPCS.find((npc) =>
            npc.name.toLowerCase().indexOf(lower) >= 0
            || npc.key.toLowerCase().indexOf(lower) >= 0
            || npc.archetype.toLowerCase().indexOf(lower) >= 0)
        ?? null;
}

function npcLevelForBond(bond: number): M310NpcLevel {
    let result = M310_NPC_LEVELS[0]!;
    for (const level of M310_NPC_LEVELS) {
        if (bond >= level.minBond) {
            result = level;
        }
    }
    return result;
}

function npcBond(key: string): number {
    return Number(readVar("bond_" + key));
}

function npcLevel(key: string): number {
    return npcLevelForBond(npcBond(key)).level;
}

function npcGiftLimit(key: string): number {
    return npcLevelForBond(npcBond(key)).giftLimit;
}

function npcMissionLimit(key: string): number {
    return npcLevelForBond(npcBond(key)).missionLimit;
}

function npcMaxBond(): number {
    const last = M310_NPC_LEVELS[M310_NPC_LEVELS.length - 1];
    return last ? last.minBond : 8;
}

function npcPresenceForLevel(npc: M310Npc, level: number): M310NpcPresence | null {
    for (const presence of npc.presence) {
        if (level >= presence.minLevel && level <= presence.maxLevel) {
            return presence;
        }
    }
    return npc.presence[0] ?? null;
}

function npcUsedGifts(key: string): number {
    const year = Number(readVar("year"));
    if (Number(readVar("gift_" + key)) !== year) {
        return 0;
    }
    return Number(readVar("gift_count_" + key));
}

function npcUsedMissions(key: string): number {
    const year = Number(readVar("year"));
    if (Number(readVar("mission_" + key)) !== year) {
        return 0;
    }
    return Number(readVar("mission_count_" + key));
}

function npcMissionValue(kind: string, field: string, state: State): number {
    if (kind === "balance") {
        const balances = slice("balances");
        return balances.totals[field] ?? 0;
    }
    if (field === "reunited") return state.reunited;
    if (field === "planted") return state.planted;
    if (field === "wood_bundles") return state.wood_bundles;
    if (field === "berry_baskets") return state.berry_baskets;
    return 0;
}

interface AwardLedger {
    marlow: number;
    tansy: number;
    bram: number;
    elowen: number;
    rowan: number;
    juniper: number;
    all: number;
}

function awardLedgerFromState(state: State): AwardLedger {
    return {
        marlow: Number(state.awards_marlow),
        tansy: Number(state.awards_tansy),
        bram: Number(state.awards_bram),
        elowen: Number(state.awards_elowen),
        rowan: Number(state.awards_rowan),
        juniper: Number(state.awards_juniper),
        all: Number(state.awards_all)
    };
}

function awardIsClaimed(ledger: AwardLedger, award: M310Award): boolean {
    const owner = award.owner as keyof AwardLedger;
    return (ledger[owner] & (1 << award.bit)) !== 0;
}

function markAwardClaimed(ledger: AwardLedger, award: M310Award): void {
    const owner = award.owner as keyof AwardLedger;
    ledger[owner] = ledger[owner] | (1 << award.bit);
}

function claimedAwardCount(ledger: AwardLedger): number {
    let count = 0;
    for (const value of [ledger.marlow, ledger.tansy, ledger.bram, ledger.elowen,
        ledger.rowan, ledger.juniper, ledger.all]) {
        let bits = value;
        while (bits > 0) {
            if ((bits & 1) !== 0) {
                count += 1;
            }
            bits = bits >> 1;
        }
    }
    return count;
}

function npcLevelWithOverrides(key: string, overrides: Record<string, number> | null): number {
    if (overrides && overrides[key] !== undefined) {
        return npcLevelForBond(overrides[key]!).level;
    }
    return npcLevel(key);
}

function awardIsAvailable(award: M310Award, ledger: AwardLedger, overrides: Record<string, number> | null): boolean {
    if (awardIsClaimed(ledger, award)) {
        return false;
    }
    if (award.owner === "all") {
        for (const npc of M310_NPCS) {
            if (npcLevelWithOverrides(npc.key, overrides) < award.level) {
                return false;
            }
        }
        return true;
    }
    return npcLevelWithOverrides(award.owner, overrides) >= award.level;
}

function availableAwards(ledger: AwardLedger, overrides: Record<string, number> | null): M310Award[] {
    return M310_AWARDS.filter((award) => awardIsAvailable(award, ledger, overrides));
}

function refreshAwardHud(state: State, ledgerOverride?: AwardLedger, bondOverrides?: Record<string, number>): void {
    const ledger = ledgerOverride ?? awardLedgerFromState(state);
    const count = availableAwards(ledger, bondOverrides ?? null).length;
    if (Number(state.ui_awards) !== count) {
        set("ui_awards", count);
    }
}

command("neighbours", (words, _state) => {
    let args = words.map((word) => word.toLowerCase());
    if (args[0] === "neighbours") {
        args = args.slice(1);
    }
    const query = args.join(" ").trim();
    if (query.length > 0) {
        const npc = npcByQuery(query);
        if (!npc) {
            return "No Hearthwood neighbour matches '" + query + "'.";
        }
        const level = npcLevel(npc.key);
        const spec = npcLevelForBond(npcBond(npc.key));
        const next = M310_NPC_LEVELS.find((candidate) => candidate.level === spec.level + 1) ?? null;
        say(npc.name + " — " + npc.archetype + ": " + npc.role);
        say("Level " + String(spec.level) + " (" + spec.title + ") · bond " + String(npcBond(npc.key)) + "/" + String(npcMaxBond())
            + " · gifts " + String(npcUsedGifts(npc.key)) + "/" + String(spec.giftLimit)
            + " · missions " + String(npcUsedMissions(npc.key)) + "/" + String(spec.missionLimit));
        if (next) {
            say("Next level: " + String(next.level) + " (" + next.title + ") at bond " + String(next.minBond) + ".");
        } else {
            say("This neighbour has reached the top of the nine-level curve.");
        }
        for (const presence of npc.presence) {
            say("Presence levels " + String(presence.minLevel) + "-" + String(presence.maxLevel) + ": "
                + presence.room + " (" + presence.area + ") at [" + String(presence.at[0]) + ", " + String(presence.at[1]) + "].");
        }
        say("Mission: " + npc.mission.summary + " — " + npc.mission.field + " >= " + String(npc.mission.min)
            + ", +" + String(npc.mission.bondGain) + " bond.");
        return;
    }
    say("Hearthwood neighbours — 6 archetypes, 9 levels, bond " + String(npcMaxBond()));
    for (const npc of M310_NPCS) {
        const bond = npcBond(npc.key);
        const spec = npcLevelForBond(bond);
        const presence = npcPresenceForLevel(npc, spec.level);
        say(npc.name + " — " + npc.archetype + " · L" + String(spec.level) + " " + spec.title
            + " · bond " + String(bond) + "/" + String(npcMaxBond())
            + " · gifts " + String(npcUsedGifts(npc.key)) + "/" + String(spec.giftLimit)
            + " · missions " + String(npcUsedMissions(npc.key)) + "/" + String(spec.missionLimit)
            + (presence ? " · " + presence.room + " [" + presence.area + "]" : ""));
    }
    return;
});

command("mission", (words, state) => {
    const b = slice("board");
    if (!b) {
        return "there is no board here.";
    }
    let args = words.map((word) => word.toLowerCase());
    if (args[0] === "mission") {
        args = args.slice(1);
    }
    const who = args.join(" ").trim();
    if (!who) {
        return "mission <neighbour> — try mission Tansy.";
    }
    const npc = npcByQuery(who);
    if (!npc) {
        return "No Hearthwood neighbour matches '" + who + "'.";
    }
    const actor = b.actors.find((candidate) => candidate.name === npc.name);
    if (!actor) {
        return npc.name + " is not here.";
    }
    if (Math.abs(actor.x - b.party.x) + Math.abs(actor.y - b.party.y) !== 1) {
        return npc.name + " is not close enough for an errand.";
    }
    const year = Number(readVar("year"));
    if (npcUsedMissions(npc.key) >= npcMissionLimit(npc.key)) {
        return npc.name + " has no more errands for you this year.";
    }
    const bond = npcBond(npc.key);
    if (bond >= npcMaxBond()) {
        return npc.name + " already holds you as close as the green allows.";
    }
    const value = npcMissionValue(npc.mission.kind, npc.mission.field, state);
    if (value < npc.mission.min) {
        return npc.name + " still needs: " + npc.mission.summary;
    }
    const next = Math.min(bond + npc.mission.bondGain, npcMaxBond());
    const used = npcUsedMissions(npc.key);
    const neighbour = NEIGHBOURS.find((candidate) => candidate.key === npc.key) ?? null;
    const missionYearVar = ("road-cover:mission_" + npc.key) as Ids["variable"];
    const missionCountVar = ("road-cover:mission_count_" + npc.key) as Ids["variable"];
    const bondVar = ("road-cover:bond_" + npc.key) as Ids["variable"];
    op({ op: "set_variable", variable: missionYearVar, value: year });
    op({ op: "set_variable", variable: missionCountVar, value: used + 1 });
    op({ op: "set_variable", variable: bondVar, value: next });
    refreshAwardHud(state, undefined, { [npc.key]: next });
    say("Errand complete for " + npc.name + ": " + npc.mission.summary + " Bond " + String(next) + ".");
    if (neighbour) {
        grantBondRewards(neighbour, bond, next);
    }
    return;
});

command("npc-trial", (words, state) => {
    let args = words.map((word) => word.toLowerCase());
    if (args[0] === "npc-trial") {
        args = args.slice(1);
    }
    if (args.length < 2) {
        return "npc-trial <neighbour> <bond>";
    }
    const npc = npcByQuery(args[0]!);
    if (!npc) {
        return "No Hearthwood neighbour matches '" + args[0] + "'.";
    }
    const target = Math.max(0, Math.min(npcMaxBond(), Math.floor(Number(args[1]))));
    const bondVar = ("road-cover:bond_" + npc.key) as Ids["variable"];
    const giftVar = ("road-cover:gift_" + npc.key) as Ids["variable"];
    const giftCountVar = ("road-cover:gift_count_" + npc.key) as Ids["variable"];
    const missionVar = ("road-cover:mission_" + npc.key) as Ids["variable"];
    const missionCountVar = ("road-cover:mission_count_" + npc.key) as Ids["variable"];
    op({ op: "set_variable", variable: bondVar, value: target });
    op({ op: "set_variable", variable: giftVar, value: 0 });
    op({ op: "set_variable", variable: giftCountVar, value: 0 });
    op({ op: "set_variable", variable: missionVar, value: 0 });
    op({ op: "set_variable", variable: missionCountVar, value: 0 });
    if (args[2] === "supply") {
        op({
            op: "apply",
            do: { op: "give_currency", currency: "road-rules:hearth_mark", amount: "5", to: "self" }
        });
        op({
            op: "apply",
            do: { op: "give_currency", currency: "road-rules:timber", amount: "2", to: "self" }
        });
        op({
            op: "apply",
            do: { op: "give_currency", currency: "road-rules:berries", amount: "2", to: "self" }
        });
        op({
            op: "apply",
            do: { op: "give_currency", currency: "road-rules:herbs", amount: "2", to: "self" }
        });
        say("NPC fixture supplied 5 Hearth Marks, 2 Timber, 2 Berries and 2 Herbs.");
    }
    refreshAwardHud(state, undefined, { [npc.key]: target });
    say("NPC fixture: " + npc.name + " bond " + String(target) + " (level " + String(npcLevelForBond(target).level) + ").");
    return;
}, { hidden: true });
