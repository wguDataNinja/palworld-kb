# YouTube Corpus Study — Initial Findings

**Status:** Design research — not implementation authority
**Date:** 2026-07-16
**Corpus:** 5 transcripts, 2506 segments, ~94,000 characters
**Creators:** RageGamingVideos (3 videos), The Pal Professor (1), Chaos Bear Gaming (1)

---

## Corpus Overview

| Video | Channel | Focus | Segments | Chars |
|-------|---------|-------|----------|-------|
| `lbdRYOk37hc` | RageGamingVideos | Day 1 guide: Pals, Bases, XP, Flight | 379 | 14,431 |
| `iM8Z05uoW08` | RageGamingVideos | Early priorities, New Pals, Iron, Flight | 463 | 17,752 |
| `6ZZE-0FiCg8` | RageGamingVideos | Base building, Work Suitability, 37 Tips | 532 | 20,331 |
| `Ntf0K6RF7Tw` | The Pal Professor | All new passive skills in 1.0 | 466 | 16,472 |
| `Fzv4M8ArNEc` | Chaos Bear Gaming | 100+ new features: breeding, leveling, map | 666 | 25,424 |

All auto-generated (English). RageGamingVideos uses the same intro/outro formula. The Pal Professor uses a walkthrough format. Chaos Bear Gaming uses a news-style changelog format.

---

## Task 1 — Knowledge Inventory

### Classification frequency across the corpus

| Knowledge type | Estimated count | Density | Where dominant |
|---|---|---|---|
| **Factual claims** (numeric/mechanical) | ~80 | Low | All, but sparse |
| **Procedures** (stepwise instructions) | ~15 | Very low | Base building, breeding |
| **Recommendations** (criteria-based advice) | ~54 | Medium | All 5 |
| **Comparisons** (X vs Y) | ~47 | Medium | Base Pals, mounts, passives |
| **Tradeoffs** (cost/benefit) | ~12 | Low | Stat point allocation, base location |
| **Warnings** (avoid this) | ~8 | Very low | Stat allocation, settings |
| **Common mistakes** | ~4 | Very low | Not applicable |
| **Progression advice** (what to prioritize when) | ~30 | Medium | Early-game, leveling path |
| **Build advice** (Pal/item configuration) | ~12 | Low | Passives, mounts |
| **Goals** (stated objective) | ~20 | Low-Medium | "so you can fly", "to automate X" |
| **Prerequisites** (X required before Y) | ~25 | Low-Medium | Level gates, material needs |
| **Version notes** ("changed in 1.0", "new") | ~18 | Low | All |
| **Demonstrations** (behavior shown, not stated) | Not measurable | N/A | Transcript can't capture visual demo |
| **Observations** (creator-tested results) | ~10 | Low | Passive testing, base mechanics |
| **Heuristics/rules of thumb** | ~15 | Low | "Dodging is your best friend" |
| **Filler/intro/outro** | ~60 | High | All creators |

### Key pattern: recommendations dominate

The corpus is overwhelmingly recommendation-heavy. Creators are not stating facts — they are telling the player what to do, when, and why. An "early game" video is not a reference document; it is a prioritized action list with reasoning.

### Representative examples by type

**Factual claim (rare, precise):**
> "whose saddle is in the tech tree unlocked at level 15" — `lbdRYOk37hc`

**Procedure (stepwise):**
> "if you just let a raid happen and then use that opportunity to catch a Direhowl, you can then make a saddle for it" — `iM8Z05uoW08`

**Recommendation (criteria + directive):**
> "stamina for your first few points is vital as it just makes a huge amount of difference" — `iM8Z05uoW08`

**Comparison (X vs Y, stated axis):**
> "two work speed points is double the base work speed, and HandiCraft pals early game that are only tier one are way slower than a player with 200 work speed" — `iM8Z05uoW08`

**Tradeoff (explicit cost/benefit):**
> "health should be your third priority for early skill ranks" — `iM8Z05uoW08`

