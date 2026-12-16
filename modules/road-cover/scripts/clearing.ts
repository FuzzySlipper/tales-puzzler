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
}

const NEIGHBOURS: Neighbour[] = [
    { key: "marlow", name: "Hearthkeeper Marlow", aliases: ["marlow", "hearthkeeper"] },
    { key: "tansy", name: "Tansy", aliases: ["tansy"] },
    { key: "bram", name: "Bram", aliases: ["bram"] },
    { key: "elowen", name: "Elowen", aliases: ["elowen"] },
    { key: "rowan", name: "Rowan", aliases: ["rowan"] },
    { key: "juniper", name: "Juniper", aliases: ["juniper"] }
];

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
    op({
        op: "apply",
        do: { op: "apply_condition", condition: LADEN, to: "self" }
    });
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
    op({
        op: "apply",
        do: { op: "remove_condition", condition: LADEN, to: "self" }
    });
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
    op({
        op: "apply",
        do: {
            op: "heal",
            track: "road-rules:wanderlight",
            amount: "999",
            to: "self"
        }
    });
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
    const marks = 2 + state.reunited + 2 * made;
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
        const homeWord = careerReunited === 1 ? "neighbour" : "neighbours";
        op({
            op: "event",
            event: {
                kind: "end",
                text: "Fifteen years in Hearthwood close: "
                    + String(careerReunited) + " " + homeWord + " home, "
                    + String(careerMade) + " pieces made. The road goes on."
            }
        });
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
    say("The year turns. Year " + String(year + 1) + " opens in Hearthwood Village.");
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
    op({
        op: "apply",
        do: {
            op: "heal",
            track: "road-rules:wanderlight",
            amount: "999",
            to: "self"
        }
    });
    op({
        op: "set_variable",
        variable: "road-cover:shrine_year",
        value: expr("campaign.var.year")
    });
    if (state.charm_granted < 1) {
        op({
            op: "apply",
            do: {
                op: "give_item",
                item: "road-rules:hearth_charm",
                count: "1",
                to: "self"
            }
        });
        op({
            op: "set_variable",
            variable: "road-cover:charm",
            value: 1
        });
        set("charm_granted", 1);
        say("The shrine warms your Wanderlight. A Hearth Charm settles into your pack—equip it to carry five extra points of Wanderlight.");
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
    const cost = costs[level];
    if (cost === undefined) {
        return "The cottage is as complete as the Wayfinder needs.";
    }
    const marks = slice("balances").totals["hearth_mark"] ?? 0;
    if (marks < cost) {
        return "The next improvement costs " + String(cost) + " Hearth Mark(s); you have " + String(marks) + ".";
    }
    op({
        op: "apply",
        do: {
            op: "take_currency",
            currency: "road-rules:hearth_mark",
            amount: String(cost)
        }
    });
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
    const who = words.join(" ").trim().toLowerCase();
    if (!who || who === "gift") {
        return "gift <neighbour> — try gift tansy.";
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
    const marks = slice("balances").totals["hearth_mark"] ?? 0;
    if (marks < 1) {
        return "A gift takes a Hearth Mark; you have none.";
    }
    op({
        op: "apply",
        do: {
            op: "take_currency",
            currency: "road-rules:hearth_mark",
            amount: "1"
        }
    });
    const next = Math.min(bond + 1, 5);
    const giftVar = ("road-cover:gift_" + npc.key) as Ids["variable"];
    const bondVar = ("road-cover:bond_" + npc.key) as Ids["variable"];
    op({ op: "set_variable", variable: giftVar, value: year });
    op({ op: "set_variable", variable: bondVar, value: next });
    say("You give " + npc.name + " a Hearth Mark and share a moment. Bond " + String(next) + ".");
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

on("turn.after", (event, state) => {
    op({ op: "set_variable", variable: "road-cover:turns", value: event.turn });

    let b = slice("board");
    if (!b) {
        return;
    }
    if (b.area.indexOf("deep_forest") >= 0) {
        op({ op: "set_variable", variable: "road-cover:deep_forest", value: 1 });
    }
    if (b.area.indexOf("hearthwood_village") >= 0) {
        op({ op: "set_variable", variable: "road-cover:village", value: 1 });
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
        op({ op: "set_variable", variable: "road-cover:reunited", value: next });
        say("The lost neighbour is safely home. Reunited: " + String(next) + ".");
        const otherCarried = b.attached.some((a) => a.id !== person.id);
        if (!otherCarried) {
            op({
                op: "apply",
                do: { op: "remove_condition", condition: LADEN, to: "self" }
            });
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
