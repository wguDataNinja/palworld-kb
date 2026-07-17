# First Retrieval Simulation — Architecture Review

**Date:** 2026-07-16
**Purpose:** Evaluate whether the current KB architecture supports agentic gameplay reasoning, not just fact storage
**Method:** Walk through specific questions using only the existing repository

---

## Part 1 — Simulation of Retrieval and Reasoning

### Question 1: I'm Level 12. Can I ride Nitewing?

**Retrieval flow:**
1. Resolve "Nitewing" → `PW-ENT-PAL-nitewing` (canonical match)
2. Load Nitewing record → has `mount.rideable: true`, `mount.required_item_id: PW-ENT-ITEM-nitewing-saddle`
3. Resolve saddle ID → `PW-ENT-ITEM-nitewing-saddle`
4. Load saddle record → find "Technology requirement" section → "Technology Level 15"
5. Compare Level 15 with player Level 12

**Provenance:**
- Mount capability: `mount.rideable: true` from nitewing.md frontmatter
- Saddle requirement: `mount.required_item_id` from nitewing.md frontmatter
- Technology Level 15: `{source: doc-wiki-gg-nitewing-saddle}` from saddle.md section

**Reasoning:**
- Player Level 12 < required Level 15 → cannot unlock saddle technology → cannot ride

**Advice entry:**
- None needed — pure factual gating

**What is missing:**
- The "saddle required before mount" rule is not formalized as a mechanic. It exists as prose in the glossary ("Saddle" entry) and in the Overivew section of nitewing.md. An agent must infer the rule from natural language rather than retrieving a structured mechanic rule.
- No structured `technology_level` field on the saddle entity — the Level 15 value lives in a Markdown section table/paragraph, not a queryable frontmatter field.
- The comparison `player_level >= technology_level` must parse the section text.

**Friction:** Getting from "canonical ID" to "unlock level" requires parsing a Markdown section title to find the right section, then parsing prose to extract "15". This is fragile.

---

### Question 2: I'm Level 18. What is the fastest flying mount available to me?

**Retrieval flow:**
1. Find all Pals with `mount.rideable: true` and `mount.mount_type: flying`
2. Load each Pal's corresponding saddle item to get technology level
3. Filter saddles where `technology_level <= 18`
4. Among qualifying mounts, find the one with highest `ride_sprint_speed`

**Where this fails:**
- Only Nitewing has `mount` frontmatter. Vanwyrm, Beakon, Ragnahawk do not.
- Only Nitewing has movement values in structured sections. The others have no movement data at all.
- Only Nitewing's saddle exists as an entity. Vanwyrm Saddle, Beakon Saddle, Ragnahawk Saddle do not exist.
- Technology levels for Vanwyrm (21), Beakon (28), Ragnahawk (37) exist only as prose in their entity records and in the topic file.

**Current KB cannot answer this question.** Only Nitewing is fully normalized. No other flying mount has complete data.

**Advice entry possible:**
- None needed for "what is fastest available" (should be computable), but since no data exists, advice could provide heuristic answers.

**What would need to exist:**
- All 4 flying Pals need normalized `mount`, `movement` fields
- All 4 saddles need entity records with structured `technology_level`
- A technology index or query mechanism to filter by `technology_level <= player_level`

---

### Question 3: I already captured Nitewing. Why can't I ride it yet?

**Retrieval flow:**
1. Resolve "Nitewing" → `PW-ENT-PAL-nitewing`
2. Extract `mount.rideable: true` — establishes that riding is *possible*
3. Extract `mount.required_item_id: PW-ENT-ITEM-nitewing-saddle`
4. Load saddle entity → "Technology requirement" section → Level 15
5. Compare with player level (unknown from question — would need to be provided)
6. Saddle also has "Crafting" section → 5 materials required

**Reasoning:**
- The mount is rideable but requires a saddle (known from `mount.required_item_id`)
- The saddle requires Level 15 to unlock (from saddle entity)
- The saddle requires 5 materials to craft (from saddle entity)
- If player is below 15 → answer: "You are below the required Technology Level 15"
- If player is 15+ but hasn't crafted → answer: "You need to craft the Nitewing Saddle at the Pal Gear Workbench with Leather x20, Cloth x10, Ingot x15, Fiber x20, Paldium Fragment x20"
- If catch-first applies → answer: "Game8 suggests you may need to catch Nitewing first for the technology to appear (unverified)"

