---
title: Final Parity Ledger — Road We Took
type: reference
status: active
tags: [m4, parity, ledger, release, coverage]
summary: The final supported-feature matrix, intentional deviations, placeholder inventory and upgrade notes for the Road We Took cover.
---

# Final Parity Ledger — Road We Took

**Status:** final parity ledger, M4.4 content pass complete. **Version basis:** 1.0.0 modules; release packaging and the clean-clone path are recorded in [release-notes.md](release-notes.md). **Workspace:** three modules (`road-rules` ruleset, `road-art` assets, `road-cover` campaign) plus the worked `examples/river_spin` example outside the root authoring list.

## Gate and counts (M4.4)

| Measure | Value |
| --- | ---: |
| Seeded golden transcripts | 29/29 |
| Tracked files | 490 |
| Runtime assets declared | 264 |
| Proof boards | 12 |
| Campaign variables | 96 |
| Item definitions in the module graph | 43 |
| Sound banks | 4 |
| Module graph | 4 areas, 31 events, 0 issues |
| Full-career transcript | 2,482 lines · SHA-256 `8a8b56c616e33aac99b20366bd603bcc7ea5a0476963f9ef04518a25c3f63023` |

`bash scripts/check.sh` validates all three modules, builds the workspace, runs all 29 seeded transcripts, save/load, the 8-seed forest and 12/8 content-world generators, terrain/audio, weather/energy, M3.8/M3.9/M3.10 checks, the River Spin example and the provenance/UI checks. It must remain green.

## Supported features

| Area | Status | Evidence |
| --- | --- | --- |
| Core board loop | Supported: lift/carry/fling, group recipes, rescue, lock groups, turn/energy cost, weather. | [m2-systems.md](m2-systems.md), [m35-parity.md](m35-parity.md), M1/M2 goldens |
| Weather and energy | Supported: four weather states, 400-cap Wanderlight, rescue warmth, reserve/carryover, freeze/respawn, HUD and weather cues. | [m3-weather-energy.md](m3-weather-energy.md), `tests/weather_check.py`, `m3-full-career` |
| Career loop | Supported: 15 years, year-end of resources/marks, rollover, retirement and graveyard, saves. | `m3-full-career`, `m3-year-rollover`, `m3-retire`, `tests/save_load_check.py` |
| Town and house | Supported: village green, six neighbours, cottage upgrades, panels, HUD. | `m3-home-hub`, `m3-village`, `m3-yearly-events`, `tests/ui_check.py` |
| Neighbour progression | Supported: six archetypes, bond-integrated levels 1–9, 18 scheduled room-presence slots, level-gated gift/errand limits, save/load. | [m310-npcs.md](m310-npcs.md), `tests/m310_check.py`, `m310-npcs*` goldens |
| Award pool | Supported: 57 awards (54 level + 3 shared), six reward types, HUD count/action, bitmask ledger, inspect/claim commands, 57/57 claim transcript. | [m310-awards.md](m310-awards.md), `tests/m310_awards_check.py`, `m310-awards` golden, [road_m310_awards.png](../modules/road-art/source/generated/road_m310_awards.png) |
| Resources, charms, trophies | Supported: 36 charms (24 bond + 12 award), 38 trophies (31 bond + 7 award), resource flow, object bans. | `m3-collections`, `m3-charms`, `m3-bans`, `tests/m310_awards_check.py` |
| Almanac, shrines and legacy | Supported: Almanac/codex, shrine checkpoints, graveyard, early retirement. | `m3-checkpoints`, `m3-graveyard`, `m3-retire` |
| Content breadth | Supported: 218 object types (197 authored + 21 expansion curios; 0 placeholder-equivalents), 91 formulas, 60 room plans, generated 3×3 worlds, 122 secrets, 42 effects. | [m38-coverage.md](m38-coverage.md), `tests/m38_check.py`, `m38_*` goldens |
| Literal object behaviors | Supported: 29/29 flags with object traits, behavior garden and four proof transcripts. | [m39-literals.md](m39-literals.md), `tests/m39_check.py`, `m39-*` goldens |
| Replaceable SFX | Supported: 19 original replaceable M4.4 cues (15 UI/action/object + 4 weather), four sound banks, skin UI cues, action/object cues, replacement manifest. | [sfx-replacement.md](sfx-replacement.md), `tests/m310_sfx_check.py` |
| Extension path | Supported: a new campaign can require only `road-rules` + `road-art`; runnable River Spin and Orchard Watch examples. | [extension-guide.md](extension-guide.md), [examples/river_spin](../examples/river_spin/README.md), [examples/orchard_watch](../examples/orchard_watch/README.md), `tests/example_spin_check.py` |
| Determinism, provenance and UI | Supported: seeded transcripts, generator checks, fresh-clone-safe provenance audit, board HUD check. | `tests/run_tests.py`, `tests/provenance_check.py`, `tests/ui_check.py` |

## Intentional deviations and out of scope

