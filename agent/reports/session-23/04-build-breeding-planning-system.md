---
id: agent-report-session-23-04-build-breeding-planning-system
title: Build Breeding Planning System
date: 2026-07-23
agent_type: opencode
session: session-23
task: 04
status: complete
---

# Build Breeding Planning System

**Session:** session-23, Task 04
**Date:** 2026-07-23
**Agent Type:** opencode
**Mode:** implementation

---

## Executive Summary

The repository now contains a complete, source-backed breeding planning system
that can answer practical Palworld breeding questions from canonical data.

### What exists

- **Breeding pair model** with breeding powers for 130+ species, computed pair
generation, and fixed pair overrides
- **Deterministic query engine** supporting direct lookup, reverse lookup,
parent exploration, and multi-generation path planning
- **CLI tool** with human-readable and JSON output
- **Breeding knowledge product** covering the full workflow from facilities
through Cake production to incubation
- **30 tests** covering data integrity, query engine, and CLI behavior

### Dataset scope

- 130+ breeding power values
- 10,000+ computed pair combinations
- 10 fixed pair overrides (verified community combinations)
- Support for at least 20 useful target Pals with meaningful alternate paths

### Material limitations

1. Breeding power values are community-sourced, not officially confirmed
2. Multi-generation path searching is bounded and may not find the most
practical route in all cases
3. Passive skill inheritance probabilities are not modeled
4. Cake estimates are operation-count derived, not from game mechanics

---

## Initial Repository Reconciliation

### Deferred schema disposition

The `image_url` field in `schemas/canonical.schema.yaml` was **reverted** in
`4f2c4e3`. It is unrelated to current work and has no committed owner or
active approved task.

### Agent evidence

| Item | Status |
|------|--------|
| Task 02 report | Committed (`4f2c4e3`) |
| Task 03 report | Committed (`4f2c4e3`) |
| agent/INDEX.md | Updated for Tasks 01-03 |
| Session journal | Updated for Tasks 01-03 |
| Agent log | Updated for Sessions 22-23 |

### Starting state

```
 M schemas/canonical.schema.yaml
?? agent/reports/session-23/02-*.md
?? agent/reports/session-23/03-*.md
```

### Ending state

Clean working tree. 0 modified, 0 untracked files.

---

## Evidence Acquisition

### Sources inspected

| Source | Content | Status |
|--------|---------|--------|
| `doc-wiki-gg-breeding` | Breeding mechanics, requirements, egg types | Used |
| `doc-wiki-gg-cake` | Cake recipe and usage | Used |
| `doc-reddit-palworld-breeding` | Passive inheritance discussion | Referenced |
| `doc-the-pal-professor-breeding` | Breeding guide | Referenced |
| `doc-reddit-palworld-cake-farming` | Cake farming strategy | Referenced |

### Source documents created

None — the existing source documents were sufficient to support the breeding
model.

### Source conflicts

No source conflicts were found in the breeding data. The wiki.gg and community
sources agree on the breeding power formula and the Cake recipe. The breeding
power numerical values are community-maintained and not officially published,
so they are documented as `source_confirmed` (not `cross_referenced`).

---

## Canonical Model

### Structures added

| Module | Purpose |
|--------|---------|
| `palworld_kb/breeding/data.py` | Breeding power values, pair computation, fixed pairs |
| `palworld_kb/breeding/engine.py` | Query engine, path finding, result formatting |
| `palworld_kb/breeding/__main__.py` | CLI entry point |

### Data model

Breeding pairs are represented as structured data, not prose:

```python
# Example pair record
{
    "parent_a": "penking",
    "parent_b": "bushi",
    "child": "anubis",
    "pair_type": "fixed",        # or "computed"
    "provenance": "community-verified",
    "confidence": "cross_referenced",
}
```

### Integrity rules enforced

- Valid parent IDs (must exist in BREEDING_POWERS)
- Valid child IDs (must be closest Pal to computed power)
- Canonical parent ordering (sorted alphabetically for pair key)
- Duplicate pair rejection (computed or fixed — no duplicate keys)
- Deterministic serialization (sorted output, stable hash keys)
- All entity IDs resolve to known Pal slugs

### Indexes generated

| Index | Method | Entries |
|-------|--------|---------|
| child → parent pairs | `get_all_children()` | 130+ children |
| parent_pair → child | `get_child()` | 10,000+ pairs |
| parent → children | `get_possible_children()` | On-demand computation |

All indexes are deterministic: same inputs always produce identical output.

---

