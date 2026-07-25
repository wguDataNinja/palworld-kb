---
id: PW-TOP-flying-mounts
title: "Flying Mounts"
aliases: [air mounts, flyers, flying pals, aerial travel]
record_type: topic
game_version: "1.0"
status: needs-verification
confidence: source_confirmed
last_reviewed: 2026-07-23
last_verified:
record_depth: 3
related:
  - PW-ENT-PAL-nitewing
  - PW-ENT-PAL-vanwyrm
  - PW-ENT-PAL-beakon
  - PW-ENT-PAL-ragnahawk
  - PW-ENT-PAL-suzaku
  - PW-ENT-PAL-faleris
  - PW-ENT-PAL-jetragon
  - PW-MECH-mounting
sources:
  - doc-wiki-gg-rideable-pals
  - doc-wiki-gg-nitewing
  - doc-wiki-gg-vanwyrm
  - doc-wiki-gg-beakon
  - doc-wiki-gg-ragnahawk
  - doc-wiki-gg-suzaku
  - doc-wiki-gg-faleris
  - doc-wiki-gg-jetragon
superseded_by:
tags: [movement, pals, mounts, progression]
---

## Overview

Flying mounts unlock air travel and are gated behind level requirements, saddle crafting, and Pal catching. Speed and stamina vary significantly between Pals. The general mounting rule is defined in the [Mount Mechanics](../mechanics/mounting.md) record. Individual saddle unlock levels, point costs, and recipes are owned by each saddle entity.

{source: doc-wiki-gg-rideable-pals}
{confidence: source_confirmed}

## Fact: Flying mount saddle unlock levels

The following table summarizes unlock levels for all saddle-gated flying mounts. Each value is canonically owned by the corresponding saddle entity — see the individual saddle records for full technology details and recipes.

{game_version: 1.0}
{source: doc-wiki-gg-rideable-pals}
{confidence: source_confirmed}

| Pal | Saddle | Level | Points | Sprint Speed | Stamina | Element |
|-----|--------|-------|--------|-------------|---------|---------|
| [Nitewing](../entities/pals/nitewing.md) | [Nitewing Saddle](../entities/items/nitewing-saddle.md) | 15 | 2 | 750 | 100 | Neutral |
| [Vanwyrm](../entities/pals/vanwyrm.md) | [Vanwyrm Saddle](../entities/items/vanwyrm-saddle.md) | 21 | 2 | 850 | 150 | Fire/Dark |
| [Beakon](../entities/pals/beakon.md) | [Beakon Saddle](../entities/items/beakon-saddle.md) | 34 | 3 | 1200 | 160 | Electric |
| [Ragnahawk](../entities/pals/ragnahawk.md) | [Ragnahawk Saddle](../entities/items/ragnahawk-saddle.md) | 37 | 3 | 1300 | 210 | Fire |
| [Suzaku](../entities/pals/suzaku.md) | [Suzaku Saddle](../entities/items/suzaku-saddle.md) | 39 | 3 | 1100 | 350 | Fire |
| [Faleris](../entities/pals/faleris.md) | [Faleris Saddle](../entities/items/faleris-saddle.md) | 43 | 3 | 1400 | 230 | Fire |
| [Jetragon](../entities/pals/jetragon.md) | — (legendary) | Catch | — | 3300 | 100 | Dragon |

Movement values from wiki.gg Pal records. Saddle unlock levels and costs from saddle entity frontmatter. Jetragon has no saddle — it requires catching the legendary boss and equipping its unique Pal Gear.

## Fact: Progression overview

{game_version: 1.0}
{confidence: source_confirmed}

The seven flying mounts form four distinct progression tiers:

**Early game (Level 15–21):** Nitewing then Vanwyrm. Nitewing is the first flyer at Level 15. Vanwyrm at Level 21 nearly doubles sprint speed for a modest unlock increase. Both cost 2 Technology Points.

**Mid game (Level 34–37):** Beakon then Ragnahawk. Beakon (Level 34, 1200 sprint) and Ragnahawk (Level 37, 1300 sprint) are significant upgrades. Both cost 3 Technology Points.

**Late game (Level 39–43):** Suzaku then Faleris. Suzaku (Level 39) has lower sprint speed (1100) but the highest stamina pool (350) of any flying mount, making it ideal for long-distance travel. Faleris (Level 43) has the second-highest sprint speed (1400).

