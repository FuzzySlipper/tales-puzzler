# M3 — Career cover: scope, milestones and task breakdown

**Goal:** turn the one-year Road We Took slice into a full 15-year career cover with the hub, relationships, resources, collections, legacy systems and behaviour/terrain parity the plan calls for. Systems parity stays the rule: each mechanic needs an original exemplar, a deterministic proof, and a text-command path. No copied Road Not Taken assets, data, names or verbatim text enter the repository.

Status is tracked in the Asset Studio project **tales-puzzler** as milestones and tasks; this document is the scope reference they link to. Local repo docs remain the narrative and provenance record. Upstream gaps continue to go to Den project `rusty-tales` (see [feedback.md](feedback.md)).

## M3.1 — Career shell and year handoff

- **M3.1.1 — Design the 15-year career state model and handoff.** Define per-year vs persistent state, the 15-year end condition, the hub/year handoff, dynamic yearly forest instances and save/load expectations. *(Done: this plan and the task breakdown.)*
- **M3.1.2 — Implement year rollover, resets and dynamic yearly forest.** `year-end` advances the year, accumulates career totals, resets per-year counters, and opens the next year in Hearthwood Village; a new forest instance is keyed by the year. Year 15 ends the career with a summary. *(Done: `m3-year-rollover` and regenerated M1/M2 full-loop goldens prove the handoff.)*
- **M3.1.3 — Add a full-career script and save/load proof.** A deterministic 15-year script reaches the finale; a save loaded mid-career resumes the same year and generated forest. *(Done: `m3-full-career` and the mid-career save/load check reach year 15 and resume year 2 into year 3.)*

**Exit:** a 15-year run can be scripted without hand edits, year state is coherent, and save/load preserves it.

## M3.2 — Hearthwood year: town, house and relationships