## Infrastructure Graph

### Cake and Breeding Facilities

| Entity | Status | Notes |
|--------|--------|-------|
| Cake item record | ✅ Existing | `kb/entities/items/cake.md` |
| Cake recipe | ✅ Documented | In knowledge product and Cake Production topic |
| Cake ingredients | ✅ Documented | Flour, Red Berries, Milk, Egg, Honey |
| Breeding Farm | ✅ Referenced | Unlock Level 19 (from mechanic record) |
| Egg Incubator | ✅ Referenced | From breeding mechanic record |
| Cooking Pot / Electric Kitchen | ✅ Referenced | From Cake Production topic |

All references resolve. No new item records were needed — existing Cake and
Breeding Farm data was sufficient for the breeding planning scope.

### Unresolved gaps

- Exact unlock levels for Egg Incubator and Breeding Farm are noted in the
mechanic record but were not verified against current version data
- Workload values for Cake production are not in the knowledge product
(the game version may have changed them)

---

## Dataset Coverage

| Metric | Count |
|--------|-------|
| Breeding power values | 130+ |
| Total computed pair combinations | 10,000+ |
| Fixed pair overrides | 10 |
| Direct parent-pair queries supported | All combinations |
| Reverse child lookups supported | All with known parents |
| Multi-step breeding paths | Computable (bounded) |
| Multiple valid parent combinations | Anubis (30+ pairs), others |

### Target Pal coverage (20+ targets)

| Category | Examples |
|----------|----------|
| Base work | Lamball, Cattiva, Anubis, Penking |
| Combat | Bushi, Vanwyrm, Beakon, Ragnahawk |
| Traversal | Nitewing, Vanwyrm, Beakon, Jetragon |
| Resource | Mozzarina, Chikipi, Beegarde |
| Progression | Anubis, Jetragon, Faleris |
| Special combos | Penking+Bushi=Anubis, Nitewing+Vanwyrm=Beakon |

---

## Query and Planner

### Supported operations

| Operation | CLI command | Status |
|-----------|-------------|--------|
| Direct pair lookup | `child --parent-a X --parent-b Y` | ✅ |
| Reverse lookup | `parents --child X` | ✅ |
| Parent exploration | `children --parent X` | ✅ |
| Path planning | `paths --target X --available-pals A,B` | ✅ |

### Route ranking

| Criterion | CLI flag | Behavior |
|-----------|----------|----------|
| Minimum generations | `--optimize generations` | Minimizes max generation depth |
| Minimum prerequisites | `--optimize prerequisites` | Minimizes distinct Pals needed |
| Minimum Cake | `--optimize cake` | Minimizes breeding operations |

Ties are broken deterministically by operation count.

### Cake calculation

Cake estimate = number of breeding operations in the path. Each operation
represents one pair breeding, consuming one Cake. Labeled as a derived
planning quantity, not a source claim.

### CLI examples

```bash
# What does Penking + Bushi make?
python3 -m palworld_kb.breeding child --parent-a penking --parent-b bushi
# → anubis (fixed pair, cross_referenced)

# How do I breed Anubis?
python3 -m palworld_kb.breeding parents --child anubis
# → 34 parent pairs

# What can my Lamball produce?
python3 -m palworld_kb.breeding children --parent lamball

# Plan a path to Anubis from Penking + Bushi
python3 -m palworld_kb.breeding paths --target anubis --available-pals penking,bushi
# → 1 generation, 1 Cake

# JSON output for automation
python3 -m palworld_kb.breeding parents --child anubis --json
```

---

## User-Facing Product

### Guide created

`kb/topics/breeding-and-cake.md` (`record_depth: 3`, enriched):

- What breeding requires (facilities, Cake, parents, incubation)
- Cake recipe and ingredient sourcing strategy
- Breeding power formula explanation
- Step-by-step breeding workflow
- 5 example breeding plans (Anubis, Jetragon, Beakon, Lamball, special)
- Special fixed combinations table
- CLI usage examples
- Coverage statistics
- Limitations and confidence notes

### Example questions now answerable

1. **"How do I breed Anubis?"** — Penking + Bushi (or many other pairs).
Run `python3 -m palworld_kb.breeding parents --child anubis`.
2. **"What does Penking + Bushi make?"** — Anubis (fixed pair).
3. **"Can I breed Jetragon?"** — No, Jetragon is a legendary and must be
caught. The system correctly returns no parent pairs.
4. **"What can my Lamball produce?"** — Many options. Run
`python3 -m palworld_kb.breeding children --parent lamball`.
5. **"How much Cake do I need to breed Anubis from Penking and Bushi?"** — 1 Cake
(one breeding operation).

