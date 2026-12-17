---
title: Release Notes — Road We Took 0.1.0
type: reference
status: active
tags: [m4, release, notes, version]
summary: Release notes for the three-module Road We Took cover, including supported features, known limits, placeholders, upgrade notes and validation commands.
---

# Release Notes — Road We Took 0.1.0

**Road We Took** is a faithful mechanical cover of Spry Fox's *Road Not Taken* (2014), built as a three-module Rusty Tales workspace with original writing, art, audio and interface. This release closes M1–M3, including M3.10, and the M4 extension/ledger work. The release-ready packaging and clean-clone path are finalized in M4.3.

## What ships

| Module | Kind | Version | Role |
| --- | --- | --- | --- |
| `road-rules` | ruleset | 0.1.0 | Campaign-free mechanics: Wayfinder/Wanderlight, conditions, currencies, items/charms, classes, actions and puzzle rules. |
| `road-art` | assets | 0.1.0 | Original Hearthwood art, tiles, figures, skins, ambient/weather audio and replaceable SFX cue pools. |
| `road-cover` | campaign | 0.1.0 | The Hearthwood cover: 15-year career, village/cottage, neighbours, resources, Almanac, content breadth, object behaviors, NPC progression, 57 awards, HUD and scripts. |

The workspace also contains the worked [River Spin example](../examples/river_spin/README.md), which requires only `road-rules` and `road-art` and shares no `road-cover` data.

## Highlights

- **Career cover:** 15-year career loop, year-end handoff, save/load, retirement/graveyard, six neighbours, cottage upgrades, resources, charms/trophies and object bans.
- **Weather and energy:** four weather states, 400-capped Wanderlight, rescue warmth, shrine reserve, freeze/respawn and generated weather cues.
- **Content breadth:** 218 original object entries (197 authored + 21 placeholder-equivalents), 91 formulas, 60 room plans, generated 3×3 worlds, 122 secrets and 42 effects.
- **Literal object behaviors:** 29/29 reference flags with generated object traits, a behavior garden, text commands and deterministic proof transcripts.
- **Neighbour meta:** six archetypes, bond-integrated levels 1–9, 18 schedule-driven presence slots, level-gated gift/errand limits, 57 original awards and HUD award inspection/claiming.
- **Replaceable SFX:** 19 temporary placeholder clips, four sound banks, UI/action/weather/object cue wiring and a replacement manifest.
- **Verification:** 29 seeded goldens, save/load, generator, terrain/audio, weather/energy, M3.8–M3.10 and extension checks, provenance and UI checks; 12 proof boards; working extension example.

## Known limits and intentional absences

- **M3.6.3 hard and timed modes** are deliberately deferred.
- **Achievements, leaderboards, ghost-child/Twitch features and basement tiers** are intentionally out of scope for this release.
- **Content and audio placeholders:** 21 catalog entries are explicitly placeholder-equivalents (all have original generated/reused art), and 19 SFX clips are temporary/replaceable. See the [final parity ledger](final-parity-ledger.md) and [sfx-replacement.md](sfx-replacement.md).
- **No copied reference material.** `local/` is untracked calibration only; tracked modules, docs and tests contain original Hearthwood and River Spin material.

## Upgrade notes

- The cover and its dependencies are versioned at `0.1.0`; downstream campaigns can require `road-rules` `^0.1.0` and `road-art` `^0.1.0` without requiring `road-cover`.
- The paired upstream Rusty Tales checkout is pinned in `tales.json` at `7f0280e8c7556190c6e2022c86eb5102afffe893`.
- Replace SFX by keeping the asset IDs/cue wiring and updating the replacement manifest; replace art through the source generators and revalidate modules before regenerating goldens.
- New covers or RPG spins should start with [extension-guide.md](extension-guide.md); keep campaign names, story and HUD out of `road-rules` and `road-art`.
- The M4.3 packaging/clean-clone changes are recorded on the release line; this note stays the feature-and-limits summary for the 0.1.0 cover.

## Quick validation

```bash
node tales.mjs tales module validate modules/road-rules --modules modules
node tales.mjs tales module validate modules/road-art --modules modules
node tales.mjs tales module validate modules/road-cover --modules modules --modules ../rusty-tales/modules
node tales.mjs tales workspace build .
node tales.mjs tales play --campaign modules/road-cover --modules modules \
  --seed 1 --script tests/m3-full-career.script
bash scripts/check.sh
```

The final support matrix, proof index and upgrade notes are in [final-parity-ledger.md](final-parity-ledger.md). The release history and packaging commands are in [README.md](../README.md) and, after M4.3, the release guide.