**Missing:**
- Player level must be provided — the KB knows the requirement but cannot know the player's state
- The catch-first mechanic is unverified and only from Game8
- No structured prerequisite chain exists — the "unlock → craft → equip → ride" sequence must be inferred

**Provenance:**
- Saddle requirement: nitewing.md `mount.required_item_id`
- Level 15: saddle.md section with `{source: doc-wiki-gg-nitewing-saddle}`
- Materials: saddle.md crafting table with `{source:}` tags

---

### Question 4: What do I need to craft a Nitewing Saddle?

**Retrieval flow:**
1. Resolve or infer "Nitewing Saddle" → `PW-ENT-ITEM-nitewing-saddle`
2. Load saddle record
3. Find "Crafting" section → material table and workstation

**Pure lookup.** This one works well.

**Provenance:**
- Each material has `{source: doc-wiki-gg-nitewing-saddle}`
- Workstation named in section
- Workload: 300 with contested note

**What's missing:**
- The Pal Gear Workbench itself has no entity record. The answer can say "craft at Pal Gear Workbench" but cannot link to a Workbench entity with its own unlock requirements.
- No `recipe` frontmatter field — materials are in Markdown table, not queryable

---

### Question 5: Which record actually owns the saddle unlock level?

**Retrieval flow:**
1. `PW-ENT-ITEM-nitewing-saddle` — the Nitewing Saddle entity
2. Confirmed by `docs/knowledge-flow-specification.md` §4 canonical ownership table
3. Confirmed by nitewing.md "Saddle requirement" section which says "See Nitewing Saddle for technology level, point cost, and crafting details"

**This works.** The ownership separation is correct. The Nitewing file explicitly delegates saddle values to the saddle entity.

**Friction:**
- The canonical ownership is documented in design reports and the architecture spec, but not in the entity records themselves (no `canonical_owner` field in the schema)
- An agent would need to know to look at the saddle entity, not the Pal entity, for unlock values

---

### Question 6: Which record owns the movement speed?

**Retrieval flow:**
1. `PW-ENT-PAL-nitewing` — the Pal entity
2. Found in the "Fact: Movement" section
3. Not in frontmatter — in a Markdown prose section

**This works** but the values are in prose, not frontmatter.

---

### Question 7: Which record owns the rule that a saddle is required before mounting?

**Retrieval flow:**
1. The glossary has "Saddle" entry: "Equipment that allows a player to ride a specific Pal. Saddles are unlocked via the Technology Tree..."
2. The glossary has "Flying Mount" entry: "Requires a Saddle specific to that Pal..."
3. nitewing.md has "Saddle requirement" section
4. No dedicated "Mount Mechanics" mechanic record exists

**No single authoritative record owns this rule.** It is fragmented across:
- `kb/mechanics/glossary.md` (general rule, prose)
- `kb/entities/pals/nitewing.md` (specific to Nitewing, "Saddle requirement" section)
- `kb/entities/items/nitewing-saddle.md` (implementation)

**Missing:** A `PW-MECH-mount-mechanics` or similar record that formally defines "rideable Pals require their saddle/gear to be unlocked and crafted before mounting." This rule is a cross-cutting mechanic that should live in a mechanic record, not be inferred from entity-level prose.

---

### Question 8: If wiki.gg and PalDB disagree about sell price, what should the assistant say?

**Current state in KB:**
- No structured sell price field exists on nitewing.md
- The only sell price mentioned is 6,300 Gold Coins from Game8 (in the "Location and acquisition" section)
- wiki.gg reports 630 (from source-shape study, not in the KB)
- PalDB reports 1012 Gold (from source-shape study, not in the KB)

**The KB does not currently have a contested sell price field.** The wiki.gg 630 vs PalDB 1012 values are documented in the source-shape study but not promoted to the Nitewing record. If a player asks about sell price, the KB would return the Game8 purchase price (6,300) which is a different context (buying vs selling).

**Friction:** The KB lacks a mechanism to represent "this value is contested and here are both sides." The `{confidence: contested}` tag exists but no structured contested-value representation.

---

### Question 9: What exact provenance should be shown for "Ride Sprint Speed = 750"?

