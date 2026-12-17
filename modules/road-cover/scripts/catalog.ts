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
            + String(M38_OBJECT_FAMILIES.length) + " families.");
        for (const family of M38_OBJECT_FAMILIES) {
            const count = M38_OBJECTS.filter((entry) => entry.family === family).length;
            say(family + ": " + String(count));
        }
        say("Use catalog objects <family> or catalog object <name-or-id>.");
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
    return "catalog [objects [family] | object <name-or-id>]";
});
