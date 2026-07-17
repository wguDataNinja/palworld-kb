---
id: PW-ENT-PAL-vanwyrm
title: "Vanwyrm"
aliases: []
record_type: entity
entity_type: pal
game_version: "1.0"
status: needs-verification
confidence: unverified
last_reviewed: 2026-07-16
last_verified:
record_depth: 2
related: [PW-TOP-flying-mounts, PW-ENT-PAL-nitewing, PW-ENT-PAL-beakon, PW-ENT-ITEM-vanwyrm-saddle, PW-MECH-mounting]
sources: [doc-wiki-gg-vanwyrm]
superseded_by:
tags: [pal, flying, mid-game]
paldeck_number: "64"
elements: [Fire, Dark]
stats:
  hp: 90
  attack: 115
  defense: 90
movement:
  walk_speed: 350
  run_speed: 700
  ride_sprint_speed: 850
  stamina: 150
work_suitability:
  - type: Kindling
    level: 2
  - type: Transporting
    level: 3
mount:
  rideable: true
  mount_type: flying
  required_item_id: PW-ENT-ITEM-vanwyrm-saddle
  required_item_name: Vanwyrm Saddle
partner_skill:
  name: Aerial Marauder
  description: "Can be ridden as a flying mount. Increases damage player deals to enemy weak points while mounted."
  required_item_id: PW-ENT-ITEM-vanwyrm-saddle
drops:
  normal:
    - item: Bone
      min: 1
      max: 2
      probability: "100%"
internal_codes:
  - BirdDragon
mounting_mechanic_id: PW-MECH-mounting
---

## Fact: Overview
{game_version: 1.0}
{source: doc-wiki-gg-vanwyrm}
{confidence: source_confirmed}

Vanwyrm (Paldeck #064) is a Fire/Dark dual-element mid-game flying Pal. Its Partner Skill, **Aerial Marauder**, enables riding as a flying mount and increases damage dealt to enemy weak points while mounted {source: doc-wiki-gg-vanwyrm}. It is faster than Nitewing and unlocks at Technology Level 21 {source: doc-wiki-gg-vanwyrm}. This record is part of the Flying Mounts progression slice.

## Fact: Stats
{game_version: 1.0}
{source: doc-wiki-gg-vanwyrm}
{confidence: source_confirmed}
{verification_method: [wiki]}

- **HP**: 90
- **Attack**: 115
- **Defense**: 90

These values are available as structured frontmatter fields (`stats.*`) for deterministic retrieval.

## Fact: Movement
{game_version: 1.0}
{source: doc-wiki-gg-vanwyrm}
{confidence: source_confirmed}
{verification_method: [wiki]}

- **Walk Speed**: 350
- **Run Speed**: 700
- **Ride Sprint Speed**: 850
- **Stamina**: 150

Also available as structured frontmatter fields (`movement.*`).

## Fact: Work Suitability
{game_version: 1.0}
{source: doc-wiki-gg-vanwyrm}
{confidence: source_confirmed}
{verification_method: [wiki]}

- **Kindling Lv 2**
- **Transporting Lv 3**

Available as structured frontmatter (`work_suitability[]`).

## Fact: Drops
{game_version: 1.0}
{source: doc-wiki-gg-vanwyrm}
{confidence: source_confirmed}
{verification_method: [wiki]}

- **Normal**: Bone ×1–2 (100%) {source: doc-wiki-gg-vanwyrm}

Available as structured frontmatter (`drops.normal`).

## Fact: Saddle requirement
{game_version: 1.0}
{source: doc-wiki-gg-vanwyrm}
{confidence: source_confirmed}

Flying Vanwyrm requires the Vanwyrm Saddle. See [Vanwyrm Saddle](../items/vanwyrm-saddle.md) for technology level, point cost, and crafting details. The general mounting rule is defined in [Mount Mechanics](../../mechanics/mounting.md).

## Fact: Version history
{game_version: 1.0}
{source: doc-wiki-gg-vanwyrm}
{confidence: source_confirmed}

- **1.0**: Present {source: doc-wiki-gg-vanwyrm}. Added in early access (0.1.2.0) per wiki.gg history convention.