**Version note (change awareness):**
> "the majority of pal partner skills have actually changed a massive amount" — `iM8Z05uoW08`

**Heuristic (rule without numbers):**
> "dodging is your best friend for survival" — `lbdRYOk37hc`

**Goal articulation:**
> "next up then is get a flying Pal mount online as soon as possible" — `lbdRYOk37hc`

---

## Task 2 — Creator Language Inventory

### Recurring phrasal concepts (3+ occurrences across corpus)

| Phrase | Freq | Used by | Context |
|--------|------|---------|---------|
| "early game" | 22 | All 5 creators | Stage label for progression advice |
| "work suit" | 29 | RageGaming, Chaos Bear, Pal Prof | Shorthand for Work Suitability |
| "work suitability" | 19 | Same 3 | Formal term, used interchangeably with "work suit" |
| "base" / "bases" | 98 | All 5 | Dominant topic in 6ZZE; "base" drives most of the corpus volume |
| "tips" / "tricks" | 40 | RageGaming, Chaos Bear | Creator frame for list-of-advice format |
| "passive" / "passives" | 115 | Mostly Pal Prof (82 of 115) | Passive skill references; one video drives 71% |
| "speed" | 36 | All 5 | Cross-cutting concern: mount speed, work speed, player speed |
| "unlock" | 23 | All except Ntf0 | Technology and feature gating |
| "craft" / "crafting" | 26 | All 5 | Recipe requirement, workstation context |
| "worth" | 17 | All 5 | Value judgment: "worth rushing", "worth noting", "worth it" |
| "recommend" | 6 | RageGaming (4), Chaos Bear (2) | Explicit recommendation marker |
| "better than" | 5 | Chaos Bear (3), Pal Prof (2) | Comparison frame |
| "upgrade" | 8 | All 5 | Progression improvement |
| "actually" | 37 | All 5 | Hedge/mitigation — "actually changed", "actually useful" |
| "definitely" | 7 | All 5 | Emphasis marker added to recommendations |
| "first" (as ordinal) | 43 | All 5 | Priority ordering: "first thing", "first flying mount" |

### Creator-specific vocabulary

**RageGamingVideos:**
- "Ladies, gentlemen, and pals of all ages" — intro formula (3/3 videos)
- "pro tip" — explicit advice marker
- "massive amount" — intensity modifier for recommendations
- "worth noting" / "worth knowing" — hedging recommendation
- "slot" / "dedicated __ slot" — base building terminology

**The Pal Professor:**
- "mutation passives" — distinction between natural and mutation passives
- "awakening" — Pal Professor uses this synonym for condensation
- "rainbow passives" — tier label for top-rarity passives
- "best builds video" — promises a follow-up comparison

**Chaos Bear Gaming:**
- "100 new features" — changelog/news frame
- "massively changed" — change intensity
- "significantly better" — comparison intensity
- "spoiler warning" — meta-content awareness

### What creators call game concepts

| Creator term | Canonical term | Consistency |
|---|---|---|
| "tech tree" | Technology Tree | Used interchangeably |
| "tech points" | Technology Points | Used but rare (1x) |
| "work suit" | Work Suitability | Used ~60% vs formal "work suitability" ~40% |
| "passives" | Passive Skills | Universal shorthand |
| "partner skill" | Partner Skill | Exact match (14x) |
| "Pal box" | Palbox | Minor variance, same concept |
| "early game" | No canonical equivalent | Stage label, not a game term |
| "end game" | No canonical equivalent | Stage label |
| "mount" | Rideable Pal | Universal usage |
| "flyer" / "flying pal" | Flying Mount | No single canonical term |
| "base pals" | Base Pals (community term) | Not a game-system concept |
| "rainbow passives" | Legendary/Rare passives | Community rarity tier |
| "mutation passives" | Random passive from breeding | No canonical equivalent |

### Notable absence

