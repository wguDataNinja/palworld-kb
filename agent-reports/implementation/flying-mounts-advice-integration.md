# Flying Mounts Advice Integration — Implementation Report

**Date:** 2026-07-16
**Status:** First bounded advice-integration proof completed. 6 reviewed advice records, hybrid answers demonstrated.

---

## 1. Factual History Audit

### Superseded values identified

| Value | Old (pre-1.0) | Current (1.0) | Source |
|-------|---------------|----------------|--------|
| Beakon saddle level | 28 (old beakon.md + old flying-mounts.md) | 34 | wiki.gg Beakon Saddle page, wiki.gg Rideable Pals |
| Beakon Paldeck | 73 (old index) | 96 | wiki.gg Beakon page |
| Ragnahawk Paldeck | 74 (old index) | 104 | wiki.gg Ragnahawk page |
| Beakon level range label | "Level 26–35" (flying-mounts.md) | Removed (no stage range labels) | Cleaned up |

**Resolution:** All current records use Version 1.0 values. The old values existed only in superseded records and the topic file which was cleaned up. No old values affect current computed answers. The Beakon Saddle page and Rideable Pals page both agree on Level 34.

---

## 2. Advice Records Selected

6 records selected from 21 study proposals, all under topic `PW-TOP-flying-mounts`:

| ID | Type | Subject | Creator phrase | Source |
|----|------|---------|----------------|--------|
| adv-fm-001 | sequencing | flying mount, Nitewing | "as soon as possible", "earliest accessible flyer" | lbdRYOk37hc |
| adv-fm-002 | sequencing | flying Pal (generic) | "wait until" | lbdRYOk37hc |
| adv-fm-003 | heuristic | (none) | "over-leveling", "worth noting" | lbdRYOk37hc |
| adv-fm-004 | observation | Nitewing | "pretty common around the world" | lbdRYOk37hc |
| adv-fm-005 | recommendation | flying mount, Nitewing | "various tiers of speed", "rather than get specifically Nitewing" | lbdRYOk37hc |
| adv-fm-006 | claimed_fact | Nitewing | "earliest accessible flyer", "tech tree" | lbdRYOk37hc |

### Records rejected

| Study proposal | Reason for rejection |
|----------------|---------------------|
| adv-rage2-003 (Direhowl raid) | About ground mounts, only tangentially related to flying mount slice |
| adv-rage3-003 (base Pal patches) | About base Pals, not mounts |
| adv-chaos-002 (spawns reworked) | Generic version warning, not specifically about mounts |
| All passive-skill advice (7 proposals) | Unrelated to Flying Mounts topic |

---

## 3. Production Advice Format

**Location:** `kb/advice/flying-mounts.jsonl` (JSONL, one record per line)

**Index:** `kb/advice/_index.yaml` — maps topic IDs to advice files

**Record structure (reviewed):**
- `advice_id`, `topic_id` — stable identifiers
- `source_document_id`, `source_video_id` — provenance chain
- `timestamp_start`, `timestamp_end` — precise locators
- `raw_excerpt` — exact creator wording preserved
- `advice_type` — one of 8 types
- `normalized_statement` — meaning preserved without strengthening
- `subjects` — generic or specific; `resolved_entity_ids` when supported
- `creator_phrases` — exact recurring phrases preserved
- `goal`, `criteria`, `alternatives`, `sequence` — structured advice metadata
- `derivability.status`, `derivability.note` — distinguishes derived vs novel
- `evidence_mode`, `verification_status`
- `review_status: reviewed` — production advice is never "study-only"
- `game_version`, `confidence`

## 4. Source Documents

All 6 advice records reference `doc-yt-ragegaming-day1-guide` (already registered in Agent 7). No new source documents needed.

## 5. Creator Phrases Preserved

| Phrase | Frequency | Type |
|--------|-----------|------|
| "as soon as possible" | 2 records | Urgency marker |
| "earliest accessible flyer" | 2 records | Description |
| "tech tree" | 2 records | Creator shorthand |
| "wait until" | 1 record | Sequencing |
| "over-leveling" | 1 record | Heuristic |
| "pretty common around the world" | 1 record | Observation |
| "rather than get specifically Nitewing" | 1 record | Caveat |
| "various tiers of speed" | 1 record | Comparison frame |

## 6. Generic vs Resolved Subjects

