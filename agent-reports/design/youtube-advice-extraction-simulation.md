# YouTube Advice Extraction Simulation — Analysis Report

**Status:** Design experiment — not implementation authority  
**Date:** 2026-07-16  
**Corpus:** 5 transcripts, 21 proposals extracted  
**Artifacts:** `_internal/proposals/studies/youtube-advice-simulation/`

---

## 1. Sample Summary

| Metric | Value |
|--------|-------|
| Total proposals | 21 |
| By advice type | sequencing 3, heuristic 2, recommendation 4, warning 3, procedure 1, comparison 3, observation 2, claimed_fact 3 |
| By transcript | lbdRYOk37hc 5, iM8Z05uoW08 5, 6ZZE-0FiCg8 4, Ntf0K6RF7Tw 3, Fzv4M8ArNEc 4 |
| With entity IDs | 2 (9.5%) |
| With generic subjects | 19 (90.5%) |
| With concrete player level | 1 (4.8%) |
| With stage-label only | 7 (33.3%) |
| Visual-review-required | 1 (4.8%) |
| Fact-check needed | 14 (66.7%) |

### Key observation: entity resolution is rare

Only 2 of 21 proposals resolved to a specific Pal entity ID. The remaining 19 use generic subjects ("a flying Pal", "Tier 1 Handiwork Pal", "Pal with Mining Lv3", "base Pals"). This confirms the corpus study finding: YouTube creators rarely name specific Pals. They talk about categories and roles.

Proposals that did resolve: Nitewing (canonical name match) and Direhowl (exact name match). Both are rare — Nitewing appears twice across 5 videos, Direhowl appears twice.

---

## 2. Field-Usage Analysis

### Fields consistently populated (useful)

| Field | Populated in | Reliability | Recommendation |
|-------|-------------|-------------|----------------|
| `advice_type` | 21/21 (100%) | High — 8 types distinguished clearly | Keep |
| `raw_excerpt` | 21/21 (100%) | High — always available | Keep |
| `normalized_statement` | 21/21 (100%) | High — straightforward to produce | Keep |
| `source_video_id` | 21/21 (100%) | High — fixed metadata | Keep |
| `timestamp_start/end` | 21/21 (100%) | High — transcript provides it | Keep |
| `creator_language.phrases` | 21/21 (100%) | High — always has at least one notable phrase | Keep |
| `derivability.status` | 21/21 (100%) | High — subjective but consistently assessable | Keep |
| `evidence_mode` | 21/21 (100%) | High — clearly narration vs claimed-testing | Keep |

### Fields occasionally populated (useful when present)

| Field | Populated in | Reliability | Recommendation |
|-------|-------------|-------------|----------------|
| `generic_subjects` | 19/21 (90%) | High — most advice is about categories | Keep — rename to `subjects` |
| `goal` | 14/21 (67%) | Medium — sometimes explicit, sometimes inferred | Keep |
| `criteria` | 9/21 (43%) | Medium — often implicit | Keep, but expect sparsity |
| `tradeoffs` | 4/21 (19%) | Low — rarely stated explicitly | Keep, but accept sparsity |
| `alternatives` | 6/21 (29%) | Medium — sometimes listed | Keep |
| `sequence.before/after` | 5/21 (24%) | Medium — sometimes explicit | Keep |
| `creator_language.stage_labels` | 7/21 (33%) | Medium — "early game" common | Keep |
| `creator_language.qualifiers` | 5/21 (24%) | Medium — "unless 1.0 changes this" | Keep |
| `verification_status` | 14/21 (67%) as fact-check-needed | High for identification, low for resolution | Keep |

### Fields mostly empty or unreliable

