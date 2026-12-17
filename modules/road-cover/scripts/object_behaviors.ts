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
}, { hidden: true });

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
}, { hidden: true });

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
}, { hidden: true });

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


function behaviorSpec(flag: string): M39Behavior | null {
    return M39_BEHAVIORS.find((behavior) => behavior.flag === flag) ?? null;
}

function freeNeighborCell(b: BoardSlice, piece: BoardPiece): [number, number] | null {
    const offsets = [[0, -1], [1, 0], [0, 1], [-1, 0]];
    for (const offset of offsets) {
        const x = piece.x + offset[0]!;
        const y = piece.y + offset[1]!;
        if (x < 1 || y < 1 || x > b.width - 2 || y > b.height - 2) {
            continue;
        }
        if (b.party.x === x && b.party.y === y) {
            continue;
        }
        if (b.objects.some((other) => other.x === x && other.y === y)) {
            continue;
        }
        return [x, y];
    }
    return null;
}

function spawnBehaviorObject(kind: string, at: [number, number], suffix: string): boolean {
    const entry = M38_OBJECT_INDEX[kind];
    if (!entry) {
        return false;
    }
    op({
        op: "spawn_object",
        id: entry.id + "_behavior_" + suffix,
        kind: entry.id,
        name: entry.name,
        at,
        blocking: entry.blocking,
        movable: entry.movable,
        tags: entry.tags,
        sprite: entry.sprite,
        force: true
    });
    return true;
}

function mutateBehaviorPiece(piece: BoardPiece, targetKind: string): boolean {
    const target = M38_OBJECT_INDEX[targetKind];
    if (!target) {
        return false;
    }
    op({
        op: "set_object_state",
        object: piece.id,
        kind: target.id,
        name: target.name,
        sprite: target.sprite,
        blocking: target.blocking,
        movable: target.movable
    });
    return true;
}

