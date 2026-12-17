// M3.9 literal object-behavior contract, trait readouts and fixture entrance.
// Mobility, mutation and town/grave/presentation handlers build on these traits.

function findBehavior(query: string): M39Behavior | null {
    const lower = query.toLowerCase();
    return M39_BEHAVIORS.find((behavior) =>
        behavior.flag.toLowerCase() === lower || behavior.exemplar.toLowerCase() === lower)
        ?? M39_BEHAVIORS.find((behavior) =>
            behavior.flag.toLowerCase().indexOf(lower) >= 0
            || behavior.exemplar.toLowerCase().indexOf(lower) >= 0
            || behavior.summary.toLowerCase().indexOf(lower) >= 0)
        ?? null;
}

function findTraitObject(query: string): M38Object | null {
    const lower = query.toLowerCase();
    return M38_OBJECTS.find((entry) => entry.id.toLowerCase() === lower || entry.name.toLowerCase() === lower)
        ?? M38_OBJECTS.find((entry) =>
            entry.id.toLowerCase().indexOf(lower) >= 0 || entry.name.toLowerCase().indexOf(lower) >= 0)
        ?? null;
}

function behaviorFamilySummary(family: string): string {
    const count = M39_BEHAVIORS.filter((behavior) => behavior.family === family).length;
    return family + " " + String(count);
}

command("literal-behaviors", (words, _state) => {
    let args = words.map((word) => word.toLowerCase());
    if (args[0] === "literal-behaviors") {
        args = args.slice(1);
    }
    const query = args.join(" ").trim();
    const entries = query.length === 0
        ? M39_BEHAVIORS
        : M39_BEHAVIORS.filter((behavior) =>
            behavior.family === query
            || behavior.flag.toLowerCase().indexOf(query) >= 0
            || behavior.exemplar.toLowerCase().indexOf(query) >= 0
            || behavior.summary.toLowerCase().indexOf(query) >= 0);
    if (entries.length === 0) {
        return "No Hearthwood behavior matches '" + query + "'.";
    }
    say("Behaviors — " + (query || "all 29 literal flags") + " (" + String(entries.length) + ").");
    if (query.length === 0) {
        for (const family of ["mobility", "mutation", "environment", "town", "grave", "presentation"]) {
            say(behaviorFamilySummary(family));
        }
    }
    for (const behavior of entries) {
        say(behavior.flag + " — " + behavior.exemplar + " · " + behavior.family + " · " + behavior.summary);
    }
    return;
});

command("literal-behavior", (words, _state) => {
    let args = words.map((word) => word.toLowerCase());
    if (args[0] === "literal-behavior") {
        args = args.slice(1);
    }
    const query = args.join(" ").trim();
    if (!query) {
        return "behavior <flag-or-exemplar> — try behavior MoveDrop.";
    }
    const behavior = findBehavior(query);
    if (!behavior) {
        return "No Hearthwood behavior matches '" + query + "'.";
    }
    const entry = M38_OBJECT_INDEX[behavior.exemplar];
    say("Behavior — " + behavior.flag + " [" + behavior.family + "]");
    say("Exemplar: " + behavior.exemplar + (entry ? " (" + entry.name + ")" : "") + " · proof " + behavior.proof);
    say("Trait: grab " + String(entry?.traits.grab ?? false) + " · carry " + String(entry?.traits.carry ?? false)
        + " · step energy " + String(entry?.traits.stepEnergy ?? 0));
    if (behavior.target) say("Target: " + behavior.target);
    if (behavior.product) say("Product: " + behavior.product);
    if (behavior.amount) say("Amount: " + String(behavior.amount));
    if (behavior.condition) say("Condition: " + behavior.condition);
    say(behavior.summary);
    return;
});

