---
id: PW-TOP-player-progression-planning
title: "Player Progression Planning"
aliases: [progression planner, what to do next, unified planner, action planner]
record_type: topic
game_version: "1.0"
status: needs-verification
confidence: source_confirmed
last_reviewed: 2026-07-23
record_depth: 3
related:
  - PW-TOP-base-operations-planning
  - PW-TOP-breeding-and-cake
  - PW-TOP-combat-preparation-planning
  - PW-TOP-flying-mounts
tags: [progression, planning, orchestration, actions]
---

## Overview

The Unified Player Progression Planner connects all existing domain systems
(breeding, base, combat, mounts, technologies, items, facilities, encounters)
into a single deterministic planner that recommends the highest-value next
actions for any player state and goal.

## Fact: Representing Player State

{game_version: 1.0}
{confidence: cross_referenced}

Player state is represented as a structured, serializable object with explicit
distinctions between known, absent, and unknown values.

### Core fields

| Field | Type | Description |
|-------|------|-------------|
| player_level | int (1-60) | Current player level |
| available_pals | list[str] | Pal slugs in roster |
| known_pals | dict[str, tri_state] | Known/absent/unknown Pal knowledge |
| preferred_team | list[str] | Current active team |
| base_workers | list[str] | Pals assigned to base |
| unlocked_technologies | dict[str, tri_state] | Technology unlock state |
| built_facilities | dict[str, tri_state] | Built facility state |
| owned_items | dict[str, int] | Item quantities |
| completed_encounters | dict[str, tri_state] | Encounter completion state |
| breeding_available | tri_state | Breeding Farm built? |
| worker_limit | int | Base worker cap |
| team_size | int | Party size |
| input_mode | partial/complete/goal | How to treat missing data |

### Input modes

- **partial**: Only supplied facts are known. Missing data is unknown.
- **complete_snapshot**: Unlisted entities are considered absent.
- **goal_specific**: Minimal state sufficient for a single goal.

### Unknown vs Absent

Unknown and absent are distinct:
- **unknown**: Not specified; the planner may recommend verification.
- **absent**: Explicitly confirmed as not owned/built/unlocked.
- **present**: Confirmed as owned/built/unlocked.

## Understanding Capabilities

{game_version: 1.0}
{confidence: source_confirmed}

Capabilities are derived from state and existing canonical data. They describe
what a player can do, not what they have.

### Supported capabilities

| Capability | Required State |
|------------|---------------|
| Flying Traversal | Flying mount obtained + saddle |
| Ground Traversal | Rideable ground Pal |
| Breeding Enabled | Breeding Farm + player level ≥ 19 |
| Cake Production | Cooking Pot/Mill + player level ≥ 19 |
| Ingot Production | Furnace + player level ≥ 10 |
| Electricity Generation | Power Generator + player level ≥ 26 |
| Cooling | Cooler + player level ≥ 15 |
| Technology Tier N | player level ≥ (N-1) × 15 + 1 |

Capabilities are derived (not canonical facts) and labeled as such.

## Selecting Goals

{game_version: 1.0}
{confidence: source_confirmed}

The planner supports explicit goal types:

| Goal Type | Description | Example Target |
|-----------|-------------|----------------|
| general_progression | Improve overall capability | — |
| obtain_pal | Acquire a specific Pal | anubis |
| prepare_encounter | Get ready for an encounter | jetragon-legendary |
| defeat_encounter | Defeat an encounter | anubis-field-boss |
| capture_encounter | Capture an encounter target | frostallion-legendary |
| unlock_technology | Unlock a specific tech | nitewing_saddle |
| build_facility | Construct a facility | breeding_farm |
| craft_item | Create an item | cake |
| enable_breeding | Start breeding | — |
| improve_base | Strengthen base operations | — |
| improve_traversal | Get a better mount | — |
| improve_combat_team | Upgrade combat roster | — |
| complete_production_chain | Finish a production chain | cake |

## Interpreting Next Actions