- "Technology" is used 6x total across 5 videos. "Tech tree" is used 3x. Creators rarely name the formal progression system.
- "Pal Gear" is **never mentioned**. The term used is "saddle."
- "Pal Gear Workbench" is never mentioned by name — only "workbench" in one video.
- "Ancient Technology" is mentioned once.
- Official Paldeck numbers are never used.

---

## Task 3 — Canonical Mapping Study

### What the existing KB can represent (already supported)

| Statement type | Example | KB mechanism |
|---|---|---|
| Explicit level gate | "unlocked at level 15" | `game_version` + prose section `## Fact: Saddle unlock` |
| Saddle requirement | "you can then make a saddle for it" | Prose fact |
| Partner Skill name | "partner skills" | `partner_skill` in entity record (proposed) |
| Work Suitability | "Gathering Lv 2" | Prose fact |
| Location reference | "findable in these early game areas" | Prose section `## Fact: Location and acquisition` |
| Material requirement | implicit in recipe | Prose fact (nitewing.md has materials) |

### What requires advice representation (unsupported)

| Statement type | Example | Why unsupported |
|---|---|---|
| Prioritized recommendation | "stamina for your first few points is vital" | Not a fact — judgment with criteria |
| Comparison | "way slower than a player with 200 work speed" | Requires comparison data structure |
| Time-sensitivity | "as soon as possible" | Temporal urgency not modelable |
| Hedged claim | "unless 1.0 changes this" | Conditional framing |
| Tradeoff | "health should be your third priority" | Multi-attribute ranking |
| Creator observation | "from my tests" | Personal testing, not generalized |
| Value judgment | "worth rushing" | Subjective evaluation |
| Stage-specific advice | "early game" | Stage label, not versionable fact |

### What is partially supported

| Statement type | Example | Current support | Gap |
|---|---|---|---|
| "early game" | "early game mount" | No `stage` field | Player stage is implicit in technology level |
| "best ___ for X" | "best early ground mount" | No `goal` relationship | Cannot express "X is best for purpose Y" |
| "replace X with Y" | implicit progression chain | `related` field exists | No upgrade/replacement semantics |
| "this changed in 1.0" | version note | `game_version` + `claim_status` | Works but requires manual authoring |
| "new passive added" | version 1.0 passive list | Prose section | No structured passive registry |

### Critical mapping observation

**The corpus is ~80% advice and ~20% fact.** If we only model facts, we capture perhaps a fifth of what these videos contain. The recommendations, comparisons, and stage-based advice are not noise — they are the primary content.

---

## Task 4 — Derived vs Native Concepts

### Hypothesis: "early game" is just player level

**Partially supported.** "Early game" correlates with low player levels (1-20), first base setup, first flying mount. A derived definition is possible:
- Player Level ≤ 20
- Available technologies: up to Level 15 (Nitewing Saddle)
- Pals available: low-level spawn zones

**But the corpus shows "early game" includes non-level concepts:**
- Base development stage (number of Pals, automation level)
- Game-mode knowledge (new player vs returning)
- Resource availability (not just level access)
- Psychological state ("it's worth noting that pretty much everything can be overcome by simply over-leveling it" — advice that assumes the player is still learning)

**Verdict:** "Early game" is partially derivable from level and technology, but includes experiential/psychological aspects that are genuinely new knowledge.

### Hypothesis: "worth rushing" is just efficiency

**Falsified** (partially). "Worth rushing" implies a value judgment — the creator believes one activity produces outsized benefit compared to alternatives. This requires:
1. Knowledge of the benefit (factual — what does X unlock?)
2. Knowledge of alternatives (what else could you do at this level?)
3. A subjective judgment (is flying more important than base defense?)

Factual KB can provide (1) and (2) but not (3). The judgment is genuinely new knowledge.

### Concepts that are genuinely native (not derivable)

