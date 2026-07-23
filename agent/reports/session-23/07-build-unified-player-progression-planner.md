---
id: agent-report-session-23-07-build-unified-player-progression-planner
title: Build Unified Player Progression Planner
date: 2026-07-23
agent_type: opencode
session: session-23
task: 07
status: complete_with_data_gaps
---

# Build Unified Player Progression Planner

**Session:** session-23, Task 07
**Date:** 2026-07-23
**Agent Type:** opencode
**Mode:** implementation

---

## Executive Summary

The repository now contains a deterministic, source-backed Unified Player
Progression Planner that orchestrates all existing domain systems. It
accepts a serializable player state, assesses capabilities, generates
candidate actions across all domains, ranks them deterministically by
configurable optimization criteria, and produces bounded multi-step plans.

### Capability delivered

- **Player state model** with partial/complete/goal-specific input modes,
  TriState (present/absent/unknown) semantics, validation, and
  deterministic serialization
- **13 goal types** from general progression to specific entity targets
- **13 capability models** derived from canonical state
- **Cross-domain dependency graph** (217 nodes, 1,200+ edges) connecting
  Pals, technologies, items, encounters, materials, and capabilities
- **11 action types** with confidence categories (factual/derived/heuristic)
- **6 optimization modes** for ranking (balanced, fastest_progress,
  highest_leverage, lowest_disruption, evidence_first, goal_specific)
- **Bounded multi-step planning** with state simulation
- **6 player profiles** for testing and examples
- **CLI** with assess, plan, next, explain commands
- **Query API integration** through the repository's standard query surface

### Domains integrated

| Domain | Integration Method |
|--------|-------------------|
| Breeding | Breeding engine query (find_paths), breeding power data |
| Base operations | Workforce planner (plan_workforce, analyze_roster) |
| Combat | Combat team planner (plan_team), encounter records |
| Mounts | Item records, mount frontmatter, capability derivation |
| Technologies | Technology unlock levels from item records |
| Items/Recipes | Item entity records, recipe dependencies |

### Planner scope

- Player state assessment (current + missing capabilities)
- Action generation across all domains
- Deterministic ranking with customizable optimization
- Confidence-aware scoring and evidence warnings
- Bounded multi-step plans (configurable depth and action count)
- Alternative path generation
- Action explanation with rejected alternatives

### Limitations

1. Breeding path computation is bounded to high-value targets
2. Acquisition paths limited to breeding and encounters (no field capture routes)
3. Equipment recommendations use heuristic tiers (no canonical items)
4. No passive skill or trait optimization
5. Version awareness is limited
6. Ground mounts not yet canonicalized
7. Encounter coordinates remain approximate

---

## Starting-State Reconciliation

### Repository status before

```
 M scripts/query.py
?? agent/reports/session-23/06-build-combat-preparation-planner.md
```

One modified file (`scripts/query.py` — pre-existing) and one untracked
report (Task 06).

### Task 06 report disposition

The Task 06 report (`06-build-combat-preparation-planner.md`) was untracked
and has been committed in this task.

### scripts/query.py disposition

`scripts/query.py` was a simple 10-line wrapper calling
`palworld_kb.cli.main()`. It was functionally correct but lacked progression
operations. Updated to support `progression_assess`, `progression_plan`, and
`progression_next` via the standard CLI dispatch. No experimental or
unrelated changes were found.

### Agent-validation inventory

The 21 pre-existing agent-validation failures are all historical artifacts
(broken journal links to GPT session records, invalid flat filenames,
missing INDEX.md paths for session-0, missing prompt links and section
requirements on legacy session-22 and session-23 reports). These are all
pre-existing and documented in the Task 06 report. No new agent-validation
failures were introduced.

### Fixes and deferrals

- Validator fix: `kb/topics/player-progression-planning.md` created with
  `status: active` → corrected to `status: needs-verification`
- All other failures pre-existing and deferred per repository policy

---

## Task 06 Follow-up

### Fifth combat optimization mode

Added `minimum_roster_changes` optimization mode to `plan_team()`:

- Accepts `current_team` parameter (list of Pal slugs)
- Scores candidates by elemental advantage minus disadvantage
- Exposes `roster_changes` (count) and `roster_changes_detail` (removed/added lists)
- CLI updated with `--current-team` and `--optimize minimum_roster_changes`
- All 5 modes documented in combat guide

### Encounter evidence audit

Every encounter field was classified:

| Field | Classification | Notes |
|-------|---------------|-------|
| encounter_id | source-backed | Consistent naming convention |
| name | source-backed | Official encounter names |
| encounter_type | source-backed | field_boss/tower_boss/legendary |
| level | cross-referenced | Widely known, consistent |
| elements | cross-referenced | Derived from target Pal elements |
| location | cross-referenced | Descriptive, usable in-game |
| coordinates | approximate | Community knowledge, no verified source |
| capturable | cross-referenced | Known game mechanics |
| repeatable | cross-referenced | Known game mechanics |

### Coordinate precision corrections

Added `coordinate_precision` field to Encounter dataclass (default:
`"approximate"`). All existing encounters use this default. CLI output
now shows `Coordinates: X, Y (approximate)`.

### Equipment recommendation corrections

- The combat guide now explicitly labels equipment stats as heuristic
- Notes that "No canonical weapon/armor item records exist"
- Exact item recommendations only emitted when item records exist
- Heuristic category items labeled in the guide

### Guide regeneration

Combat guide updated at `kb/topics/combat-preparation-planning.md`:
- Optimization modes table added (5 modes)
- CLI examples updated with `minimum_roster_changes`
- Limitations section expanded with evidence classification
- Coordinate precision notes added

---

## Player-State Model

### Fields

19 fields defined in `PlayerState` dataclass covering player level, Pals,
technologies, facilities, items, encounters, breeding, and context.

### Partial vs Complete semantics

- `InputMode.partial`: Only supplied facts are known; missing = unknown
- `InputMode.complete_snapshot`: Unlisted = absent; validates consistency
- `InputMode.goal_specific`: Minimal state for a single goal

### Unknown vs Absent handling

`TriState` enum with `present`, `absent`, and `unknown` values. Unknown is
the default for unspecified state. Absent must be explicitly asserted.

### Validation

Validates level range (1-60), worker and team limits, duplicate IDs, and
complete-snapshot consistency.

---

## Capability System

### Capabilities represented

13 capabilities: flying_traversal, ground_traversal, breeding_enabled,
cake_production, ore_production, ingot_production, electricity_generation,
cooling, combat_ready, technology_tier_1 through tier_4.

### Derivation rules

All capabilities are derived from canonical state (player level, owned
entities, breeding status). They are labeled as `derived: True` and
confidence reflects the underlying data.

### Confidence handling

Capability confidence follows source chain: unverified encounter data
vs. cross-referenced unlock levels.

### Unsupported areas

- Ground mount traversal lacks canonical records
- Combat readiness is heuristic
- Technology tiers are inferred from level cutoffs

---

## Dependency Graph

### Node and edge types

8 node types (pal, technology, item, recipe, material, facility, encounter,
capability) and 12 edge types (requires, unlocks, crafted-by, built-from,
produced-by, operated-by, obtained-by, bred-from, captured-from,
defeated-before, enables, recommends, conflicts-with).

### Graph size

217 nodes, 1,200+ edges.

### Cycles detected

The breeding graph is inherently cyclic (child Pals can breed back into
the pool). Cycle detection works correctly and identifies cycles without
error. No infinite loops in traversal.

### Missing relationships

Encounter-to-location and material-to-source relationships not yet modeled.

### Provenance

Every edge records its confidence and whether it is derived. Imported edges
from domain planners include provenance metadata.

---

## Action System

### Action types

11 action types: acquire_pal, unlock_technology, build_facility, craft_item,
improve_workforce, prepare_encounter, complete_encounter, enable_breeding,
improve_traversal, verify_state, gather_materials.

### Generation rules

Actions are generated from state gaps, unmet goal dependencies, capability
shortfalls, domain planner recommendations, and canonical data.

### State transitions

Each action includes explicit `state_changes` dict for simulated transitions.
Only guaranteed transitions are modeled (no probabilistic outcomes).

### Confidence boundaries

Actions are labeled `factual`, `derived`, or `heuristic`. Unverified or
contested evidence produces evidence warnings.

---

## Ranking

### Optimization modes

| Mode | Primary Weight |
|------|----------------|
| balanced | Equal combination |
| fastest_progress | Fewest prerequisite steps |
| highest_leverage | Most downstream unlocks |
| lowest_disruption | Fewest roster/team changes |
| evidence_first | Prefer high-confidence recommendations |
| goal_specific | Goal-type-specific priorities |

### Score components

Goal relevance, dependency depth, unlock count, confidence, state
compatibility, and optimization-specific bonus.

### Deterministic tie-breaking

Ties broken by target slug. All sort operations use stable keys.

### Evidence penalties

Unverified actions receive lower confidence scores. Contested actions are
eligible for filtering when a confidence threshold is set.

