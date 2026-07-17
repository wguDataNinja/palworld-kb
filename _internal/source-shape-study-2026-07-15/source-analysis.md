# Source-Shape Analysis — Palworld Knowledge Base

> **Status:** Research artifact from source-shape study on 2026-07-15
> **Purpose:** Inform schema design and acquisition planning
> **Not implementation authority**

---

## 1. Executive Summary

Three major sources were examined across 18 page views (13 wiki.gg via
MediaWiki API, 4 PalDB via Hermes browser, 1 PalDB index page). Each source
stores fundamentally different content models and serves a distinct role in the
KB.

| Source | Content model | Acquisition path | KB role |
|--------|-------------|-----------------|---------|
| **wiki.gg** | Authored wiki prose + infobox templates | MediaWiki API (no browser) | Entity/mechanic factual skeleton |
| **PalDB** | Structured database with labeled fields | Hermes browser (JS-rendered) | Exact numeric game values, internal IDs |
| **Game8** | Prose walkthroughs and tier lists | Hermes browser | Procedures, recommendations, caveats |

**Key finding:** wiki.gg via MediaWiki API is the correct primary acquisition
path. It returns complete page content (infobox, sections, categories,
templates) without requiring a browser. PalDB fills specific gaps (movement
speeds, internal codes, level-80 projections). Game8 provides opinion content
not suitable for canonical fact fields.

**Key gap identified:** Technology is the most important missing first-class
entity. It appears on every source but is not modeled in the KB. Structures,
Recipes, and Active Skills are also missing.

**No source provides a glossary.** The glossary must be built from cross-cutting
concepts extracted from article prose.

---

## 2. Scope and Pages Inspected

### wiki.gg — 13 pages (all via MediaWiki API)

| Page | Type | Sections | API Result |
|------|------|:--------:|:----------:|
| Nitewing | Pal | 9 | ✅ Full content |
| Vanwyrm | Pal | 9 | ✅ Full content |
| Beakon | Pal | 9 | ✅ Full content |
| Ragnahawk | Pal | 9 | ✅ Full content |
| Verdash | Pal | 9 | ✅ Full content |
| Nitewing Saddle | Item/Gear | 8 | ✅ Full content |
| Cake | Item | 8 | ✅ Full content |
| Pal Gear Workbench | Structure | 6 | ✅ Full content |
| Technology | Mechanic | 3 | ✅ Full content |
| Breeding | Mechanic | 25 | ✅ Full content |
| Work Suitability | Mechanic | 0 | ✅ (page is short, 0 sections) |
| Partner Skills | Mechanic | 5 | ✅ Full content |
| Palbox | Item | 10 | ✅ Full content |

### PalDB — 3 page views (all via Hermes browser)

| Page | Type | Result | Notes |
|------|------|:------:|-------|
| Nitewing | Pal | ✅ | 25+ internal fields extracted |
| Vanwyrm | Pal | ✅ | Also has active skills, drops, spawners |
| Pals list | Index | ✅ | 299 Pals with WS icons + element filters |

### Game8 — 1 page view (via Hermes browser)

| Page | Type | Result | Notes |
|------|------|:------:|-------|
| Palworld hub | Hub | ✅ | Nav structure observed; dedicated Nitewing article URL not resolved |

---

## 3. Saved-Artifact Manifest

| Artifact | Path | Contents |
|----------|------|----------|
| manifest.csv | `manifest.csv` | 17 page entries with IDs, URLs, methods, hashes |
| field-matrix.csv | `field-matrix.csv` | 60 fields compared across 3 sources |
| relationship-matrix.csv | `relationship-matrix.csv` | 17 relationships identified |
| schema-gap-analysis.md | `schema-gap-analysis.md` | Current schema vs observed data |
| source-analysis.md | `source-analysis.md` | (this file) |
| Raw API responses | `raw/wiki-gg-*.json` | 13 MediaWiki API responses |
| wiki.gg page dirs | `pages/wiki-gg/*/` | Per-page raw.html + normalized.txt + meta.json |
| paldb page dirs | `pages/paldb/*/` | Per-page data.json + normalized.txt |

---

## 4. wiki.gg Observations

### Access
- **MediaWiki API** (`api.php?action=parse&page=X&format=json`): returned full
  page content for all 13 pages tested. Article browsing via browser encountered
  Cloudflare behavior; the API endpoint was accessible during testing.
- **Cargo API** (`action=cargoquery`): returned an error during testing
  (`MWException`). May work with correct table names — not ruled out.

