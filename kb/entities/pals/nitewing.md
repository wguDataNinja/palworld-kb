---
id: PW-ENT-PAL-nitewing
title: "Nitewing"
aliases: []
record_type: entity
entity_type: pal
game_version: "1.0"
status: needs-verification
confidence: unverified
last_reviewed: 2026-07-16
last_verified:
record_depth: 2
related: [PW-TOP-flying-mounts, PW-ENT-PAL-vanwyrm, PW-ENT-ITEM-nitewing-saddle, PW-MECH-mounting]
sources:
  - doc-wiki-gg-nitewing
  - doc-wiki-gg-nitewing-saddle
  - doc-wiki-gg-rideable-pals
  - doc-paldb-nitewing
  - doc-paldb-nitewing-saddle
  - doc-game8-nitewing
supereeded_by:
tags: [pal, flying, early-game]
paldeck_number: "51"
elements: [Neutral]
stats:
  hp: 100
  attack: 95
  defense: 80
movement:
  walk_speed: 150
  run_speed: 600
  ride_sprint_speed: 750
  stamina: 100
work_suitability:
  - type: Gathering
    level: 2
mount:
  rideable: true
  mount_type: flying
  required_item_id: PW-ENT-ITEM-nitewing-saddle
  required_item_name: Nitewing Saddle
partner_skill:
  name: Travel Companion
  description: "Can be ridden as a flying mount. Movement speed increases with Condensation level."
  required_item_id: PW-ENT-ITEM-nitewing-saddle
active_skills:
  - name: Air Cannon
    unlock_level: 1
    element: Neutral
    power: 25
  - name: Tornado Attack
    unlock_level: 7
    element: Neutral
    power: 65
  - name: Wind Cutter
    unlock_level: 15
    element: Grass
    power: 30
  - name: Power Bomb
    unlock_level: 22
    element: Neutral
    power: 70
  - name: Sand Tornado
    unlock_level: 30
    element: Ground
    power: 80
  - name: Grass Tornado
    unlock_level: 40
    element: Grass
    power: 80
  - name: Pal Blast
    unlock_level: 50
    element: Neutral
    power: 150
drops:
  normal:
    - item: Leather
      min: 1
      max: 3
      probability: "100%"
  alpha:
    - item: Ancient Civilization Parts
      min: 4
      max: 6
      probability: "100%"
    - item: Leather
      min: 1
      max: 3
      probability: "100%"
    - item: Precious Plume
      min: 4
      max: 6
      probability: "100%"
    - item: Ring of Neutral Resistance
      min: 1
      max: 1
      probability: "5%"
internal_codes:
  - HawkBird
mounting_mechanic_id: PW-MECH-mounting
---

## Fact: Overview
{game_version: 1.0}
{source: doc-wiki-gg-nitewing}
{confidence: source_confirmed}

