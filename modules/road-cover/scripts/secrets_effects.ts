// M3.8 secrets, discovery and the 42-effect year-handoff pool.

interface SecretPresence {
    area: Record<string, boolean>;
    near: Record<string, boolean>;
    carried: Record<string, boolean>;
}

function secretSeen(raw: string, id: string): boolean {
    return ("," + raw + ",").indexOf("," + id + ",") >= 0;
}

function secretAdd(raw: string, id: string): string {
    return raw.length === 0 ? id : raw + "," + id;
}

function effectCount(raw: string, id: string): number {
    for (const part of raw.split("|")) {
        if (part.length === 0) {
            continue;
        }
        const fields = part.split(":");
        if (fields[0] === id) {
            return Number(fields[1]);
        }
    }
    return 0;
}

function effectSetCount(raw: string, id: string, count: number): string {
    const parts: string[] = [];
    for (const part of raw.split("|")) {
        if (part.length === 0) {
            continue;
        }
        if (part.split(":")[0] !== id) {
            parts.push(part);
        }
    }
    parts.push(id + ":" + String(count));
    return parts.join("|");
}

function secretNearParty(piece: BoardPiece, px: number, py: number): boolean {
    if (piece.attached) {
        return true;
    }
    const right = piece.x + piece.width - 1;
    const bottom = piece.y + piece.height - 1;
    const dx = px < piece.x ? piece.x - px : (px > right ? px - right : 0);
    const dy = py < piece.y ? piece.y - py : (py > bottom ? py - bottom : 0);
    return dx + dy <= 1;
}

function secretPresence(b: BoardSlice): SecretPresence {
    const presence: SecretPresence = { area: {}, near: {}, carried: {} };
    for (const piece of b.objects) {
        const kind = piece.kind;
        presence.area[kind] = true;
        if (piece.attached) {
            presence.carried[kind] = true;
            presence.near[kind] = true;
        } else if (secretNearParty(piece, b.party.x, b.party.y)) {
            presence.near[kind] = true;
        }
    }
    return presence;
}

function secretConditionMet(condition: string, presence: SecretPresence, kind: string): boolean {
    if (condition === "area") {
        return presence.area[kind] === true;
    }
    if (condition === "adjacent") {
        return presence.near[kind] === true;
    }
    if (condition === "carry") {
        return presence.carried[kind] === true;
    }
    return false;
}

function findSecret(query: string): M38Secret | null {
    const lower = query.toLowerCase();
    return M38_SECRETS.find((secret) =>
        secret.id.toLowerCase() === lower
        || secret.object.toLowerCase() === lower
        || secret.name.toLowerCase() === lower)
        ?? M38_SECRETS.find((secret) =>
            secret.id.toLowerCase().indexOf(lower) >= 0
            || secret.object.toLowerCase().indexOf(lower) >= 0
            || secret.name.toLowerCase().indexOf(lower) >= 0)
        ?? null;
}

function findEffect(query: string): M38Effect | null {
    const lower = query.toLowerCase();
    return M38_EFFECTS.find((effect) =>
        effect.id.toLowerCase() === lower || effect.name.toLowerCase() === lower)
        ?? M38_EFFECTS.find((effect) =>
            effect.id.toLowerCase().indexOf(lower) >= 0
            || effect.name.toLowerCase().indexOf(lower) >= 0)
        ?? null;
}

function conditionText(condition: M38EffectCondition): string {
    const parts: string[] = [];
    if (condition.minYear !== undefined) parts.push("year >= " + String(condition.minYear));
    if (condition.maxYear !== undefined) parts.push("year <= " + String(condition.maxYear));
    if (condition.terrain !== undefined) parts.push("terrain " + condition.terrain.join("/"));
    if (condition.weather !== undefined) parts.push("weather " + condition.weather.join("/"));
    if (condition.minBonds !== undefined) parts.push("bonds >= " + String(condition.minBonds));
    if (condition.minCharms !== undefined) parts.push("charms >= " + String(condition.minCharms));
    if (condition.minCareerReunited !== undefined) parts.push("career reunited >= " + String(condition.minCareerReunited));
    if (condition.minCareerMade !== undefined) parts.push("career made >= " + String(condition.minCareerMade));
    if (condition.targetBondBelow !== undefined) parts.push("target bond < " + String(condition.targetBondBelow));
    if (condition.missingCharm !== undefined) parts.push("missing charm " + condition.missingCharm);
    if (condition.missingTrophy !== undefined) parts.push("missing trophy " + condition.missingTrophy);
    if (condition.missingSecret !== undefined) parts.push("missing secret " + condition.missingSecret);
    return parts.join(" · ");
}

