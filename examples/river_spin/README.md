# River Spin — worked extension example

This small campaign proves a new cover can require only `road-rules` and `road-art` and provide its own story, character, map, entries, events and text actions. It shares no data, names, map or scripts with `road-cover`.

```bash
node tales.mjs tales module validate examples/river_spin --modules modules
node tales.mjs tales play --campaign examples/river_spin --modules modules --seed 1 \
  --script examples/river_spin/demo.script
```

Files:

| File | Purpose |
| --- | --- |
| `module.json` | Campaign module `river-spin`, version `0.1.0`, requiring `road-rules` and `road-art`. |
| `campaign.json` | Start at `river_crossing:start`, one-party setup, Hearthwood skin dependency, intro event and two spin-specific actions. |
| `npc.json` | The Ferry Warden, built from the reusable ruleset race, creation, class and Wanderlight track. |
| `figures.json` | Maps the Ferry Warden's class to an existing `road-art` figure asset, so the example still needs no `road-cover`. |
| `tileset.json` | A new `river_tiles` tileset over the existing `road-art:road_tiles_p0` sheet, including a non-passable river glyph. |
| `areas/river_crossing.json` | The 11×8 river map with near/far entries, two props and no Hearthwood map data. |
| `events/river.json` | The intro text and two teleport events used by the `ferry` and `punt` actions. |
| `demo.script` | Four commands that show the intro, the near bank, the far bank and the return crossing. |

The full walkthrough is [docs/extension-guide.md](../../docs/extension-guide.md). To make a different cover or RPG spin, copy this directory, change the module ID and local IDs, replace the campaign, NPC, tileset, areas and events, and add a bounded script module only where data cannot express the new campaign-only rule.