**Endgame:** Jetragon. Sprint speed 3300 — more than double any other mount. Requires catching the Level 50 legendary boss. No saddle crafting needed.

## Fact: Comparison dimensions

{game_version: 1.0}
{confidence: cross_referenced}

| Dimension | Fastest | Best Stamina | Earliest | Highest Crafting Cost |
|-----------|---------|--------------|----------|----------------------|
| Mount | Jetragon (3300) | Suzaku (350) | Nitewing (Level 15) | Faleris (5 mats, 43) |
| Runner-up | Faleris (1400) | Faleris (230) | Vanwyrm (Level 21) | Suzaku (5 mats, 39) |

**Speed vs stamina tradeoff:** Early mounts (Nitewing, Vanwyrm) have low stamina (100–150) — short flight bursts. Mid mounts (Beakon, Ragnahawk) balance speed and stamina (160–210). Suzaku prioritizes stamina over speed (350 stamina, 1100 sprint). Jetragon prioritizes speed overwhelmingly (3300 sprint, 100 stamina).

{source: doc-wiki-gg-suzaku}
{confidence: source_confirmed}

## Recommendation: Mount progression guide

{game_version: 1.0}
{confidence: source_confirmed}

### Level 15 — Nitewing (first flyer)
{source: doc-wiki-gg-nitewing-saddle}
- Unlock the Nitewing Saddle at Technology Level 15 (2 points)
- Craft at Pal Gear Workbench: Leather x20, Cloth x10, Ingot x15, Fiber x20, Paldium Fragment x20
- Ride sprint speed: 750. Stamina: 100.
- **Replace at:** Level 21 with Vanwyrm Saddle

### Level 21 — Vanwyrm (speed upgrade)
{source: doc-wiki-gg-rideable-pals}
- Unlock Vanwyrm Saddle at Technology Level 21 (2 points)
- Ride sprint speed: 850 (+13% over Nitewing). Stamina: 150 (+50%).
- Dual Fire/Dark element provides combat flexibility.
- **Replace at:** Level 34 with Beakon Saddle

### Level 34 — Beakon (mid-game upgrade)
{source: doc-wiki-gg-beakon}
- Unlock Beakon Saddle at Technology Level 34 (3 points)
- Ride sprint speed: 1200. Stamina: 160.
- Electric element. Costs Electric Organs instead of Flame Organs.
- **Replace at:** Level 37 with Ragnahawk Saddle or Level 39 with Suzaku Saddle

### Level 37 — Ragnahawk (speed upgrade)
{source: doc-wiki-gg-rideable-pals}
- Unlock Ragnahawk Saddle at Technology Level 37 (3 points)
- Ride sprint speed: 1300. Stamina: 210.
- Fastest mid-game mount before Suzaku/Faleris.

### Level 39 — Suzaku (long-distance)
{source: doc-wiki-gg-suzaku}
- Unlock Suzaku Saddle at Technology Level 39 (3 points)
- Ride sprint speed: 1100 (slower than Beakon/Ragnahawk). Stamina: 350 (highest of any mount).
- **Best for:** long exploration flights where frequent landing is undesirable.
- **Tradeoff:** slower short-range speed than Beakon or Ragnahawk.

### Level 43 — Faleris (late-game speed)
{source: doc-wiki-gg-faleris}
- Unlock Faleris Saddle at Technology Level 43 (3 points)
- Ride sprint speed: 1400. Stamina: 230.
- Fastest saddle-gated mount. Kindling Level 6 (best in class for cooking/ smelting).
- **Replace at:** Jetragon (endgame)

### Endgame — Jetragon (legendary)
{source: doc-wiki-gg-jetragon}
- No saddle. Requires catching the Level 50 legendary boss.
- Ride sprint speed: 3300 (2.4× Faleris). Stamina: 100.
- **Acquisition:** Defeat and capture Jetragon in the endgame zone.
- **Limitation:** Low stamina limits continuous flight duration despite extreme speed.

## See also

- [Mount Mechanics](../mechanics/mounting.md) — the cross-cutting mounting prerequisite rule
- [Technology index](../../generated/indexes/technology-unlocks.yaml) — generated unlock-level index
- [Nitewing Saddle](../entities/items/nitewing-saddle.md) — example saddle item record
- [Cross-Source Conflict Report](../../generated/reports/mount-speed-conflicts.md) — generated conflict analysis