**Trace:**
1. Value "750" found in nitewing.md → "Fact: Movement" section → "Ride Sprint Speed: 750"
2. Section `{source: doc-wiki-gg-nitewing}` → wiki.gg Nitewing page
3. Section `{confidence: source_confirmed}`, `{verification_method: [wiki]}`
4. Document record: `sources/documents/doc-wiki-gg-nitewing.md` → publisher palworld.wiki.gg, URL palworld.wiki.gg/wiki/Nitewing
5. Additional corroboration: "{source: doc-paldb-nitewing}" confirms 750

**Provenance chain works:**
- Section → `{source:}` → document record → publisher record → URL
- Per-section `{confidence:}` and `{verification_method:}` provide context
- Cross-source confirmation noted inline

**Friction:**
- The value is in Markdown prose, not a queryable field. An automated provenance system would need to parse the section text to extract "750" and know it belongs to "Ride Sprint Speed."
- The section has multiple values (Walk 150, Run 600, Ride Sprint 750, Stamina 100) sharing one `{source:}` tag. If one value needed different provenance, the current structure can't express that.

---

### Question 10: If YouTube later says "Don't bother with Nitewing" — how would that appear?

**Future reasoning path:**

1. YouTube transcript processed → advice record created:
   ```
   advice_id: ADV-yt-xxx
   advice_type: recommendation
   subjects: ["Nitewing"]
   normalized_statement: "Don't bother with Nitewing"
   creator_phrases: ["don't bother"]
   goal: "efficient progression"
   criteria: []
   ```

2. Q&A agent receives "Should I get Nitewing?"
3. Resolves "Nitewing" → `PW-ENT-PAL-nitewing`
4. Retrieves Nitewing factual record:
   - `mount.rideable: true`
   - saddle at Level 15
   - Ride Sprint 750
   - "slowest flying Pal"
5. Retrieves advice records for Nitewing:
   - ADV-yt-rage-001: "earliest accessible flyer, get ASAP"
   - ADV-yt-xxx: "Don't bother with Nitewing"
6. Conflicting advice detected:
   - One says prioritize it
   - One says skip it
7. Assistant surfaces both:
   - **Fact:** Nitewing is the first flying mount at Level 15, slowest flyer
   - **Advice (RageGamingVideos):** Get it ASAP for exploration
   - **Advice (other creator):** Skip it
   - **Conflict noted:** Creators disagree on whether Nitewing is worth obtaining

**This works under the architecture.** The factual layer and advice layer are separate. Conflicting advice coexists. The factual layer provides the objective data; advice provides opinions. The assistant surfaces both.

**What's needed:**
- Advice records must exist (not yet implemented beyond the 21-record study)
- The advice retrieval mechanism must support entity-based filtering
- Conflict detection must work at the advice level (same subject, contradictory normalized_statements)

---

## Part 2 — Compute, Don't Retrieve

### Questions by Type

| Question | Type | Current KB support |
|----------|------|-------------------|
| "What is Nitewing's Partner Skill?" | Pure lookup | ✅ Yes — frontmatter `partner_skill.name` |
| "What level does Nitewing Saddle unlock?" | Pure lookup (saddle entity) | ⚠️ In prose section, not frontmatter |
| "What materials craft the Nitewing Saddle?" | Pure lookup (saddle entity) | ⚠️ In Markdown table, not frontmatter |
| "What is Nitewing's Ride Sprint Speed?" | Pure lookup | ⚠️ In prose section, not frontmatter |
| "Can I ride Nitewing at Level 12?" | Computed: player_level < technology_level | ✅ Structure supports comparison, but level is in prose |
| "What is the fastest flying mount I can ride at Level 18?" | Computed: filter by level, sort by speed | ❌ Other mounts lack structured data |
| "Which mounts are available to me?" | Computed: filter by level | ❌ Only Nitewing has complete data |
| "Do I have the materials to craft the saddle?" | Computed: compare recipe to player inventory | ❌ No player-inventory model |
| "What workstation does the saddle need?" | Pure lookup | ⚠️ In prose section text |
| "How many Technology Points does the saddle cost?" | Pure lookup | ⚠️ In prose section text |
| "Is Nitewing worth getting?" | Advice + facts | 🟡 Structure exists, no populated advice records |
| "What should my first flying mount be?" | Advice + computed facts | 🟡 Structure exists, advice layer not populated |

### Key finding