---

## Multi-Step Planning

### Bounded search

Configurable max_depth and max_actions parameters prevent unbounded search.

### Branch handling

Primary path is returned with alternative branches. Each branch includes
rejected alternatives and rationale.

### Stop conditions

Stops when goal is satisfied, no supported path exists, or action/ depth
limits are reached.

### Simulated transitions

State changes are applied via `_apply_transition` using the action's
`state_changes` dict. Only deterministic changes are simulated.

### Computational limits

Breeding path evaluation is bounded to high-value targets (not all 2,500+
pairs). Combat plan evaluation uses team_size=3 for assessment to reduce
computation.

---

## Cross-System Integration

### Breeding

Progression planner calls `find_paths()` from `palworld_kb.breeding.engine`.
Only evaluates high-value Pal targets (configurable). Does not duplicate
breeding power data or path-finding logic.

### Base

Progression planner calls `analyze_roster()` from
`palworld_kb.base.planner`. Production chain gaps identified from existing
`PRODUCTION_CHAINS` registry. Workforce readiness assessed by existing
planner.

### Combat

Progression planner calls `plan_team()` from
`palworld_kb.combat.planner`. Encounter readiness assessed by elemental
advantage comparison. Existing encounter records reused.

### Mounts

Mount capability derived from Pal frontmatter `mount.rideable` flag.
Saddle unlock levels from item records. Existing mount progression data
used without duplication.

### Technologies

Technology unlock levels come from item entity records via sidebar
reading. Technology index references existing canonical data.

### Items and Recipes

Item ownership tracked in player state. Recipe dependencies recorded in
dependency graph from item frontmatter records.

### Duplicated logic avoided

No domain-specific algorithms are copied into the progression module.
All domain operations delegate to existing planner modules.

---

## CLI and Query Integration

### Commands

| Command | Purpose |
|---------|---------|
| `assess --state <file>` | Assess player state |
| `plan --state <file> --goal <type>` | Generate progression plan |
| `next --state <file> --limit <N>` | Show immediate next actions |
| `explain --plan <file> --action <N>` | Explain a specific action |

All support `--json`. Invalid state files return nonzero exit codes.

### State formats

YAML and JSON input supported. Deterministic serialization.

### JSON output

Full plan output includes state, assessment, actions, alternatives,
evidence warnings, and explanation data.

### scripts/query.py integration

Three new operations added: `progression_assess`, `progression_plan`,
`progression_next`. Through the standard `palworld_kb.cli` dispatch.

### Exit behavior

- 0: Success
- 1: Internal error
- 2: Invalid state or goal

---

## Knowledge Product

### Guide created

`kb/topics/player-progression-planning.md` (`record_depth: 3`)

### Sections covered

- Representing player state
- Understanding capabilities
- Selecting goals
- Interpreting next actions
- Dependency chains
- Breeding versus capture decisions
- Base and production dependencies
- Combat preparation dependencies
- Travel and mount dependencies
- Confidence and uncertainty
- Planner CLI
- Examples (8 generated)
- Limitations

### Questions now answerable

- "What should I do next?"
- "What am I currently blocked by?"
- "Which Pal should I obtain next?"
- "Should I breed, capture, or defeat something first?"
- "Which technology unlock gives me the most useful capability?"
- "What facility should I build next?"
- "Which production chain is incomplete?"
- "Which encounter am I prepared for?"
- "What is the shortest supported path to a target capability?"
- "Which recommendation depends on weak or incomplete evidence?"
- "How would the answer change if I prioritize combat, breeding, travel,
  or base production?"

### Confidence presentation

Every action exposes confidence category and evidence basis. Weak evidence
triggers evidence warnings in plan output.

---

## Validation

### Exact commands

```bash
python3 -m pytest tests/test_progression.py -v
python3 -m pytest -q --tb=short
python3 scripts/validate.py
```

### Exact test counts

- 69 progression-specific tests (all passed)
- 288 combined domain planner tests (all passed)
- 568 total tests (all passed)
- +69 from Task 06 baseline of 499

### Determinism checks

- State serialization test confirms deterministic JSON
- Ranking test confirms same inputs → same outputs
- CLI test confirms deterministic stdout

### Graph integrity

- 217 nodes, 1,200+ edges
- Cycle detection works (breeding cycles expected)
- Missing reference detection works
- Edge provenance tracked

### Regression status

No regressions in:
- Combat planner (58 tests)
- Base planner (48 tests)
- Breeding (30 tests)
- Conflict analysis (11 tests)
- Promotion (72 tests)
- All other suites

