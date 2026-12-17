# Orchard Watch — second worked spin

A second small campaign that requires only `road-rules ^1.0.0` and `road-art ^1.0.0`. It adds an original orchard map, four apple trees, two berry bushes, a bench, a sign, a guarded `harvest` action, a `rest` action, a campaign variable and a HUD basket counter. It shares no data or map with `road-cover`.

```bash
node tales.mjs tales module validate examples/orchard_watch --modules modules
node tales.mjs tales play --campaign examples/orchard_watch --modules modules --seed 1 \
  --script examples/orchard_watch/demo.script
```

| File | Purpose |
| --- | --- |
| `module.json` | Campaign module `orchard-watch`; requires `road-rules` and `road-art`. |
| `campaign.json` | Orchard start, party, intro, HUD `Baskets` readout and the `harvest`/`rest` actions. |
| `variables.json` | The `baskets` counter. |
| `npc.json` | The Orchard Keeper, built from the reusable ruleset race, creation, class and Wanderlight track. |
| `figures.json` | Maps the Keeper's class to an existing `road-art` figure sheet. |
| `tileset.json` | A new orchard tileset over `road-art:road_tiles_p0`. |
| `areas/orchard_rows.json` | The 10×8 orchard with trees, bushes, bench, sign and start entry. |
| `events/orchard.json` | Intro text, harvest `set` event, harvest text and rest text. |
| `demo.script` | `look`, `harvest`, `harvest`, `rest`, `harvest`. |

The harvest action increments `campaign.var.baskets` and is guarded to stop at six baskets; the campaign HUD shows the counter. The full extension explanation is [docs/extension-guide.md](../../docs/extension-guide.md).
