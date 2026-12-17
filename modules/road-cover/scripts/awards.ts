// M3.10.2 award ledger: inspect and claim the 57 neighbour level-up awards.

function awardOwnerLabel(award: M310Award): string {
    if (award.owner === "all") {
        return "All six neighbours";
    }
    return npcByKey(award.owner)?.name ?? award.owner;
}

function awardLevelTitle(level: number): string {
    return M310_NPC_LEVELS.find((entry) => entry.level === level)?.title ?? "Unknown";
}

function awardByIdOrName(query: string): M310Award | null {
    const lower = query.toLowerCase().trim();
    return M310_AWARDS.find((award) =>
        award.id.toLowerCase() === lower || award.name.toLowerCase() === lower)
        ?? M310_AWARDS.find((award) =>
            award.id.toLowerCase().indexOf(lower) >= 0 || award.name.toLowerCase().indexOf(lower) >= 0)
        ?? null;
}

function awardStatus(award: M310Award, ledger: AwardLedger): string {
    if (awardIsClaimed(ledger, award)) {
        return "claimed";
    }
    return awardIsAvailable(award, ledger, null) ? "available" : "locked";
}

function awardRewardSummary(award: M310Award): string {
    const reward = award.reward;
    if (reward.kind === "relationship") {
        return "bond with " + (npcByKey(String(reward.npc))?.name ?? String(reward.npc))
            + " +" + String(reward.amount ?? 1);
    }
    if (reward.kind === "resource") {
        const names: Record<string, string> = {
            hearth_mark: "Hearth Mark", timber: "Timber", berries: "Berries", herbs: "Herbs"
        };
        return String(reward.amount ?? 1) + " " + (names[String(reward.currency)] ?? String(reward.currency));
    }
    if (reward.kind === "item") {
        return "keepsake " + award.name;
    }
    if (reward.kind === "charm") {
        return "charm " + award.name;
    }
    if (reward.kind === "trophy") {
        return "trophy " + award.name;
    }
    if (reward.kind === "house") {
        return "one free cottage improvement";
    }
    return reward.kind;
}

function awardLine(award: M310Award, ledger: AwardLedger): string {
    return "[" + awardStatus(award, ledger) + "] " + award.id + " — " + award.name
        + " (" + awardOwnerLabel(award) + " L" + String(award.level) + " · " + award.type + ")";
}

function sayAwardDetail(award: M310Award, ledger: AwardLedger): void {
    say(award.name + " — " + awardOwnerLabel(award) + " level " + String(award.level)
        + " (" + awardLevelTitle(award.level) + ") · " + award.type + " · " + awardStatus(award, ledger));
    say("ID: " + award.id);
    say(award.description);
    say("Reward: " + awardRewardSummary(award) + ".");
}

command("awards", (words, state) => {
    let args = words.map((word) => word.toLowerCase());
    if (args[0] === "awards") {
        args = args.slice(1);
    }
    const ledger = awardLedgerFromState(state);
    refreshAwardHud(state);
    const available = availableAwards(ledger, null);
    if (args.length === 0) {
        say("Awards — " + String(M310_AWARDS.length) + " total · "
            + String(claimedAwardCount(ledger)) + " claimed · " + String(available.length) + " available.");
        for (const award of available) {
            say(awardLine(award, ledger));
        }
        return;
    }
    const query = args.join(" ").trim();
    if (query === "all") {
        for (const award of M310_AWARDS) {
            say(awardLine(award, ledger));
        }
        return;
    }
    if (query === "available") {
        if (available.length === 0) {
            say("No awards are available.");
        }
        for (const award of available) {
            say(awardLine(award, ledger));
        }
        return;
    }
    const ownerNpc = npcByQuery(query);
    const ownerKey = query === "all" ? "all" : ownerNpc?.key ?? null;
    if (ownerKey) {
        for (const award of M310_AWARDS.filter((entry) => entry.owner === ownerKey)) {
            say(awardLine(award, ledger));
        }
        return;
    }
    const byType = M310_AWARDS.filter((entry) => entry.type === query);
    if (byType.length > 0) {
        for (const award of byType) {
            say(awardLine(award, ledger));
        }
        return;
    }
    const detail = awardByIdOrName(query);
    if (detail) {
        sayAwardDetail(detail, ledger);
        return;
    }
    return "No award, neighbour or award type matches '" + query + "'.";
});

