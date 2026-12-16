# tales-puzzler — Road We Took

**Road We Took** is a faithful mechanical cover of Spry Fox's **Road Not Taken** (2014), built as a modular [Rusty Tales](https://github.com/FuzzySlipper/rusty-tales) game with original writing, art, audio, and interface.

It is a *cover* in the musical sense: we learn the tune and lyrics—the career loop, turn/energy economy, grab-and-throw puzzle board, groups and locks, reactive creatures, procedural forest, shrine, town/house meta—and perform them in our own voice. It is not a mod, an asset rip, or a data dump.

The cover exists to do three things:

1. Prove that Rusty Tales can express every load-bearing Road Not Taken mechanic using data and bounded scripts—promoting missing generic primitives upstream instead of hiding them in campaign code.
2. Provide clean native rules/art/campaign module sources that a downstream RPG spin can require, patch, or fork.
3. Be a warm, playable 15-year forest fable in its own right.

## Status

**M1 is playable; M2 has its generated forest.** The three modules validate and build. **One Clearing** is a real board loop:

- `lift` picks up every adjacent liftable piece; `fling` keeps each piece on the side it was lifted from and slides it until wall, edge, or blocker.
- Cold Snap charges one Wanderlight per step, and carrying adds another through a `road-rules:laden` condition.
- Three connected acorns trigger a group recipe and become a sapling. Two connected acorns open the Old Gate; separating the group closes it (`tests/m1-gate-refusal.script`).
- A lost neighbour carried next to a searcher is reunited, raising the HUD count. When both goals are met, `year-end` closes the year with a summary.
- Movement, lifting, flinging, refusals and the year-end action are all driven by the landed per-action turn clock and `turn.after` hook.

The P0 Hearthwood art is generated from its own source scripts and wired into the preview: tileset, Wayfinder class figure, per-character `directional_stills` sheets, distinct prop sprites, Hearthwood skin and the Weather/Reunited/Turns HUD.

**M2 in progress:** path east from One Clearing into the generated **Deep Forest**. Every seed makes a 3×2 grid of six rooms with one locked room behind a three-flower group, at least three flowers reachable before the lock across two rooms, four lost folk, two searchers, a shrine, berry bushes, saplings, boulders, lanterns, and shy Mossling actors whose `actor.turn` behavior uses the landed actor hooks. The exit feature returns to the clearing.

Six seeded golden transcripts, a mid-room save/load check, and an eight-seed generator check pass under `bash scripts/check.sh`. All five upstream tasks are now landed and adapted; see [docs/feedback.md](docs/feedback.md). M2 still needs its remaining year content: more group recipes and behaviors, shrine use, Almanac entries, one charm, the hub, and the full-year script.

![Hearthwood Storybook P0 style board](modules/road-art/source/generated/road_p0_style_board.png)

- [Adaptation plan](docs/road-we-took-plan.md) — the tune, the three-module split, Rusty Tales fit, candidate upstream tasks, milestones, and verification.
- [Art & audio direction](docs/art-direction.md) — the original **Hearthwood Storybook** look and the Asset Studio pipeline.
- [Provenance](PROVENANCE.md) — attribution, licensing, and the no-copied-material boundary.
- [Agent guidance](AGENTS.md) — rules for working in this workspace.

## The module stack

| Module | Rusty Tales kind | Role |
| --- | --- | --- |
| `road-rules` | `ruleset` | Campaign-agnostic puzzle-survival mechanics: Wayfinder/Wanderlight, actions and turns, weather costs, grid-piece behaviors, grab/carry/throw traits, group recipes, locks, charms, resources. No story, maps, or art. Currently owns the Wayfinder/Wanderlight core and the Cold Snap / Laden step conditions. |
| `road-art` | `assets` | Original Hearthwood Storybook tiles, figures, object sheets, HUD/skin, FX, and audio, plus ignored `source/` generators and style profile. P0 currently ships the tile/prop/figure sheets, per-character stills, individual prop sprites, the Hearthwood skin, the Wanderlight icon, and the style board. |
| `road-cover` | `campaign` | The Road Not Taken-shaped campaign: 15-year loop, generated forest, town/house hub, lost folk and searchers, shrine, Almanac, NPCs, year handoff, and HUD. Requires `road-rules` + `road-art`. Currently contains the One Clearing board loop, the generated Deep Forest, and the bounded campaign script. |

The plan recommends **systems parity first**: every mechanic and behavior class gets an exemplar and a test; content breadth (the reference's 218 object types, 91 recipes, 60 custom rooms, etc.) is a separate expansion track. That keeps the bones useful to the RPG spin before we recreate a whole game's worth of content.

## Repository map

```text
tales-puzzler/
  tales.json                     workspace manifest; pairs with rusty-tales 37428c6
  tales.mjs                      paired driver (node tales.mjs tales ... / dev)
  asset-studio.json              Asset Studio project, mounts, palette/style, catalog
  README.md, AGENTS.md, PROVENANCE.md, LICENSE
  docs/
    road-we-took-plan.md         adaptation plan and milestones
    art-direction.md             Hearthwood Storybook direction and asset plan
    feedback.md                  upstream gap ledger (filled as tasks are confirmed)
  modules/
    road-rules/                  Wayfinder/Wanderlight core, cold/laden conditions
    road-art/                    P0 tiles/props/figures, generator, style, proof board
    road-cover/                  One Clearing, generated Deep Forest, board script, HUD/skin
  tests/                         golden transcripts + save/load + generator checks
  scripts/check.sh               validate, build, run transcripts + save/load + generation
  local/                         git-ignored Road Not Taken reference copy; never shipped
```

`local/` contains the local reference copy of Road Not Taken and any raw extracts. It stays outside git and is never required to build, validate, or play this workspace. See [PROVENANCE.md](PROVENANCE.md).

## Working in the workspace

Requires the .NET 10 SDK, Node.js 20+, and the pinned `rusty-tales` pairing (the driver fetches it into `.tales/` on first use; for local iteration set `TALES_SOURCE=../rusty-tales`).

Run the whole check locally:

```bash
bash scripts/check.sh

# or step by step
node tales.mjs tales module validate modules/road-cover --modules modules
node tales.mjs tales workspace build .
node tales.mjs tales play --campaign modules/road-cover --modules modules \
  --seed 1 --script tests/m1-clearing.script --fail-on-refusal
```

The three modules are listed in `tales.json` under `authoring.modules` with staging `.tales/staged` and exports `exports`. See [tests/README.md](tests/README.md) for what each M1 proof script covers and where the remaining upstream gap (E) is tracked.

## Attribution

*Road Not Taken* is a game by Spry Fox. We make no claim of ownership over its original designs, trademarks, art, text, or audio, and this project is not affiliated with or endorsed by Spry Fox. No original Road Not Taken files are distributed here; see [PROVENANCE.md](PROVENANCE.md) and [LICENSE](LICENSE).