{game_version: 1.0}
{confidence: source_confirmed}

Each recommended action includes:

- **Label** — What to do (e.g., "Build Breeding Farm")
- **Type** — Action category (acquire, unlock, build, craft, etc.)
- **Confidence** — Evidence quality (cross_referenced, source_confirmed, unverified)
- **Category** — factual, derived, or heuristic
- **Score** — Deterministic ranking score
- **Rationale** — Why this action was selected
- **Prerequisites** — What must be true first
- **Unlocks** — What becomes possible afterward
- **Rejected alternatives** — What was considered but not selected

## Dependency Chains

{game_version: 1.0}
{confidence: source_confirmed}

Actions form dependency chains. Each action's prerequisites must be satisfied
before it can be recommended. The planner simulates state transitions to
build multi-step plans.

Example chain for obtaining a flying mount:
1. Reach Level 15 (prerequisite for Nitewing Saddle)
2. Unlock Nitewing Saddle technology
3. Craft Nitewing Saddle (requires Fiber, Cloth, Ingot, Leather, Paldium)
4. Capture or obtain Nitewing
5. Equip saddle → Flying Traversal capability unlocked

## Breeding vs Capture Decisions

{game_version: 1.0}
{confidence: source_confirmed}

For obtaining Pals, the planner evaluates:

- **Breeding path**: Requires Breeding Farm, Cake production, and specific
  parent Pals. Slower but deterministic and reproducible.
- **Capture path**: Requires encounter preparation, spheres, and traversal.
  Faster but may require higher player level or combat readiness.
- **Unknown path**: No canonical acquisition data available.

The planner does not claim one method is easier without an explicit criterion
(generations, cake cost, level requirement, confidence).

## Base and Production Dependencies

{game_version: 1.0}
{confidence: source_confirmed}

Base operations require:

1. **Workforce**: Pals with matching work suitability levels
2. **Facilities**: Required crafting stations built
3. **Technology**: Minimum unlock level
4. **Materials**: Upstream production chains complete

The planner delegates workforce analysis to the base operations planner and
does not duplicate its logic.

## Combat Preparation Dependencies

{game_version: 1.0}
{confidence: source_confirmed}

Combat readiness requires:

1. **Team composition**: Elemental advantages against target
2. **Player level**: Close to or above encounter level
3. **Equipment**: Heuristic tier recommendations
4. **Preparation items**: Spheres, healing, armor

The planner delegates team analysis to the combat preparation planner and
does not duplicate its logic.

## Travel and Mount Dependencies

{game_version: 1.0}
{confidence: source_confirmed}

Mount progression follows the canonical mount mechanical chain:

1. Pal must be rideable (canonical frontmatter flag)
2. Saddle technology must be unlocked
3. Saddle must be crafted from materials
4. Pal must be obtained (capture or breed)
5. Equipped saddle → traversal capability

The planner uses mount progression data from the existing mount knowledge
slice and saddle item records.

## Confidence and Uncertainty

{game_version: 1.0}
{confidence: source_confirmed}

The planner distinguishes confidence levels:

- **cross_referenced**: Confident — consistent across multiple sources
- **source_confirmed**: Confident the source exists, less confident in accuracy
- **unverified**: Not yet verified — labeled with warnings
- **contested**: Conflicting evidence — withheld when possible

Weak evidence is penalized in ranking. Actions based on unverified data are
clearly labeled with evidence warnings.

## Planner CLI

{game_version: 1.0}
{confidence: source_confirmed}

```bash
# Assess current state
python3 -m palworld_kb.progression assess --state player-state.yaml

# Generate full progression plan
python3 -m palworld_kb.progression plan \
  --state player-state.yaml \
  --goal obtain_pal \
  --target anubis \
  --optimize fastest_progress \
  --limit 5

# Show immediate next actions
python3 -m palworld_kb.progression next \
  --state player-state.yaml \
  --goal general_progression \
  --limit 3

# Explain a specific action in a plan
python3 -m palworld_kb.progression explain \
  --plan plan.json --action 2
```