| Record | Subject type | Detail |
|--------|------------|--------|
| adv-fm-001 | Mixed | "flying mount" (generic) + "Nitewing" (resolved to PW-ENT-PAL-nitewing) |
| adv-fm-002 | Generic | "flying Pal" — no entity ID |
| adv-fm-003 | None | General heuristic |
| adv-fm-004 | Resolved | "Nitewing" → PW-ENT-PAL-nitewing |
| adv-fm-005 | Mixed | "flying mount" (generic) + "Nitewing" (resolved) |
| adv-fm-006 | Resolved | "Nitewing" → PW-ENT-PAL-nitewing |

## 7. Derivability Decisions

| Record | Status | Explanation |
|--------|--------|-------------|
| adv-fm-001 | partially-derived | Level 15 gate is factual; urgency is creator judgment |
| adv-fm-002 | not-derived | Sequencing recommendation purely about efficiency |
| adv-fm-003 | not-derived | General progression heuristic |
| adv-fm-004 | fully-derived-from-facts | Nitewing habitat is already documented in entity record |
| adv-fm-005 | partially-derived | Level 15 and earliest-flyer status are factual; caveat is creator awareness |
| adv-fm-006 | fully-derived-from-facts | Both claims corroborated by wiki.gg and PalDB |

## 8. Retrieval Behavior

`get_advice()` supports filtering by:
- `topic_id` — scope to a topic area
- `entity_id` — find advice about a specific entity
- `advice_type` — filter by type
- `goal` — keyword match
- `game_version` — version filter
- `reviewed_only` — defaults to True (production advice only)

No vector search. No LLM at runtime.

## 9. Hybrid Answer Examples

```
Level 12:
  FACT: 0 of 4 mounts meet the level prerequisite.
  COMPUTED: next unlock is Nitewing at Level 15.
  ADVICE: 6 reviewed records available about flying mounts.
  UNKNOWNS: Pal acquired?, technology unlocked?, saddle crafted?

Level 18:
  FACT: 1 of 4 mounts meet the level prerequisite.
  COMPUTED: Nitewing is the fastest qualifying mount (750 sprint).
  COMPUTED: next unlock is Vanwyrm at Level 21.
  ADVICE: 6 reviewed records (sequencing, heuristic, observation, recommendation).

Level 21:
  FACT: 2 of 4 mounts qualify.
  COMPUTED: Vanwyrm is fastest (850 sprint).
  COMPUTED: next unlock is Beakon at Level 34.
  ADVICE: 6 reviewed records.

Level 34:
  FACT: 3 of 4 mounts qualify.
  COMPUTED: Beakon is fastest (1200 sprint) — uses Level 34, not historical 28.
  COMPUTED: next unlock is Ragnahawk at Level 37.

Level 37:
  FACT: All 4 mounts qualify.
  COMPUTED: Ragnahawk is fastest (1300 sprint).
```

## 10. Disagreements Surfaced

The current advice set does not contain directly contradictory recommendations (all from the same creator). The architecture supports contradictory advice — multiple records coexist; no single answer is selected. The test suite confirms `test_multiple_advice_coexists`.

## 11. Schema Pressure

| Pressure | Severity | Notes |
|----------|----------|-------|
| Generic subjects are the majority | Low | Expected and supported by the architecture |
| Derivability note is subjective | Low | Free-text field; not used for computation |
| No per-advice entity index | Low | `get_advice(entity_id=...)` works but requires scanning all records |
| Advice counts vs advice quality | Low | No contradiction yet — will emerge with more creators |

## 12. Fact/Advice Split Remains Valid

The hybrid answer demonstrates clean separation:
- `answer["facts"]` — only factual statements
- `answer["computed"]` — deterministic derivations
- `answer["advice"]` — creator recommendations with preserved language
- `answer["unknowns"]` — explicitly marked player-state gaps

No advice text appears in the facts block. No factual value is changed by advice.

## 13. Validation

- `uv run python -m pytest tests/ -v` — **258 passed**, 0 failed
- `uv run python scripts/validate.py` — **56 files, ALL CHECKS PASSED**

### Tests added (26)

| Test file | Test count | Coverage |
|-----------|-----------|----------|
| `test_advice.py` | 20 | JSONL parsing, required fields, document resolution, topic/entity/type filtering, generic subjects, creator language, hybrid answers at 5 levels, metric disclosure, citations, disagreement coexistence |

## 14. Next Task

**Build representative Q&A evaluation set** — the next step per the roadmap. With the Flying Mounts factual slice complete and a small reviewed advice layer existing, the KB can now be evaluated against the question types defined in `docs/knowledge-flow-specification.md` §13 (retrieval behavior) and `docs/hermes-kb-work-plan.md` §2 (question types).