| Field | Populated in | Issue | Recommendation |
|-------|-------------|-------|----------------|
| `subject_entity_ids` | 2/21 (9.5%) | Most advice uses generic subjects | **Rename to `resolved_entity_ids`** — current name overstates reliability |
| `applicability.player_level_min` | 1/21 (5%) | Creators rarely give numeric levels | Keep field but expect 80%+ null rate. Stage labels carry the actual signal. |
| `applicability.player_level_max` | 0/21 (0%) | Never given | **Remove** — not used |
| `applicability.required_technology_ids` | 1/21 (5%) | Rarely named | **Remove** — not derivable from transcript alone |
| `applicability.required_structure_ids` | 1/21 (5%) | Rarely named | **Remove** — same reason |
| `applicability.required_region_ids` | 0/21 (0%) | Never given | **Remove** — not used |
| `applicability.platform` | 0/21 (0%) | Never mentioned | **Remove** — not relevant for Palworld |
| `applicability.world_settings` | 0/21 (0%) | Never mentioned | **Remove** — not relevant |
| `evidence_mode` (visual-review-required) | 1/21 (5%) | Hard to determine from transcript alone | **Keep** but accept ~5% rate |
| `creator_language.shorthand_terms` | 5/21 (24%) | Overlaps with `phrases` | **Merge into `phrases`** — distinction not useful |

### Fields to reconsider

| Field | Issue | Recommendation |
|-------|-------|----------------|
| `sequence.priority_rank` | Only 2/21 had clear priority. Creators say "first" but rarely "second" or "third." | Keep as optional integer. Accept 10% fill rate. |
| `derivability.required_fact_ids` | Hard to populate without running a query. Would require live KB lookup. | **Convert to free-text `explanation` field** — remove structured `required_fact_ids` |
| `transcript_locator` | Redundant with `source_video_id + timestamp_start` | Keep as convenience URL but mark auto-generated |

---

## 3. Creator-Language Findings

### Recurring phrases (across multiple creators)

| Phrase | Videos | Creators | Derivable? |
|--------|--------|----------|------------|
| "early game" | 4 of 5 | 2 of 3 | Partially — correlates with Level 1-20 but includes experiential aspects |
| "work suit" | 4 of 5 | 3 of 3 | Fully — shorthand for Work Suitability |
| "base Pals" | 3 of 5 | 2 of 3 | Not derived — community category, not game system |
| "worth ___" | 5 of 5 | 3 of 3 | Not derived — value judgment |
| "best ___ for ___" | 3 of 5 | 1 of 3 | Partially — could derive from comparison data |
| "as soon as possible" | 2 of 5 | 1 of 3 | Not derived — urgency marker |

### Phrases likely derivable from facts

- "level 15" → Technology gate on Nitewing Saddle (already in KB)
- "saddle" → Pal Gear (game system)
- "tech tree" → Technology Tree (game system)
- "work suit" → Work Suitability (game system)
- "partner skill" → Partner Skill (game system)
- "Tier 1 Handiwork" → Work Suitability Lv1 (already in KB)

### Phrases preserving genuine creator judgment

- "worth rushing" — value judgment
- "best friend for survival" — playstyle heuristic
- "slick ways to sneak out" — game knowledge exploit (patched in 1.0)
- "incredible to have early" — intensity judgment
- "way slower" — experiential comparison

### Rhetorical-only phrases

- "actually" (37x) — hedge/discourse marker
- "honestly" (5x) — emphasis/hedge
- "definitely" (7x) — rhetorical certainty

### Phrases that may become useful filters

- "early game" — player stage filter (if we can define it)
- "from my tests" — evidence-quality signal (indicates claimed-testing)
- "pro tip" — advice-importance marker (single-creator, but recognizable)

### Phrases that should remain source-local

- "mutation passives" (single creator: The Pal Professor)
- "pro tip" (single creator: RageGamingVideos)
- "rainbow passives" (2 creators, but community term — no KB value until verified)

---

## 4. Advice vs. Factual Computation

### Questions answerable from canonical facts alone

These should be computed from entity records + indexes, not extracted from YouTube:

| Question | Derivation |
|----------|-----------|
| "What level does the Nitewing Saddle unlock?" | Technology level field on saddle entity |
| "What is Nitewing's fastest movement speed?" | Movement stats on Pal entity |
| "Does Nitewing have Gathering Lv2?" | Work Suitability field on Pal entity |
| "What materials do I need for the Nitewing Saddle?" | Recipe field on saddle entity |
| "What is the cheapest flying mount?" | Technology level comparison across flying mounts |
| "What is the fastest flying mount I can unlock at level 30?" | Technology level + movement speed cross-query |

### Questions requiring advice records

These cannot be derived from facts and require creator judgment:

| Question | Why |
|----------|-----|
| "What should I prioritize at level 15?" | Sequencing judgment — depends on player goals |
| "Is Nitewing worth rushing?" | Value judgment — depends on playstyle |
| "Should I invest in work speed or stamina first?" | Stat tradeoff — no single correct answer |
| "What's the best early base Pal?" | Goal-relative ranking — "best for what?" |
| "Is the Pal Gear Workbench worth building early?" | Utility judgment — depends on progression path |
| "What mistake should I avoid when allocating stat points?" | Heuristic warning — experiential knowledge |

### Hybrid questions (partially derivable, partially advisory)

| Question | Factual part | Advisory part |
|----------|-------------|---------------|
| "When should I get a flying mount?" | Level 15 gate is factual | "ASAP" urgency is judgment |
| "Is Nitewing better than Vanwyrm?" | Speed values are factual | "Better for what?" requires goal |
| "How many Technology Points do I need?" | Cost is factual (2 TP) | What to skip to afford it is advice |
| "What Pal should I use for ore mining?" | Mining Lv requirement is factual | Specific Pal recommendation is advice |

---

## 5. Retrieval Implications

### How an agent should combine knowledge sources

```
User question: "When should I get a flying mount?"

1. Resolve entities: "flying mount" → generic subject (no single entity)
2. Query factual KB for saddle unlock levels across all flying mounts
   → Returns: Nitewing at 15, Vanwyrm at 21, Beakon at 28, etc.
3. Query advice records for flying mount sequencing
   → Returns: "get a flying mount as soon as possible" (adv-rage-001)
4. Combine:
   Factual: earliest flying mount is Nitewing at Level 15
   Advice: creators recommend prioritizing this over other goals
5. Return:
   "You can unlock Nitewing at Level 15. Creators recommend making this a priority
   because flying significantly improves exploration."
```

### Rules of combination

1. **Facts answer "can I?" questions.** "Can I unlock a flying mount at level 14?" → No (Level 15 required)
2. **Advice answers "should I?" questions.** "Should I rush a flying mount at 15?" → Yes (creators say ASAP)
3. **Comparisons answer "which?" questions.** "Which flying mount is fastest?" → Factual ranking from movement data
4. **Warnings answer "what to avoid?" questions.** "What stat should I not invest in?" → Creator judgment
5. **Only citations matter for facts.** Advice provenance (creator + timestamp) is part of the answer, not the evidence
6. **Generic subjects resolve to queries, not entities.** "a flying Pal" → query all Pals with mount capability
7. **Factual KB wins on disagreements.** If a YouTube creator says "level 16" but wiki.gg says "level 15", wiki.gg governs the canonical answer. The YouTube claim becomes a discrepancy note.

### Abstention rules

- If the question requires a value judgment and no advice record covers it, abstain
- If the question requires a factual value not in the KB, abstain
- If the question is about visual-only content (base layout, pathing), state the limitation

---

## 6. Final Recommendation

### Recommended minimal advice record

Based on 21 extracted proposals, the study format should be simplified to:

```jsonl
{"advice_id": "adv-xxx", "source_video_id": "xxx", "timestamp_start": 123, "timestamp_end": 456, "raw_excerpt": "...", "normalized_statement": "...", "advice_type": "recommendation", "subjects": ["flying mount"], "resolved_entity_ids": ["PW-ENT-PAL-nitewing"], "creator_phrases": ["as soon as possible", "early game"], "goal": "unlock flight", "criteria": ["earliest unlockable flying mount"], "alternatives": [], "sequence_before": [], "sequence_after": [], "derivability": "partially-derived", "derivability_note": "Level 15 gate is factual; urgency is judgment", "evidence_mode": "narration", "verification_status": "not-checked"}
```

### Fields to keep

| Field | Rationale |
|-------|-----------|
| `advice_id` | Stable identifier for cross-referencing |
| `source_video_id` | Provenance chain |
| `timestamp_start/end` | Locator for UI |
| `raw_excerpt` | Preservation of creator language |
| `normalized_statement` | Retrieval and display |
| `advice_type` | Faceted filtering (8 types validated) |
| `subjects` | Generic or specific — replaces `generic_subjects` |
| `resolved_entity_ids` | Entity linkage (accept low fill rate) |
| `creator_phrases` | Preserves terminology for query matching |
| `goal` | Makes advice actionable |
| `criteria` | Supports "why" reasoning (accept sparsity) |
| `alternatives` | Supports comparison queries |
| `derivability` + `derivability_note` | Prevents advice from being mistaken for fact |
| `evidence_mode` | Determines trustworthiness |
| `verification_status` | Tracks fact-checking state |