command("object-traits", (words, _state) => {
    let args = words.map((word) => word.toLowerCase());
    if (args[0] === "object-traits") {
        args = args.slice(1);
    }
    const query = args.join(" ").trim();
    if (!query) {
        return "traits <name-or-id> — try traits acorn.";
    }
    const entry = findTraitObject(query);
    if (!entry) {
        return "No Hearthwood object matches '" + query + "'.";
    }
    say("Traits — " + entry.name + " [" + entry.id + "]");
    say("grab " + String(entry.traits.grab) + " · carry " + String(entry.traits.carry)
        + " · step energy " + String(entry.traits.stepEnergy));
    const weather: string[] = [];
    for (const key of Object.keys(entry.traits.weather)) {
        weather.push(key + " " + String(entry.traits.weather[key] ?? 0));
    }
    say("weather step values: " + weather.join(", "));
    if (entry.traits.behaviors.length > 0) {
        say("behavior: " + entry.traits.behaviors.join(", ")
            + (entry.traits.behaviorTarget ? " · target " + entry.traits.behaviorTarget : "")
            + (entry.traits.behaviorProduct ? " · product " + entry.traits.behaviorProduct : "")
            + (entry.traits.behaviorAmount ? " · amount " + String(entry.traits.behaviorAmount) : "")
            + (entry.traits.behaviorCondition ? " · condition " + entry.traits.behaviorCondition : ""));
    } else {
        say("behavior: none");
    }
    return;
});

command("behavior-garden", (_words, _state) => {
    op({
        op: "event",
        event: {
            kind: "teleport",
            generator: "road-cover:behavior_garden",
            instance: "'garden_1'",
            entry: "entry"
        }
    });
    return;
}, { hidden: true });

function looseBehaviorPiece(b: BoardSlice, kind: string): BoardPiece | null {
    return b.objects.find((piece) => piece.kind === kind && !piece.attached) ?? null;
}

function directionFromTo(fromX: number, fromY: number, toX: number, toY: number): "north" | "east" | "south" | "west" {
    const dx = toX - fromX;
    const dy = toY - fromY;
    if (Math.abs(dx) >= Math.abs(dy)) {
        return dx >= 0 ? "east" : "west";
    }
    return dy >= 0 ? "south" : "north";
}

function directionAway(fromX: number, fromY: number, otherX: number, otherY: number): "north" | "east" | "south" | "west" {
    const dx = otherX - fromX;
    const dy = otherY - fromY;
    if (Math.abs(dx) >= Math.abs(dy)) {
        return dx >= 0 ? "east" : "west";
    }
    return dy >= 0 ? "south" : "north";
}

function swapPieceCells(b: BoardSlice, first: BoardPiece, second: BoardPiece): void {
    op({ op: "move_object", object: first.id, at: [second.x, second.y], check_collision: false });
    op({ op: "move_object", object: second.id, at: [first.x, first.y], check_collision: false });
}