| Concept | Why not derivable | Example |
|---|---|---|
| "worth" | Subjective value judgment | "worth rushing", "worth knowing" |
| "best ___ for ___" | Goal-relative ranking | "best early base pal" |
| "dodging is your best friend" | Playstyle heuristic | Not a game mechanic |
| "from my tests" | Personal empirical data | Not generalizable |
| "honestly" / "actually" | Discourse marker | No factual content |
| "pro tip" | Meta-label | Requires human judgment |

### Concepts that ARE fully derivable

| Concept | Derivation | Evidence from corpus |
|---|---|---|
| "level 15" | Technology gate on saddle | wiki.gg saddle page |
| "saddle required" | Pal Gear requirement | All sources |
| "2 Technology Points" | Technology cost | wiki.gg + Game8 |
| "common around the world" | Habitat data | wiki.gg location zones |
| "tiers of speed on mounts" | Movement stats | wiki.gg Rideable Pals table |

---

## Task 5 — Schema Pressure Report

### Where the corpus repeatedly presses against the current architecture

**Pressure Point 1: Stage labels without stage fields**
- "early game" appears 22x, "end game" 3x, "late game" 3x
- Current schema has no `player_stage` or `progression_stage` concept
- Every recommendation implicitly references the player's current stage
- **Pressure:** The KB needs a way to scope advice to a progression stage

**Pressure Point 2: Goal-relative ranking**
- "best early ground mount", "best early base pal", "best non-legendary flyer"
- Creators rank entities relative to a goal + stage
- Current schema has no `goal` relationship on advice/facts
- **Pressure:** Without goal-relative ranking, "what's the best Pal for X?" cannot be answered from facts alone

**Pressure Point 3: Comparison as a first-class pattern**
- 47 comparison statements in 5 videos
- Not just "X is faster" — multi-attribute comparisons ("faster but harder to get")
- **Pressure:** Comparisons are not edge cases. They may be the most common advice pattern after simple recommendations.

**Pressure Point 4: Creator confidence language**
- "definitely", "absolutely", "honestly", "from my tests", "I recommend", "I think"
- Confidence varies between claims even from the same creator
- **Pressure:** Advice extraction needs per-claim confidence assessment, not per-video confidence

**Pressure Point 5: Change awareness**
- 18 explicit version/change references
- "has been changed with 1.0", "unless 1.0 changes this", "now requires"
- **Pressure:** Version annotation is not just for canonical facts. Advice statements also need version context — old advice becomes misleading after a patch.

**Pressure Point 6: Absence of official terminology**
- Creators don't say "Pal Gear" — they say "saddle"
- Creators don't say "Technology Points" — they imply the concept
- **Pressure:** The canonical-fact layer and the creator-language layer coexist. The advice layer needs its own entity mapping that bridges creator terms to canonical terms.

**Pressure Point 7: Named Pal references are surprisingly sparse**
- Only 7 distinct Pals are named across 5 videos (Nitewing, Direhowl, Cattiva, Chillet, Lifmunk, Hangyu, Penking)
- Most pal references are generic ("your base pals", "good early pals", "tier one HandiCraft")
- **Pressure:** Entity resolution for YouTube cannot rely on named entity recognition alone. Generic references ("a flying pal", "that pal") dominate.

**Pressure Point 8: Recipes and materials are almost never stated**
- Materials are mentioned only 3x across 5 videos
- Creators assume the player will look up recipes elsewhere or craft by experimentation
- **Pressure:** For recipes, YouTube is not a useful source. Wiki.gg is the correct acquisition path.

---

## Task 6 — Entity Resolution Study

### Pal name observations

| Pal | Mentions | Context | Resolution type |
|---|---|---|---|
| Nitewing | 2 (both in `lbdRYOk37hc`) | Early flyer, saddle level | Exact canonical match |
| Direhowl | 2 (`iM8Z05uoW08`) | Fast early ground mount, saddle at level 9 | Exact canonical |
| Cattiva | 1 | Party bonus (weight) | Exact canonical |
| Chillet | 2 (`Ntf0K6RF7Tw`, `Fzv4M8ArNEc`) | Mount for combat, resource reference | Exact canonical |
| Lifmunk | 2 (`iM8Z05uoW08`, `lbdRYOk37hc`) | Effigies, Statue of Power | Exact canonical |
| Hangyu | 1 (`iM8Z05uoW08`) | Early game flying alternative | Exact canonical |
| Penking | 1 (`iM8Z05uoW08`) | Boss fight location | Exact canonical |