**Pure lookups** currently require parsing Markdown sections because structured values (stats, movement, tech level, materials) live in prose rather than frontmatter. The architecture allows frontmatter but hasn't added these fields yet.

**Computed answers** (filter, sort, compare) are structurally possible but cannot be implemented without:
1. All entities having parallel structured fields
2. A query mechanism that can filter by field values across entities
3. A technology index for level-based filtering

---

## Part 3 — Schema Pressure

### Where friction occurred during the simulation

| Pressure point | Location | What happened | Severity |
|----------------|----------|---------------|----------|
| **Values in prose** | nitewing.md "Stats/Movement/Work" sections | To get HP 100, an agent must parse a section, find the bullet point, extract the number | High — prevents deterministic computation |
| **Technology level in prose** | nitewing-saddle.md "Technology requirement" section | Same problem — "15" must be extracted from "Technology Level 15" | High — blocks eligibility computation |
| **No mount mechanic record** | No `PW-MECH-mount-mechanics` | The rule "saddle required for mount" is inferred from multiple prose locations | Medium — works but fragile |
| **Only one normalized Pal** | nitewing.md vs vanwyrm/beakon/ragnahawk | Cannot compute "fastest available" because only Nitewing has movement data | High — blocks cross-Pal queries |
| **No saddle entities for other mounts** | No Vanwyrm/Beakon/Ragnahawk saddles | No unlock levels, no recipes for comparison | High — blocks level-filtered queries |
| **No technology index** | No technology.md | Cannot query "all technologies at Level X" | Medium — gating all progression queries |
| **Topic file duplicates values** | flying-mounts.md has its own level table | Values duplicated from entity records, could drift | Medium — duplication risk |
| **Sell price contention not in KB** | Only Game8 purchase price in nitewing.md | wiki.gg 630 vs PalDB 1012 documented only in source-shape study | Low — minor field, but shows gap in conflict representation |
| **Glossary duplicates ownership** | Glossary Nitewing entry has saddle level | Glossary duplicates values that belong to saddle entity | Low — but creates a secondary maintenance burden |
| **Aliases still descriptive on other Pals** | vanwyrm/beakon/ragnahawk aliases | "fast mid-game mount", "level 21 saddle" violate alias policy | Medium — inconsistency with Nitewing's clean aliases |

### Under-normalization vs over-normalization

**Under-normalized:**
- Stats, movement, work suitability, active skills, drops, technology level, recipe — all in prose, not frontmatter
- No mount mechanic record
- No technology index

**Over-normalized (fragile separation):**
- The split between Pal entity and saddle entity is clean and correct, but there is no formal relationship type. The `mount.required_item_id` field is frontmatter but not schema-defined.
- No canonical owner field on entity records — ownership is documented in architecture docs but not in the records themselves

---

## Part 4 — Missing Derived Concepts

Concepts the assistant naturally wants during reasoning, but that should NOT become canonical fields:

| Concept | Why it emerges | Why NOT a canonical field |
|---------|---------------|--------------------------|
| **"early game"** | Agent wants to explain that Nitewing is for early game. This is a stage concept derivable from Level 15 threshold. | Stage labels are creator abstractions, not game values. A player at Level 12 is in "early game" by most definitions, but the KB should use the concrete level gate, not the label. |
| **"progression bottleneck"** | Level 15 is a gate the player wants to reach. "Bottleneck" implies an opinion about which gates matter most. | Subjective. Nitewing's level gate is a fact. Whether it's a "bottleneck" depends on player goals. |
| **"mobility upgrade"** | Flight dramatically improves exploration compared to ground travel. "Upgrade" is a relational concept (better than what you had before). | Relational — Nitewing is an upgrade over running, but that's a factual comparison (flight vs ground), not a stored attribute. |
| **"first flyer"** | Nitewing is the earliest flying mount. "First" is relative to unlock order. | Derivable from technology level ordering. Storing "first" as a field would require updating it if a Pal with a lower level is added later. |
| **"replacement" / "upgrade path"** | Vanwyrm is described as replacing Nitewing after Level 21. | A progression relationship, not a fact about Nitewing. The `related` field links them, but the upgrade semantics are advice. |
| **"wort rushing"** | A creator says "worth rushing." The agent considers whether to communicate the urgency. | Pure value judgment. Should live only in advice records. |
| **"common"** | Nitewing is "pretty common around the world." This describes spawn frequency. | Habitat data is descriptive. "Common" is a community assessment, not a game value. |

