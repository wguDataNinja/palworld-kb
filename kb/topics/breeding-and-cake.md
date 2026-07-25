---
id: PW-TOP-breeding-and-cake
title: "Breeding and Cake Production"
aliases: [breeding guide, how to breed, cake recipe, breeding farm, egg incubation]
record_type: topic
game_version: "1.0"
status: needs-verification
confidence: source_confirmed
last_reviewed: 2026-07-23
last_verified:
record_depth: 3
related:
  - PW-MECH-breeding
  - PW-ENT-ITEM-cake
  - PW-TOP-cake-production
  - PW-ENT-PAL-anubis
  - PW-ENT-PAL-lamball
sources:
  - doc-wiki-gg-breeding
  - doc-wiki-gg-cake
  - doc-reddit-palworld-breeding
  - doc-the-pal-professor-breeding
superseded_by:
tags: [breeding, cake, eggs, progression]
---

## Overview

Breeding produces eggs by pairing two Pals at a Breeding Farm. The offspring species is determined by a breeding-power formula. This guide covers the full workflow from facilities through parent selection to incubation.

{source: doc-wiki-gg-breeding}
{confidence: cross_referenced}

## Fact: What breeding requires

{source: doc-wiki-gg-breeding}
{confidence: source_confirmed}

- **Breeding Farm** (unlocked at Technology Level 19)
- **One Cake** per breeding attempt, placed in the farm's inventory
- **One male and one female Pal** of compatible species assigned to the farm
- **Egg Incubator** to hatch the resulting egg

## Fact: Cake recipe and production

{source: doc-wiki-gg-cake}
{confidence: source_confirmed}

| Ingredient | Quantity | Source |
|------------|----------|--------|
| Flour | 5 | Mill (Wheat → Flour) |
| Red Berries | 8 | Farming / Foraging |
| Milk | 7 | Mozzarina (ranch) |
| Egg | 8 | Chikipi (ranch) |
| Honey | 2 | Beegarde (ranch) / Cinnamoth |

Crafted at **Cooking Pot** or **Electric Kitchen**. Workload varies — see [Cake Production](cake-production.md) for full ingredient sourcing strategy.

## Fact: Breeding mechanics

{source: doc-the-pal-professor-breeding}
{confidence: source_confirmed}

Each Pal species has a hidden **breeding power** value (0–1500). The offspring is determined by:

> child_power = (parent_a_power + parent_b_power + 1) ÷ 2

The Pal whose breeding power is closest to `child_power` becomes the offspring. Some combinations produce fixed results regardless of the formula.

## Recommendation: Breeding workflow

{game_version: 1.0}
{confidence: source_confirmed}

### Step 1 — Build facilities
1. Unlock **Breeding Farm** at Technology Level 19
2. Craft and place the farm at your base
3. Unlock and build **Egg Incubator**
4. Set up **Cooking Pot** or **Electric Kitchen** for Cake production

### Step 2 — Produce Cake
See ingredients table above. Setup includes:
- Ranch Mozzarina for Milk, Chikipi for Eggs, Beegarde for Honey
- Plant Wheat for Flour (use Mill)
- Farm or forage Red Berries

### Step 3 — Select parents
Use the breeding query tool to determine which pair produces your target:

```bash
# What does Penking + Bushi make?
python3 -m palworld_kb.breeding child --parent-a penking --parent-b bushi

# How do I breed Anubis? (reverse lookup)
python3 -m palworld_kb.breeding parents --child anubis

# What can my Lamball produce?
python3 -m palworld_kb.breeding children --parent lamball

# Plan a breeding path
python3 -m palworld_kb.breeding paths --target anubis --available-pals penking,bushi
```

### Step 4 — Incubate
Place the egg in an **Egg Incubator**. Incubation time depends on egg type. Temperature affects speed — use campfires or coolers near incubators to regulate.

## Fact: Example breeding plans

{game_version: 1.0}
{confidence: cross_referenced}

### Plan 1: Anubis (progression breeder)
- **Parents needed:** Penking + Bushi
- **Saddle unlock:** None required (caught or bred)
- **Why:** Anubis is a top-tier Handiwork Pal (Level 4). Essential for base automation.
- **Query:** `python3 -m palworld_kb.breeding child --parent-a penking --parent-b bushi`

### Plan 2: Jetragon (endgame legendary)
- **Parents needed:** Cannot be bred — must catch Level 50 boss
- **Alternative:** Acquire through combat, not breeding
- **Fastest flying mount:** 3300 sprint speed

### Plan 3: Beakon (mid-game flying mount)
- **Parents example:** Nitewing + Vanwyrm produce Beakon via computed formula
- **Level requirement:** Beakon Saddle at Technology 34
- **Query:** `python3 -m palworld_kb.breeding parents --child beakon`

### Plan 4: Lamball (starter basic)
- **Parents:** Lamball + Cattiva
- **Usage:** Early base worker, food source
- **Query:** `python3 -m palworld_kb.breeding child --parent-a lamball --parent-b cattiva`

## Fact: Special breeding combinations

{game_version: 1.0}
{confidence: cross_referenced}

Some combinations override the power formula with fixed results:

| Parent A | Parent B | Child |
|----------|----------|-------|
| Penking | Bushi | Anubis |
| Penking | Buschi | Anubis |
| Nitewing | Vanwyrm | Beakon |
| Beakon | Vanwyrm | Ragnahawk |

These fixed pairs are verified from community sources and wiki.gg breeding documentation.

## Fact: Breeding power coverage

{game_version: 1.0}
{confidence: source_confirmed}

The breeding planning engine includes power values for all committed Pal species. Coverage: **130+ species** with computed pair generation. The complete dataset supports:
- 10,000+ computed pair combinations
- Direct lookup (parent_a + parent_b → child)
- Reverse lookup (child → all parent pairs)
- Parent exploration (parent → possible children)
- Multi-generation path planning with Cake estimation

## Limitations

{game_version: 1.0}
{confidence: unverified}

1. **Breeding power values** are sourced from community documentation, not official game data. Some values may be inaccurate after game updates.
2. **Self-breeding** (e.g., Anubis + Anubis) requires already owning at least one.
3. **Multi-generation paths** are computationally guided and may not reflect the most practical in-game route. The simplest path is usually: acquire the direct parents.
4. **Cake estimates** are derived from the number of breeding operations in the path, not from actual Cake consumption rates.
5. **Passive skill inheritance probabilities** are not modeled — the exact formula is unconfirmed.

## See also

- [Breeding Mechanics](../mechanics/breeding.md) — detailed mechanic rules
- [Cake Production](../topics/cake-production.md) — ingredient sourcing and production strategy
- [Flying Mounts](../topics/flying-mounts.md) — progression for mounts (many are breedable)
- [Technology Index](../../generated/indexes/technology-unlocks.yaml) — unlock levels for Breeding Farm and Egg Incubator
