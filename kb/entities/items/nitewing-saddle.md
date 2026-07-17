---
id: PW-ENT-ITEM-nitewing-saddle
title: "Nitewing Saddle"
aliases: []
record_type: entity
entity_type: item
game_version: "1.0"
status: needs-verification
confidence: source_confirmed
last_reviewed: 2026-07-16
last_verified:
record_depth: 2
related: [PW-ENT-PAL-nitewing, PW-MECH-mounting]
sources: [doc-wiki-gg-nitewing-saddle, doc-paldb-nitewing-saddle, doc-game8-nitewing-saddle]
superseded_by:
tags: [item, saddle, pal-gear, key-item]
item_category: saddle
pal_id: PW-ENT-PAL-nitewing
technology:
  unlock_level: 15
  point_cost: 2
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
      quantity: 15
    - item: Fiber
      quantity: 20
    - item: Paldium Fragment
      quantity: 20
function:
  enables_mount_for:
    - PW-ENT-PAL-nitewing
mounting_mechanic_id: PW-MECH-mounting
---

## Fact: Overview
{game_version: 1.0}
{source: doc-wiki-gg-nitewing-saddle}
{confidence: source_confirmed}

The Nitewing Saddle is a piece of Pal Gear used to unlock Nitewing's Partner Skill, **Travel Companion**, enabling it to be ridden as a flying mount. It is stored in the Key Items section of the player's inventory. Once crafted, Pal Gear does not need to be repeatedly equipped {source: doc-wiki-gg-nitewing-saddle}.

## Fact: Technology requirement
{game_version: 1.0}
{source: doc-wiki-gg-nitewing-saddle}
{confidence: source_confirmed}
{verification_method: [wiki]}

The Nitewing Saddle is unlocked at **Technology Level 15** for **2 Technology Points** {source: doc-wiki-gg-nitewing-saddle}. PalDB and Game8 independently confirm Technology Level 15 {source: doc-paldb-nitewing-saddle}. Game8 confirms Level 15 {source: doc-game8-nitewing-saddle}. These values are also available as structured frontmatter fields (`technology.unlock_level`, `technology.point_cost`) for deterministic retrieval.

## Fact: Crafting
{game_version: 1.0}
{source: doc-wiki-gg-nitewing-saddle}
{confidence: source_confirmed}
{verification_method: [wiki]}

Crafted at the **Pal Gear Workbench** with these materials:

| Material | Quantity |
|----------|----------|
| Leather | 20 |
| Cloth | 10 |
| Ingot | 15 |
| Fiber | 20 |
| Paldium Fragment | 20 |

Workload: 300 {source: doc-wiki-gg-nitewing-saddle}. PalDB reports workload 30000 — values may use different units. The workload value is contested; no single canonical value is set. Materials confirmed across wiki.gg, PalDB, and Game8 {source: doc-paldb-nitewing-saddle}. Game8 materials match {source: doc-game8-nitewing-saddle}. Recipe also available as structured frontmatter array (`crafting.recipe[]`) for deterministic retrieval.

## Fact: Internal identifier
{game_version: 1.0}
{source: doc-paldb-nitewing-saddle}
{confidence: source_confirmed}

Internal technology identifier: **SkillUnlock_HawkBird** {source: doc-paldb-nitewing-saddle}. The PalDB item code is SkillUnlock_HawkBird; the icon resource name is SkillUnlock_Saddle.
