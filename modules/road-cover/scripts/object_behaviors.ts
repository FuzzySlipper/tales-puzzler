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
