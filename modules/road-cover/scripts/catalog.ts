// M3.8 content catalog readouts. The heavy data lives in generated content_data.ts.

function catalogFamily(query: string): string | null {
    const key = query.trim().toLowerCase();
    if (!key) {
        return null;
    }
    for (const family of M38_OBJECT_FAMILIES) {
        if (family.toLowerCase() === key
            || family.toLowerCase().split("_").join(" ") === key
            || family.toLowerCase().indexOf(key) >= 0) {
            return family;
        }
    }
    return null;
}

command("catalog", (words, _state) => {
    let args = words.map((word) => word.toLowerCase());
    if (args[0] === "catalog") {
        args = args.slice(1);
    }
    if (args.length === 0) {
        say("Catalog — " + String(M38_OBJECTS.length) + " Hearthwood object types across "
            + String(M38_OBJECT_FAMILIES.length) + " families, and "
            + String(M38_FORMULAS.length) + " formula classes.");
        for (const family of M38_OBJECT_FAMILIES) {
            const count = M38_OBJECTS.filter((entry) => entry.family === family).length;
            say(family + ": " + String(count));
        }
        say("Use catalog objects <family> or catalog object <name-or-id>.");
        say("Use catalog formulas [class] or catalog formula <name-or-id>.");
        return;
    }
    if (args[0] === "objects") {
        const query = args.slice(1).join(" ");
        const family = catalogFamily(query);
        if (query && !family) {
            return "No catalog family matched '" + query + "'. Try catalog for the family list.";
        }
        const entries = family
            ? M38_OBJECTS.filter((entry) => entry.family === family)
            : M38_OBJECTS;
        say("Catalog objects — " + (family ?? "all") + " (" + String(entries.length) + ").");
        for (const entry of entries) {
            say(entry.name + " [" + entry.id + "] — " + entry.family
                + (entry.secret ? " · secret" : "")
                + (entry.placeholder ? " · placeholder" : ""));
        }
        return;
    }
    if (args[0] === "object" && args.length > 1) {
        const query = args.slice(1).join(" ");
        const lower = query.toLowerCase();
        const entry = M38_OBJECTS.find((candidate) =>
            candidate.id.toLowerCase() === lower || candidate.name.toLowerCase() === lower)
            ?? M38_OBJECTS.find((candidate) =>
                candidate.id.toLowerCase().indexOf(lower) >= 0 || candidate.name.toLowerCase().indexOf(lower) >= 0);
        if (!entry) {
            return "No catalog object matched '" + query + "'.";
        }
        say("Object — " + entry.name + " [" + entry.id + "]");
        say(entry.family + (entry.secret ? " · secret" : "") + (entry.placeholder ? " · placeholder" : "")
            + " · " + entry.artSource + " art: " + entry.sprite);
        say(entry.description);
        say("Tags: " + (entry.tags.length > 0 ? entry.tags.join(", ") : "none")
            + " · blocking " + String(entry.blocking) + " · movable " + String(entry.movable));
        say("Spawn: " + (entry.spawn.placements.length > 0 ? entry.spawn.placements.join("/") : "none")
            + (entry.spawn.terrains.length > 0 ? " in " + entry.spawn.terrains.join(", ") : "")
            + " · years " + String(entry.spawn.minYear) + "-" + String(entry.spawn.maxYear)
            + " · weight " + String(entry.spawn.weight)
            + " · region cap " + String(entry.spawn.maxPerRegion)
            + " · footprint " + String(entry.spawn.footprint[0]) + "x" + String(entry.spawn.footprint[1]));
        return;
    }
    if (args[0] === "formulas") {
        const query = args.slice(1).join(" ").toLowerCase();
        const classQuery = query.split(" ").join("_");
        const entries = query
            ? M38_FORMULAS.filter((formula) =>
                formula.class.toLowerCase() === classQuery
                || formula.name.toLowerCase().indexOf(query) >= 0
                || formula.id.toLowerCase() === query)
            : M38_FORMULAS;
        if (entries.length === 0) {
            return "No catalog formula class or formula matched '" + query + "'.";
        }
        say("Catalog formulas — " + (query || "all") + " (" + String(entries.length) + ").");
        for (const formula of entries) {
            const product = M38_OBJECT_INDEX[formula.product];
            say(formula.name + " [" + formula.id + "] — " + formula.class
                + " · " + String(formula.ingredientCount) + " ingredient(s)"
                + (formula.priority ? " · priority" : "")
                + (formula.multiCell ? " · multi-cell" : "")
                + " → " + (product ? product.name : formula.product));
        }
        return;
    }
    if (args[0] === "formula" && args.length > 1) {
        const query = args.slice(1).join(" ");
        const lower = query.toLowerCase();
        const formula = M38_FORMULAS.find((candidate) =>
            candidate.id.toLowerCase() === lower || candidate.name.toLowerCase() === lower)
            ?? M38_FORMULAS.find((candidate) =>
                candidate.id.toLowerCase().indexOf(lower) >= 0 || candidate.name.toLowerCase().indexOf(lower) >= 0);
        if (!formula) {
            return "No catalog formula matched '" + query + "'.";
        }
        const product = M38_OBJECT_INDEX[formula.product];
        say("Formula — " + formula.name + " [" + formula.id + "]");
        say("Product: " + (product ? product.name + " [" + product.id + "]" : formula.product)
            + " · class " + formula.class + " · " + String(formula.ingredientCount) + " ingredient(s)"
            + (formula.priority ? " · priority" : "")
            + (formula.multiCell ? " · multi-cell" : ""));
        for (const ingredient of formula.ingredients) {
            const entry = M38_OBJECT_INDEX[ingredient.kind];
            say("  " + (entry ? entry.name : ingredient.kind) + " [" + ingredient.kind + "]"
                + " · " + String(ingredient.min) + "-" + String(ingredient.max)
                + (ingredient.catalyst ? " · catalyst" : "")
                + (ingredient.remote ? " · remote/non-touching" : ""));
        }
        say(formula.message);
        return;
    }
    return "catalog [objects [family] | object <name-or-id> | formulas [class] | formula <name-or-id>]";
});

