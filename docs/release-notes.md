---
title: Release Notes — Road We Took 1.0.0
type: reference
status: active
tags: [m4, release, notes, version]
summary: Release notes for the three-module Road We Took cover, including supported features, known limits, placeholders, upgrade notes and validation commands.
---

# Release Notes — Road We Took 1.0.0

**Road We Took** is a faithful mechanical cover of Spry Fox's *Road Not Taken* (2014), built as a three-module Rusty Tales workspace with original writing, art, audio and interface. This 1.0.0 release closes M1–M3, including M3.10, the M4 extension/ledger/release-packaging work and the optional M4.4 content pass. The three shipped modules are versioned 1.0.0.

## What ships

| Module | Kind | Version | Role |
| --- | --- | --- | --- |
| `road-rules` | ruleset | 1.0.0 | Campaign-free mechanics: Wayfinder/Wanderlight, conditions, currencies, items/charms, classes, actions and puzzle rules. |
| `road-art` | assets | 1.0.0 | Original Hearthwood art, tiles, figures, skins, ambient/weather audio and replaceable SFX cue pools. |
| `road-cover` | campaign | 1.0.0 | The Hearthwood cover: 15-year career, village/cottage, neighbours, resources, Almanac, content breadth, object behaviors, NPC progression, 57 awards, HUD and scripts. |

The workspace also contains the worked [River Spin example](../examples/river_spin/README.md), which requires only `road-rules` and `road-art` and shares no `road-cover` data.

## Highlights

- **Career cover:** 15-year career loop, year-end handoff, save/load, retirement/graveyard, six neighbours, cottage upgrades, resources, charms/trophies and object bans.
- **Weather and energy:** four weather states, 400-capped Wanderlight, rescue warmth, shrine reserve, freeze/respawn and generated weather cues.
- **Content breadth:** 218 original object entries (197 authored + 21 M4.4 expansion curios; 0 placeholder-equivalents), 91 formulas, 60 room plans, generated 3×3 worlds, 122 secrets and 42 effects.
- **Literal object behaviors:** 29/29 reference flags with generated object traits, a behavior garden, text commands and deterministic proof transcripts.
- **Neighbour meta:** six archetypes, bond-integrated levels 1–9, 18 schedule-driven presence slots, level-gated gift/errand limits, 57 original awards and HUD award inspection/claiming.
- **Replaceable SFX:** 19 original M4.4 synth cues (non-temporary, replaceable), four sound banks, UI/action/weather/object cue wiring and a replacement manifest.
- **Extra content and spin variations:** 21 original expansion curios replace the placeholder-equivalent catalog entries, and [Orchard Watch](../examples/orchard_watch/README.md) is a second worked spin with a HUD-backed basket counter and guarded harvest action.
- **Verification:** 29 seeded goldens, save/load, generator, terrain/audio, weather/energy, M3.8–M3.10 and extension checks, provenance and UI checks; 12 proof boards; two working extension examples.

## Known limits and intentional absences

- **M3.6.3 hard and timed modes** are deliberately deferred.
- **Achievements, leaderboards, ghost-child/Twitch features and basement tiers** are intentionally out of scope for this release.
- **Content and audio replacement:** the 21 placeholder-equivalents were replaced by original expansion curios in M4.4; all 218 catalog entries have original generated/reused art. The 19 SFX cues are original M4.4 synth cues, non-temporary and still replaceable. See [m44-content-pass.md](m44-content-pass.md), the [final parity ledger](final-parity-ledger.md) and [sfx-replacement.md](sfx-replacement.md).
- **No copied reference material.** `local/` is untracked calibration only; tracked modules, docs and tests contain original Hearthwood and River Spin material.

## Upgrade notes

- The cover and its dependencies are versioned at `1.0.0`; downstream campaigns can require `road-rules` `^1.0.0` and `road-art` `^1.0.0` without requiring `road-cover`.
- The paired upstream Rusty Tales checkout is pinned in `tales.json` at `acce7cf8f70966e5717f39a3fd8f926430afa83d`.
- Replace SFX by keeping the asset IDs/cue wiring and updating the replacement manifest; replace art through the source generators and revalidate modules before regenerating goldens.
- New covers or RPG spins should start with [extension-guide.md](extension-guide.md); keep campaign names, story and HUD out of `road-rules` and `road-art`.
- The M4.3 release line records packaging and the clean-clone check below; this note stays the feature-and-limits summary for the 1.0.0 cover.

## Packaging and clean-clone validation

M4.3 makes the modules release-ready:

- `modules/road-rules/module.json`, `modules/road-art/module.json` and `modules/road-cover/module.json` are version `1.0.0`; `road-cover` requires `road-rules ^1.0.0` and `road-art ^1.0.0`.
- `scripts/release.sh` validates the versions and dependencies, packs each module as `<id>-1.0.0.rpak`, merges their generated indexes into a single `module-index.json`, and writes `SHA256SUMS`. The default output is `exports/release/` (ignored build output).
- `tests/release_check.py` runs the release script in a temporary directory, verifies the three packages and merged index, then installs `road-cover` into an empty `TALES_MODULE_LIBRARY` with `module get`, proving both required modules resolve and install too.
- `scripts/clean_clone_check.sh` clones the committed repository into a temporary directory and runs the full `scripts/check.sh` gate there. It uses a sibling `../rusty-tales` CLI through `TALES_CLI` when available; otherwise `tales.mjs` syncs the recorded upstream pair.

```bash
bash scripts/release.sh
# exports/release/road-rules-1.0.0.rpak
# exports/release/road-art-1.0.0.rpak
# exports/release/road-cover-1.0.0.rpak
# exports/release/module-index.json
# exports/release/SHA256SUMS

TALES_MODULE_LIBRARY=/tmp/road-modules \
  node tales.mjs tales module get exports/release --id road-cover

bash scripts/clean_clone_check.sh
```

The example module `examples/river_spin` stays outside the root authoring list, requires `road-rules ^1.0.0` and `road-art ^1.0.0`, and is validated separately by `tests/example_spin_check.py`.

## Quick validation

```bash
node tales.mjs tales module validate modules/road-rules --modules modules
node tales.mjs tales module validate modules/road-art --modules modules
node tales.mjs tales module validate modules/road-cover --modules modules
node tales.mjs tales workspace build .
node tales.mjs tales play --campaign modules/road-cover --modules modules \
  --seed 1 --script tests/m3-full-career.script
bash scripts/check.sh
```

The final support matrix, proof index and upgrade notes are in [final-parity-ledger.md](final-parity-ledger.md). The release history and packaging commands are in [README.md](../README.md) and, after M4.3, the release guide.
