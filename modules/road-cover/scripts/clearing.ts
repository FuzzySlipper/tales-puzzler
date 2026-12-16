// One Clearing — bounded M1 board logic.
//
// Rusty Tales owns occupancy, attachment, sliding, collision, group queries,
// per-action turns and the each_step condition tick. This script supplies only
// the cover's multi-piece action semantics and its two authored reactions:
//   - lift all adjacent liftable pieces, carry them on their pickup sides,
//     then fling them all on those same sides;
//   - reunite a lost neighbour with a searcher, and let three acorns take root
//     as a sapling (the group recipe is campaign-specific composition).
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
    if (state.reunited < 1) {
        return "The clearing still has a lost neighbour.";
    }
    if (state.planted < 1) {
        return "The acorns have not yet taken root.";
    }
    say("Year 1 in Hearthwood closes: "
        + String(state.reunited) + " neighbour reunited, "
        + String(state.planted) + " sapling planted, "
        + String(b.turns) + " turns taken.");
    op({
        op: "event",
        event: { kind: "end", text: "The first clearing is whole. The road goes on." }
    });
    return;
});

on("actor.turn", (event, _state) => {
    if (event.name !== "Mossling") {
        return;
    }
    // The mossling is shy: once the Wayfinder comes close, it hops one cell
    // away. move_actor enforces walls, occupancy and map bounds.
    if (event.distance > 0 && event.distance <= 2) {
        op({ op: "move_actor", actor: event.actor, direction: "away_from_party", steps: 1 });
    }
});

on("turn.after", (event, state) => {
    op({ op: "set_variable", variable: "road-cover:turns", value: event.turn });

    let b = slice("board");
    if (!b) {
        return;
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
        say("Three acorns take root and become a sapling.");
    }
});
