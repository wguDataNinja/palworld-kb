---
id: PW-ENT-PAL-ragnahawk
title: "Ragnahawk"
aliases: []
record_type: entity
entity_type: pal
game_version: "1.0"
status: needs-verification
confidence: unverified
last_reviewed: 2026-07-16
last_verified:
record_depth: 2
related: [PW-TOP-flying-mounts, PW-ENT-PAL-beakon, PW-ENT-ITEM-ragnahawk-saddle, PW-MECH-mounting]
sources: [doc-wiki-gg-ragnahawk, doc-wiki-gg-rideable-pals]
superseded_by:
tags: [pal, flying, late-game]
paldeck_number: "104"
elements: [Fire]
stats:
  hp: 95
  attack: 105
  defense: 120
movement:
  walk_speed: 200
  run_speed: 800
  ride_sprint_speed: 1300
  stamina: 150
work_suitability:
  - type: Kindling
    level: 3
  - type: Transporting
    level: 3
mount:
  rideable: true
  mount_type: flying
  required_item_id: PW-ENT-ITEM-ragnahawk-saddle
  required_item_name: Ragnahawk Saddle
partner_skill:
  name: Flame Wing
  description: "Can be ridden as a flying mount. Changes the player's attack type to Fire while mounted."
  required_item_id: PW-ENT-ITEM-ragnahawk-saddle
mounting_mechanic_id: PW-MECH-mounting
---

## Fact: Overview
{game_version: 1.0}
{source: doc-wiki-gg-ragnahawk}
{confidence: source_confirmed}

Ragnahawk (Paldeck #104) is a Fire-element late-game flying Pal. Its Partner Skill, **Flame Wing**, enables riding as a flying mount and changes the player's attack type to Fire while mounted {source: doc-wiki-gg-ragnahawk}. It unlocks at Technology Level 37 and is the fastest non-Legendary flying mount {source: doc-wiki-gg-rideable-pals}.

## Fact: Stats
{game_version: 1.0}
{source: doc-wiki-gg-ragnahawk}
{confidence: source_confirmed}

- **HP**: 95
- **Attack**: 105
- **Defense**: 120

Available as structured frontmatter (`stats.*`).

## Fact: Movement
{game_version: 1.0}
{source: doc-wiki-gg-ragnahawk}
{confidence: source_confirmed}

- **Walk Speed**: 200
- **Run Speed**: 800
- **Ride Sprint Speed**: 1300
- **Stamina**: 150

Available as structured frontmatter (`movement.*`).

## Fact: Work Suitability
{game_version: 1.0}
{source: doc-wiki-gg-ragnahawk}
{confidence: source_confirmed}

- **Kindling Lv 3**
- **Transporting Lv 3**

Available as structured frontmatter (`work_suitability[]`).

## Fact: Saddle requirement
{game_version: 1.0}
{source: doc-wiki-gg-ragnahawk}
{confidence: source_confirmed}

Flying Ragnahawk requires the Ragnahawk Saddle. See [Ragnahawk Saddle](../items/ragnahawk-saddle.md) for technology level, point cost, and crafting details. The general mounting rule is defined in [Mount Mechanics](../../mechanics/mounting.md).
