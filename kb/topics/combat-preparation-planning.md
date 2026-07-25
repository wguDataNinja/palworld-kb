---
id: PW-TOP-combat-preparation-planning
title: "Combat Preparation Planning"
aliases: [combat planner, team builder, boss guide, elemental strength, encounter guide]
record_type: topic
game_version: "1.0"
status: needs-verification
confidence: source_confirmed
last_reviewed: 2026-07-23
last_verified:
record_depth: 3
related:
  - PW-TOP-base-operations-planning
  - PW-TOP-breeding-and-cake
superseded_by:
tags: [combat, elements, encounters, bosses, preparation, team]
---

## Overview

Combat preparation connects Pal elements, encounter data, and equipment to recommend a team and preparation checklist for any target encounter.

## Fact: Elemental relationships

{game_version: 1.0}
{confidence: cross_referenced}

Palworld has 9 elements with offensive strengths and weaknesses:

| Attacker | Strong Against | Weak Against |
|----------|---------------|--------------|
| Neutral | Neutral | Dark |
| Fire | Grass, Ice | Water, Ground |
| Water | Fire, Ground | Electric, Grass |
| Electric | Water, Dragon | Ground, Grass |
| Grass | Electric, Ground | Fire, Water |
| Ice | Dragon, Ground | Fire, Water |
| Ground | Fire, Electric | Water, Grass |
| Dark | Neutral, Dark | Dragon |
| Dragon | Dark | Ice, Dragon |

{source: doc-wiki-gg-rideable-pals}
{confidence: cross_referenced}

### Dual-element interactions

When attacker or defender has multiple elements, check each matchup independently. The planner averages element scores across all combinations.

## Recommendation: Selecting a combat team

{game_version: 1.0}
{confidence: source_confirmed}

1. **Identify the target's elements** — Every Pal has 1-2 elements
2. **Select elemental advantage** — Bring Pals whose elements are strong against the target's elements
3. **Avoid elemental disadvantage** — Avoid Pals weak to the target's attack element
4. **Check combat stats** — HP, Attack, and Defense matter (available in canonical records)
5. **Consider active skills** — Pals with more skills offer tactical flexibility

## Fact: Encounter types

{game_version: 1.0}
{confidence: source_confirmed}

| Type | Capture | Repeatable | Example |
|------|---------|------------|---------|
| Field Boss | ✅ Yes | ✅ Yes | Chillet (Lv11), Anubis (Lv47) |
| Legendary | ✅ Yes | ❌ Limited | Jetragon (Lv50), Frostallion (Lv50) |
| Tower Boss | ❌ No | ✅ Yes | Zoe & Grizzbolt (Lv10) |

## CLI usage

```bash
# Elemental matchup
python3 -m palworld_kb.combat elements --attacker fire --defender grass

# Encounter details
python3 -m palworld_kb.combat encounter --id jetragon-legendary

# Plan a team
python3 -m palworld_kb.combat plan --encounter anubis-field-boss \
  --available-pals penking,bushi,azurobe --team-size 4

# Roster gap analysis
python3 -m palworld_kb.combat roster --encounter jetragon-legendary \
  --available-pals frostallion,anubis

# Preparation checklist
python3 -m palworld_kb.combat prepare --encounter frostallion-legendary \
  --objective capture
```

## Examples

### Example 1: Early field boss (Chillet, Lv11)
Ice/Dragon elements. Weak to Fire (counters Ice), Dragon (counters Ice), and Ice/Dragon (counters Dragon). A Foxparks (Fire) player's starter provides a strong counter.

### Example 2: Mid-game elemental counter (Anubis, Lv47)
Ground element. Weak to Water (2x) and Grass. Water-type Pals like Penking or Azurobe are strong choices. Grass Pals like Lyleen also work.

### Example 3: Tower boss (Zoe & Grizzbolt, Lv10)
Electric element. Not capturable. Ground-type Pals are strong against Electric. Bring a Ground Pal like Gumoss or Rushoar. Focus on survival and damage.

### Example 4: Legendary encounter (Jetragon, Lv50)
Dragon element. Weak to Ice. Frostallion is ideal. Bring heat-resistant armor (Mount Obsidian is volcanic). Legendary respawns after 1 hour if not captured.

### Example 5: Capture preparation (Frostallion, Lv50)
Ice element. Bring Fire-type Pals. Cold-resistant armor recommended. High-tier Spheres needed (Hyper/Ultra). Bring healing items.

### Example 6: Roster gap analysis
Given limited Pals, the planner identifies the missing elemental coverage and recommends the single most valuable Pal to acquire.

## Limitations

{game_version: 1.0}
{confidence: unverified}

1. **Active skills** are only available as frontmatter for a subset of Pals (the original Flying Mounts records). Most bulk-generated records have skills in prose sections only.
2. **Passive skill effects** on combat performance are not modeled.
3. **Exact damage calculations** are not available — the planner uses relative scoring.
4. **Equipment stats** use tier estimates rather than exact game values.
5. **Encounter coordinates** are approximate and should be confirmed in-game.
6. **Tower boss mechanics** (phases, special attacks) are not modeled in detail.