function actionText(action: M38EffectAction): string {
    if (action.kind === "bond") return "bond " + String(action.amount ?? 1) + " with " + String(action.npc);
    if (action.kind === "energy") return "next-year Wanderlight +" + String(action.amount ?? 0);
    if (action.kind === "resource") return String(action.amount ?? 0) + " " + String(action.currency);
    if (action.kind === "charm") return "charm " + String(action.item);
    if (action.kind === "trophy") return "trophy " + String(action.trophy);
    if (action.kind === "secret") return "reveal secret " + String(action.secret);
    return action.kind;
}

function effectConditionHolds(
    effect: M38Effect,
    year: number,
    terrain: string,
    weather: string,
    careerReunited: number,
    careerMade: number,
    seen: string,
    bondNow: Record<string, number>,
    totalBonds: number,
    charmCount: number,
    plannedCharms: Record<string, boolean>,
    plannedTrophies: Record<string, boolean>,
    plannedSecrets: Record<string, boolean>
): boolean {
    const condition = effect.condition;
    if (condition.minYear !== undefined && year < condition.minYear) return false;
    if (condition.maxYear !== undefined && year > condition.maxYear) return false;
    if (condition.terrain !== undefined && condition.terrain.indexOf(terrain) < 0) return false;
    if (condition.weather !== undefined && condition.weather.indexOf(weather) < 0) return false;
    if (condition.minBonds !== undefined && totalBonds < condition.minBonds) return false;
    if (condition.minCharms !== undefined && charmCount < condition.minCharms) return false;
    if (condition.minCareerReunited !== undefined && careerReunited < condition.minCareerReunited) return false;
    if (condition.minCareerMade !== undefined && careerMade < condition.minCareerMade) return false;
    if (condition.targetBondBelow !== undefined) {
        const npc = effect.action.npc;
        if (!npc || (bondNow[npc] ?? 0) >= condition.targetBondBelow) return false;
    }
    if (condition.missingCharm !== undefined) {
        if (plannedCharms[condition.missingCharm] || ownedItemIds().indexOf(condition.missingCharm) >= 0) return false;
    }
    if (condition.missingTrophy !== undefined) {
        if (plannedTrophies[condition.missingTrophy] || trophyOwned(condition.missingTrophy)) return false;
    }
    if (condition.missingSecret !== undefined) {
        if (plannedSecrets[condition.missingSecret] || secretSeen(seen, condition.missingSecret)) return false;
    }
    return true;
}