1. **Hard and timed modes (M3.6.3)** remain deliberately deferred. They are not part of this release and were not attempted.
2. **Achievements, leaderboards, ghost-child/Twitch features and basement tiers** are intentionally absent. The M3.10 meta scope is neighbours, levels, awards and replaceable SFX.
3. **Content parity is functional, not copied.** The 218-object/91-formula/60-room/122-secret/42-effect set is original Hearthwood content authored to reference counts and functional classes. Reference names, text, maps, art, audio and payloads are not shipped; `local/` is git-ignored calibration only.
4. **The 29 behavior classes are the cover's own taxonomy.** Some reference flags are composed into campaign systems; the mapping and calibration index are in [m35-parity.md](m35-parity.md), and the literal 29/29 flag contract is in [m39-literals.md](m39-literals.md).
5. **The extension example is outside the root authoring module list.** `examples/river_spin` is validated and played separately; it does not import `road-cover` and does not change the three shipped modules.
6. **Bounded TypeScript is campaign-only.** Generic mechanisms are not hidden in the campaign; upstream primitives are recorded in [feedback.md](feedback.md). No native C# module baking is used.
7. **SFX placeholders are deterministic fallbacks.** Comfy was not required; all 19 placeholder clips are generated in Python and are replaceable via the manifest without rewriting gameplay tests.

## Placeholder and temporary assets

| Kind | Count | Location / replacement path |
| --- | ---: | --- |
| Placeholder-equivalent object content | 0 | The 21 placeholder-equivalents were replaced by 21 original catalog-only expansion curios in M4.4; all 218 catalog entries have original generated/reused art. |
| Replaceable SFX clips | 19 | [sfx_replacement_manifest.json](../modules/road-art/source/generated/sfx_replacement_manifest.json); all `sfx_*.wav` on disk (15 UI/action/object + 4 weather) are refreshed M4.4 originals, replaceable by ID. |
| Generated art | 194 one-frame object icons plus the P0–P5 proof/art batches | `modules/road-art/source/generated/`; regenerate from the generators under the locked palette. |
| Runtime assets missing from declarations | 0 | The provenance audit requires every runtime art/audio file to be declared in `assets.json`. |

All 21 expansion curios are original catalog-only content with generated icons; no placeholder-equivalent objects remain. The 19 audio clips are original M4.4 cues, non-temporary and still replaceable.

## Upgrade notes

- **Upstream pin:** `tales.json` pins `../rusty-tales` at `7f0280e8c7556190c6e2022c86eb5102afffe893`. Re-pin only after validating a fresh clone and the workspace build.
- **Dependencies:** `road-cover` requires `road-rules` and `road-art` at `^1.0.0`; the River Spin example requires only those two modules. `road-rules` stays campaign-free and `road-art` stays presentation-only.
- **Replacing audio:** follow [sfx-replacement.md](sfx-replacement.md). Keep asset IDs and cue/bank references, update the manifest duration, and re-run `bash scripts/check.sh`. Gameplay transcripts never reference placeholder clip IDs.
- **Replacing or adding content:** use the source generators under `modules/road-cover/source/content/` and `modules/road-art/source/generated/`, then validate modules before regenerating goldens. Do not hand-edit generated `content_data.ts`.
- **New campaigns or RPG spins:** use [extension-guide.md](extension-guide.md); start from `examples/river_spin`, require `road-rules` + `road-art`, and put reusable new mechanics in an extension module rather than in the campaign.
- **Deferred features:** do not expect M3.6.3 hard/timed modes or the out-of-scope meta systems. They remain deliberately absent; add them as new tasks if the release is reopened.
- **Release packaging:** the three modules are version `1.0.0`; `scripts/release.sh` writes the three `.rpak` containers, merged `module-index.json` and `SHA256SUMS` to `exports/release/`, `tests/release_check.py` proves clean installation and dependency resolution, and `scripts/clean_clone_check.sh` runs the full gate in a fresh clone. See [release-notes.md](release-notes.md).
- **M4.4 expansion:** the optional content pass is documented in [m44-content-pass.md](m44-content-pass.md); rebuild release packages after it if distributing the final content set.

## Proof index

- Foundations: [m2-systems.md](m2-systems.md), [m35-parity.md](m35-parity.md), [m3-weather-energy.md](m3-weather-energy.md), [m3-certification.md](m3-certification.md).
- M3.8–M3.10: [m38-coverage.md](m38-coverage.md), [m39-literals.md](m39-literals.md), [m310-npcs.md](m310-npcs.md), [m310-awards.md](m310-awards.md), [sfx-replacement.md](sfx-replacement.md), [m310-meta.md](m310-meta.md).
- M4: [extension-guide.md](extension-guide.md), [release-notes.md](release-notes.md), [m44-content-pass.md](m44-content-pass.md), this ledger.
- Machine checks: `tests/run_tests.py`, `tests/save_load_check.py`, `tests/generator_check.py`, `tests/terrain_check.py`, `tests/weather_check.py`, `tests/m38_*_check.py`, `tests/m39_check.py`, `tests/m310*_check.py`, `tests/example_spin_check.py`, `tests/provenance_check.py`, `tests/ui_check.py`.