### Optimization modes

| Mode | Description |
|------|-------------|
| balanced | Combine all factors equally |
| fastest_progress | Fewest prerequisite steps |
| highest_leverage | Most downstream capabilities unlocked |
| lowest_disruption | Fewest roster/team/base changes |
| evidence_first | Prefer highly supported recommendations |
| goal_specific | Domain-specific priorities for the goal |

### State file format

```yaml
player_level: 14
available_pals:
  - lamball
  - cattiva
  - foxparks
unlocked_technologies:
  nitewing_saddle: present
built_facilities:
  campfire: present
input_mode: partial
state_confidence: confirmed
```

## Examples

### Example 1: New player asking what to do next

State: Level 1 with starter Pals. The planner recommends reaching Level 15 to
unlock Nitewing Saddle, building basic production chains (food, wood, stone),
and defeating nearby low-level encounters.

### Example 2: Player wanting to obtain Anubis

State: Level 25 with breeding-available Pals. The planner evaluates breeding
paths (Bushi + Penking is the cheapest fixed pair), recommends building a
Breeding Farm if absent, and preparing Cake production chain. Alternative:
capture Anubis field boss (Lv47, requires higher level).

### Example 3: Player wanting to begin breeding

State: Level 19+. The planner recommends building a Breeding Farm, setting
up the Cake production chain (requires Cooking Pot, Mill, Ranch, and workers
for Kindling, Planting, Farming, Transporting), and acquiring parent Pals.

### Example 4: Player preparing for a midgame boss (Anubis, Lv47)

State: Level 35, combat roster includes Beakon, Jormuntide. The planner
identifies elemental advantages (Water, Grass, Ground), recommends obtaining
Water-type Pals (Penking, Azurobe) and leveling up, and flags the level gap.

### Example 5: Player missing an electricity-capable worker

State: Level 26+ with Power Generator built. The planner uses the base
workforce planner to identify gaps: no Pal with Generating Electricity Lv2+.
It recommends capturing or breeding a Pal with that suitability (e.g.,
Helzephyr, Univolt, or Dazzi).

### Example 6: Player wanting a better flying mount

State: Level 14 with Nitewing. The planner identifies Vanwyrm as the next
tier (Lv21, 850 sprint speed), recommends leveling up, unlocking Vanwyrm
Saddle, and obtaining Vanwyrm (capture or breed from breeding data).

### Example 7: Player blocked from crafting a target item

State: Missing materials for a saddle. The planner traces the production
chain: the bottleneck is Ingots (need Furnace + Mining + Ore). Recommends
building a Furnace, assigning Mining workers, and setting up ore production.

### Example 8: Late-game player choosing among high-leverage actions

State: Level 44, all base facilities, several legendaries remaining. The
planner ranks obtaining a legendary (Frostallion, Paladius, Necromus,
Jetragon), unlocking electricity-dependent production, and breeding for
combat-optimized Pals.

## Limitations

{game_version: 1.0}
{confidence: unverified}

1. **Acquisition paths** are limited to breeding and encounter records. Field
   capture locations and spawn conditions are not yet canonical.
2. **Equipment recommendations** use heuristic tiers, not canonical item records.
3. **Passive skills** and trait optimization are not modeled.
4. **Exact damage formulas** are not available.
5. **Version awareness** is limited — claims without version tags are treated
   as active but may be outdated.
6. **The planner requires explicit state** — it cannot infer player roster from
   vague descriptions.
7. **Multi-step planning** simulates guaranteed transitions only. Uncertain
   rewards (e.g., capturing a low-probability Pal) are not modeled.
8. **Encounter coordinates** are approximate and should be confirmed in-game.
9. **Breeding path computation** is bounded to high-value targets; not all
   2,500+ breeding pairs are evaluated exhaustively.
10. **Mount progression** covers flying mounts only. Ground mounts are not yet
    canonicalized.