function applyEffects(state: State, year: number, terrain: string, weather: string,
    careerReunited: number, careerMade: number): number {
    let effectYear = String(state.effect_year);
    let effectCareer = String(state.effect_career);
    let seen = String(state.secrets_seen);
    let foundTotal = Number(state.secrets_found_total);
    let charmCount = Number(read("vars.charms_owned"));
    let trophyCount = Number(read("vars.trophies_owned"));
    const initialCharmCount = charmCount;
    const initialTrophyCount = trophyCount;
    const plannedCharms: Record<string, boolean> = {};
    const plannedTrophies: Record<string, boolean> = {};
    const plannedSecrets: Record<string, boolean> = {};
    const bondNow: Record<string, number> = {};
    let totalBonds = 0;
    for (const neighbour of NEIGHBOURS) {
        const value = Number(readVar("bond_" + neighbour.key));
        bondNow[neighbour.key] = value;
        totalBonds += value;
    }
    const initialTotalBonds = totalBonds;
    let energy = 0;

    for (const effect of M38_EFFECTS) {
        const yearCount = effectCount(effectYear, effect.id);
        const careerCount = effectCount(effectCareer, effect.id);
        if (yearCount >= effect.yearlyCap || careerCount >= effect.careerCap) {
            continue;
        }
        if (!effectConditionHolds(effect, year, terrain, weather, careerReunited, careerMade,
            seen, bondNow, totalBonds, charmCount, plannedCharms, plannedTrophies, plannedSecrets)) {
            continue;
        }
        let applied = false;
        const action = effect.action;
        if (action.kind === "bond") {
            const npc = action.npc;
            const neighbour = NEIGHBOURS.find((candidate) => candidate.key === npc);
            if (neighbour && npc) {
                const current = bondNow[npc] ?? 0;
                const target = Math.min(5, current + (action.amount ?? 1));
                if (target > current) {
                    for (let level = current + 1; level <= target; level += 1) {
                        const charmId = CHARM_GRANTS[npc]?.[level];
                        if (charmId && !plannedCharms[charmId] && ownedItemIds().indexOf(charmId) < 0) {
                            if (grantCharm(charmId)) {
                                plannedCharms[charmId] = true;
                                charmCount += 1;
                                say(neighbour.name + " shares the " + charmName(charmId) + " charm.");
                            }
                        }
                        const trophyId = TROPHY_GRANTS[npc]?.[level];
                        if (trophyId && !plannedTrophies[trophyId] && !trophyOwned(trophyId)) {
                            if (grantTrophy(trophyId)) {
                                plannedTrophies[trophyId] = true;
                                trophyCount += 1;
                                say(neighbour.name + " gives you the " + trophyName(trophyId) + " trophy.");
                            }
                        }
                    }
                    bondNow[npc] = target;
                    totalBonds += target - current;
                    op({
                        op: "set_variable",
                        variable: ("road-cover:bond_" + npc) as Ids["variable"],
                        value: target
                    });
                    applied = true;
                }
            }
        } else if (action.kind === "energy") {
            energy += action.amount ?? 0;
            applied = true;
        } else if (action.kind === "resource") {
            const amount = action.amount ?? 0;
            if (amount > 0 && action.currency) {
                op({
                    op: "apply",
                    do: {
                        op: "give_currency",
                        currency: ("road-rules:" + action.currency) as Ids["currency"],
                        amount: String(amount),
                        to: "self"
                    }
                });
                applied = true;
            }
        } else if (action.kind === "charm") {
            const item = action.item;
            if (item && !plannedCharms[item] && ownedItemIds().indexOf(item) < 0) {
                if (grantCharm(item)) {
                    plannedCharms[item] = true;
                    charmCount += 1;
                    say("Charm gained: " + charmName(item) + ".");
                    applied = true;
                }
            }
        } else if (action.kind === "trophy") {
            const trophy = action.trophy;
            if (trophy && !plannedTrophies[trophy] && !trophyOwned(trophy)) {
                if (grantTrophy(trophy)) {
                    plannedTrophies[trophy] = true;
                    trophyCount += 1;
                    say("Trophy gained: " + trophyName(trophy) + ".");
                    applied = true;
                }
            }
        } else if (action.kind === "secret") {
            const secretId = action.secret;
            if (secretId && !plannedSecrets[secretId] && !secretSeen(seen, secretId)) {
                const secret = M38_SECRETS.find((candidate) => candidate.id === secretId);
                if (secret) {
                    plannedSecrets[secretId] = true;
                    seen = secretAdd(seen, secretId);
                    foundTotal += 1;
                    say("Secret revealed: " + secret.name + ".");
                    applied = true;
                }
            }
        }
        if (!applied) {
            continue;
        }
        effectYear = effectSetCount(effectYear, effect.id, yearCount + 1);
        effectCareer = effectSetCount(effectCareer, effect.id, careerCount + 1);
        say(effect.text);
        op({
            op: "record_history",
            category: effect.family,
            title: effect.name,
            text: effect.text
        });
    }

    set("effect_year", "");
    if (effectCareer !== String(state.effect_career)) {
        set("effect_career", effectCareer);
    }
    if (foundTotal !== Number(state.secrets_found_total)) {
        set("secrets_seen", seen);
        set("secrets_found_total", foundTotal);
        op({ op: "set_variable", variable: "road-cover:secrets_found", value: foundTotal });
    }
    if (charmCount !== initialCharmCount) {
        op({ op: "set_variable", variable: "road-cover:charms_owned", value: charmCount });
        set("ui_charms", charmCount);
    }
    if (trophyCount !== initialTrophyCount) {
        op({ op: "set_variable", variable: "road-cover:trophies_owned", value: trophyCount });
        set("ui_trophies", trophyCount);
    }
    if (totalBonds !== initialTotalBonds) {
        set("ui_bonds", totalBonds);
    }
    return energy;
}

command("discover", (_words, state) => {
    const b = slice("board");
    if (!b) {
        return "there is no board here.";
    }
    const presence = secretPresence(b);
    let seen = String(state.secrets_seen);
    let foundTotal = Number(state.secrets_found_total);
    const found: M38Secret[] = [];
    for (const secret of M38_SECRETS) {
        if (secretSeen(seen, secret.id)) {
            continue;
        }
        if (!secretConditionMet(secret.condition, presence, secret.object)) {
            continue;
        }
        found.push(secret);
    }
    for (const secret of found) {
        seen = secretAdd(seen, secret.id);
        foundTotal += 1;
        say("Secret found — " + secret.name + ": " + secret.text);
        op({
            op: "record_history",
            category: "Discovery",
            title: secret.name,
            text: secret.text
        });
    }
    if (found.length > 0) {
        set("secrets_seen", seen);
        set("secrets_found_total", foundTotal);
        op({ op: "set_variable", variable: "road-cover:secrets_found", value: foundTotal });
    } else {
        say("Nothing new answers to the Almanac here.");
    }
    return;
});