function runMutationBehavior(flag: string, b: BoardSlice, playerEnergy: { value: number; changed: boolean }): boolean {
    const spec = behaviorSpec(flag);
    if (!spec) {
        return false;
    }
    if (flag === "MutateIf") {
        const piece = looseBehaviorPiece(b, spec.exemplar);
        if (!piece) {
            return false;
        }
        if (spec.condition === "party_moved" && b.turns < 2) {
            return false;
        }
        if (!mutateBehaviorPiece(piece, spec.target)) {
            return false;
        }
        say("MutateIf: " + piece.name + " becomes " + (M38_OBJECT_INDEX[spec.target]?.name ?? spec.target)
            + " after the party's move.");
        return true;
    }
    if (flag === "MutateWhenPushed") {
        const piece = looseBehaviorPiece(b, spec.exemplar);
        if (!piece) {
            return false;
        }
        const cell = freeNeighborCell(b, piece);
        if (!cell) {
            return false;
        }
        const direction = directionFromTo(piece.x, piece.y, cell[0], cell[1]);
        op({ op: "move_object", object: piece.id, direction, steps: "1", check_collision: true });
        if (!mutateBehaviorPiece(piece, spec.target)) {
            return false;
        }
        say("MutateWhenPushed: " + piece.name + " is shoved " + direction + " and becomes "
            + (M38_OBJECT_INDEX[spec.target]?.name ?? spec.target) + ".");
        return true;
    }
    if (flag === "MutateAfter") {
        const piece = looseBehaviorPiece(b, spec.exemplar);
        if (!piece) {
            return false;
        }
        const count = Number(piece.state["pulse"] ?? 0) + 1;
        const amount = spec.amount > 0 ? spec.amount : 1;
        if (count >= amount) {
            if (!mutateBehaviorPiece(piece, spec.target)) {
                return false;
            }
            say("MutateAfter: " + piece.name + " becomes " + (M38_OBJECT_INDEX[spec.target]?.name ?? spec.target)
                + " after " + String(amount) + " pulse(s).");
        } else {
            op({ op: "set_object_state", object: piece.id, state: "pulse", value: String(count) });
            say("MutateAfter: " + piece.name + " holds its shape (" + String(count) + "/" + String(amount) + ").");
        }
        return true;
    }
    if (flag === "EatAndPoop") {
        const piece = looseBehaviorPiece(b, spec.exemplar);
        const food = looseBehaviorPiece(b, spec.target);
        if (!piece || !food) {
            return false;
        }
        const at: [number, number] = [food.x, food.y];
        op({ op: "destroy_object", id: food.id });
        if (!spawnBehaviorObject(spec.product, at, piece.id)) {
            return false;
        }
        say("EatAndPoop: " + piece.name + " eats " + food.name + " and leaves "
            + (M38_OBJECT_INDEX[spec.product]?.name ?? spec.product) + ".");
        return true;
    }
    if (flag === "Potion") {
        const piece = looseBehaviorPiece(b, spec.exemplar);
        if (!piece) {
            return false;
        }
        playerEnergy.value = Math.min(400, playerEnergy.value + spec.amount);
        playerEnergy.changed = true;
        op({ op: "destroy_object", id: piece.id });
        say("Potion: " + piece.name + " restores " + String(spec.amount) + " Wanderlight.");
        return true;
    }
    if (flag === "Charge") {
        const piece = looseBehaviorPiece(b, spec.exemplar);
        if (!piece) {
            return false;
        }
        op({ op: "set_object_state", object: piece.id, state: "charged", value: "1" });
        say("Charge: " + piece.name + " holds a " + String(spec.amount) + "-point carried-step charge.");
        return true;
    }
    if (flag === "Web") {
        const piece = looseBehaviorPiece(b, spec.exemplar);
        if (!piece) {
            return false;
        }
        const cell = freeNeighborCell(b, piece);
        if (!cell) {
            return false;
        }
        if (!spawnBehaviorObject(spec.product, cell, piece.id)) {
            return false;
        }
        say("Web: " + piece.name + " spins a web into [" + String(cell[0]) + ", " + String(cell[1]) + "].");
        return true;
    }
    if (flag === "WalkOnWeb") {
        const piece = looseBehaviorPiece(b, spec.exemplar);
        const web = looseBehaviorPiece(b, spec.target);
        if (!piece || !web) {
            return false;
        }
        const webX = web.x;
        const webY = web.y;
        op({ op: "destroy_object", id: web.id });
        op({ op: "move_object", object: piece.id, at: [webX, webY], check_collision: false });
        playerEnergy.value = Math.max(0, playerEnergy.value - spec.amount);
        playerEnergy.changed = true;
        say("WalkOnWeb: " + piece.name + " steps onto the web at [" + String(webX) + ", " + String(webY)
            + "] and spends " + String(spec.amount) + " Wanderlight.");
        return true;
    }
    if (flag === "Ice") {
        const piece = looseBehaviorPiece(b, spec.exemplar);
        if (!piece) {
            return false;
        }
        const cell = freeNeighborCell(b, piece);
        if (!cell) {
            return false;
        }
        if (!spawnBehaviorObject(spec.product, cell, piece.id)) {
            return false;
        }
        say("Ice: " + piece.name + " leaves a cold token at [" + String(cell[0]) + ", " + String(cell[1]) + "].");
        return true;
    }
    return false;
}