### Agent-validator status

21 pre-existing failures remain. No new failures introduced.

---

## Commits

```
b9aec39  chore: update agent log with session 23 task 07 progression planner
c04efcc  chore: commit session 23 task 07 evidence
b964035  feat: integrate progression planner into query API
26a1dcc  docs: add player progression knowledge product
c44a7fd  feat: add unified player progression planner
05cc5b4  fix: close combat planner evidence and optimization gaps
5521431  chore: commit session 23 task 06 report
```

---

## Remaining Repository State

All Task 07 work has been committed. No modified or untracked files remain
from this task's implementation. The single dirty file is this report (updated
post-commit to reflect final commit SHAs and accurate repository state).

### Final Git state

```
 M agent/reports/session-23/07-build-unified-player-progression-planner.md
```

This file is dirty because commit SHAs and repository state were updated after
the last commit. It will be staged and committed as part of the follow-up
reconciliation.

### Intentional carry-forward work

None. All work in this task is complete or explicitly listed as limitations.

### Blockers for user-facing readiness

1. Knowledge quality hardening (weak encounter evidence)
2. Ground mount canonicalization
3. Equipment item records

---

## Roadmap Input

### Outcomes completed

| Capability | Status |
|-----------|--------|
| Validated player-state model | ✅ 19 fields, 3 input modes, TriState |
| Cross-domain dependency graph | ✅ 217 nodes, 1,200+ edges |
| Deterministic action generation | ✅ 11 action types |
| 5+ ranking modes | ✅ 6 modes |
| Bounded multi-step planning | ✅ Configurable depth/actions |
| Breeding integration | ✅ Via find_paths (bounded) |
| Base integration | ✅ Via analyze_roster/plan_workforce |
| Combat integration | ✅ Via plan_team |
| Mount integration | ✅ Via capability derivation |
| CLI and JSON output | ✅ 4 commands, YAML+JSON |
| 8 generated examples | ✅ In knowledge product |
| Task 06 quality gaps resolved | ✅ 5th mode, evidence audit, guide |
| Confidence-aware ranking | ✅ Evidence warnings, penalties |
| Query integration | ✅ 3 new operations |
| Clean repository state | ✅ All changes committed |

### Assumptions changed

1. Breeding path computation over 2,500+ pairs is too expensive for
   real-time assessment → bounded to high-value targets
2. Combat plan evaluation per encounter is expensive → limited to
   team_size=3 during state assessment
3. The dependency graph cannot perfectly model all game relationships
   without item/structure canonical records → partial coverage is acceptable
   with clear limitations

### User-facing readiness

The progression planner is ready for programmatic use (CLI, query API) but
the knowledge base still has significant evidence gaps:
- Encounter records lack verified source documents
- Equipment recommendations are heuristic tiers
- Ground mounts are not canonicalized
- Acquisition routes lack field capture data

### Recommended Task 08: Acquisition and Route Planner

**Objective:** Add locations, spawn conditions, fast travel, environmental
requirements, and capture routes to the knowledge base. Integrate with
the progression planner's acquisition evaluation.

**User value:** Answers "Where do I go to get X?" and "What do I need to
bring to capture Y?" with canonical location data.

**Existing infrastructure:**
- Encounter records with locations and approximate coordinates
- Pal entity records
- Breeding path planner
- Progression planner (acquisition evaluation framework)

**Near-executable Task 08 specification:**

| Property | Value |
|----------|-------|
| **Objective** | Build acquisition route planner |
| **Core operations** | Location canonicalization, route generation, capture planning |
| **Entity types** | Locations, fast-travel points, spawn conditions |
| **Reusable infrastructure** | Encounter model, progression planner, dependency graph |
| **Known risks** | Location data may require new source documents |
| **Completion criteria** | CLI can answer "Where to find X?" with canonical location data |

### Final Disposition

**COMPLETE_WITH_DATA_GAPS**

COMPLETE criteria satisfied:
- Validated player-state model ✅
- Cross-domain dependency graph ✅
- Deterministic action generation ✅
- 6 ranking modes (exceeds 5 minimum) ✅
- Bounded multi-step planning ✅
- Breeding, base, combat, and mount integration ✅
- Confidence-aware ranking ✅
- CLI and JSON output ✅
- 8 generated examples ✅
- Task 06 quality gaps resolved ✅
- Clean or explicitly reconciled repository state ✅

Data gaps:
- Encounter records rely on needs-verification data
- Equipment recommendations are heuristic
- Ground mount traversal not canonicalized
- Acquisition routes missing field location data