---

## Part 5 — Future Advice Layer Simulation

### Question: "I'm Level 18. Which flying mount should I work toward?"

**Step 1 — Facts (canonical KB):**

| Records retrieved | Key values |
|-------------------|------------|
| Nitewing | mount.rideable=true, required_item_id=NW-saddle |
| Nitewing Saddle | technology_level=15, Ride Sprint=750 |
| Vanwyrm | "faster than Nitewing", "Level 21" |
| Beakon | "faster than Vanwyrm", "Level 28" |
| Ragnahawk | "one of the fastest", "Level 37" |
| Flying Mounts topic | level ordering: 15, 21, 28, 37 |

**Step 2 — Computed facts:**
- Available now (Level ≤ 18): Nitewing (Level 15) ✅
- Available soon (Level ≤ 21): Vanwyrm (Level 21) — player at 18, needs 3 more levels
- Available mid-game: Beakon (28), Ragnahawk (37) — not soon
- Speed ordering: Nitewing < Vanwyrm < Beakon < Ragnahawk

**Step 3 — Advice (YouTube records):**
- ADV-rage-001: "Get a flying mount ASAP — Nitewing is the earliest accessible flyer"
- ADV-rage-003: "Direhowl is a fast early ground mount" (alternative)

**Step 4 — Creator language:**
- "as soon as possible"
- "earliest accessible flyer"

**Step 5 — Evidence:**
- Fact: saddle technology level from wiki.gg Nitewing Saddle page
- Advice: timestamped YouTube transcript segment

**Step 6 — Confidence:**
- Fact: `{confidence: source_confirmed}`, `{verification_method: [wiki]}`
- Advice: `verification_status: not-applicable` (recommendation, not fact)

**Answer construction:**
> Based on your level (18), you can already unlock **Nitewing** (Level 15). It's the earliest flying mount.
>
> Creators recommend prioritizing Nitewing for exploration (RageGamingVideos).
>
> If you want to wait a few levels, **Vanwyrm** unlocks at Level 21 and is faster, but Nitewing is available now.
>
> Note: the catch-first mechanic is unverified — you may need to catch Nitewing before the saddle appears in the tech tree.

**What flows where:**
| Layer | Content |
|-------|---------|
| Facts | Nitewing exists, is rideable, requires saddle at Level 15 |
| Computed facts | Level 15 ≤ 18 → eligible now |
| Advice | "Get ASAP" — value judgment from creator |
| Creator language | Preserved as "as soon as possible" in citation |
| Evidence | wiki.gg page for level; YouTube transcript for advice |
| Confidence | Level 15 = source_confirmed; advice = not-applicable (not a factual claim) |

---

## Part 6 — Architecture Review

### Does the ownership model still look correct?

**Yes, for the Nitewing + Nitewing Saddle pair.** The split between Pal entity (owns stats, movement, skills, mount capability) and saddle item entity (owns unlock level, cost, recipe) is clean and intuitive. The Pal record links to the saddle via `required_item_id` without duplicating saddle values.

**The model generalizes well** to other mounted Pals. Each rideable Pal would have a `mount` frontmatter block and a corresponding saddle item entity.

**But the model breaks down** when applied to non-mount Pals. A Lamball entity would have no `mount`, no `partner_skill.unlocks_mount`, no saddle relationship. The frontmatter would have many empty or absent fields. This is acceptable — not every entity needs every field — but it means the schema must tolerate sparsity.

### Would you normalize another 150 Pals using this exact structure?

**No, not without changes.** The current structure works for one pair but would be painful at scale:

1. **Prose-based values cannot be queried.** Normalizing 150 Pals with stats/movement/skills/drops in Markdown sections would create a KB that humans can read but computers cannot compute with. Every agent query would require section parsing and value extraction.

2. **No technology index.** Without a central technology index, every "what can I unlock at level X?" query requires loading every Pal entity and every saddle entity and parsing their unlock levels from prose.

3. **No mount mechanic record.** Every rideable Pal needs to independently state "saddle required" because there's no cross-cutting mount mechanic record.

4. **Inconsistent normalization levels.** Nitewing has structured frontmatter (`mount`, `partner_skill`, `internal_codes`). Vanwyrm/Beakon/Ragnahawk have none of these. Normalizing 150 Pals requires a clear standard for what frontmatter fields every entity gets.