Nitewing (Paldeck #051) is a Neutral-element early-game flying Pal. Its Partner Skill, **Travel Companion**, enables riding as a flying mount. The Nitewing Saddle must be crafted at a Pal Gear Workbench to activate this skill. Nitewing is described as the first flying mount the player can unlock and the slowest flying Pal in the game {source: doc-wiki-gg-nitewing}.

## Fact: Stats
{game_version: 1.0}
{source: doc-wiki-gg-nitewing}
{confidence: source_confirmed}
{verification_method: [wiki]}

- **HP**: 100
- **Attack**: 95
- **Defense**: 80

All three values are confirmed by PalDB {source: doc-paldb-nitewing}. PalDB additionally reports Work Speed 100, Support 100, Rarity 3. These values are also available as structured frontmatter fields (`stats.hp`, `stats.attack`, `stats.defense`) for deterministic retrieval.

## Fact: Movement
{game_version: 1.0}
{source: doc-wiki-gg-nitewing}
{confidence: source_confirmed}
{verification_method: [wiki]}

- **Walk Speed**: 150
- **Run Speed**: 600
- **Ride Sprint Speed**: 750
- **Stamina**: 100

All values confirmed by PalDB {source: doc-paldb-nitewing}. PalDB additionally reports Transport Speed 450, Swim Speed 600, Swim Dash Speed 600. These values are also available as structured frontmatter fields (`movement.*`) for deterministic retrieval.

## Fact: Work Suitability
{game_version: 1.0}
{source: doc-wiki-gg-nitewing}
{confidence: source_confirmed}
{verification_method: [wiki]}

Nitewing's only Work Suitability is **Gathering Lv 2** {source: doc-wiki-gg-nitewing}. Also available as structured frontmatter field (`work_suitability[].type/level`).

## Fact: Active skills
{game_version: 1.0}
{source: doc-wiki-gg-nitewing}
{confidence: source_confirmed}
{verification_method: [wiki]}

| Level | Skill | Element | Power |
|-------|-------|---------|-------|
| 1 | Air Cannon | Neutral | 25 |
| 7 | Tornado Attack | Neutral | 65 |
| 15 | Wind Cutter | Grass | 30 |
| 22 | Power Bomb | Neutral | 70 |
| 30 | Sand Tornado | Ground | 80 |
| 40 | Grass Tornado | Grass | 80 |
| 50 | Pal Blast | Neutral | 150 |

Tornado Attack is Nitewing's exclusive skill {source: doc-wiki-gg-nitewing}. Skill data also available as structured frontmatter array (`active_skills[]`).

## Fact: Drops
{game_version: 1.0}
{source: doc-wiki-gg-nitewing}
{confidence: source_confirmed}
{verification_method: [wiki]}

- **Normal**: Leather ×1–3 (100%) {source: doc-wiki-gg-nitewing}
- **Alpha boss**: Ancient Civilization Parts ×4–6, Leather ×1–3, Precious Plume ×4–6, Ring of Neutral Resistance ×1 (5%) {source: doc-wiki-gg-nitewing}

Drop data also available as structured frontmatter arrays (`drops.normal`, `drops.alpha`).

## Fact: Saddle requirement
{game_version: 1.0}
{source: doc-wiki-gg-nitewing}
{confidence: source_confirmed}

Flying Nitewing requires the Nitewing Saddle. See [Nitewing Saddle](../items/nitewing-saddle.md) for technology level, point cost, and crafting details. This record links to the saddle as the canonical owner of those values. The general mounting rule is defined in [Mount Mechanics](../../mechanics/mounting.md).

## Fact: Location and acquisition
{game_version: 1.0}
{source: doc-wiki-gg-nitewing}
{confidence: source_confirmed}

Nitewing can be found in Windswept Hills, Sea Breeze Archipelago, Forgotten Island, and Desiccated Dunes. An Alpha Nitewing boss spawns at (-276, -70) on Ice Wind Island {source: doc-wiki-gg-nitewing}. It can also be purchased from Black Marketeers or the Duneshelter Pal Merchant for a base price of 6,300 Gold Coins {source: doc-game8-nitewing}.

## Fact: Catch-first requirement
{game_version: 1.0}
{source: doc-game8-nitewing-saddle}
{confidence: unverified}

Game8 states that "The Nitewing Saddle unlocks at level 15 if you've caught Nitewing," suggesting the technology may require catching Nitewing before it appears in the Tech Tree. Not independently verified.

## Fact: Version history
{game_version: 1.0}
{source: doc-wiki-gg-nitewing}
{confidence: source_confirmed}

- **1.0**: Palpedia number changed from #038 to #051 {source: doc-wiki-gg-nitewing}.
- **0.2.4.0**: Alpha Received Damage Rate increased from 0.4 to 0.48.
- **0.1.2.0**: Introduced.

## Recommendation: When to use Nitewing
{source: doc-wiki-gg-nitewing}
{confidence: source_confirmed}

When early flight is the priority, Nitewing is the earliest available flying mount (Level 15) {source: doc-wiki-gg-rideable-pals}. It has medium speed (Riding Sprint Speed 750, Run Speed 600) {source: doc-paldb-nitewing} but significantly improves early exploration. It is the slowest flying mount {source: doc-wiki-gg-nitewing}. Consider replacing with Vanwyrm (Level 21) or a faster mount as soon as possible.
