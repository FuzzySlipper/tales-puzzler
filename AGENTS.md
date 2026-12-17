---
title: Road We Took — Agent Guidance
type: guide
status: active
tags: [agents, workflow, rusty-tales, asset-studio, provenance]
summary: Boundaries, upstream-gap policy, IP hygiene, and validation workflow for the Road We Took cover workspace.
pinned: true
---

# Road We Took — agent guidance

Read [README.md](README.md) and [the adaptation plan](docs/road-we-took-plan.md) first.

## Non-negotiable boundaries

1. **Keep the three modules separate.** `road-rules` is campaign-free and art-free. `road-art` is presentation-only. `road-cover` owns the Road Not Taken-shaped campaign, story, maps, NPCs, and HUD panels. Never put Hearthwood names, quest flags, or area IDs in the ruleset.
2. **No copied Road Not Taken material.** `local/` is for calibration only and is git-ignored. Never commit the game binary, config JSON, extracted source, decompiled output, tables, art, audio, logo, or verbatim text. Authored/derived project files under `modules/` and `docs/` are tracked. Use the cover's own names (Wayfinder, Hearthwood, Wanderlight, Almanac) rather than RNT proper nouns in rules IDs.
3. **No RNT binary is required.** A fresh clone must validate and play without `local/`. Tests may not read the reference copy.
4. **No mouse-only play actions.** Every mechanic must be reachable from a text command in `tales play`, the in-game console, and `tales live`.
5. **No native C# module baking.** Data first, bounded TypeScript second, heavy/shared mechanisms promoted into `rusty-tales` C#. Do not modify `../rusty-tales` directly unless asked for cross-repo work.

## When Rusty Tales is missing a primitive

- A–E (#11790–#11794) have landed and are adapted (see [docs/feedback.md](docs/feedback.md)). The M1 clearing uses A–C; `forest_world` and the Mossling actors use D–E. A later gap, **#11802** (scripts and hooks dropped after runtime generation), landed in `5ca46115` and is adapted; `enter_forest` is generator-backed. The workspace is pinned to `acce7cf8`, which includes the #11802 fix, the #11808 respawn fix, the M3.8–M3.10 primitives and the console-help/localNav fixes; see [docs/feedback.md](docs/feedback.md). File a new narrow task if a further generic gap appears.
- Confirm the gap with a small ruleset-agnostic spike, then file a narrow task in Den project `rusty-tales` (`rusty-goldbox`) with a tiny fixture and acceptance criteria. Do not put Road Not Taken names in the task.
- Record the task ID, blocked slice, landing commit, and adaptation in `docs/feedback.md`; re-pin `tales.json` when a landed fix is used.
- Bounded TS is for campaign-only glue that names its gap. It is not a place to hide a missing generic mechanism. A failing mechanic needs a task, not a 500-line workaround.
- **M3 tracking lives in Asset Studio.** Milestones M3.1–M3.6 and their tasks are in the project's SQLite PM store (`studio task ... --dir .`); the scope reference is [docs/m3-career-plan.md](docs/m3-career-plan.md). Update task status/comments as work lands so Lore can follow progress in the hub.

## Data and authoring rules

- Discover exact schemas from the paired CLI before inventing shapes: `node tales.mjs tales schema`, `schema events`, `schema area`, `schema generator`, `schema panel`, `schema scripts`, and `schema --module modules/road-cover`.
- Prefer JSON and expressions; only add TS for campaign state and actions the data layer cannot express.
- Every accepted behavior gets a deterministic seeded `tales play` transcript. Generation changes get property tests over many seeds (reachable rooms, reachable keys before locks, budgets).
- Keep `modules/*/scripts/out/`, `.tales/`, `.runtime/`, `.asset-studio/`, `exports/`, and `*.rpak` out of git.
- The three modules are already listed in `tales.json` under `authoring.modules` with staging `.tales/staged` and exports `exports`.

## Art and Asset Studio

- Follow [docs/art-direction.md](docs/art-direction.md); update the style profile before a new batch.
- Runtime art/audio lives under `modules/road-art/` and is tracked. `source/` holds generators, style, and workflows; heavy runs and drafts stay ignored.
- Review batches through Asset Studio / the art-proof tools and record accepted asset families in [PROVENANCE.md](PROVENANCE.md). Do not accept copied or un-reviewed assets.
- `asset-studio.json` is present and points at the current `road-art`, `road-rules`, and `road-cover` paths; extend its catalog as new asset families land.

## Validation and git

From the repo root:

```bash
node tales.mjs tales module validate modules/road-rules
node tales.mjs tales module validate modules/road-art
node tales.mjs tales module validate modules/road-cover
node tales.mjs tales workspace build .
node tales.mjs tales module graph modules/road-cover --modules modules --json
bash scripts/check.sh
```

This is a public solo repository (`FuzzySlipper/tales-puzzler`). Work directly on `main`; commit and push completed work once relevant checks pass. Before every commit, confirm `local/` is ignored and no reference extracts are staged.
