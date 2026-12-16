# Seeded transcripts

The tests directory holds deterministic `tales play` scripts for the **Road We Took** cover.

## Working now

- `m1-clearing.script` — the static M1 preview room: movement through the Hearthwood clearing, the map, the journal, the Almanac, the Year/Reunited HUD, and inspecting the Lantern and Waystone prop sprites. Golden output lives in `tests/golden/`.

Run:

```bash
python3 tests/run_tests.py
python3 tests/run_tests.py --update   # only after reviewing intentional changes
```

## Blocked on upstream primitives

The distinctive M1 proof scripts wait on the Den tasks recorded in [docs/feedback.md](../docs/feedback.md):

| Proof | Waits on |
| --- | --- |
| Pick up all adjacent pieces, carry two steps (paying Wanderlight), throw on fixed sides, collide/land | Den **#11790** |
| Three connected pieces open a gate; separating them closes it; one group recipe merges | Den **#11792** |
| Move, pick-up, throw, use, interaction, and custom command each consume one turn; refusals do not | Den **#11791** |

Add those scripts here, one mechanic per file, with their goldens once the primitives land. Do not replace them with campaign TypeScript workarounds.
