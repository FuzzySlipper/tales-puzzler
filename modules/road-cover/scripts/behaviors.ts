// Exploration, area-entry and defeat behaviors.

function carriedSide(dx: number | null, dy: number | null): string {
    if (dx !== null && dx > 0) return "E";
    if (dx !== null && dx < 0) return "W";
    if (dy !== null && dy > 0) return "S";
    if (dy !== null && dy < 0) return "N";
    return "here";
}

function carriedDescription(pieces: Array<{ name: string; dx: number | null; dy: number | null }>): string {
    return pieces.map((piece) => piece.name + " (" + carriedSide(piece.dx, piece.dy) + ")").join(", ");
}

function refreshCarryingHud(state: State, removedIds: string[]): void {
    const b = slice("board");
    if (!b) {
        return;
    }
    const carried = b.attached.filter((piece) => removedIds.indexOf(piece.id) < 0);
    const text = carried.length > 0 ? carriedDescription(carried) : "nothing";
    if (String(state.ui_carrying) !== text) {
        set("ui_carrying", text);
    }
}

function pruneBannedForestObjects(): void {
    const b = slice("board");
    if (!b || b.area.indexOf("deep_forest") < 0) {
        return;
    }
    const banned = banTargets();
    if (banned.length === 0) {
        return;
    }
    for (const piece of b.objects) {
        if (!piece.attached && banned.indexOf(piece.kind) >= 0) {
            op({ op: "destroy_object", id: piece.id });
        }
    }
}

hook("party.defeat", (event, _state) => {
    const year = Number(read("vars.year"));
    const checkpointYear = Number(read("vars.checkpoint_year"));
    const checkpointArea = String(read("vars.checkpoint_area"));
    const checkpointEntry = String(read("vars.checkpoint_entry"));
    const failures = Number(read("vars.failures")) + 1;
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
    if (checkpointYear === year && checkpointArea.length > 0 && checkpointEntry.length > 0) {
        say("The last warmed shrine pulls you back from the dark." + toll);
        return checkpointArea + "/" + checkpointEntry;
    }
    say("You wake on the green in Hearthwood Village." + toll);
    return "road-cover:hearthwood_village/start";
});

on("party.defeated", (event, _state) => {
    if (event.outcome !== "respawned") {
        return;
    }
    const weather = String(read("vars.weather"));
    setWanderlight(SHRINE_START_ENERGY);
    applyWeatherMarker(weather);
    applyWeatherEnergy(weather, false);
});

on("area.entered", (event, _state) => {
    chatterOnEnter();
    if (event.area.indexOf("deep_forest") >= 0) {
        op({ op: "set_variable", variable: "road-cover:deep_forest", value: 1 });
        pruneBannedForestObjects();
    }
    if (event.area.indexOf("hearthwood_village") >= 0) {
        op({ op: "set_variable", variable: "road-cover:village", value: 1 });
    }
    if (event.area.indexOf("hearthwood_graveyard") >= 0
        && Number(read("vars.graveyard_visited")) < 1) {
        op({ op: "set_variable", variable: "road-cover:graveyard_visited", value: 1 });
    }
});

on("turn.after", (event, state) => {
    op({ op: "set_variable", variable: "road-cover:turns", value: event.turn });
    carriedTraitStepDrain(String(read("vars.weather")), event.action);
    const b = slice("board");
    if (!b) {
        return;
    }

    // A lost neighbour next to a searcher is home. The lost piece leaves the
    // board and the campaign's Reunited score rises.
    const searchers = b.objects.filter((o) => o.kind === "searcher");
    const lost = b.objects.filter((o) => o.kind === "lost_folk");
    const removedIds: string[] = [];
    for (const person of lost) {
        const beside = searchers.some((s) => Math.abs(s.x - person.x) + Math.abs(s.y - person.y) === 1);
        if (!beside) {
            continue;
        }
        op({ op: "destroy_object", id: person.id });
        removedIds.push(person.id);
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
            applyWeatherEnergy(String(read("vars.weather")), false);
        }
        break;
    }

    refreshCarryingHud(state, removedIds);
    if (!applyFormulas(state)) {
        return;
    }
});
