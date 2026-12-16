# tales-puzzler — Road We Took

**Road We Took** is a faithful mechanical cover of Spry Fox's **Road Not Taken** (2014), built as a modular [Rusty Tales](https://github.com/FuzzySlipper/rusty-tales) game with original writing, art, audio, and interface.

It is a *cover* in the musical sense: we learn the tune and lyrics—the career loop, turn/energy economy, grab-and-throw puzzle board, groups and locks, reactive creatures, procedural forest, shrine, town/house meta—and perform them in our own voice. It is not a mod, an asset rip, or a data dump.

The cover exists to do three things:

1. Prove that Rusty Tales can express every load-bearing Road Not Taken mechanic using data and bounded scripts—promoting missing generic primitives upstream instead of hiding them in campaign code.
2. Provide clean native rules/art/campaign module sources that a downstream RPG spin can require, patch, or fork.
3. Be a warm, playable 15-year forest fable in its own right.

## Status

**Planning and workspace scaffold.** This repository currently contains the paired workspace manifest, the adaptation plan, and the art direction. The three game modules have not been scaffolded yet; the plan defines their first vertical slice and the upstream Rusty Tales gaps it expects to expose.

- [Adaptation plan](docs/road-we-took-plan.md) — the tune, the three-module split, Rusty Tales fit, candidate upstream tasks, milestones, and verification.
- [Art & audio direction](docs/art-direction.md) — the original **Hearthwood Storybook** look and the Asset Studio pipeline.
- [Provenance](PROVENANCE.md) — attribution, licensing, and the no-copied-material boundary.
- [Agent guidance](AGENTS.md) — rules for working in this workspace.

## The planned module stack

| Module | Rusty Tales kind | Role |
| --- | --- | --- |
| `road-rules` | `ruleset` | Campaign-agnostic puzzle-survival mechanics: Wayfinder/Wanderlight, actions and turns, weather costs, grid-piece behaviors, grab/carry/throw traits, group recipes, locks, charms, resources. No story, maps, or art. |
| `road-art` | `assets` | Original Hearthwood Storybook tiles, figures, object sheets, HUD/skin, FX, and audio, plus ignored `source/` generators and style profile. |
| `road-cover` | `campaign` | The Road Not Taken-shaped campaign: 15-year loop, generated forest, town/house hub, lost folk and searchers, shrine, Almanac, NPCs, year handoff, and HUD. Requires `road-rules` + `road-art`. |

The plan recommends **systems parity first**: every mechanic and behavior class gets an exemplar and a test; content breadth (the reference's 218 object types, 91 recipes, 60 custom rooms, etc.) is a separate expansion track. That keeps the bones useful to the RPG spin before we recreate a whole game's worth of content.

## Repository map

```text
tales-puzzler/
  tales.json                     workspace manifest; pairs with rusty-tales be8c4141
  tales.mjs                      paired driver (node tales.mjs tales ... / dev)
  README.md, AGENTS.md, PROVENANCE.md, LICENSE
  docs/
    road-we-took-plan.md         adaptation plan and milestones
    art-direction.md             Hearthwood Storybook direction and asset plan
    feedback.md                  upstream gap ledger (filled as tasks are confirmed)
  modules/                       planned: road-rules/, road-art/, road-cover/
  local/                         git-ignored Road Not Taken reference copy; never shipped
```

`local/` contains the local reference copy of Road Not Taken and any raw extracts. It stays outside git and is never required to build, validate, or play this workspace. See [PROVENANCE.md](PROVENANCE.md).

## Working in the workspace

Requires the .NET 10 SDK, Node.js 20+, and the pinned `rusty-tales` pairing (the driver fetches it into `.tales/` on first use; for local iteration set `TALES_SOURCE=../rusty-tales`).

Once modules land:

```bash
node tales.mjs tales module validate modules/road-rules
node tales.mjs tales module validate modules/road-art
node tales.mjs tales module validate modules/road-cover
node tales.mjs tales workspace build .
node tales.mjs tales play --campaign modules/road-cover --seed 1 --script tests/smoke.script --fail-on-refusal
node tales.mjs dev
```

When the modules exist, add them to `tales.json` under `authoring.modules` with staging `.tales/staged` and exports `exports`.

## Attribution

*Road Not Taken* is a game by Spry Fox. We make no claim of ownership over its original designs, trademarks, art, text, or audio, and this project is not affiliated with or endorsed by Spry Fox. No original Road Not Taken files are distributed here; see [PROVENANCE.md](PROVENANCE.md) and [LICENSE](LICENSE).
