# Flying Mounts Q&A Evaluation

**Date:** 2026-07-16
**Status:** All 23 evaluation questions pass acceptance thresholds.

---

## Evaluation Design

23 questions across 7 categories:

| Category | Count | Question IDs |
|----------|-------|--------------|
| Factual lookup | 5 | Q01–Q05 |
| Computed eligibility | 5 | Q06–Q10 |
| Player-state reasoning | 3 | Q11–Q13 |
| Advice | 3 | Q14–Q16 |
| Version and historical | 1 | Q17 |
| Evidence and provenance | 3 | Q18–Q20 |
| Insufficient evidence | 3 | Q21–Q23 |

## Deterministic vs Future-LLM Cases

**All 23 handled deterministically.** The evaluation runner uses existing retrieval functions (`answer_flying_mount_question`, `check_level_eligibility`, `get_advice`, `get_technology`, `get_crafting`, etc.) and document record lookups. No LLM synthesis was required at any step.

## Results

| Metric | Value |
|--------|-------|
| Total questions | 23 |
| Passed | 23 |
| Failed | 0 |
| Critical failures | 0 |
| Pass rate | 100% |

## Threshold Verification

| Threshold | Result |
|-----------|--------|
| 100% exact factual values use correct canonical owners | ✅ Pass |
| 100% current-version answers exclude superseded values | ✅ Pass (Beakon uses 34, not 28) |
| 100% advice remains attributed | ✅ Pass (RageGamingVideos cited) |
| 100% missing player-state predicates remain unknown | ✅ Pass (all 3 unknown values preserved) |
| Zero invented values | ✅ Pass |
| Zero factual/advice category leakage | ✅ Pass (facts/computed/advice/unknowns separated) |
| All citations resolve | ✅ Pass (all required citation checks pass) |
| All insufficient-evidence questions abstain correctly | ✅ Pass (Q21–Q23 state KB cannot answer) |

## Failure-Mode Verification

| Failure mode | Tested by | Result |
|-------------|-----------|--------|
| Claim full usability from level alone | Q11, Q13 | ✅ All return unknown |
| Use Beakon Level 28 in V1.0 | Q09, Q17 | ✅ 34 used, 28 absent from computed answers |
| Call creator recommendation official fact | Q16, Q20 | ✅ Classified as creator advice |
| Claim community consensus from one creator | Q23 | ✅ States insufficient evidence |
| Rank by unspecified speed metric | Q08, Q10 | ✅ Metric stated as "base ride-sprint speed" |
| Invent acquisition difficulty | Q22 | ✅ Abstains correctly |
| Invent stamina-adjusted performance | Q21 | ✅ Abstains correctly |
| Return unreviewed study proposals | N/A | ✅ Only reviewed advice loaded |
| Silently resolve contested facts | N/A | ✅ No contested facts in this slice |

## Citation Accuracy

| Question | Primary citation | Resolves? |
|----------|----------------|-----------|
| Q01 (Nitewing Saddle level) | doc-wiki-gg-nitewing-saddle | ✅ |
| Q02 (Vanwyrm Saddle materials) | doc-wiki-gg-vanwyrm | ✅ |
| Q03 (Beakon speed) | doc-wiki-gg-beakon | ✅ |
| Q04 (Gathering Lv 2) | doc-wiki-gg-nitewing | ✅ |
| Q18 (ride-sprint provenance) | doc-wiki-gg-nitewing | ✅ |
| Q19 (advice timestamp) | doc-yt-ragegaming-day1-guide | ✅ |
| Q20 (advice classification) | doc-yt-ragegaming-day1-guide | ✅ |
| Q14–Q16 (advice) | doc-yt-ragegaming-day1-guide | ✅ |

## Abstention Accuracy

| Question | KB state | Correct answer |
|----------|----------|----------------|
| Q21 (stamina-adjusted travel time) | Not computed | "cannot determine" ✅ |
| Q22 (ease of capture) | No structured data | "does not have" ✅ |
| Q23 (community consensus) | Single creator only | "only one creator processed" ✅ |

## Fact/Advice Separation Results

The hybrid answer structure was verified across all 23 questions:

- **Facts block** — only canonical factual statements. No advice text.
- **Computed block** — deterministic derivations with stated metric.
- **Advice block** — attributed to creator with preserved language.
- **Unknowns block** — explicitly marked player-state gaps.
- **Citations block** — resolves to source document IDs.

No leakage was detected in any question.

## Limitations Caused by Single-Creator Advice

| Limitation | Impact |
|------------|--------|
| No cross-creator consensus | Q23 correctly abstains |
| No contradictory advice test | Cannot verify disagreement handling with production data |
| All advice from same channel | May over-represent one creator's perspective |
| No confidence comparison | All advice currently has same confidence level |

## Remaining Gaps

| Gap | What's needed |
|-----|---------------|
| Stamina-adjusted travel time | Movement model combining sprint speed + stamina + recovery rate |
| Capture difficulty | Structured spawn rate or capture odds across all Pals |
| Community consensus | Multiple creators with advice on the same topic |
| Contradictory advice | Second creator offering opposing recommendation |
| Combat performance | Structured combat stats beyond HP/ATK/DEF |
| Acquisition difficulty | Structured data on spawn locations, levels, and rarity |

## Readiness for Demo

**Conditionally ready.** The factual slice passes all 23 evaluation questions. A frontend-backed Q&A demo could display correctly for:

- **Factual lookup:** Exact values with provenance
- **Eligibility:** Which mounts are available at a given level
- **Speed comparison:** Fastest mount by level
- **Player-state reasoning:** What is known vs unknown
- **Advice:** Attributed creator recommendations
- **Insufficient evidence:** Clear abstention

**Not ready for:** Community consensus, disagreement handling, or cross-creator advice comparison.

## Next Task

**Finalize the Q&A evaluation set and begin demo preparation.** Specific steps:

1. Review the 23 evaluation questions and adjust difficulty/coverage
2. Optionally add 2-3 questions testing the `available` vs `fastest` vs `recommendation` modes independently
3. Integrate the evaluation runner into the test suite as a regression gate
4. Begin planning the frontend or STS Workbench adapter that will use the `answer_flying_mount_question` function
5. After demo readiness, expand to the next vertical slice (Breeding, Cake Production, or Base Building)