### ASR variant observations

**No ASR variants found in these 5 transcripts.** All Pal names were transcribed correctly. This may be because:
- Auto-generated captions from English-language creators with clear pronunciation
- The 5 creators tested all speak clearly
- The corpus may be too small to trigger errors

**Expected ASR variants not observed:** "Nightwing" (for Nitewing), "Vanworm" (for Vanwyrm), "Direhowl" (no error).

### Generic entity references (not nameable)

The corpus is dominated by generic references:

| Generic phrase | Count (approx) | Potential canonical target |
|---|---|---|
| "a flying pal" / "flyer" | 6 | Any flying mount |
| "mount" | 25 | Any rideable Pal |
| "saddle" | 3 | Pal Gear (specific saddle) |
| "your base pals" | ~5 | Base Pals (no canonical index) |
| "good early pals" | ~3 | Stage-specific Pals (no canonical classification) |
| "that pal" | ~8 | Context-dependent pronoun |
| "tier one" / "tier 1" | ~5 | Work Suitability level |
| "raid pal" | ~3 | Pal used for base defense/raid events |

### Item/structure/mechanic references

| Entity | Count | Resolution |
|---|---|---|
| Work Suitability | 19 | Exact mechanic name |
| Partner Skill | 14 | Exact mechanic name |
| Sphere (generic) | 11 | Item class |
| Breeding Farm | 3 | Exact structure name |
| Egg Incubator | 3 | Exact structure name |
| Furnace | 3 | Structure (could refer to multiple types) |
| Hot Spring | 3 | Exact structure name |
| Palbox | 2 | Exact item name |
| Statue of Power | 2 | Exact structure name |
| Crusher | 1 | Exact structure name |

### Observation: entity resolution for YouTube is harder than expected

Only 7 unique Pals named in ~94,000 characters. The corpus is not entity-dense. Most advice is about activities ("get a flying mount", "upgrade your base") rather than specific entities. This means:

1. Entity resolution algorithms will have low recall (most references are generic)
2. Advice-to-entity mapping will often require contextual inference
3. A "named entity" approach alone will miss most of the actionable content

---

## Task 7 — Recommendation Study

### Anatomy of a YouTube recommendation

From analyzing 54 recommendation statements:

**Structural pattern (most common):**
```
Goal articulation → Criteria → Directive → Rationale
```

**Example from `iM8Z05uoW08`:**
> "stamina for your first few points is vital [rationale: it just makes a huge amount of difference because stamina is required for...]"

**Example from `lbdRYOk37hc`:**
> "next up then is get a flying Pal mount online as soon as possible [goal: enables exploration options]"

**Example from `6ZZE-0FiCg8`:**
> "The PAL box itself can offer you objectives to upgrade your base's level, and I do generally recommend following those [rationale: walks you through the system]"

### Recommendation features observed

| Feature | Frequency | Example |
|---|---|---|
| Stated goal | High | "to get a flying mount", "to automate food" |
| Stated criteria | Medium | "if speed is your priority", "for early game at least" |
| Prerequisites | Medium | "once you have basic wood and stone automation" |
| Tradeoffs | Low-Medium | "health should be your third priority" — implies ranking |
| Alternatives | Medium | "or even something like Hangyu" |
| Evidence presented | Low | "from my tests", "I do generally recommend" |
| Confidence language | High | "definitely", "absolutely", "I think", "might be" |

### Confidence language spectrum

