// Mossling actor turn behavior.

function isDeepForestArea(area: string): boolean {
    return area.indexOf("deep_forest") >= 0;
}

function deepForestRoomKey(x: number, y: number): number {
    return Math.floor(x / 9) * 10 + Math.floor(y / 7);
}

function canActorStep(b: BoardSlice, actorId: string, tx: number, ty: number): boolean {
    if (tx <= 0 || ty <= 0 || tx >= b.width - 1 || ty >= b.height - 1) {
        return false;
    }
    if (isDeepForestArea(b.area) && (tx % 9 === 0 || ty % 7 === 0)) {
        return false;
    }
    if (tx === b.party.x && ty === b.party.y) {
        return false;
    }
    for (const actor of b.actors) {
        if (actor.id !== actorId && actor.x === tx && actor.y === ty) {
            return false;
        }
    }
    for (const piece of b.objects) {
        if (!piece.blocking) {
            continue;
        }
        if (tx >= piece.x && tx < piece.x + piece.width && ty >= piece.y && ty < piece.y + piece.height) {
            return false;
        }
    }
    return true;
}

function stepDirectionDelta(direction: "north" | "east" | "south" | "west"): [number, number] {
    if (direction === "north") return [0, -1];
    if (direction === "east") return [1, 0];
    if (direction === "south") return [0, 1];
    return [-1, 0];
}

function pickOpenDirection(
    b: BoardSlice,
    actorId: string,
    x: number,
    y: number,
    candidates: readonly ("north" | "east" | "south" | "west")[]
): "north" | "east" | "south" | "west" | null {
    for (const direction of candidates) {
        const [dx, dy] = stepDirectionDelta(direction);
        if (canActorStep(b, actorId, x + dx, y + dy)) {
            return direction;
        }
    }
    return null;
}

on("actor.turn", (event, _state) => {
    const b = slice("board");
    if (!b) {
        return;
    }
    if (event.state === "forager") {
        const deepForest = isDeepForestArea(b.area);
        const actorRoom = deepForestRoomKey(event.x, event.y);
        let nearestX = 0;
        let nearestY = 0;
        let best = 999;
        for (const piece of b.objects) {
            if (piece.kind !== "fallen_branch" || piece.attached) {
                continue;
            }
            if (deepForest && deepForestRoomKey(piece.x, piece.y) !== actorRoom) {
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
        const candidates: ("north" | "east" | "south" | "west")[] = [];
        if (Math.abs(dx) >= Math.abs(dy)) {
            if (dx !== 0) candidates.push(dx > 0 ? "east" : "west");
            if (dy !== 0) candidates.push(dy > 0 ? "south" : "north");
        } else {
            if (dy !== 0) candidates.push(dy > 0 ? "south" : "north");
            if (dx !== 0) candidates.push(dx > 0 ? "east" : "west");
        }
        const direction = pickOpenDirection(b, event.actor, event.x, event.y, candidates);
        if (direction) {
            op({ op: "move_actor", actor: event.actor, direction, steps: 1 });
        }
        return;
    }
    // Shy mosslings hop away when the Wayfinder comes close. Pre-check open
    // neighbors so cornered actors never emit noisy move_actor refusal logs.
    if (event.state === "shy" && event.distance > 0 && event.distance <= 2) {
        const dx = event.x - b.party.x;
        const dy = event.y - b.party.y;
        const candidates: ("north" | "east" | "south" | "west")[] = [];
        if (Math.abs(dx) >= Math.abs(dy)) {
            if (dx !== 0) candidates.push(dx > 0 ? "east" : "west");
            if (dy !== 0) candidates.push(dy > 0 ? "south" : "north");
            candidates.push(dy >= 0 ? "south" : "north");
            candidates.push(dy >= 0 ? "north" : "south");
        } else {
            if (dy !== 0) candidates.push(dy > 0 ? "south" : "north");
            if (dx !== 0) candidates.push(dx > 0 ? "east" : "west");
            candidates.push(dx >= 0 ? "east" : "west");
            candidates.push(dx >= 0 ? "west" : "east");
        }
        const open = pickOpenDirection(b, event.actor, event.x, event.y, candidates);
        if (open) {
            op({ op: "move_actor", actor: event.actor, direction: open, steps: 1 });
        }
    }
});
