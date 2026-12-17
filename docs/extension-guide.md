---
title: Extension Guide — New Covers and RPG Spins
type: guide
status: active
tags: [m4, extension, modules, campaign, spin, example]
summary: How a new campaign can require road-rules and road-art, ship its own story and art direction, and use the River Spin example as a runnable starting point.
---

# Extension Guide — New Covers and RPG Spins

A new campaign can require **`road-rules`** and **`road-art`** and nothing else. `road-rules` supplies campaign-agnostic mechanics and reusable character pieces; `road-art` supplies presentational assets. The new campaign module supplies its own story, characters, map, UI, art choices, actions and optional bounded scripts. It does not need `road-cover`, the Hearthwood map, or any Hearthwood proper noun.

The runnable worked example is **[River Spin](../examples/river_spin/README.md)**. It has its own module ID, character, river map, entries, events and two text actions, and it references no `road-cover` data. A second sketch is at the end of this guide.

## Module boundaries

| Module | Kind | What it owns | What it must not own |
| --- | --- | --- | --- |
| `road-rules` | ruleset | Generic mechanics: attributes, tracks, class/race/creation, conditions, currencies, items, slots, actions, group rules. | Any campaign story, proper noun, map, HUD or presentation. |
| `road-art` | assets | Assets, skin styles, figures, ambient loops, weather icons and replaceable SFX cues/pools. | Campaign story or rules mechanics. |
| Your campaign | campaign | Campaign start, party, NPCs, figures, tileset, areas, events, HUD/panels, campaign-only scripts. | A new copy of `road-rules` or `road-art`; do not fork either to add story or art. |

A downstream RPG spin may add an **extension** module between rules and campaign for extra classes, party rules, conditions, items or mechanics. A campaign module may also use `extends` on rules definitions when it needs a variant, but the reusable ruleset itself stays campaign-free.

## Minimal file tree

```text
my-spin/
  module.json              # module id, version, requires road-rules + road-art
  campaign.json            # start, party, intro, skin, campaign actions, HUD
  npc.json                 # starting character using road-rules race/creation/class
  figures.json             # maps the character class to a road-art figure
  tileset.json             # map glyphs over a road-art tilesheet
  areas/my_area.json       # tilemap, entries, objects, cells, actors
  events/my_events.json    # text, teleport, branch, set, menu or other event kinds
  scripts/optional.ts      # only when data cannot express campaign-only state
  README.md
```

The authoritative shapes are the schemas from the paired CLI: `tales schema campaign`, `schema area`, `schema event`, `schema npc`, `schema tileset`, `schema item`, `schema script`. Use them before inventing a field.

## Worked example — River Spin

River Spin (`examples/river_spin`, module ID `river-spin`) is an 11×8 river crossing with a river column, a near landing and a far landing. The campaign supplies a Ferry Warden, its own intro, its own tileset and two campaign actions. The actions call teleport events; no Hearthwood map or script is loaded.

| File | What it demonstrates |
| --- | --- |
| `module.json` | A campaign module requiring exactly `road-rules` and `road-art`. |
| `campaign.json` | `start`, `party`, `starting_party`, `skin`, `intro` and data-first `actions` (`ferry`, `punt`). |
| `npc.json` | A new character using `road-rules:hearthfolk`, `road-rules:wayfinder_creation` and `road-rules:wayfinder`. |
| `figures.json` | A new figure binding a `road-rules:wayfinder` class figure to an existing `road-art` sheet. |
| `tileset.json` | A new tileset over `road-art:road_tiles_p0`, with a non-passable `~` river glyph. |
| `areas/river_crossing.json` | Two named entries, a 11×8 tilemap and two decorative props from `road-art`. |
| `events/river.json` | Intro text plus `cross_river` and `return_river` teleports used by the actions. |
| `demo.script` | Reproducible four-command playthrough. |

Run it from the repository root:

```bash
node tales.mjs tales module validate examples/river_spin --modules modules
node tales.mjs tales play --campaign examples/river_spin --modules modules --seed 1 \
  --script examples/river_spin/demo.script
```