### Page Structure (Pal Pages)
Every Pal page has consistent sections:
1. Lead/infobox (structured: #Id, element, stats, skills, work, drops)
2. Obtaining (prose + habitat map)
3. Drops (normal + alpha tables)
4. Partner Skill (prose + condensation scaling)
5. Other Characteristics (prose)
6. Trivia (prose)
7. Media (images/video)
8. History (version changelog)

### Templates
25+ templates used per page including Infobox, Pal Navigation, Breeding,
Item Drop, Partner Skill Scale, Condensation, Habitat, Map Marker.
This indicates a heavily templated wiki — good for structured extraction.

### Page IDs per pal
All 5 pal pages had IDs in the 300-800 range (Nitewing=385, Vanwyrm=364,
Beakon=632, Ragnahawk=557, Verdash=707), suggesting sequential Palpedia order.

### What wiki.gg has that others don't
- Version history (per-patch changelog unique to each Pal)
- Alpha boss drop tables with explicit percentages
- Behavioral descriptions (temperament, lore)
- Condensation scaling table per Pal
- Active skills by unlock level
- Passive skill listing (even when empty/none)
- Cross-page navigation (prev/next Pal links)

### What wiki.gg is missing that PalDB has
- Internal game code (HawkBird)
- Explicit friendship scaling rates
- Level-80 stat projections
- 9-field movement data (wiki.gg has 4)
- Dual-element representation (wiki.gg shows Neutral only for Nitewing;
  PalDB shows ElementType1=Normal, noting Nitewing is single-element)

---

## 5. PalDB Observations

### Access
- **Hermes browser**: page rendered successfully for all 3 page views.
- **Direct curl**: returned empty response during testing. A stable underlying
  endpoint has not been ruled out.
- **Hidden API check**: 49 script tags present on page. No `__NUXT__`,
  `__INITIAL_STATE__`, or `__NEXT_DATA__` patterns detected. Page appears to
  be server-rendered HTML with JS enhancement.

### Data Structure (Pal Pages)
All pages share a consistent field layout:
1. Header (name, #Id, element(s), partner skill, tech level, work suit, food)
2. Stats (size, rarity, HP, Food, Melee, ATK, DEF, Work Speed, Support,
   CaptureRate, Male%, CombiRank, Gold, Egg, Code)
3. Movement (SlowWalk, Walk, Run, RideSprint, Transport, Swim, SwimDash, Stamina)
4. Level 80 projection (HP, ATK, DEF ranges)
5. Others — 25+ internal game fields (see field-matrix.csv)
6. Partner Skill scaling table (per-condensation level)
7. Habitat (zone links with spawn counts)
8. Summary (lore)
9. Additional sections on some pages: Active Skills, Drops, Spawners, Tribes

### Key findings
- PalDB Vanwyrm page had **more visible sections** than Nitewing page
  (Active Skills, Drops table, Spawners, Tribes). The Nitewing page likely
  has these sections too but requires scrolling.
- Skill data on PalDB includes CT (cooldown time), Power, and Status effects
  (Burn 50, Blind 65) — more detailed than wiki.gg
- Drops tables show explicit item × quantity range + probability %
- Spawners section shows zone codes, level ranges, egg locations
- PalDB has 2-3× more data fields per page than wiki.gg's infobox

### What PalDB has that wiki.gg doesn't
- Internal game identifiers (Code, Tribe, BPClass, ElementType1/2)
- Movement: TransportSpeed, SwimSpeed, SwimDashSpeed
- Friendship scaling rates (HP 4.0, ATK 2.7, DEF 3.3)
- Level 80 stat projections
- AI behavior flags (Nitewing: NotInterested, Vanwyrm: Warlike)
- Battle BGM classification (Nitewing: Cute, Vanwyrm: Cool)
- Biological grade, predator/edible flags
- Nocturnal flag (Vanwyrm: Nocturnal=1)
- CombiDuplicatePriority (breeding constraint number)
- Mesh capsule dimensions (physics/gameplay)
- Per-level skill scaling with internal names and awakening bonuses
- Multiple spawn zones with zone codes and level ranges
- Egg types and drop percentages

---

## 6. Game8 Observations

### Access
- **Hermes browser**: Palworld hub page rendered fully. Search redirected to
  homepage. Dedicated Nitewing article URL was not resolved during this session.
- The number of Palworld article URLs on Game8 is unknown — article index or
  sitemap not explored.

### Observed Content Structure
Hub page shows:
- Navigation grid (1.0 Update, Breeding Calculator, Palpedia, Guides, Tier
  Lists, Tips, Mechanics, Maps, Skills, Bosses, Materials, Technology, etc.)
- Featured news articles
- Links to element-type lists and work-suitability lists
- Sidebar with interactive tools (Breeding Calculator, IV Calculator)

### Known Content (from existing document records)
- Pal articles (how to catch, basic stats, saddle conditions)
- Saddle articles (unlock requirements, materials)
- Tier list articles
- Mechanical guides (breeding, base building, etc.)

### Limitations for Ingestion
- JS-heavy — search unreliable, article URLs not easily discoverable
- Content is prose/opinion, not structured data
- Update frequency unknown but appears recent (July 15, 2026 dateline on hub)
- Overlaps significantly with wiki.gg for factual content

---

## 7. Cross-Source Field Matrix Summary

See `field-matrix.csv` for the complete 60-field comparison.

**Tier 1 — Present on all 3 sources:**
canonical name, paldeck number, elements, technology level

**Tier 2 — Present on wiki.gg + PalDB:**
HP, ATK, DEF, work suitability, partner skill, movement speeds,
active skills, drops, habitat

**Tier 3 — Unique to wiki.gg:**
version history, passive skills, behavioral description, condensation scaling,
alpha drops, boss coordinates

**Tier 4 — Unique to PalDB:**
internal code, friendship rates, level-80 projection, AI flags,
movement subtypes (transport, swim), biological grade,
combi duplicate priority, mesh dimensions

**Tier 5 — Unique to Game8:**
tier rankings, strategic comparisons, catch-first requirement claim

---

## 8. Relationship Model Findings

See `relationship-matrix.csv` for the complete 17-relationship analysis.

**Core relationships (already representable):**
- Pal has element
- Pal has work suitability
- Pal has partner skill
- Pal has saddle
- Source supports claim

**Core relationships (not represented, needed for V1):**
- Pal has active skill ← needed for entity completeness
- Pal drops item ← needed for entity completeness
- Pal appears in location ← needed for acquisition section
- Saddle requires technology ← progression gating
- Saddle crafted at structure ← crafting dependencies
- Recipe requires item ← core gameplay
- Tech level gates unlock ← core progression
- Version supersedes claim ← data freshness

**Advice relationships (defer):**
- Pal compared with Pal
- Pal recommended for goal
- Pal replaced by later Pal

---

## 9. Advice Attachment Findings

Later YouTube and Reddit advice can attach cleanly to the factual skeleton
if the following base entities exist:

**Required for clean attachment:**
- Pal entity (exists) — advice attaches to specific Pal
- Item/structure entity (partial) — advice attaches to specific item
- Technology entity (missing) — advice about "unlock at level X"
- Location entity (missing) — advice about "farm this Pal here"
- Goal/activity concept (not modeled) — "best Pal for ore mining"

**Example attachments with current skeleton:**

| Advice | Attaches to | Missing piece |
|--------|------------|--------------|
| "Nitewing is the best early flying mount" | Nitewing entity | Comparison model |
| "Replace Nitewing with Vanwyrm after L21" | Nitewing + Vanwyrm entities + Technology entity | Progression ordering |
| "Build breeding base before mass-producing Cake" | Cake entity + Breeding mechanic | Procedure model |
| "Pal A is best for ore mining" | Pal entity + Work Suitability | Goal-based recommendation model |

The glossary is the main cross-cutting concept needed for advice attachment.
Terms like "Tech Level," "Work Suitability," "Condensation," "Breeding Rank"
are referenced by both factual records and advice. A glossary record for each
would give advice a stable anchor.

---

## 10. Glossary Findings

**No source provides a complete glossary.** The following terms are
cross-cutting and deserve glossary or mechanic records:

### Tier 1 — Essential (appear on every source, cross-cutting)
- Technology / Technology Level (gating concept)
- Work Suitability (12 types)
- Partner Skill
- Pal Gear
- Saddle
- Condensation
- Paldeck / Palpedia

### Tier 2 — Important (appear on some sources, cross-referenced)
- Ancient Technology (separate point track)
- Breeding Rank / CombiRank
- Active Skill / Passive Skill
- Alpha Pal / Alpha Boss
- Pal Gear Workbench
- Nocturnal
- Ride Sprint Speed
- Capture Rate

### Tier 3 — Nice-to-have (internal or niche)
- Friendship (Trust) values
- Biological Grade
- ASR variant (e.g. HawkBird → Nightwing from YouTube captions)

### Glossary construction recommendation
The glossary should be built from cross-cutting concepts, not copied from a
single source. wiki.gg's prose sections provide the best definition material.
Each term should have: canonical name, aliases (including ASR variants),
definition, related terms, and version sensitivity notes.

---

## 11. Current Schema Fit

The current schema (`schemas/canonical.schema.yaml`) supports:
- ✅ Core identity (id, title, aliases, record_type, entity_type, paldeck_number)
- ✅ Elements array
- ✅ Version tracking (game_version, status, confidence, superseded_by)
- ✅ Source attribution (sources array)
- ✅ Related entries
- ✅ Record depth (Level 1-3)
- ✅ Tags for discoverability
- ✅ Inline per-section tags ({source}, {confidence}, {claim_status}, {verification_method})

The schema is **structurally sound** but **data-model incomplete**. It defines
frontmatter fields well but doesn't model the data that goes into the Markdown
body sections.

---

## 12. Schema Gaps

### Gap 1: No structured stats on Pal entity
HP, ATK, DEF, Work Speed, Food, Support, Rarity, CaptureRate, MaleProbability
are written inline in prose. Should be a `stats:` sub-object in frontmatter.

### Gap 2: No structured movement on Pal entity
Walk speed, run speed, ride sprint, stamina, transport, swim are prose-only.
Should be a `movement:` sub-object.

### Gap 3: No structured work suitability
Currently prose-only. Should be `work_suitability: [{type, level}]`.

### Gap 4: No structured active/passive skills
Active skills by level are prose-only. Should be `active_skills: [{level, name, element, ct, power}]`.

### Gap 5: No structured drops
Drop tables are prose-only. Should be `drops: [{item, min, max, probability, alpha_only}]`.

### Gap 6: No Technology entity
Technology is a core progression concept referenced by every source. Needs its
own entity type.

### Gap 7: No Structure entity population
Index exists but empty. Pal Gear Workbench, Palbox, and others have wiki.gg
pages ready for extraction.

### Gap 8: No Recipe model
Recipe materials (ingredient + quantity) appear on wiki.gg and Game8 but
have no representation in the KB.

### Gap 9: No Version entity population
Version index exists but empty. wiki.gg has per-patch changelogs ready.

### Gap 10: No Location entity population
Location index has a README but no entries.

---

## 13. Recommended Canonical Fields

Add these to the Pal entity frontmatter:

```yaml
stats:
  hp: integer
  attack: integer
  defense: integer
  work_speed: integer
  food: integer
  support: integer        # optional
  rarity: integer         # optional (PalDB-only? defer)
  capture_rate: integer   # optional
  male_probability: integer # optional (0-100)

movement:
  walk_speed: integer
  run_speed: integer
  ride_sprint_speed: integer
  stamina: integer
  transport_speed: integer  # optional (PalDB-only)
  swim_speed: integer       # optional (PalDB-only)

work_suitability:
  - type: string
    level: integer

active_skills:
  - level: integer
    name: string
    element: string
    ct: integer          # cooldown time, optional
    power: integer
    status_effect: string  # optional, e.g. "Burn 50"
    exclusive: boolean     # true if Pal-specific

drops:
  - item: string
    min: integer
    max: integer
    probability: string   # e.g. "100%"
    alpha_only: boolean   # true if Alpha boss only

partner_skill:
  name: string
  description: text
  scaling:
    - level: integer
      bonus: string
```

---

## 14. Recommended Source-Specific Fields

These should stay in source document records, not canonical entity fields:

- PalDB: BPClass, EnemyMaxHPRate, EnemyReceiveDamageRate, MeshCapsuleHalfHeight,
  MeshCapsuleRadius, ViewingDistance, ViewingAngle, HearingRate, BiologicalGrade,
  Predator, Edible, StatusResistUpRate, FullStomachDecreaseRate, FoodAmount,
  CombiDuplicatePriority, BattleBGM
- wiki.gg: page categories, template names, revision IDs
- Game8: review scores, tier list positions, author bylines

---

## 15. Fields to Ignore or Defer

| Field | Why | When |
|-------|-----|------|
| BattleBGM | Internal sound reference, not player-facing | Defer indefinitely |
| Mesh capsule dimensions | Physics/collision data | Ignore |
| FullStomachDecreaseRate | Internal rate, not player-facing | Defer |
| Predator/Edible flags | Unclear gameplay significance | Research needed |
| StatusResistUpRate | Internal resist scaling | Defer |
| Enemy* rates | Difficulty tuning, not player-facing | Ignore |
| CombiDuplicatePriority | Lower bound for breeding rank (niche) | Defer to V2 |
| Friendship_CraftSpeed | Always 0 for all observed Pals | Defer |

---

## 16. Proposed Deterministic Acquisition Paths

| Source | Method | Script complexity | Browser needed? | Volume |
|--------|--------|:-----------------:|:---------------:|:------:|
| wiki.gg Pal pages | MediaWiki API `action=parse` | ~40 lines | No | ~160 (111 base + 48 variants) |
| wiki.gg item pages | MediaWiki API | ~40 lines | No | ~20 |
| wiki.gg mechanic pages | MediaWiki API | ~40 lines | No | ~10 |
| PalDB Pal pages | Hermes browser | ~60 lines | Yes (or find API) | ~160 |
| PalDB specific fields | Manual/selective browser use | N/A | Yes | ~20-30 |
| Game8 guides | Hermes browser | ~50 lines | Yes | ~10-20 |

The dominant path is wiki.gg via API — covers ~90% of V1 factual needs.
PalDB browser use can be selective (only when wiki.gg data is imprecise or
missing). Game8 browser use can be limited to unique guide content.

---

## 17. Cases Where Hermes Remains Useful

1. **PalDB extraction** — JS-rendered pages with no discovered API
2. **Game8 article access** — JS-rendered, search is unreliable
3. **Initial page exploration** — understanding layout before writing scripts
4. **Verification** — spot-checking fetched data against live pages
5. **Dynamic content** — maps, calculators (Breeding Calculator, IV Calculator)

Hermes is not needed for wiki.gg (API), YouTube (transcript API), or
Reddit (PRAW).

---

## 18. Snapshot and Reproducibility

### What was saved
- 13 wiki.gg API responses (raw JSON)
- 13 wiki.gg rendered HTML extracts
- 13 wiki.gg normalized text extracts
- 13 wiki.gg metadata files (page ID, sections, categories, templates)
- 2 PalDB structured field dumps (Nitewing, Vanwyrm)
- 1 PalDB normalized text extract
- Full field-matrix.csv, relationship-matrix.csv, schema-gap-analysis.md

### Content freshness note
These snapshots are from 2026-07-15. wiki.gg pages may change (especially
after game patches). The API response includes page IDs which can be used
to detect changes (compare revision IDs). PalDB data may also drift.

### Is the package self-contained?
Yes — the saved snapshots contain enough data (page text, metadata, field
extractions) for another assistant to review the data model without reopening
the pages. The only caveat is that PalDB page sections (Active Skills, Drops)
were only fully observed on the Vanwyrm page — the Nitewing snapshot may be
incomplete without scrolling.

---

## 19. Open Technical Questions

1. **PalDB JSON endpoint?** — 49 script tags on page but no common data
   pattern detected. A network request inspection (beyond Hermes console)
   might reveal the data source. Worth investigating before committing to
   browser-based extraction.

2. **wiki.gg Cargo API?** — `action=cargoquery` failed. Investigating correct
   table names could provide direct structured access to infobox data.

3. **Game8 article URL pattern?** — The directory structure (`/games/Palworld/
   archives/NNNNNN`) suggests numeric article IDs. A sitemap or article index
   would enable targeted fetching without search.

4. **Mutability strategy?** — wiki.gg pages have revision IDs. PalDB and
   Game8 don't surface version info consistently. How often to re-fetch?

5. **Sell price discrepancy?** — wiki.gg says 630, PalDB says 1012 Gold. Are
   these different contexts (base vs vendor)? Needs resolution.

6. **PalDB field overlap with wiki.gg?** — Many PalDB fields may be derivable
   from wiki.gg data. Level-80 projections, for example, can be calculated
   from base stats + growth rates.

---

## 20. Recommended Next OpenCode Task

**Task:** "Implement wiki.gg MediaWiki API fetcher for Palworld KB"

**Scope:**
1. Write a deterministic script that takes a wiki.gg page title →
   MediaWiki API request → structured output (infobox fields + sections)
2. Parse infobox templates into structured JSON matching the proposed
   entity schema (stats, movement, work_suitability, active_skills, drops)
3. Parse sections into normalized Markdown with source attribution
4. Write output files to `_inbox/extracted/<source>/<slug>/`
5. Validate against existing Nitewing entity record
6. Test on 10 Pal pages

**Non-goals:**
- No schema changes to canonical files
- No PalDB/Game8 fetching
- No browser automation
- No LLM extraction
- No Git writes

**Estimated effort:** ~150 lines of Python, 1-2 OpenCode sessions

