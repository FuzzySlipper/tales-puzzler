// Mossling actor turn behavior.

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

