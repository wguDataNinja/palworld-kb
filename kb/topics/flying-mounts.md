---
id: PW-TOP-flying-mounts
title: "Flying Mounts"
aliases: [air mounts, flyers, flying pals, aerial travel]
record_type: topic
game_version: "1.0"
status: needs-verification
confidence: source_confirmed
last_reviewed: 2026-07-16
last_verified:
record_depth: 2
related:
  - PW-ENT-PAL-nitewing
  - PW-ENT-PAL-vanwyrm
  - PW-ENT-PAL-beakon
  - PW-ENT-PAL-ragnahawk
  - PW-MECH-mounting
sources:
  - doc-wiki-gg-rideable-pals
  - doc-wiki-gg-nitewing
  - doc-wiki-gg-vanwyrm
  - doc-wiki-gg-beakon
  - doc-wiki-gg-ragnahawk
superseded_by:
tags: [movement, pals, mounts]
---

## Overview

Flying mounts unlock air travel and are gated behind level requirements, saddle crafting, and Pal catching. Speed and stamina vary significantly between Pals. The general mounting rule is defined in the [Mount Mechanics](../mechanics/mounting.md) record. Individual saddle unlock levels, point costs, and recipes are owned by each saddle entity.

{source: doc-wiki-gg-rideable-pals}
{confidence: source_confirmed}

## Fact: Flying mount saddle unlock levels

The following table summarizes unlock levels for the four normalized flying mounts. Each value is canonically owned by the corresponding saddle entity — see the individual saddle records for full technology details and recipes.

{game_version: 1.0}
{source: doc-wiki-gg-rideable-pals}
{confidence: source_confirmed}

| Pal | Saddle | Level | Point Cost | Base Ride Sprint |
|-----|--------|-------|------------|------------------|
| [Nitewing](../entities/pals/nitewing.md) | [Nitewing Saddle](../entities/items/nitewing-saddle.md) | 15 | 2 | 750 |
| [Vanwyrm](../entities/pals/vanwyrm.md) | [Vanwyrm Saddle](../entities/items/vanwyrm-saddle.md) | 21 | 2 | 850 |
| [Beakon](../entities/pals/beakon.md) | [Beakon Saddle](../entities/items/beakon-saddle.md) | 34 | 3 | 1200 |
| [Ragnahawk](../entities/pals/ragnahawk.md) | [Ragnahawk Saddle](../entities/items/ragnahawk-saddle.md) | 37 | 3 | 1300 |

These values are also available as structured frontmatter fields for deterministic retrieval. No recipe or workstation details are duplicated in this topic file — see the individual saddle entity records.

## Recommendation: Choosing an early flying mount
{source: doc-wiki-gg-rideable-pals}
{confidence: source_confirmed}

When speed and early availability are the priority, Nitewing (Level 15) is the earliest flying mount. Vanwyrm (Level 21) offers a significant speed upgrade at a modest level increase. Beakon (Level 34) and Ragnahawk (Level 37) provide progressively higher speeds but require higher player levels.

## See also

- [Mount Mechanics](../mechanics/mounting.md) — the cross-cutting mounting prerequisite rule
- [Technology index](../../generated/indexes/technology-unlocks.yaml) — generated unlock-level index
