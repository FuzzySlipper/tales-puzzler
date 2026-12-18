// Hearthwood formula engine. One board_groups query per turn feeds all 91
// data-first formulas. Legacy group recipes are formula_001..003.

function isClearingGateCell(area: string, x: number, y: number): boolean {
    if (area.indexOf("clearing") < 0) {
        return false;
    }
    return (x === 9 && y === 4) || (x === 8 && y === 4)
        || (x === 0 && y === 4) || (x === 1 && y === 4)
        || (x === 3 && y === 0) || (x === 3 && y === 1);
}

type FormulaObject = BoardSlice["objects"][number];

function formulaTouchesGroup(object: FormulaObject, group: BoardGroupInfo): boolean {
    for (const cell of group.cells) {
        for (let x = object.x; x < object.x + object.width; x += 1) {
            for (let y = object.y; y < object.y + object.height; y += 1) {
                if (Math.abs(x - cell.x) + Math.abs(y - cell.y) === 1) {
                    return true;
                }
            }
        }
    }
    return false;
}

function applyFormulas(state: State): boolean {
    const b = slice("board");
    if (!b) {
        return true;
    }
    const groups = board_groups("", 1);
    const groupsByKind: Record<string, BoardGroupInfo[]> = {};
    for (const group of groups) {
        const list = groupsByKind[group.key] ?? [];
        list.push(group);
        groupsByKind[group.key] = list;
    }
    const objectsByKind: Record<string, FormulaObject[]> = {};
    for (const object of b.objects) {
        if (object.attached) {
            continue;
        }
        const list = objectsByKind[object.kind] ?? [];
        list.push(object);
        objectsByKind[object.kind] = list;
    }

    const claimed: Record<string, boolean> = {};
    let crafted = Number(state.crafted_total);
    for (const formula of M38_FORMULAS) {
        const primary = formula.ingredients[0];
        if (!primary || primary.catalyst || primary.remote) {
            continue;
        }
        const candidates = groupsByKind[primary.kind] ?? [];
        for (const group of candidates) {
            if (group.count < primary.min || group.count > primary.max) {
                continue;
            }
            let alreadyClaimed = false;
            for (const id of group.ids) {
                if (claimed[id]) {
                    alreadyClaimed = true;
                    break;
                }
            }
            if (alreadyClaimed) {
                continue;
            }
            let anchor = group.cells[0];
            if (!anchor) {
                return false;
            }
            if (b.area.indexOf("deep_forest") >= 0) {
                const partyRx = Math.floor(b.party.x / 9);
                const partyRy = Math.floor(b.party.y / 7);
                const anchorRx = Math.floor(anchor.x / 9);
                const anchorRy = Math.floor(anchor.y / 7);
                if (anchorRx !== partyRx || anchorRy !== partyRy) {
                    continue;
                }
            }
            const consume: string[] = group.ids.slice(0, primary.min);
            let valid = true;
            for (let index = 1; index < formula.ingredients.length; index += 1) {
                const ingredient = formula.ingredients[index]!;
                const all = objectsByKind[ingredient.kind] ?? [];
                const matching: FormulaObject[] = [];
                for (const object of all) {
                    if (claimed[object.id]) {
                        continue;
                    }
                    if (ingredient.catalyst && !ingredient.remote) {
                        if (formulaTouchesGroup(object, group)) {
                            matching.push(object);
                        }
                    } else if (ingredient.remote) {
                        matching.push(object);
                    } else {
                        if (formulaTouchesGroup(object, group)) {
                            matching.push(object);
                        }
                    }
                }
                if (matching.length < ingredient.min || matching.length > ingredient.max) {
                    valid = false;
                    break;
                }
                if (!ingredient.catalyst) {
                    for (const object of matching.slice(0, ingredient.min)) {
                        consume.push(object.id);
                    }
                }
            }
            if (!valid) {
                continue;
            }
            const product = M38_OBJECT_INDEX[formula.product];
            if (!product) {
                continue;
            }
            let spawnBlocking = product.blocking;
            if (spawnBlocking && isClearingGateCell(b.area, anchor.x, anchor.y)) {
                const safe = group.cells.find((cell) => !isClearingGateCell(b.area, cell.x, cell.y));
                if (safe) {
                    anchor = safe;
                } else {
                    spawnBlocking = false;
                }
            }
            for (const id of consume) {
                if (claimed[id]) {
                    valid = false;
                    break;
                }
                claimed[id] = true;
                op({ op: "destroy_object", id });
            }
            if (!valid) {
                continue;
            }
            crafted += 1;
            let next = crafted;
            if (formula.counter) {
                next = Number(state[formula.counter]) + 1;
            }
            op({
                op: "spawn_object",
                id: formula.product + "_" + String(next),
                kind: product.id,
                name: product.name,
                at: [anchor.x, anchor.y],
                blocking: spawnBlocking,
                movable: product.movable,
                tags: product.tags,
                sprite: product.sprite
            });
            if (formula.counter) {
                set(formula.counter, next);
            }
            if (formula.uiField) {
                set(formula.uiField, next);
            }
            if (formula.campaignVariable) {
                op({
                    op: "set_variable",
                    variable: formula.campaignVariable,
                    value: next
                });
            }
            say(formula.message);
            break;
        }
    }
    if (crafted !== Number(state.crafted_total)) {
        set("crafted_total", crafted);
    }
    return true;
}
