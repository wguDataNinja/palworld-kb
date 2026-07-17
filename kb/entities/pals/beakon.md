---
id: PW-ENT-PAL-beakon
title: "Beakon"
aliases: []
record_type: entity
entity_type: pal
game_version: "1.0"
status: needs-verification
confidence: unverified
last_reviewed: 2026-07-16
last_verified:
record_depth: 2
related: [PW-TOP-flying-mounts, PW-ENT-PAL-vanwyrm, PW-ENT-PAL-ragnahawk, PW-ENT-ITEM-beakon-saddle, PW-MECH-mounting]
sources: [doc-wiki-gg-beakon, doc-wiki-gg-rideable-pals]
superseded_by:
tags: [pal, flying, mid-game]
paldeck_number: "96"
elements: [Electric]
stats:
  hp: 105
  attack: 115
  defense: 80
movement:
  walk_speed: 200
  run_speed: 750
  ride_sprint_speed: 1200
  stamina: 160
work_suitability:
  - type: Generating Electricity
    level: 4
  - type: Gathering
    level: 2
  - type: Transporting
    level: 5
mount:
  rideable: true
  mount_type: flying
  required_item_id: PW-ENT-ITEM-beakon-saddle
  required_item_name: Beakon Saddle
partner_skill:
  name: Thunderous
  description: "Can be ridden as a flying mount. Changes the player's attack type to Electric while mounted."
  required_item_id: PW-ENT-ITEM-beakon-saddle
mounting_mechanic_id: PW-MECH-mounting
---

## Fact: Overview
{game_version: 1.0}
{source: doc-wiki-gg-beakon}
{confidence: source_confirmed}

Beakon (Paldeck #096) is an Electric-element mid-game flying Pal. Its Partner Skill, **Thunderous**, enables riding as a flying mount and changes the player's attack type to Electric while mounted {source: doc-wiki-gg-beakon}. It unlocks at Technology Level 34 and is faster than Vanwyrm {source: doc-wiki-gg-rideable-pals}.

## Fact: Stats
{game_version: 1.0}
{source: doc-wiki-gg-beakon}
{confidence: source_confirmed}

- **HP**: 105
- **Attack**: 115
- **Defense**: 80

Available as structured frontmatter (`stats.*`).

## Fact: Movement
{game_version: 1.0}
{source: doc-wiki-gg-beakon}
{confidence: source_confirmed}

- **Walk Speed**: 200
- **Run Speed**: 750
- **Ride Sprint Speed**: 1200
- **Stamina**: 160

Available as structured frontmatter (`movement.*`).

## Fact: Work Suitability
{game_version: 1.0}
{source: doc-wiki-gg-beakon}
{confidence: source_confirmed}

- **Generating Electricity Lv 4**
- **Gathering Lv 2**
- **Transporting Lv 5**

Available as structured frontmatter (`work_suitability[]`).

## Fact: Saddle requirement
{game_version: 1.0}
{source: doc-wiki-gg-rideable-pals}
{confidence: source_confirmed}

Flying Beakon requires the Beakon Saddle. See [Beakon Saddle](../items/beakon-saddle.md) for technology level, point cost, and crafting details. The level requirement is **34** per the Beakon Saddle page {source: doc-wiki-gg-beakon} and the Rideable Pals page {source: doc-wiki-gg-rideable-pals}. The general mounting rule is defined in [Mount Mechanics](../../mechanics/mounting.md).