| Strength | Phrase | Count | Used by |
|---|---|---|---|
| Strong certainty | "definitely", "absolutely" | 13 | All |
| Qualified | "I do generally recommend" | 2 | RageGaming |
| Hedged | "might", "I think", "maybe" | ~10 | All |
| Personal | "from my tests" | 2 | Pal Professor |
| Version-aware | "unless 1.0 changes this" | 1 | RageGaming |

### What recommendations never include

- **Explicit disclaimers** about version applicability (only 1 instance)
- **Quantified confidence** ("I'm 80% sure of this")
- **Correction history** ("I said X in a previous video but Y is actually better")
- **Source citations** (creators never say "per the wiki" or "per the patch notes")
- **Difficulty level** ("this is easy/hard to do")

### Pattern: recommendations are primarily about sequencing

The dominant recommendation pattern is not "what to do" but "what to do **when**." Creators assume the player knows the game exists — they are telling them the optimal order:

> "first you spend points on stamina, then work speed, then health"
> "next up then is get a flying Pal mount"
> "once you have basic wood and stone automation..."

**This is a progression order, not a fact database.** The knowledge YouTube provides is temporal and sequential.

---

## Task 8 — Final Assessment

### 1. What kinds of knowledge dominate YouTube?

**Recommendation with temporal sequencing.** Creators tell players what to do *when* — not what exists. The dominant pattern is:

> At stage X, prioritize Y because Z.

Comparisons and tradeoffs are the second most common pattern. Factual claims (numeric values, exact requirements) are sparse.

### 2. What information is absent?

- **Exact recipes/materials** — almost never stated
- **Pal stats (HP, ATK, DEF)** — never mentioned
- **Movement speeds** — never mentioned numerically
- **Technology Point costs** — mentioned 1x
- **Paldeck numbers** — never mentioned
- **Breeding combinations** — referenced generally but never specifically
- **Spawn coordinates** — only one reference (Penking boss)
- **Corrections or version change details** — vague ("changed", not "now requires X instead of Y")
- **Explicit disclaimers** — almost never

### 3. Which parts fit naturally into the existing KB?

- **Explicit unlock levels** → entity record prose sections
- **Version/change notes** → `game_version` + `claim_status: deprecated`
- **Partner Skill mentions** → partner_skill field
- **Location/habitat mentions** → location prose section
- **Pal name mentions** → entity resolution via alias index

### 4. Which parts require a new representation?

| Part | Required representation | Because |
|---|---|---|
| Stage-labeled advice | Advice record with `player_stage` field | "early game" is not a version or level |
| Goal-relative ranking | `goal` field + `better_than` relationship | "best ___ for ___" cannot be derived from facts |
| Comparisons | Comparison record with `axis` + `winner` + `loser` | 47 comparisons in 5 videos — edge case no longer |
| Temporal sequencing | `order` or `priority` field on advice | Creators primarily communicate sequence, not facts |
| Version-qualified advice | `game_version` on advice records | Advice goes stale — "unless 1.0 changes this" |
| Confidence/hedging | `creator_confidence` field | "definitely" vs "might" — significant signal |

### 5. Which creator concepts should remain raw language until more corpus evidence exists?

- **"worth rushing"** — too few examples (5x across corpus) to determine a consistent structure. Keep as raw excerpt.
- **"pro tip"** — meta-label, 3x. Insufficient to determine whether it signals anything distinct from other tips.
- **"playstyle" cues** — "dodging is your best friend" is a single heuristic. Not generalizable.
- **Creator-specific terminology** — "mutation passives" (Pal Professor only), "awakening" (Pal Professor only). Wait for cross-creator adoption before modeling.

### 6. Which concepts appear so consistently that they may eventually deserve canonical support?

| Concept | Occurrences | Evidence | When to add |
|---|---|---|---|
| **Player stage** ("early game", "mid-game", "end game") | 28x across all 5 videos | Strong | After 20 transcripts — need to see if stages are consistent across creators |
| **Goal-relative ranking** ("best ___ for ___") | ~15x | Moderate | After 20 transcripts — need to see if goals are enumerable |
| **Comparison patterns** ("faster than", "better than") | 47x | Strong | Now — this is the most consistent advice structure |
| **Progression ordering** ("first X, then Y") | ~30x | Strong | Now — temporal sequence is the primary advice pattern |
| **Work Suitability shorthand** ("work suit") | 29x | Strong | Now — add as alias on Work Suitability mechanic |
| **"Base Pals"** as a category | ~15x | Moderate | After 20 transcripts — need to see if it means the same thing across creators |

