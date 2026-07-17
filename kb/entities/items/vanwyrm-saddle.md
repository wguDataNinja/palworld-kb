---
id: PW-ENT-ITEM-vanwyrm-saddle
title: "Vanwyrm Saddle"
aliases: []
record_type: entity
entity_type: item
game_version: "1.0"
status: needs-verification
confidence: source_confirmed
last_reviewed: 2026-07-16
last_verified:
record_depth: 2
related: [PW-ENT-PAL-vanwyrm, PW-MECH-mounting]
sources: [doc-wiki-gg-vanwyrm, doc-wiki-gg-rideable-pals]
superseded_by:
tags: [item, saddle, pal-gear, key-item]
item_category: saddle
pal_id: PW-ENT-PAL-vanwyrm
technology:
  unlock_level: 21
  point_cost: 2
  technology_type: regular
crafting:
  workstation_id: null
  workstation_name: Pal Gear Workbench
  recipe:
    - item: Leather
      quantity: 20
    - item: Flame Organ
      quantity: 10
    - item: Ingot
      quantity: 15
    - item: Fiber
      quantity: 30
    - item: Paldium Fragment
      quantity: 20
function:
  enables_mount_for:
    - PW-ENT-PAL-vanwyrm
mounting_mechanic_id: PW-MECH-mounting
---

## Fact: Overview
{game_version: 1.0}
{source: doc-wiki-gg-vanwyrm}
{confidence: source_confirmed}

The Vanwyrm Saddle is a piece of Pal Gear used to unlock Vanwyrm's Partner Skill, **Aerial Marauder**, enabling it to be ridden as a flying mount {source: doc-wiki-gg-vanwyrm}. It is stored in the Key Items section of the player's inventory.

## Fact: Technology requirement
{game_version: 1.0}
{source: doc-wiki-gg-vanwyrm}
{confidence: source_confirmed}
{verification_method: [wiki]}

The Vanwyrm Saddle is unlocked at **Technology Level 21** for **2 Technology Points** {source: doc-wiki-gg-vanwyrm}. The Rideable Pals wiki.gg page independently confirms Level 21 {source: doc-wiki-gg-rideable-pals}. These values are also available as structured frontmatter fields (`technology.unlock_level`, `technology.point_cost`).

## Fact: Crafting
{game_version: 1.0}
{source: doc-wiki-gg-vanwyrm}
{confidence: source_confirmed}
{verification_method: [wiki]}

Crafted at the **Pal Gear Workbench** with these materials:

| Material | Quantity |
|----------|----------|
| Leather | 20 |
| Flame Organ | 10 |
| Ingot | 15 |
| Fiber | 30 |
| Paldium Fragment | 20 |

Workload: 200 {source: doc-wiki-gg-vanwyrm}. Recipe available as structured frontmatter array (`crafting.recipe[]`).
