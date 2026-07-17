---
id: PW-ENT-ITEM-beakon-saddle
title: "Beakon Saddle"
aliases: []
record_type: entity
entity_type: item
game_version: "1.0"
status: needs-verification
confidence: source_confirmed
last_reviewed: 2026-07-16
last_verified:
record_depth: 2
related: [PW-ENT-PAL-beakon, PW-MECH-mounting]
sources: [doc-wiki-gg-beakon, doc-wiki-gg-rideable-pals]
superseded_by:
tags: [item, saddle, pal-gear, key-item]
item_category: saddle
pal_id: PW-ENT-PAL-beakon
technology:
  unlock_level: 34
  point_cost: 3
  technology_type: regular
crafting:
  workstation_id: null
  workstation_name: Pal Gear Workbench
  recipe:
    - item: Leather
      quantity: 20
    - item: Cloth
      quantity: 10
    - item: Ingot
      quantity: 20
    - item: Electric Organ
      quantity: 20
    - item: Paldium Fragment
      quantity: 25
function:
  enables_mount_for:
    - PW-ENT-PAL-beakon
mounting_mechanic_id: PW-MECH-mounting
---

## Fact: Overview
{game_version: 1.0}
{source: doc-wiki-gg-beakon}
{confidence: source_confirmed}

The Beakon Saddle is a piece of Pal Gear used to unlock Beakon's Partner Skill, **Thunderous**, enabling it to be ridden as a flying mount {source: doc-wiki-gg-beakon}.

## Fact: Technology requirement
{game_version: 1.0}
{source: doc-wiki-gg-beakon}
{confidence: source_confirmed}

The Beakon Saddle is unlocked at **Technology Level 34** for **3 Technology Points** {source: doc-wiki-gg-beakon}. The Rideable Pals page independently confirms Level 34 {source: doc-wiki-gg-rideable-pals}. Available as structured frontmatter (`technology.*`).

## Fact: Crafting
{game_version: 1.0}
{source: doc-wiki-gg-beakon}
{confidence: source_confirmed}

Crafted at the **Pal Gear Workbench** with these materials:

| Material | Quantity |
|----------|----------|
| Leather | 20 |
| Cloth | 10 |
| Ingot | 20 |
| Electric Organ | 20 |
| Paldium Fragment | 25 |

Workload: 200 {source: doc-wiki-gg-beakon}. Recipe available as structured frontmatter (`crafting.recipe[]`).