function runMobilityBehavior(flag: string, b: BoardSlice): boolean {
    if (flag === "MoveDrop") {
        const carried = b.objects.find((piece) => piece.kind === "m38_stag_drop" && piece.attached);
        if (!carried) {
            return false;
        }
        op({ op: "detach_object", id: carried.id });
        say("MoveDrop: " + carried.name + " slips free of the harness.");
        return true;
    }
    if (flag === "DropOneAsFreeMove") {
        if (!looseBehaviorPiece(b, "m38_briar_pearl") || b.attached.length === 0) {
            return false;
        }
        const carried = b.attached[0];
        if (!carried) {
            return false;
        }
        op({ op: "detach_object", id: carried.id });
        say("DropOneAsFreeMove: " + carried.name + " is set down without an extra turn.");
        return true;
    }
    if (flag === "Stalker") {
        const piece = looseBehaviorPiece(b, "m38_mossback_otter");
        if (!piece) {
            return false;
        }
        const direction = directionFromTo(piece.x, piece.y, b.party.x, b.party.y);
        op({ op: "move_object", object: piece.id, direction, steps: "1", check_collision: true });
        say("Stalker: " + piece.name + " pads " + direction + " toward the Wayfinder.");
        return true;
    }
    if (flag === "RandomMove") {
        const piece = looseBehaviorPiece(b, "m38_dusk_hare");
        if (!piece) {
            return false;
        }
        const directions: Array<"north" | "east" | "south" | "west"> = ["north", "east", "south", "west"];
        const direction = directions[Math.floor((b.turns + piece.x * 3 + piece.y * 5) % 4)]!;
        op({ op: "move_object", object: piece.id, direction, steps: "1", check_collision: true });
        say("RandomMove: " + piece.name + " wanders " + direction + ".");
        return true;
    }
    if (flag === "PredictableMove") {
        const piece = looseBehaviorPiece(b, "m38_copper_squirrel");
        if (!piece) {
            return false;
        }
        const step = Number(piece.state["step"] ?? 0);
        const directions: Array<"south" | "west" | "north" | "east"> = ["south", "west", "north", "east"];
        const direction = directions[step % 4]!;
        op({
            op: "set_object_state",
            object: piece.id,
            state: "step",
            value: String(step + 1)
        });
        op({ op: "move_object", object: piece.id, direction, steps: "1", check_collision: true });
        say("PredictableMove: " + piece.name + " takes its predictable " + direction + " step.");
        return true;
    }
    if (flag === "Pusher") {
        const piece = looseBehaviorPiece(b, "m38_reed_badger");
        const target = looseBehaviorPiece(b, "fallen_branch");
        if (!piece || !target) {
            return false;
        }
        const direction = directionAway(piece.x, piece.y, target.x, target.y);
        op({ op: "move_object", object: target.id, direction, steps: "1", check_collision: true });
        say("Pusher: " + piece.name + " shoves " + target.name + " " + direction + ".");
        return true;
    }
    if (flag === "SwapOnStalkerMove") {
        const piece = looseBehaviorPiece(b, "m38_dusk_owl");
        const target = looseBehaviorPiece(b, "flower");
        if (!piece || !target) {
            return false;
        }
        swapPieceCells(b, piece, target);
        say("SwapOnStalkerMove: " + piece.name + " swaps places with " + target.name + ".");
        return true;
    }
    if (flag === "SwapWhenPushed") {
        const piece = looseBehaviorPiece(b, "m38_briar_finch");
        const target = looseBehaviorPiece(b, "m38_frost_carter");
        if (!piece || !target) {
            return false;
        }
        swapPieceCells(b, piece, target);
        say("SwapWhenPushed: " + piece.name + " swaps places with " + target.name + ".");
        return true;
    }
    if (flag === "TeleportSelf") {
        const piece = looseBehaviorPiece(b, "m38_runed_mirror");
        if (!piece) {
            return false;
        }
        op({ op: "move_object", object: piece.id, at: [4, 15], check_collision: false });
        say("TeleportSelf: " + piece.name + " blinks to [4, 15].");
        return true;
    }
    if (flag === "FlyAndSnatch") {
        const piece = looseBehaviorPiece(b, "m38_hollow_thrush");
        const target = looseBehaviorPiece(b, "m38_silver_ring");
        if (!piece || !target) {
            return false;
        }
        const targetX = target.x;
        const targetY = target.y;
        op({ op: "destroy_object", id: target.id });
        op({ op: "move_object", object: piece.id, at: [targetX, targetY], check_collision: false });
        say("FlyAndSnatch: " + piece.name + " flies to " + target.name + " and snatches it.");
        return true;
    }
    if (flag === "GrabOne") {
        const piece = looseBehaviorPiece(b, "m38_frost_squirrel");
        const target = looseBehaviorPiece(b, "acorn");
        if (!piece || !target) {
            return false;
        }
        op({ op: "destroy_object", id: target.id });
        say("GrabOne: " + piece.name + " grabs one " + target.name + ".");
        return true;
    }
    return false;
}

command("behave", (words, _state) => {
    let args = words.map((word) => word.toLowerCase());
    if (args[0] === "behave") {
        args = args.slice(1);
    }
    const query = args.join(" ").trim();
    let selected: M39Behavior[];
    if (query.length === 0 || query === "all") {
        selected = M39_BEHAVIORS;
    } else {
        const family = M39_BEHAVIORS.filter((behavior) => behavior.family === query);
        if (family.length > 0) {
            selected = family;
        } else {
            const behavior = findBehavior(query);
            if (!behavior) {
                return "No Hearthwood behavior matches '" + query + "'.";
            }
            selected = [behavior];
        }
    }
    const b = slice("board");
    if (!b) {
        return "there is no board here.";
    }
    let ran = 0;
    for (const behavior of selected) {
        const mobility = ["MoveDrop", "Stalker", "RandomMove", "PredictableMove", "Pusher",
            "SwapOnStalkerMove", "SwapWhenPushed", "TeleportSelf", "FlyAndSnatch",
            "GrabOne", "DropOneAsFreeMove"];
        if (mobility.indexOf(behavior.flag) >= 0 && runMobilityBehavior(behavior.flag, b)) {
            ran += 1;
        }
    }
    if (ran === 0) {
        say("No implemented behavior could act here.");
    }
    return;
});