If your CLI is the paired dotnet build, use `dotnet run --no-build --project ../rusty-tales/src/RustyTales.Cli --` in place of `node tales.mjs tales`, or set `TALES_CLI`. The repository check runs the same example as a regression:

```bash
python3 tests/example_spin_check.py
```

The demo transcript begins with the intro, then the near bank, far bank and return crossing:

```text
The party is in River Crossing at [2, 6], facing east.
A silver river divides the crossing. The ferry answers to a call, and the far bank waits beyond the water.
> ferry
The party is in River Crossing at [8, 2], facing west.
> punt
The party is in River Crossing at [2, 6], facing east.
```

### Extending the example

- **Different map or story:** copy the example directory, change the module ID (module IDs allow lowercase letters, digits and hyphen-separated segments), then replace `campaign.json`, `npc.json`, `tileset.json`, `areas/` and `events/`. Keep local IDs unique inside each definition.
- **Different art direction:** keep `road-rules` and replace or extend the presentation assets. Use a different assets module, or swap the `road-art:` references in your campaign and textures; no ruleset change is required. See [art-direction.md](art-direction.md).
- **More than one area or entry:** add areas and `teleport` events; use `actions` or area-cell events to move the party. The reference `road-cover` campaign shows more complex data-first sites, but it is not required by your spin.
- **A campaign-only text command:** add a TypeScript file under `scripts/`, list it in `module.json.scripts.files`, and use the bounded script API. For example, the shape of a campaign-only command is:

```ts
command("cross", (_words, _state) => {
    say("The ferry pole bites the riverbed, and the crossing begins.");
    return;
});
```

Only add scripts for campaign state, actions or data lookups that the data layer cannot express. Generic mechanics belong in `road-rules` or an extension module; follow the upstream-gap policy in [AGENTS.md](../AGENTS.md).

- **Adding custom mechanics:** put new reusable classes, items, conditions, recipes or mechanics in an extension module that requires `road-rules`; put only campaign names, story and presentation choices in the campaign. Do not copy Hearthwood names into `road-rules` or `road-art`.

## Second spin sketch — Orchard Watch

Orchard Watch would use the same seams differently:

- Require `road-rules` and a different presentation module (or a new art module), not `road-cover`.
- Define a new starting NPC and class in a rules-extension or campaign module, or reuse `road-rules:wayfinder` while changing the story and map.
- Ship a tileset and campaign-specific orchard areas/events, with actions such as `harvest` and `rest` implemented as data-first campaign actions or bounded commands.
- Add a campaign HUD that reads its own variables, for example `campaign.var.baskets`, without changing `road-rules`.
- Keep its own tests and proof scripts beside its module; the River Spin check is a template.

## Validation and packaging

From the repository root, validate the example in isolation:

```bash
node tales.mjs tales module validate examples/river_spin --modules modules
node tales.mjs tales play --campaign examples/river_spin --modules modules --seed 1 \
  --script examples/river_spin/demo.script --fail-on-refusal
```

The example is intentionally outside the root `tales.json` authoring module list so it cannot accidentally inherit `road-cover` content. To make it part of a workspace, add its module path to `tales.json` `authoring.modules` and list it in that workspace's `modules` resolution path. For release packaging, version the campaign and any extension module with the required `road-rules`/`road-art` ranges, then run the package validation from a fresh clone.

The full project gate remains:

```bash
bash scripts/check.sh
```

That gate validates the three shipped modules, builds the workspace, runs all seeded transcripts, runs save/load and generator checks, runs the extension-example check (`tests/example_spin_check.py`) and runs the release-packaging/clean-install check (`tests/release_check.py`). The [final parity ledger](final-parity-ledger.md) and [release notes](release-notes.md) record the support matrix, intentional deviations, packaging and clean-clone validation steps.

## Related docs

- [Adaptation plan](road-we-took-plan.md) — the three-module split and the cover's design.
- [M3.7–M3.10 parity plan](m3-parity-plan.md) — the parity work that preceded this guide.
- [M3.10 meta certification](m310-meta.md) — progression, awards and replaceable SFX.
- [Provenance](../PROVENANCE.md) — attribution and no-copied-material boundaries.
- [River Spin example README](../examples/river_spin/README.md) — the runnable files.