command("secrets", (words, state) => {
    let args = words.map((word) => word.toLowerCase());
    if (args[0] === "secrets") {
        args = args.slice(1);
    }
    const query = args.join(" ").trim();
    const seen = String(state.secrets_seen);
    const total = Number(state.secrets_found_total);
    if (query.length === 0) {
        say("Secrets — " + String(total) + "/" + String(M38_SECRETS.length) + " discovered.");
        const found = M38_SECRETS.filter((secret) => secretSeen(seen, secret.id));
        if (found.length === 0) {
            say("No secrets have been found yet. Use discover where you stand.");
        } else {
            for (const secret of found) {
                say("[x] " + secret.name + " [" + secret.id + "] — " + secret.family + " · " + secret.condition);
            }
        }
        return;
    }
    const filter = query === "all" ? "" : query;
    const entries = M38_SECRETS.filter((secret) =>
        filter.length === 0
        || secret.family.toLowerCase() === filter
        || secret.condition.toLowerCase() === filter
        || secret.id.toLowerCase().indexOf(filter) >= 0
        || secret.name.toLowerCase().indexOf(filter) >= 0);
    if (entries.length === 0) {
        return "No Hearthwood secrets match '" + query + "'.";
    }
    say("Secret Almanac — " + (filter || "all") + " (" + String(entries.length) + ").");
    for (const secret of entries) {
        say((secretSeen(seen, secret.id) ? "[x] " : "[ ] ") + secret.name + " [" + secret.id + "] — "
            + secret.family + " · " + secret.condition + " · " + String(secret.yearlyCap) + "/" + String(secret.careerCap));
    }
    return;
});

command("secret", (words, state) => {
    let args = words.map((word) => word.toLowerCase());
    if (args[0] === "secret") {
        args = args.slice(1);
    }
    const query = args.join(" ").trim();
    if (!query) {
        return "secret <name-or-id> — try secret acorn.";
    }
    const secret = findSecret(query);
    if (!secret) {
        return "No Hearthwood secret matches '" + query + "'.";
    }
    const seen = String(state.secrets_seen);
    say("Secret — " + secret.name + " [" + secret.id + "]");
    say("Object: " + secret.object + " · family " + secret.family + " · condition " + secret.condition
        + " · caps " + String(secret.yearlyCap) + "/" + String(secret.careerCap));
    if (secretSeen(seen, secret.id)) {
        say(secret.text);
    } else {
        say("Not yet discovered. Use discover near or with this thing.");
    }
    return;
});

command("effects", (words, state) => {
    let args = words.map((word) => word.toLowerCase());
    if (args[0] === "effects") {
        args = args.slice(1);
    }
    const query = args.join(" ").trim();
    const year = String(state.effect_year);
    const career = String(state.effect_career);
    if (query.length === 0) {
        say("Effects — " + String(M38_EFFECTS.length) + " in the year-handoff pool.");
        for (const family of ["bond", "weather", "resource", "charm", "curiosity", "legacy"]) {
            const entries = M38_EFFECTS.filter((effect) => effect.family === family);
            say(family + ": " + String(entries.length));
        }
        say("Use effects all, effects <family>, or effect <name-or-id>.");
        return;
    }
    const filter = query === "all" ? "" : query;
    const entries = M38_EFFECTS.filter((effect) =>
        filter.length === 0
        || effect.family === filter
        || effect.id === filter
        || effect.name.toLowerCase().indexOf(filter) >= 0);
    if (entries.length === 0) {
        return "No Hearthwood effect matches '" + query + "'.";
    }
    say("Effects — " + (filter || "all") + " (" + String(entries.length) + ").");
    for (const effect of entries) {
        say(effect.name + " [" + effect.id + "] — " + effect.family
            + " · caps " + String(effect.yearlyCap) + "/" + String(effect.careerCap)
            + " · now " + String(effectCount(year, effect.id)) + "/" + String(effectCount(career, effect.id))
            + " · " + actionText(effect.action));
    }
    return;
});

command("effect", (words, state) => {
    let args = words.map((word) => word.toLowerCase());
    if (args[0] === "effect") {
        args = args.slice(1);
    }
    const query = args.join(" ").trim();
    if (!query) {
        return "effect <name-or-id> — try effect Cold Snap Kindling.";
    }
    const effect = findEffect(query);
    if (!effect) {
        return "No Hearthwood effect matches '" + query + "'.";
    }
    say("Effect — " + effect.name + " [" + effect.id + "] — " + effect.family);
    say("Caps: " + String(effect.yearlyCap) + " per year, " + String(effect.careerCap) + " per career; now "
        + String(effectCount(String(state.effect_year), effect.id)) + " this year and "
        + String(effectCount(String(state.effect_career), effect.id)) + " this career.");
    say("Condition: " + conditionText(effect.condition));
    say("Result: " + actionText(effect.action));
    say(effect.text);
    return;
});