### Fields to remove

| Field | Reason |
|-------|--------|
| `applicability.player_level_max` | Never populated |
| `applicability.required_technology_ids` | Not reliably extractable from transcripts |
| `applicability.required_structure_ids` | Same |
| `applicability.required_region_ids` | Never populated |
| `applicability.platform` | Never mentioned in corpus |
| `applicability.world_settings` | Never mentioned in corpus |
| `derivability.required_fact_ids` | Too expensive to compute at extraction time |
| `transcript_locator` | Redundant with video_id + timestamp |
| `creator_language.shorthand_terms` | Distinction from `phrases` not useful |
| `creator_language.qualifiers` as separate field | Merge into `creator_phrases` |

### Fields to defer

| Field | When to add | Why |
|-------|-------------|-----|
| `tradeoffs` | After 50+ proposals | Rarely explicit; need more data to model |
| `sequence.priority_rank` | After 50+ proposals | "First" is common but ordinal ranking requires multi-item sequences |
| `entity_resolution.resolved/unresolved` | When entity resolver exists | Currently manual; automate after resolver is integrated |
| `review_status` | When review workflow exists | Study-artifact only; production would need `proposed/reviewed/accepted` |

### JSONL recommendation

**JSONL remains appropriate.** 21 records verified:
- Single-line JSON works — all 21 records written and parsed cleanly
- Append-only — easy to add more proposals
- Grep-friendly — each record is one `grep` call away

No format change needed.

### Creator-concept inventory status

**Retain as a study artifact** (`_internal/proposals/studies/youtube-advice-simulation/creator-concepts.yaml`).

The inventory contains 11 concepts. Of these:
- 1 should promote to KB alias soon: "work suit" → alias on Work Suitability mechanic
- 2 should promote after 20+ transcripts: "early game" (if consistent across creators), "best for" (if goals are enumerable)
- 2 should remain creator-local: "mutation passives" (single-creator), "pro tip" (single-creator)
- 6 should remain raw language: "worth rushing", "base Pals", "rainbow passives", "first priority", "ASAP", "from my tests"

### Recommended documentation changes (if approved)

1. **Remove from the provisional advice schema:**
   - `applicability` sub-object (all fields except `player_level_min`)
   - `derivability.required_fact_ids`
   - `transcript_locator` (auto-generate from video_id + timestamp)
   - `creator_language.shorthand_terms` and `creator_language.qualifiers` (merge into phrases)

2. **Rename:**
   - `generic_subjects` → `subjects`
   - `subject_entity_ids` → `resolved_entity_ids`
   - `creator_language.phrases` → `creator_phrases`

3. **Add:**
   - `derivability_note` (free-text explanation)
   - `verification_status` as explicit field (already in study format)

4. **Add alias:**
   - "work suit" → canonical Work Suitability mechanic

### Recommended implementation task (if approved)

**Task:** "Implement advice-extraction CLI command"

**Scope:**
1. Create `palworld_kb/extraction/advice.py` with the simplified advice record model
2. Create `scripts/extract_advice.py` that reads a normalized transcript and produces JSONL
3. The command should be interactive/prompted — extraction requires human judgment
4. Write extracted proposals to `_internal/proposals/{video_id}/`
5. Validate: JSONL is valid, required fields present, timestamps in range

**Non-goals:**
- No LLM-based extraction
- No automated entity resolution
- No schema changes to canonical KB
- No bulk extraction — one transcript at a time

---

## Summary of Key Numbers

| Metric | Value |
|--------|-------|
| Total proposals | 21 |
| Advice types | 8 distinct |
| Transcripts covered | 5 of 5 |
| Entity resolution rate | 9.5% |
| Generic subject rate | 90.5% |
| Fact-check needed | 66.7% |
| Visual-review-required | 4.8% |
| Concrete level gate extracted | 4.8% |
| Creator concepts catalogued | 11 |
| Unresolved mappings | 9 |
| Fields recommended to keep | 16 |
| Fields recommended to remove | 8 |
| Fields recommended to defer | 4 |