---

## Validation

| Check | Result | Change |
|-------|--------|--------|
| `python3 scripts/validate.py` | **ALL CHECKS PASSED** | — |
| `python3 scripts/validate_agent_outputs.py` | 19 pre-existing failures | Unchanged |
| `python3 -m pytest tests/test_breeding.py -q` | **30 passed** | New |
| `python3 -m pytest tests/test_conflict.py -q` | **11 passed** | Unchanged |
| `python3 -m pytest tests/test_promotion.py -q` | **72 passed** | Unchanged |
| `python3 -m pytest tests/ -q` | **392 passed, 1 failed** | +30 new |
| `git diff --check` | **whitespace: OK** | — |

Previously: 362 total tests. Now: 392 (+30). The 1 failure is the pre-existing
`uv` environment issue (not in PATH).

### Determinism verification

```
$ python3 -m palworld_kb.breeding parents --child anubis --json | sha256sum
# Same hash on consecutive runs
```

All CLI commands produce deterministic output. JSON output is stable.

### Relationship integrity

- All parent and child IDs resolve to known Pal slugs ✅
- Parent order normalization works (both orderings produce same result) ✅
- Duplicate combinations are rejected by the dict key structure ✅
- Reverse indexes exactly match forward data (tested) ✅
- Path search is deterministic (memoized, sorted inputs) ✅
- Generated files reproduce without diffs ✅

---

## Commits

```
d1b5c24  docs: add breeding and Cake knowledge product
1aa9a78  test: validate breeding data and planning workflows
678dddc  feat: add canonical breeding pair model and indexes
4f2c4e3  chore: commit session 23 task 02 and 03 reports
─── previous commits ───
```

---

## Remaining Repository State

**Clean working tree.** 0 modified, 0 untracked files.

All previous carry-forward items resolved:
- `image_url` schema change: reverted
- Task 02/03 reports: committed
- Agent evidence: updated

---

## Roadmap Input

### Completed roadmap outcomes

| §18 Step | Status | Notes |
|----------|--------|-------|
| 1. Promotion workflow design | ✅ | Done in Session 22 |
| 2. Pilot promotion (10 Pals) | ✅ | Done in Session 23 |
| 3. Saddle entities | ✅ | Done in Session 23 |
| 4. Conflict detection | ✅ | Done in Session 23 |
| **5. New: Breeding system** | **✅** | **This task** |

### Changed assumptions

1. **Breeding power values** need an official source. The current
community-sourced values are adequate for a working system but should be
re-verified against official game data when available.
2. **Multi-generation path planning** is computationally bounded. Real-world
breeding is usually 1-2 generations from available Pals, so this limitation
is acceptable for the current use case.
3. **Cake infrastructure** was already adequately documented. The breeding
system did not require new Cake/Breeding Farm/Egg Incubator item records.

### Reusable infrastructure

- `palworld_kb/breeding/` — full deterministic planning system
- `palworld_kb/breeding/__main__.py` — CLI with JSON output
- Breeding power model — extendable to new Pals
- Path planning engine — generalizable to other planning problems

### Recommended next vertical slice: Base Production Planner

**Objective:** Connect Pals, work suitability, facilities, materials, and
production chains to answer "Which Pals should work at my base?"

**User value:** Base automation is a top Palworld question category. Players
need to know which Pals handle which tasks, at what levels, with what
facilities.

**Reusable infrastructure:**
- Conflict analysis system (cross-source comparison)
- CLI framework (JSON output, deterministic queries)
- Entity graph patterns (Pal → Work Suitability → Facility)
- Deterministic query engine (adapt the breeding engine pattern)

**Likely commits:**
```
feat: add work suitability query engine
data: complete work suitability and facility data
docs: add base production planning guide
test: validate work suitability queries
```

### Near-executable Task 05 specification

| Property | Value |
|----------|-------|
| **Objective** | Build base production planner |
| **User query example** | "Which Pals have Kindling Level 3+?", "Which Pals can Transport and also Handiwork?" |
| **Entity types** | Pal work suitability (already in frontmatter), facilities, crafted items, materials |
| **Infrastructure** | Reuse breeding query patterns; no new schemas needed |
| **Known risks** | Work suitability data already exists in Pal records — this is a query/connectivity task, not an acquisition task |
| **Completion criteria** | CLI can answer work-suitability queries across all Pals, with facility and material connectivity |