function runTownBehavior(flag: string, b: BoardSlice, playerEnergy: { value: number; changed: boolean }, state: State): boolean {
    const spec = behaviorSpec(flag);
    if (!spec) {
        return false;
    }
    const piece = looseBehaviorPiece(b, spec.exemplar);
    if (!piece) {
        return false;
    }
    if (flag === "NPC") {
        const line = "The lane remembers every kind footstep.";
        op({ op: "set_object_state", object: piece.id, state: "greeted", value: "1" });
        op({ op: "record_history", category: "town", title: piece.name, text: line });
        say("NPC: " + piece.name + " says, '" + line + "'");
        return true;
    }
    if (flag === "Mayor") {
        op({
            op: "apply",
            do: {
                op: "give_currency",
                currency: "road-rules:hearth_mark",
                amount: String(spec.amount > 0 ? spec.amount : 1),
                to: "self"
            }
        });
        say("Mayor: " + piece.name + " leaves " + String(spec.amount > 0 ? spec.amount : 1) + " Hearth Mark on the green.");
        return true;
    }
    if (flag === "Doctor") {
        playerEnergy.value = Math.min(400, playerEnergy.value + spec.amount);
        playerEnergy.changed = true;
        say("Doctor: " + piece.name + " restores " + String(spec.amount) + " Wanderlight.");
        return true;
    }
    if (flag === "Rescue") {
        const lost = looseBehaviorPiece(b, spec.target);
        if (!lost) {
            return false;
        }
        op({ op: "destroy_object", id: lost.id });
        const next = Number(state.reunited) + 1;
        set("reunited", next);
        set("ui_reunited", next);
        op({ op: "set_variable", variable: "road-cover:reunited", value: next });
        playerEnergy.value = Math.min(400, playerEnergy.value + 15);
        playerEnergy.changed = true;
        say("Rescue: " + piece.name + " brings " + lost.name + " home. Reunited: " + String(next) + ".");
        return true;
    }
    if (flag === "Grave") {
        const line = "He walked the lane by lantern light.";
        op({ op: "set_object_state", object: piece.id, state: "read", value: "1" });
        op({ op: "record_history", category: "grave", title: piece.name, text: line });
        say("Grave: " + piece.name + "'s marker reads: '" + line + "'");
        return true;
    }
    if (flag === "NPCGrave") {
        const line = "She shaped the green from clay and patience.";
        op({ op: "set_object_state", object: piece.id, state: "read", value: "1" });
        op({ op: "record_history", category: "grave", title: piece.name, text: line });
        say("NPCGrave: " + piece.name + "'s marker reads: '" + line + "'");
        return true;
    }
    if (flag === "ViewCredits") {
        const line = "The Hearthwood remembers the road and the hands that kept it.";
        op({ op: "set_object_state", object: piece.id, state: "read", value: "1" });
        op({ op: "record_history", category: "credits", title: piece.name, text: line });
        say("ViewCredits: " + piece.name + " turns the Almanac to its closing page.");
        return true;
    }
    if (flag === "ChatterOnEnter") {
        if (piece.state["greeted"]) {
            return false;
        }
        op({ op: "set_object_state", object: piece.id, state: "greeted", value: "1" });
        say("ChatterOnEnter: " + piece.name + " calls, 'Lamp lit, kettle warm, road open!'");
        return true;
    }
    if (flag === "KidAnimation") {
        op({ op: "set_object_state", object: piece.id, state: "anim", value: "hop" });
        say("KidAnimation: " + piece.name + " hops twice and spins a bright thread.");
        return true;
    }
    return false;
}

function chatterOnEnter(): void {
    const b = slice("board");
    if (!b) {
        return;
    }
    const carter = b.objects.find((piece) => piece.kind === "m38_wandering_carter");
    if (!carter || carter.state["greeted"]) {
        return;
    }
    op({ op: "set_object_state", object: carter.id, state: "greeted", value: "1" });
    say("ChatterOnEnter: " + carter.name + " calls, 'Lamp lit, kettle warm, road open!'");
}

command("behave", (words, state) => {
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
    const playerEnergy = { value: wanderlightNow(), changed: false };
    for (const behavior of selected) {
        const mobility = ["MoveDrop", "Stalker", "RandomMove", "PredictableMove", "Pusher",
            "SwapOnStalkerMove", "SwapWhenPushed", "TeleportSelf", "FlyAndSnatch",
            "GrabOne", "DropOneAsFreeMove"];
        const mutation = ["MutateIf", "MutateWhenPushed", "MutateAfter", "EatAndPoop",
            "Potion", "Charge", "Web", "WalkOnWeb", "Ice"];
        const town = ["NPC", "Mayor", "Doctor", "Rescue", "Grave",
            "NPCGrave", "ViewCredits", "ChatterOnEnter", "KidAnimation"];
        if (mobility.indexOf(behavior.flag) >= 0) {
            if (runMobilityBehavior(behavior.flag, b)) {
                ran += 1;
            }
        } else if (mutation.indexOf(behavior.flag) >= 0) {
            if (runMutationBehavior(behavior.flag, b, playerEnergy)) {
                ran += 1;
            }
        } else if (town.indexOf(behavior.flag) >= 0) {
            if (runTownBehavior(behavior.flag, b, playerEnergy, state)) {
                ran += 1;
            }
        }
    }
    if (ran === 0) {
        say("No implemented behavior could act here.");
    }
    if (playerEnergy.changed) {
        setWanderlight(playerEnergy.value);
    }
    return;
});