- **M3.2.1 — Expand Hearthwood Village into the town hub** with the Wayfinder's cottage, house upgrades and the season's hub loop. *(Done: enterable cottage interior, P2 interior tiles/furniture, Hearth Mark year-end income, three Hearth Mark upgrades with visible hearth/guest bed/shelf, and `m3-home-hub` proof.)*
- **M3.2.2 — Add six relationship NPCs** with talk, gift and yearly-event paths, and a relationship readout. *(Done: Marlow, Tansy, Bram, Elowen, Rowan and Juniper on the green with P3 stills, hello/warm/yearly talk branches, once-a-year `gift <neighbour>`, persistent bonds and a `friends` readout; `m3-relationships` proves all six.)*
- **M3.2.3 — Add yearly events** tied to relationships, resources and the year handoff. *(Done: bonds are surfaced in the HUD Bonds total and six Almanac entries; year-end triggers every bonded neighbour's yearly event; `m3-yearly-events` proves it.)*
- **M3.2.4 — Add gift/resource hooks** that connect the town to the forest's pieces and recipes. *(Done: year-end pays 2 marks + 1 per neighbour reunited + 2 per made piece; `gift <neighbour>` spends 1 mark for a bond; the Hearth Marks Almanac entry records the loop.)*

**Exit met:** the year opens and closes in a readable hub; six relationships and their events have deterministic proofs.

## M3.3 — Resources, charms and trophies

- **M3.3.1 — Define resources and their acquisition/spending flows** in the ruleset and hub. *(Done: Timber, Berries and Herbs currencies; year-end conversion from Wood Bundles, Berry Baskets, planted saplings and reunions; resource gifts and preferred-resource bonuses; journal wealth line and Almanac entry.)*
- **M3.3.2 — Define and wire 24 charms** as global modifiers, with the charm slot and acquisition paths. *(Done: Hearth Charm plus 23 new charm items, granted at bond levels 1–4 by the six neighbours; engine modifiers for max/recovery charms and campaign effects for year-end, gift and upgrade charms; `m3-charms` proves the bond-4 Gate Mender path.)*
- **M3.3.3 — Define 31 trophies and the object-ban rules** they apply. *(Done: First Stone plus 30 neighbour trophies, each mapped to a unique ban target; `ban` toggles the active object ban with one slot plus Patient Row; the Deep Forest filters banned kinds; 9 targets are live kinds today and 22 are forward-declared for M3.5.)*
- **M3.3.4 — Add charm/trophy collection, equip/show text actions and proofs.** *(Done: `charms`, `trophies`, `ban`, `survey` text actions; HUD Charms/Trophies totals; full Almanac catalogs; `m3-collections`, `m3-charms` and `m3-bans` pass.)*

**Exit met:** every charm and trophy is reachable through data/scripts and is visible in the HUD/Almanac; the effects are covered by tests.

## M3.4 — Almanac, shrines and legacy

- **M3.4.1 — Expand the Wayfinder's Almanac / Book of Secrets** with discovery rules and M3 entries. *(Done: Almanac introduction, The Long Road, Shrine Checkpoints, Hearthwood Graveyard and The Wayfinder's Rest entries with discovery conditions; HUD Falls; `m3-graveyard` discovery proof.)*
- **M3.4.2 — Make shrines true checkpoints** with restore, return and failure handling. *(Done: generated `shrine` entry, checkpoint variables, `party.defeat` hook, one-Hearth-Mark toll, failure counter and `checkpoint` command. The earlier each-step respawn overwrite is Den **#11808**, fixed upstream at `be1002ef`; the campaign now restores from `party.defeated` with `set_track`, and `m3-checkpoints` proves restored 60/400, Cold Snap reapplied and continued movement.)*
- **M3.4.3 — Add retirement, the graveyard and the end-of-career epilogue**, including the 15-year finale and an early-retire path. *(Done: visitable Hearthwood Graveyard area, `graveyard` and `retire` commands, shared graveyard record/epilogue for early retirement and year 15, graveyard record variable; `m3-retire` and `m3-full-career` prove both endings.)*

**Exit met:** discovery, checkpoints and retirement have text actions, visible state and deterministic tests.

## M3.5 — Behaviour and terrain parity

- **M3.5.1 — Build the 29-behaviour parity matrix** with one original exemplar and proof per behaviour class. *(Done: [m35-parity.md](m35-parity.md) lists 29 original classes with exemplars, fixtures and proofs, plus a calibration index for the reference's 29 flags.)*
- **M3.5.2 — Add the remaining behaviour exemplars** to the Deep Forest, village and test fixtures. *(Done: the matrix covers board physics, generated forest pieces and actors, village relationships and hub systems, graveyard/legacy, and the new terrain-family rotation; all proofs are in the suite.)*
- **M3.5.3 — Add all terrain families and their P2 art/audio coverage**, keeping the locked style and provenance rules. *(Done: P4 atlas with Hearthwood, Amberfall, Duskwood, Frostmere, Icehollow and Weaver; `deep_forest_terrain` `tile_when` selection; six ambient WAV loops in `terrain_ambience`; `terrain` command, HUD and `m3-full-career` proof; `terrain_check.py`.)*

**Exit met:** the matrix is green for all 29 classes and all terrain families; the generated Deep Forest uses the new terrain/audio exemplars and the campaign uses the rest.

## M3.6 — Certification and stretch

- **M3.6.1 — Run full-career determinism, save/load, pack validation and provenance audit.** *(Done: [m3-certification.md](m3-certification.md) records 19/19 goldens, byte-identical full-career reruns, save/load, all three module packs, graph issues 0, terrain/audio/provenance checks and the local-reference audit.)*
- **M3.6.2 — Publish the M3 proof boards and parity matrix.** *(Done: P2/P3/P4 boards and the generated `road_m3_parity_board.png` posted to the Workbench feed; [m35-parity.md](m35-parity.md) and [m3-certification.md](m3-certification.md) are in Asset Studio project docs.)*
- **M3.6.3 — Hard and timed modes (stretch)** if the core M3 exit is green without compromising it. *(Deferred; revisit after the M3.7–M3.10 parity path.)*

**Core exit met for M3.1–M3.6.2; M3.7 weather/energy also complete:** systems-parity matrix green; deterministic full-career goldens; modules validate and pack; no reference material; documentation and Asset Studio tasks reflect the accepted state. M3.6.3 is deferred; the remaining M3.8–M3.10 parity path and M4 are in [m3-parity-plan.md](m3-parity-plan.md) and Asset Studio milestones 8–11.
