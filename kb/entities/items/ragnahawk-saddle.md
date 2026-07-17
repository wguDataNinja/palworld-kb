---
id: PW-ENT-ITEM-ragnahawk-saddle
title: "Ragnahawk Saddle"
aliases: []
record_type: entity
entity_type: item
game_version: "1.0"
status: needs-verification
confidence: source_confirmed
last_reviewed: 2026-07-16
last_verified:
record_depth: 2
related: [PW-ENT-PAL-ragnahawk, PW-MECH-mounting]
sources: [doc-wiki-gg-ragnahawk, doc-wiki-gg-rideable-pals]
superseded_by:
tags: [item, saddle, pal-gear, key-item]
item_category: saddle
pal_id: PW-ENT-PAL-ragnahawk
technology:
  unlock_level: 37
  point_cost: 3
  technology_type: regular
crafting:
  workstation_id: null
  workstation_name: Pal Gear Workbench
  recipe:
    - item: Leather
      quantity: 25
    - item: Cloth
      quantity: 15
    - item: Ingot
      quantity: 20
    - item: Flame Organ
      quantity: 20
    - item: Paldium Fragment
      quantity: 25
function:
  enables_mount_for:
    - PW-ENT-PAL-ragnahawk
mounting_mechanic_id: PW-MECH-mounting
---

## Fact: Overview
{game_version: 1.0}
{source: doc-wiki-gg-ragnahawk}
{confidence: source_confirmed}

The Ragnahawk Saddle is a piece of Pal Gear used to unlock Ragnahawk's Partner Skill, **Flame Wing**, enabling it to be ridden as a flying mount {source: doc-wiki-gg-ragnahawk}.

## Fact: Technology requirement
{game_version: 1.0}
{source: doc-wiki-gg-ragnahawk}
{confidence: source_confirmed}

The Ragnahawk Saddle is unlocked at **Technology Level 37** for **3 Technology Points** {source: doc-wiki-gg-ragnahawk}. The Rideable Pals page independently confirms Level 37 {source: doc-wiki-gg-rideable-pals}. Available as structured frontmatter (`technology.*`).

## Fact: Crafting
{game_version: 1.0}
{source: doc-wiki-gg-ragnahawk}
{confidence: source_confirmed}

Crafted at the **Pal Gear Workbench** with these materials:

| Material | Quantity |
|----------|----------|
| Leather | 25 |
| Cloth | 15 |
| Ingot | 20 |
| Flame Organ | 20 |
| Paldium Fragment | 25 |

Workload: 200 {source: doc-wiki-gg-ragnahawk}. Recipe available as structured frontmatter (`crafting.recipe[]`).