### 7. What surprised you?

**Surprise 1: Entity sparsity.** Only 7 unique Pals named in ~94,000 characters. I expected dense entity references. Instead, creators talk about activities ("get a flying mount"), not specific Pals ("catch Nitewing").

**Surprise 2: No ASR errors.** All 5 transcripts transcribed Pal names correctly. The "Nightwing" ASR variant that motivated our defensive alias strategy did not appear once. The auto-generated captions from these English-speaking creators are better than expected.

**Surprise 3: Creator terminology diverges from game terminology.** "Work suit" (creator) vs "Work Suitability" (game). "Passives" vs "Passive Skills." "Tech tree" vs "Technology Tree." "Pal box" vs "Palbox." Never "Pal Gear" — always "saddle." If we only support game-canonical terms, we will miss most of what creators say.

**Surprise 4: Recipes are absent.** Creators apparently assume players look up recipes externally. If we want recipe data, wiki.gg is the correct source — not YouTube.

**Surprise 5: The corpus is not primarily about facts.** I went in expecting to extract factual claims. Roughly 80% of meaningful content is recommendation, comparison, or sequencing. The KB's factual layer captures the minority of what these transcripts contain.

### 8. If we processed another 95 videos, what would you change about our extraction strategy?

1. **Invert priority:** Extract recommendations and comparisons before facts. Facts are sparse and already better covered by wiki.gg. Advice is what YouTube uniquely provides.

2. **Entity resolution is secondary.** Only ~7 Pals per 5 videos. Generic entity linking (mapping "a flying pal" to "flying mount category") is more useful than named entity extraction.

3. **Prioritize sequencing.** The most valuable extraction is not "X unlocks at level 15" (already in wiki.gg) but "at level 15, you should do X before Y because Z." This is temporal, judgment-based knowledge that wiki.gg does not provide.

4. **Add creator-diversity sampling.** All 5 current transcripts are from English-speaking guide creators. Processing videos from non-English creators, entertainment-focused creators, or creators with heavy accents would reveal ASR patterns we haven't seen yet.

5. **Do not extract recipes or exact stats from YouTube.** These are better sourced from wiki.gg. Save the extraction budget for comparison, sequencing, and recommendations.

6. **Build a comparison data model first.** 47 comparisons in 5 videos is the strongest signal. If we only model one thing from YouTube, model comparisons: entity X is better than entity Y on axis Z for goal W at stage V.

7. **Version-tag all advice.** 18 version/change references in 5 videos. Advice from a pre-1.0 video is not just stale — it's actively misleading. Every advice record needs `game_version`.

8. **Don't bother with confidence language extraction yet.** "Definitely" vs "I think" is interesting but 5 transcripts is too small to model. Wait for 50+ transcripts.

9. **Pivot from entity-dense extraction to recommendation-focused extraction.** Current strategy assumes dense entity references. The corpus shows sparse entities but dense recommendations. Design for what the corpus actually contains.

---

## Files Inspected

- `data/raw/youtube/transcripts/lbdRYOk37hc/normalized.json` (379 segments)
- `data/raw/youtube/transcripts/iM8Z05uoW08/normalized.json` (463 segments)
- `data/raw/youtube/transcripts/6ZZE-0FiCg8/normalized.json` (532 segments)
- `data/raw/youtube/transcripts/Ntf0K6RF7Tw/normalized.json` (466 segments)
- `data/raw/youtube/transcripts/Fzv4M8ArNEc/normalized.json` (666 segments)

## Validation

No repository files were modified during this study. No validation run needed.