### Which parts now feel stable?

| Component | Assessment |
|-----------|------------|
| **Entity ID scheme** (`PW-ENT-PAL-xxx`, `PW-ENT-ITEM-xxx`) | Stable — clear prefixes, no collisions |
| **Source document provenance** (publisher → document → `{source:}` tag) | Stable — provenance chain works |
| **Frontmatter + Markdown body separation** | Stable — structured metadata plus authored prose |
| **Canonical ownership distinction** (Pal vs Saddle) | Stable — the split is correct |
| **Alias policy** (no descriptive aliases) | Stable — confirmed correct by the simulation |
| **Fact vs advice separation** | Stable — no YouTube or advice in canonical facts |
| **Per-section inline tags** (`{source:}`, `{confidence:}`, `{game_version:}`) | Stable — essential for provenance |

### Which parts still feel experimental?

| Component | Assessment |
|-----------|------------|
| **Structured frontmatter beyond identity fields** | Experimental — `mount`, `partner_skill`, `internal_codes` added but not schema-defined. No `stats`, `movement`, `work_suitability`, `active_skills`, `drops` as frontmatter yet. |
| **Evidence/advice retrieval system** | Experimental — `answer_flight_unlock` is a hardcoded prototype. No general retrieval exists. |
| **Technology index** | Not started — missing entirely |
| **Mount mechanic record** | Not started — missing entirely |
| **Cross-Pal comparison** | Not possible — only one Pal is fully normalized |
| **Conflict representation** | Experimental — `{confidence: contested}` exists but no structured contested-value mechanism |
| **Advice record storage** | Experimental — 21 study proposals exist but no production advice records or retrieval |

### Did the first complete entity pair change your opinion of the architecture?

**Yes, in several ways:**

1. **The ownership split is better than expected.** Separating Pal entity from saddle entity felt like over-normalization during design, but the simulation proved it correct. The saddle entity cleanly owns its unlock data. The Pal entity cleanly owns its properties. Neither duplicates the other.

2. **The prose barrier is worse than expected.** The simulation repeatedly hit the same wall: values that are easy for humans to read (Markdown bullets and tables) are difficult for an agent to query. Moving stats, movement, work suitability, active skills, drops, technology level, and recipe materials into frontmatter is not cosmetic — it's a prerequisite for computable answers.

3. **Technology index is more critical than we thought.** The Flying Mounts question requires level-based filtering across multiple Pals. Without a technology index, every query must load every entity and parse prose. A single technology index (Level → unlocks) would solve the entire class of "what can I do at level X?" queries with a single file read.

4. **Mechanic records are underutilized.** The glossary holds the "saddle required for mount" rule, but this is a cross-cutting mechanic that deserves its own record. A `mount-mechanics.md` file would let the agent retrieve the general rule once instead of inferring it from every rideable Pal.

5. **The fact-advice separation is validated by the simulation.** When working through "should I work toward Nitewing at level 18?", the separation of factual layer (level gates, speeds) from advice layer (prioritize ASAP) produced a clean answer structure. The simulation did not reveal any pressure to merge them.

---

## Summary of Architecture Confidence

| Question | Verdict |
|----------|---------|
| Can the KB store facts? | ✅ Yes — entity records, source provenance, version tracking all work |
| Can the KB answer "can I?" questions? | ⚠️ For Nitewing only. Requires technology level in frontmatter and a mount mechanic record. |
| Can the KB answer "which?" comparisons? | ❌ Not yet — requires multiple normalized entities and a query mechanism |
| Can the KB compute eligibility? | ⚠️ Structurally possible but blocked by prose-based values |
| Can the KB integrate advice? | 🟡 Architecture supports it, but no production advice records exist |
| Can the KB surface conflicts? | ⚠️ Per-section `contested` confidence exists, but no structured conflict mechanism |
| Can the KB provide provenance? | ✅ Every `{source:}` tag resolves to a document record, which resolves to a publisher |

**The KB is not yet ready for agentic reasoning, but the architecture is not the blocker.** The blocker is incomplete normalization: prose values need to become frontmatter fields, missing mechanic records need to be created, and a technology index needs to exist. The separation of concerns (fact vs advice, Pal vs saddle, entity vs mechanic) is validated and correct.
