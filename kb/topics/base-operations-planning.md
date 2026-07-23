---
id: PW-TOP-base-operations-planning
title: "Base Operations Planning"
aliases: [base planner, workforce planner, work suitability guide, base staffing]
record_type: topic
game_version: "1.0"
status: needs-verification
confidence: source_confirmed
last_reviewed: 2026-07-23
last_verified:
record_depth: 3
related:
  - PW-MECH-breeding
  - PW-TOP-breeding-and-cake
  - PW-TOP-cake-production
sources:
  - doc-wiki-gg-breeding
  - doc-wiki-gg-cake
superseded_by:
tags: [base, work, staffing, production, facilities]
---

## Overview

Base operations planning connects Pal work suitability to facility requirements and production goals. This guide covers work types, worker selection, role conflicts, production chains, and roster gap analysis.

## Fact: How work suitability functions

{game_version: 1.0}
{confidence: source_confirmed}

Each Pal has up to 12 work suitability types with levels from 1 to 5 (some Pals exceed 5 for legendary forms). The higher the level, the more efficient the Pal is at that task. Pals automatically perform any work they are suited for at their base.

### Work types

| Work Type | Facilities | Key Use |
|-----------|-----------|---------|
| Kindling | Campfire, Furnace, Cooking Pot | Cooking, smelting, ore processing |
| Watering | Plantation, Mill | Crop growth, milling |
| Planting | Plantation | Planting seeds |
| Generating Electricity | Power Generator | Powered production |
| Handiwork | Workbench, Assembly Line | Item crafting, base construction |
| Gathering | Berry Plantation, Tree Farm | Resource collection |
| Lumbering | Logging Site | Wood production |
| Mining | Stone Pit, Ore Mine, Crusher | Stone, ore, paldium |
| Medicine Production | Medicine Workbench | Medicine crafting |
| Cooling | Cooler, Refrigerated Crusher | Food preservation, refrigeration |
| Transporting | All facilities | Moving items between facilities |
| Farming | Ranch | Ranch production (milk, eggs, honey) |

## Recommendation: Interpreting suitability levels

{game_version: 1.0}
{confidence: source_confirmed}

- **Level 1**: Can perform the task at base speed
- **Level 2–3**: Noticeably faster; preferred for production-critical roles
- **Level 4–5**: Very fast; ideal for bottleneck work
- **Level 6+**: Legendary/exclusive Pals (e.g., Jormuntide Ignis Lv7 Kindling)

## Recommendation: Focused versus multi-role workers

{game_version: 1.0}
{confidence: cross_referenced}

A Pal with many work types may seem versatile, but versatility creates role-conflict risk. A Pal assigned to one job may wander to another task it is also suited for, reducing reliability.

**Focused workers** (1–2 work types): Predictable assignment, low conflict.

**Multi-role workers** (3+ work types): Flexible coverage, higher conflict risk.

The planner models both coverage benefit and conflict risk.

## Fact: Production chains

{game_version: 1.0}
{confidence: source_confirmed}

### Cake Production
- **Facilities:** Cooking Pot, Mill, Ranch (Mozzarina, Chikipi, Beegarde)
- **Jobs:** Kindling, Planting, Farming, Transporting
- **Output:** Cake (required for breeding)

### Ingot Production
- **Facilities:** Furnace, Improved Furnace
- **Jobs:** Kindling, Mining, Transporting
- **Inputs:** Ore, Coal, Wood

### Basic Food
- **Facilities:** Cooking Pot, Plantation
- **Jobs:** Kindling, Planting, Watering, Transporting

### Wood
- **Facilities:** Logging Site
- **Jobs:** Lumbering, Transporting

### Stone and Mining
- **Facilities:** Stone Pit, Ore Mine, Crusher
- **Jobs:** Mining, Transporting

### Electricity
- **Facilities:** Power Generator
- **Jobs:** Generating Electricity

### Cooling
- **Facilities:** Cooler, Refrigerated Crusher
- **Jobs:** Cooling

### Medicine
- **Facilities:** Medicine Workbench, Electric Medicine Workbench
- **Jobs:** Medicine Production, Transporting

## CLI usage

```bash
# Find Pals for a specific job
python3 -m palworld_kb.base workers --work Kindling --minimum-level 3

# Compare workers across jobs
python3 -m palworld_kb.base compare --pals anubis,digtoise --work mining,handiwork,transporting

# Plan a workforce
python3 -m palworld_kb.base plan --requirements "Mining:2:2,Kindling:1:1,Transporting:1:1" --max-workers 5

# Plan for a production chain
python3 -m palworld_kb.base chain --name cake

# Analyze your roster
python3 -m palworld_kb.base roster --available-pals lamball,cattiva,anubis --profile general
```

## Example: Generated workforce plans

### Example 1: Starter general-purpose base
```
python3 -m palworld_kb.base plan \
  --requirements "Kindling:1:1,Planting:1:1,Watering:1:1,Handiwork:1:1,Transporting:1:1,Mining:1:1,Lumbering:1:1,Gathering:1:1" \
  --max-workers 5
```
Expected: Multi-role Pals cover multiple jobs. Some coverage gaps for jobs with no available suited Pal.

### Example 2: Mining and ingot base
```
python3 -m palworld_kb.base chain --name ingots
```
Expected: Miners focused on Mining Lv2+, with Kindling for furnaces and Transporting for materials.

### Example 3: Cake production base
```
python3 -m palworld_kb.base chain --name cake
```
Expected: Kindling for cooking, Planting for wheat, Farming for ranch products, Transporting for logistics.

### Example 4: Compact workforce (strict limit)
```
python3 -m palworld_kb.base plan \
  --requirements "Kindling:2:1,Mining:2:1,Handiwork:2:1,Transporting:1:1" \
  --max-workers 3
```
Expected: Selection favors multi-role Pals to cover more jobs per worker.

### Example 5: Roster gap analysis
```
python3 -m palworld_kb.base roster --available-pals lamball,cattiva,foxparks --profile general
```
Expected: Identifies uncovered jobs and recommends most valuable missing Pals.

## Limitations

{game_version: 1.0}
{confidence: unverified}

1. **Production rates** are not modeled. The planner knows which Pals are suited for which jobs but not how fast they produce.
2. **Passive skill effects** on work speed are not included. Skills like "Serious" or "Artisan" improve speed but are Pal-specific and not in the suitability data.
3. **SAN and food consumption** are not modeled. Pals with lower SAN work slower; food restores SAN.
4. **Nocturnal behavior** is noted in the profile but does not affect planning recommendations.
5. **Condensation bonuses** and **Pal Soul enhancements** are not accounted for.
6. **Work assignment priority** (which task a multi-role Pal chooses first) follows game logic that is not fully documented.

## See also

- [Breeding and Cake Production](breeding-and-cake.md) — Cake chain details
- [Cake Production](cake-production.md) — ingredient sourcing
- [Breeding Mechanics](../mechanics/breeding.md) — breeding facility requirements