command("award", (words, state) => {
    let args = words.map((word) => word.toLowerCase());
    if (args[0] === "award") {
        args = args.slice(1);
    }
    const query = args.join(" ").trim();
    if (!query) {
        return "award <award-id-or-name> — try award wellside_welcome or award award_marlow_l1_wellside_welcome.";
    }
    const award = awardByIdOrName(query);
    if (!award) {
        return "No award matches '" + query + "'.";
    }
    const ledger = awardLedgerFromState(state);
    sayAwardDetail(award, ledger);
    return;
});

command("claim", (words, state) => {
    let args = words.map((word) => word.toLowerCase());
    if (args[0] === "claim") {
        args = args.slice(1);
    }
    const query = args.join(" ").trim();
    if (!query) {
        return "claim <award-id-or-name> — try awards to see what is available.";
    }
    const award = awardByIdOrName(query);
    if (!award) {
        return "No award matches '" + query + "'.";
    }
    const ledger = awardLedgerFromState(state);
    if (awardIsClaimed(ledger, award)) {
        return "That award has already been claimed.";
    }
    if (!awardIsAvailable(award, ledger, null)) {
        return "That award is still locked: reach " + awardOwnerLabel(award) + " level "
            + String(award.level) + " (" + awardLevelTitle(award.level) + ").";
    }
    markAwardClaimed(ledger, award);
    let bondOverrides: Record<string, number> | undefined = undefined;
    const reward = award.reward;
    if (reward.kind === "relationship") {
        const npcKey = String(reward.npc);
        const neighbour = NEIGHBOURS.find((candidate) => candidate.key === npcKey) ?? null;
        const bond = Number(readVar("bond_" + npcKey));
        const next = Math.min(npcMaxBond(), bond + Number(reward.amount ?? 1));
        if (next > bond) {
            op({
                op: "set_variable",
                variable: ("road-cover:bond_" + npcKey) as Ids["variable"],
                value: next
            });
            if (neighbour) {
                grantBondRewards(neighbour, bond, next);
            }
            bondOverrides = {};
            bondOverrides[npcKey] = next;
        }
    } else if (reward.kind === "resource") {
        op({
            op: "apply",
            do: {
                op: "give_currency",
                currency: ("road-rules:" + String(reward.currency)) as Ids["currency"],
                amount: String(reward.amount ?? 1),
                to: "self"
            }
        });
    } else if (reward.kind === "item") {
        op({
            op: "apply",
            do: {
                op: "give_item",
                item: String(reward.item) as Ids["item"],
                count: "1",
                to: "self"
            }
        });
    } else if (reward.kind === "charm") {
        const itemId = String(reward.item);
        if (grantCharm(itemId)) {
            const count = Number(read("vars.charms_owned")) + 1;
            op({ op: "set_variable", variable: "road-cover:charms_owned", value: count });
            set("ui_charms", count);
        }
    } else if (reward.kind === "trophy") {
        const trophyId = String(reward.trophy);
        if (grantTrophy(trophyId)) {
            const count = Number(read("vars.trophies_owned")) + 1;
            op({ op: "set_variable", variable: "road-cover:trophies_owned", value: count });
            set("ui_trophies", count);
        }
    } else if (reward.kind === "house") {
        const current = Number(read("vars.home_level"));
        const next = Math.min(3, current + Number(reward.levels ?? 1));
        if (next > current) {
            op({ op: "set_variable", variable: "road-cover:home_level", value: next });
            say("The Wayfinder's Cottage gains an improvement from " + award.name + ".");
        } else {
            op({
                op: "apply",
                do: { op: "give_currency", currency: "road-rules:hearth_mark", amount: "2", to: "self" }
            });
            say("The cottage is already complete; " + award.name + " pays 2 Hearth Marks instead.");
        }
    }
    if (award.owner === "marlow") {
        set("awards_marlow", ledger.marlow);
    } else if (award.owner === "tansy") {
        set("awards_tansy", ledger.tansy);
    } else if (award.owner === "bram") {
        set("awards_bram", ledger.bram);
    } else if (award.owner === "elowen") {
        set("awards_elowen", ledger.elowen);
    } else if (award.owner === "rowan") {
        set("awards_rowan", ledger.rowan);
    } else if (award.owner === "juniper") {
        set("awards_juniper", ledger.juniper);
    } else {
        set("awards_all", ledger.all);
    }
    refreshAwardHud(state, ledger, bondOverrides);
    say("Award claimed: " + award.name + " — " + awardRewardSummary(award) + ".");
    return;
});
