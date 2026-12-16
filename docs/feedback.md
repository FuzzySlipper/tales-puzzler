# Upstream feedback & gaps

This ledger records Rusty Tales primitives that **Road We Took** needs, the Den task that tracks each one, and the landing commit once it is available. The five candidates below were confirmed against `rusty-tales` at `be8c4141` and filed in Den project `rusty-tales` (`rusty-goldbox`) on 2026-12-15:

| Candidate | Blocker | Task | Landed | Adapted |
| --- | --- | --- | --- | --- |
| A | Grid occupants: move, carry, throw, collide, persist, render | Den **#11790** | — | — |
| B | Connected-group predicates, group recipes, group-gated passability | Den **#11792** (depends on #11790) | — | — |
| C | Per-action exploration turn clock and hook | Den **#11791** | — | — |
| D | Turn-based exploration actor behaviors | Den **#11793** (depends on #11790, #11791) | — | — |
| E | Seeded object placement, budgets, and lock/key world generation | Den **#11794** (depends on #11790, #11792) | — | — |

Task A and task C are the first upstream dependencies for the M1 proof; B unlocks grouping and locks. Add the landing commit and the module-side adaptation here when each lands, and re-pin `tales.json`.