command("formula-trial", (words, _state) => {
    // Hidden fixture: place the ingredients for a primary-multi-cell formula on
    // known free Clearing cells. The next exploration turn exercises the real
    // evaluator. It is deliberately limited to the four multi-cell exemplars.
    let args = words.map((word) => word.toLowerCase());
    if (args[0] === "formula-trial") {
        args = args.slice(1);
    }
    const query = args.join(" ").trim();
    if (!query) {
        return "formula-trial <formula-id>";
    }
    const formula = M38_FORMULAS.find((candidate) => candidate.id.toLowerCase() === query)
        ?? M38_FORMULAS.find((candidate) => candidate.name.toLowerCase() === query);
    if (!formula) {
        return "No catalog formula matched '" + query + "'.";
    }
    const primary = formula.ingredients[0];
    const product = M38_OBJECT_INDEX[formula.product];
    if (!primary || !product || !primary.kind.startsWith("m38_")) {
        return "formula-trial supports only the M3.8 multi-cell exemplars.";
    }
    const primaryEntry = M38_OBJECT_INDEX[primary.kind];
    if (!primaryEntry || primary.min !== 1 || primaryEntry.spawn.footprint === undefined) {
        return "formula-trial supports only formulas with a single primary object.";
    }
    if (primaryEntry.spawn.footprint[0] === 1 && primaryEntry.spawn.footprint[1] === 1) {
        return "formula-trial supports only multi-cell primary exemplars.";
    }
    let adjacent = 0;
    let remote = 0;
    for (let index = 1; index < formula.ingredients.length; index += 1) {
        const ingredient = formula.ingredients[index]!;
        if (ingredient.min < 1 || ingredient.min > 2) {
            return "formula-trial supports secondary counts from 1 to 2.";
        }
        if (ingredient.remote) {
            remote += ingredient.min;
        } else {
            adjacent += ingredient.min;
        }
    }
    if (adjacent > 2 || remote > 2) {
        return "formula-trial supports at most two adjacent and two remote secondary objects.";
    }
    const adjacentCells: Array<[number, number]> = [[4, 1], [4, 2]];
    const remoteCells: Array<[number, number]> = [[1, 1], [3, 1]];
    let adjacentUsed = 0;
    let remoteUsed = 0;
    const b = slice("board");
    if (!b) {
        return "there is no board here.";
    }
    op({
        op: "spawn_object",
        id: "trial_primary_" + formula.id,
        kind: primaryEntry.id,
        name: primaryEntry.name,
        at: [5, 1],
        footprint: primaryEntry.spawn.footprint,
        blocking: primaryEntry.blocking,
        movable: primaryEntry.movable,
        tags: primaryEntry.tags,
        sprite: primaryEntry.sprite
    });
    for (let index = 1; index < formula.ingredients.length; index += 1) {
        const ingredient = formula.ingredients[index]!;
        const entry = M38_OBJECT_INDEX[ingredient.kind];
        if (!entry) {
            return "formula ingredient is missing from the catalog.";
        }
        const slots = ingredient.remote ? remoteCells : adjacentCells;
        const used = ingredient.remote ? remoteUsed : adjacentUsed;
        for (let count = 0; count < ingredient.min; count += 1) {
            const at = slots[used + count];
            if (!at) {
                return "formula-trial has no free fixture cell for that secondary.";
            }
            op({
                op: "spawn_object",
                id: "trial_secondary_" + formula.id + "_" + String(index) + "_" + String(count),
                kind: entry.id,
                name: entry.name,
                at,
                blocking: entry.blocking,
                movable: entry.movable,
                tags: entry.tags,
                sprite: entry.sprite
            });
        }
        if (ingredient.remote) {
            remoteUsed += ingredient.min;
        } else {
            adjacentUsed += ingredient.min;
        }
    }
    say("Formula trial prepared: " + formula.id + " (" + formula.name + ").");
    return;
}, { hidden: true });

command("content-world", (_words, _state) => {
    op({
        op: "event",
        event: {
            kind: "teleport",
            generator: "road-cover:hearthwood_3x3",
            instance: "campaign.var.content_world_instance",
            params: { year: "campaign.var.year" },
            entry: "entry"
        }
    });
    return;
}, { hidden: true });
