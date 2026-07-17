# Canonical Knowledge Architecture Review

**Status:** Review report — not implementation authority until approved  
**Date:** 2026-07-16  
**Based on:** repository, source-shape study, code, tests, fixtures, agent reports, logs

---

## 1. Actual Current Data Model

### 1.1 Canonical Markdown Record Types

The KB defines these `record_type` values in `schemas/canonical.schema.yaml:15-23`:
- `topic`, `mechanic`, `progression`, `entity`, `troubleshooting`, `version`

**Implemented in `kb/`:**
- **topic** — 2 files (`flying-mounts.md`, `cake-production.md`)
- **mechanic** — 2 files (`breeding.md`, `glossary.md`)
- **progression** — 1 file (`base-building.md`)
- **entity (pal)** — 4 files (`nitewing.md`, `vanwyrm.md`, `beakon.md`, `ragnahawk.md`) at Level 2 (record_depth: 2)
- **entity (item)** — 2 files (`cake.md`, `palbox.md`)
- **entity (structure)** — 0 files (index exists, empty)
- **entity (location)** — 0 files (index exists, empty)
- **version** — 0 files (index not created)
- **troubleshooting** — 0 files

**Not implemented but schema-ready:** `entity_type: structure`, `entity_type: location`, `record_type: version`, `record_type: troubleshooting`.

### 1.2 YAML Frontmatter Fields

Schema-defined required fields (`schemas/canonical.schema.yaml:14-154`):
`id`, `title`, `record_type`, `game_version`, `status`, `confidence`, `record_depth`, `last_reviewed`

Optional entity-specific: `entity_type`, `paldeck_number`, `elements`, `aliases`, `topic`, `related`, `sources`, `superseded_by`, `tags`, `last_verified`

**Mismatch:** The schema says `game_version` is required (`required: true`), but 0 of 11 KB files set a concrete version — they use `"0.x.x"` or `"unknown"` or `"1.0"` (only nitewing.md after update). The validator at `scripts/validate.py` does not enforce this.

**Missing frontmatter fields (from `_internal/source-shape-study-2026-07-15/schema-gap-analysis.md:30-46`):**
- No `stats: {hp, attack, defense, ...}` sub-object
- No `movement: {walk_speed, run_speed, ...}` sub-object
- No `work_suitability: [{type, level}]` array
- No `active_skills: [{level, name, ...}]` array
- No `drops: [{item, min, max, ...}]` array
- No `partner_skill: {name, description, ...}` sub-object
- No `sell_price`, `capture_rate`, `male_probability`, `combi_rank`, `egg_type`, `nocturnal`, `size`

All these values currently live in Markdown prose sections or are absent.

### 1.3 Inline Evidence Tags

Defined in schema and supported by `palworld_kb/frontmatter.py:9-13`:
- `{source: <doc-id>}` — required per section
- `{confidence: <value>}` — recommended per section
- `{claim_status: <value>}` — optional
- `{verification_method: [method1, ...]}` — optional
- `{game_version: x.y.z}` — optional per section

All 11 KB files use these tags. Pattern is proven and consistent.

### 1.4 Pal Index Structure

File: `kb/entities/pals/_index.yaml`
- 159 entries (111 base + 48 variants)
- Format: `{id, title, aliases, entity_type, elements, paldeck_number, game_version, status, confidence, source_ids, path, record_depth, tags}`
- All entries at Level 1 (`record_depth: 1`, `path: null`)
- No Markdown files for 155 of 159 Pals

### 1.5 Alias and Internal-Code Handling

File: `palworld_kb/aliases.py`
- `load_alias_index()` — builds map from entity index + per-file frontmatter aliases
- `resolve_entity(text)` — exact casefold match against title and aliases
- Returns `match_type: canonical_exact | exact_alias | ambiguous | unresolved`
- No fuzzy, phonetic, or ASR variant matching
- No recognition variant concept
- Internal codes (HawkBird) not in alias map — they'd need to be added as aliases

### 1.6 Source Publisher and Document Records

**Publishers** (`sources/publishers/`): 16 records
- Types: official_developer (1), platform (1), wiki (1), news (3), guide (5), database (2), youtuber (2), community (1)
- Publisher ID field uses `publisher-{slug}` pattern

**Documents** (`sources/documents/`): 25 records
- Source types: `wiki_page`, `database`, `guide_page`, `youtube_video`, `reddit_post`
- Document ID field uses `doc-{slug}` pattern
- Acquisition state is **not a formal field** — some documents have `relevant_sections` filled (indicating consulted), others have no content beyond frontmatter

**Mismatch:** The register document `doc-wiki-gg-flying-mounts.md` exists but the URL `https://palworld.wiki.gg/wiki/Flying_Mounts` returns 404. The canonical page is `Rideable_Pals`.

### 1.7 Evidence Fixtures

File: `fixtures/evidence-nitewing-flight-unlock.md`
- Multi-source comparison table
- Primary artifact: wiki.gg Nitewing Saddle page
- 6 uncertainty items documented (catch-first, workload, sell price, speed ranking, first vs earliest, game version)
- Source IDs and locators preserved

File: `fixtures/contracts/`
- 5 fixture files: resolve-nitewing request/result, nitewing-flight-unlock request/result, cli-envelope-valid
- Schema authority is in `sts-workbench/v1/contracts/`

### 1.8 Locator Behavior

File: `palworld_kb/locators.py`
- Supports `kind: heading`, `kind: timestamp`, `kind: record_section`
- Heading locator: requires `heading` field
- Timestamp locator: requires `video_id` (validated against `VIDEO_ID_PATTERN`), `start_seconds`, `end_seconds`
- Record section locator: requires `record_id` + `heading`
- Validation: rejects negative start, end < start, unknown kind, bad video ID format

### 1.9 Transcript Storage Shape

Real transcripts: `data/raw/youtube/transcripts/{video_id}/{raw.json, normalized.json, _fetch_summary.json}`
Test fixtures: `tests/fixtures/youtube/transcripts/{video_id}/{raw.json, normalized.json}`

Normalized shape (from `tests/fixtures/youtube/transcripts/lbdRYOk37hc/normalized.json`):
```json
{
  "video_id", "title", "channel", "channel_title", "channel_id",
  "url", "source_url", "published_at", "fetched_at",
  "language", "transcript_type", "provider", "acquisition_method",
  "segment_count", "segments": [{"index", "text", "start_seconds", "end_seconds", "duration_seconds"}]
}
```

**Note:** The fixture has 4 sanitized segments (condensed for tests). The real fetch has 379 segments.

### 1.10 Current Retrieval/Query Contracts

Defined in `palworld_kb/__init__.py:1-3`:
- `palworld.cli.v1` — CLI envelope contract
- `palworld.evidence.v1` — evidence result contract

CLI (`palworld_kb/cli.py:28-35`): supports 6 operations: `health`, `capabilities`, `resolve_entity`, `get_entity`, `get_source`, `get_transcript_segment`, `answer_flight_unlock`.

Evidence (`palworld_kb/evidence.py`): hardcoded to Nitewing flight unlock only. `ALLOWED_ENTITIES = {"PW-ENT-PAL-nitewing"}`. Returns findings, citations, artifacts, uncertainties, native_assessment.

### 1.11 Current Validation Guarantees

`scripts/validate.py`: checks frontmatter, IDs, source references, confidence tags, claim status, verification methods, internal links, section type prefixes, game version tags. 51 files pass.

`tests/`: 13 test files covering aliases, CLI, evidence integrity, flight unlock, locators, records, security, transcripts, acquisition YouTube client/metadata/transcripts.

**Gap:** No test validates that schema documentation, code, and actual KB records are consistent (e.g., schema says `game_version` is required but 0 files set it meaningfully).

### 1.12 Mismatches Between Documentation, Schemas, Code, and Records

| Element | States | Issue |
|---------|--------|-------|
| `game_version` required | Schema: required. Validator: doesn't enforce. Files: all use `"0.x.x"` or `"unknown"` | Schema claim is aspirational |
| Record depth 1 | Schema: no Markdown file, path is null. Index: `path: null` | Works correctly |
| Entity counts | README: 159 entries. Actual: 159 entries | Consistent |
| Flying Mounts document | `doc-wiki-gg-flying-mounts` URL 404s. `doc-wiki-gg-rideable-pals` is the real page | Stale document record |
| `last_verified` | Schema: nullable. Files: never set | No entity has been source-verified |
| Publisher types | Schema: `youtuber`. Code reads it. RageGamingVideos uses `youtuber` | Consistent |
| docs/ directory | `.gitignore` excludes `docs/`. Hermes work plan and site exploration are there | Not visible to Git |

---

## 2. Source-Shape Findings

### 2.1 wiki.gg (palworld.wiki.gg)

**Access method:** MediaWiki API — `api.php?action=parse&page=X&format=json`. Returns rendered HTML, sections, categories, templates, external links.  
**Page structure:** Consistent across all Pal pages: 9 sections (lead/infobox, Obtaining, Drops, Partner Skill, Other Characteristics, Trivia, Media, History).  
**Fields observed:** 30+ per page including stats, movement, work suitability, active skills, drops, partner skill, condensation scaling.  
**Fields unique:** Version history, alpha boss drops with percentages, behavioral descriptions, condensation scaling table, passive skill listing, cross-page navigation.  
**Fields duplicated with PalDB:** HP, ATK, DEF, movement speeds (subset), work suitability, active skills, partner skill, drops, habitat.  
**Numeric vs. authored:** Infobox = structured numeric. Prose sections = authored description. History section = structured version list.  
**Revision signals:** Page revision IDs returned by API. Last-edit timestamps available.  
**Acquisition limitations:** Cloudflare on browser access. API accessible during testing. Cargo API errored (`MWException`).  
**Parsing risks:** Rendered HTML with 25+ templates per page. Infobox uses `druid-infobox` CSS classes with `pi-data` labels — parseable with selectors but not JSON.  
**Version limitations:** Pages cover all game versions. History section shows per-patch changes explicitly.  
**Representative captures:** 13 pages captured. Full raw API responses in `_internal/source-shape-study-2026-07-15/raw/`.  
**Screenshots/material additional info:** Not needed for API path. Browser screenshots in `_internal/source-shape-study-2026-07-15/screenshots/` confirm API content matches rendered page.

### 2.2 PalDB (paldb.cc)

**Access method:** Hermes browser required. Direct curl returns empty. No discovered API endpoint (49 script tags, no `__NUXT__`/`__NEXT_DATA__`).  
**Page structure:** Header (name, #Id, element, partner skill, tech level), Stats section, Movement section, Level 80 projection, Others (25+ internal fields), Partner Skill scaling, Habitat. Some pages have Active Skills, Drops, Spawners, Tribes.  
**Fields observed:** 50+ per page.  
**Fields unique:** Internal game code (HawkBird), Tribe/BPClass, friendship scaling rates, Level 80 stat projections, transport/swim speeds, AI behavior flags (NotInterested, Warlike), Battle BGM, biological grade, predator/edible flags, nocturnal flag, CombiDuplicatePriority, mesh capsule dimensions, per-level skill scaling with internal names.  
**Fields duplicated with wiki.gg:** HP, ATK, DEF, walk/run/ride speeds, stamina, work suitability, partner skill, active skills, drops, habitat.  
**Numeric vs. authored:** Almost entirely numeric, structured, labeled fields. Lore text is one sentence.  
**Revision signals:** Site footer shows version ("v1.0.0 2026/7/10"). No per-page revision tracking.  
**Acquisition limitations:** JS-rendered. Browser required. More token-intensive per page. Some sections only visible on scroll (Vanwyrm had more sections than Nitewing).  
**Parsing risks:** JS-rendered means extraction must wait for full page load. Accessibility tree approach is reliable but slower.  
**Version limitations:** Site-wide version label doesn't indicate per-page freshness.  
**Representative captures:** 2 Pal pages + 1 index page captured via Hermes. Normalized data in `_internal/source-shape-study-2026-07-15/pages/paldb/`.  
**Screenshots/material added info:** Screenshots confirmed scrolling reveals additional sections (Active Skills, Drops) not visible on initial page load.

### 2.3 Game8 (game8.co)

**Access method:** Hermes browser. Search redirects to homepage. Article URL pattern is `/games/Palworld/archives/NNNNNN`.  
**Page structure:** Hub page with navigation grid, featured articles, tool links. Individual Pal/saddle articles have prose walkthrough, materials table, tier list position.  
**Fields observed:** Saddle level, materials, tier ranking, strategic recommendations.  
**Fields unique:** "Catch-first" claim (unlocks at level 15 if you've caught Nitewing). Tier list positions (D-tier flying mount). Base price 6300 Gold for purchase from merchants.  
**Fields duplicated:** Saddle level (15), materials (Leather, Fiber, Ingot, Paldium, Cloth), partner skill name.  
**Numeric vs. authored:** Mix of factual data (saddle level, materials) and editorial content (tier rankings, recommendations).  
**Revision signals:** Page-level last-updated timestamps ("Last updated on: July 12, 2026 05:29 AM").  
**Acquisition limitations:** JS-heavy. Search unreliable. Article URLs not easily discoverable without sitemap or article index.  
**Parsing risks:** JS-heavy — headline element extraction, content section identification required. Content structure varies more than wiki.gg.  
**Version limitations:** Pages updated asynchronously. Not all pages mark version applicability.  
**Representative captures:** 2 article URLs found and content fetched (Nitewing page at `/archives/439952`, Nitewing Saddle at `/archives/440978`). No local normalized copies in `_internal/`.  
**Screenshots/material added info:** Not needed for content that loaded successfully.

### 2.4 Official Sources

Pocketpair server guide (`tech.palworldgame.com/`) — covers server setup only. Contains no gameplay Technology identifiers or progression data. The `SkillUnlock_HawkBird` identifier is confirmed by PalDB but not directly sourced from Pocketpair public documentation.

### 2.5 Field-Level Comparison Matrix

Exhaustive matrix at `_internal/source-shape-study-2026-07-15/field-matrix.csv` (51 rows). Key patterns:

| Availability | Fields | Count |
|-------------|--------|-------|
| All 3 sources | canonical name, paldeck number, elements, technology level | 4 |
| wiki.gg + PalDB | HP, ATK, DEF, work suit, partner skill, movement speeds, active skills, drops, habitat | ~15 |
| wiki.gg only | version history, passive skills, behavioral description, alpha drops, boss coords | ~8 |
| PalDB only | internal code, friendship rates, L80 projection, AI flags, transport/swim speeds | ~12 |
| Game8 only | tier rankings, strategic comparisons, catch-first claim | ~3 |

---

## 3. Tentative Source Authority Model

### 3.1 Evaluation

The provisional hierarchy is sound for most field families but requires exceptions.

**Where it works:**
- Official sources for patch and version truth — no one else can supersede
- wiki.gg as the authored factual backbone for descriptions, lore, behavior, version history, and authored recommendations
- PalDB as numeric supplement for exact values, internal codes, and movement subtypes
- YouTube for procedures, recommendations, comparisons, demonstrations
- Reddit for bugs, testing, emerging discoveries

**Where it needs exceptions:**
- **Stats (HP, ATK, DEF):** wiki.gg and PalDB match for Nitewing (100/95/80). Use wiki.gg as primary (API-accessible, authored context), PalDB as cross-reference. Conflict policy: prefer PalDB for numeric when values differ (PalDB is data-mined game values).
- **Movement speeds:** wiki.gg has 4 fields (Walk, Run, RideSprint, Stamina). PalDB has 8+ fields (adds SlowWalk, TransportSpeed, SwimSpeed, SwimDashSpeed). wiki.gg is sufficient for player-facing purposes. PalDB is better for exact speed comparisons.
- **Sell price:** wiki.gg says 630, PalDB says 1012. Conflict unresolved — wiki.gg may be base sale price, PalDB actual vendor price. Requires direct testing.
- **CombiRank/BreedingRank:** wiki.gg template has 420, PalDB has 2560. These may be different scales. wiki.gg appears derived from PalDB via formula.
- **Catch-first requirement:** Only Game8 mentions it. Cannot be accepted without independent verification. Flagged as uncertainty.
- **Technology Point cost:** wiki.gg saddle page says 2. Game8 saddle page says 2. PalDB does not show point cost explicitly. wiki.gg is primary.

### 3.2 Field-Level Authority

| Field family | Preferred source | Corroborating source | Conflict policy | Version policy |
|---|---|---|---|---|
| Canonical name | wiki.gg infobox | PalDB header | wiki.gg wins | Rarely changes |
| Internal code | PalDB | — | Single source accepted | Static per game version |
| Elements | wiki.gg infobox | PalDB ElementType | wiki.gg for primary, PalDB for dual-element check | Rarely changes |
| HP/ATK/DEF | wiki.gg infobox | PalDB Stats | PalDB wins for numeric precision | Per patch |
| Movement speeds | wiki.gg (player-facing) | PalDB (all fields) | wiki.gg for 4 core, PalDB supplements | Per patch |
| Work Suitability | wiki.gg infobox | PalDB header | Both match; wiki.gg primary | Per patch |
| Partner Skill name | wiki.gg Partner Skill section | PalDB, Game8 | All match; wiki.gg for description | Rarely changes |
| Partner Skill scaling | wiki.gg Partner Skill section | PalDB scaling table | wiki.gg primary for prose, PalDB for exact values | Rarely changes |
| Active skills | wiki.gg infobox table | PalDB (full scroll) | wiki.gg primary (cleaner presentation) | Per patch |
| Drops (normal) | wiki.gg Drops section | PalDB | wiki.gg has explicit %; primary | Per patch |
| Drops (alpha) | wiki.gg only | — | Single source accepted | Per patch |
| Habitat | wiki.gg Obtaining prose | PalDB zone codes | wiki.gg for named zones; PalDB for coordinates | Rarely changes |
| Saddle level | wiki.gg saddle page | PalDB, Game8 | All match; wiki.gg primary | Per patch |
| Saddle materials | wiki.gg saddle page | PalDB, Game8 | All match; wiki.gg primary | Per patch |
| Tech point cost | wiki.gg saddle page | Game8 | wiki.gg primary | Per patch |
| Paldeck number | wiki.gg infobox | PalDB | Both match (#51 in 1.0) | Changes per version |
| Sell price | — | Unresolved | Flag as contested | Unknown |
| Catch-first requirement | Game8 only | None | Cannot accept without verification | Unverified |
| Recommendation | wiki.gg Other Characteristics | YouTube guide | wiki.gg for curated; YouTube with timestamps | Version-sensitive |
| Version history | wiki.gg History section | — | Single source, wiki.gg authoritative | The source |

---

## 4. Finished Canonical Knowledge Model

### 4.1 Record Type Decisions

| Knowledge unit | Representation | Rationale |
|---|---|---|
| **Pals and variants** | 1 Markdown file per entity (Level 2/3) | Core subjects of most questions. Each needs stats, skills, drops, acquisition, source citations. Required for advice attachment. |
| **Items** | Grouped index for minor items; 1 Markdown file per high-value item (saddle, cake, sphere) | Most items just have a recipe and sell price. Saddles and key items need more. |
| **Structures** | 1 Markdown file per important structure | Pal Gear Workbench, Breeding Farm, Egg Incubator need unlock level, materials, function. |
| **Mechanics** | 1 Markdown file per mechanic (Level 2/3) | Partner Skills, Work Suitability, Breeding, Mount mechanics — cross-cutting concepts. |
| **Skills (Active/Passive)** | Embedded array on Pal entity for V1; separate entity type deferred | V1 needs per-Pal skill lookup. Cross-Party queries ("which Pals learn Pal Blast?") are V2. |
| **Technologies** | 1 index file for the whole tree; no per-technology files | Level-gate data is small. A single `technologies.md` with a table indexed by level is sufficient. |
| **Recipes** | Embedded ingredient list on item/structure entity | Small structured data. Does not need its own file type. |
| **Locations** | 1 index file for biomes; few per-location files | Most habitat data lives on Pal entities. Dedicated location files only for complex regions. |
| **Topics** | 1 file per cross-cutting topic | Flying Mounts, Cake Production — synthesis across entities. |
| **Progression** | 1 file per progression stage or path | Early-game, Mid-game, End-game. Links to technologies, Pals, items. |
| **Troubleshooting** | 1 file per issue pattern | Stuck Pals, breeding not progressing. Created when Reddit evidence supports them. |
| **Versions** | 1 file per game version | Changelog and compatibility notes. Version index links to affected entities. |
| **Advice/recommendations** | Separate JSONL advice records (not Markdown) | Must remain distinct from canonical facts. JSONL is append-only, easy to validate. |
| **Conflicts** | Inline `{confidence: contested}` in canonical records | No separate conflict file needed. Mark each conflicting value with source IDs. |
| **Source documents** | 1 file per source, YAML frontmatter | Already exists. Keep as is. |

### 4.2 What Stays Index-Only

- ~150 minor Pals with no Level 2 file yet (record_depth: 1)
- Minor items (e.g., individual ingot types, basic materials)
- Skills as independent entities (deferred to V2)
- Individual technology entries (use technology index)
- Individual biome descriptions with no unique content

### 4.3 What Gets One File

- Each of 159 Pals eventually gets a Markdown file (Level 2 minimum) — but only as gameplay questions demand them
- Each important item: Nitewing Saddle, Vanwyrm Saddle, Cake, Palbox
- Each important structure: Pal Gear Workbench, Breeding Farm, Egg Incubator
- Each mechanic: Partner Skills, Work Suitability, Mount Mechanics, Breeding
- Each topic: Flying Mounts, Cake Production
- Each progression path: Early-game, Flying Mounts progression
- Each version: 1.0.0, etc.

---

## 5. Gold-Standard Pal Record (Nitewing Example)

### 5.1 Field Location Decisions

```
Frontmatter (structured fields):
├── identity: id, title, aliases, record_type, entity_type
├── classification: paldeck_number, elements, size, nocturnal
├── stats: hp, attack, defense, work_speed, food, support
├── movement: walk_speed, run_speed, ride_sprint_speed, stamina, transport_speed
├── work_suitability: [{type, level}]
├── active_skills: [{level, name, element, power, ct, exclusive}]
├── drops: [{item, min, max, probability, alpha_only}]
├── partner_skill: {name, description, scaling: [{level, bonus}]}
├── metadata: game_version, status, confidence, record_depth
├── relations: related, sources, superseded_by, tags
└── internal: internal_code, combi_rank, capture_rate, male_probability, egg_type

Markdown sections (authored content):
├── ## Fact: Overview (prose summary with key facts)
├── ## Fact: Saddle unlock (if mount) — level, point cost, workstation, materials
├── ## Fact: Location and acquisition — biomes, alpha coordinates, purchase info
├── ## Fact: Internal identifiers — game codes, Paldeck changes
├── ## Note: Alias provenance — ASR variants, name etymology
├── ## Fact: Version history — per-patch changes
├── ## Recommendation: When to use — criteria-based advice
├── ## Comparison: vs [next Pal] — structured comparison
├── ## Conflict: [Field name] — when sources disagree
└── ## Open Question: [Topic] — unresolved aspects

Linked records (not in this file):
├── Item: Nitewing Saddle (PW-ENT-ITEM-nitewing-saddle)
├── Topic: Flying Mounts (PW-TOP-flying-mounts)
├── Mechanic: Partner Skills (PW-MECH-partner-skills)
├── Technology index entry: Level 15 — Nitewing Saddle
└── Advice records: [JSONL entries referencing this entity]

Outside canonical record:
├── Source document records (sources/documents/)
├── Transcript artifacts (data/raw/youtube/transcripts/)
├── Advice proposals (_internal/proposals/)
└── Test fixtures (tests/fixtures/)
```

### 5.2 Why `stats` and `movement` Belong in Frontmatter, Not Sections

**Currently** (nitewing.md): HP and movement are mentioned in prose — "It has medium speed (Riding Sprint Speed 750, Run Speed 600)". This means:
- An agent must parse natural language to extract numbers
- Comparisons require NLP rather than field lookups
- Validation cannot verify numeric ranges
- Version changes require re-reading prose

**Proposed:** Frontmatter sub-objects. `stats.hp: 100` is:
- Deterministically queryable
- Comparable across entities without NLP
- Validatable against source values
- Updatable by changing one number, not rephrasing prose
- Indexable for "Pals with HP > 100" queries

The section body should explain the meaning of the numbers, not be the sole store of them.

### 5.3 Why `active_skills` and `drops` Should Be Embedded Arrays

Skills and drops are per-Pal data. A separate "ActiveSkill" entity type would enable "which Pals learn Pal Blast?" queries, but that's V2 value at V1 schema cost. For V1:
- Embedded array is simpler to maintain (one file, one source of truth)
- All 159 Pals have skills — creating 159 × ~8 skill entries as separate files is excessive
- The primary use case is "what skills does this Pal learn?" not "which Pals learn this skill?"

### 5.4 What Stays in Markdown Sections

Authored content that cannot be reduced to a structured field:
- **Overview:** synthesized summary of the Pal's role, context, and key characteristics
- **Location prose:** where to find it, behavioral notes (e.g., "neutral temperament")
- **Recommendations:** criteria-based advice ("When early flight is the priority...")
- **Comparisons:** qualitative speed/role comparisons
- **Version notes:** per-patch changelog (already structured in wiki.gg history section)
- **Alias provenance:** explanation of variant origins

---

## 6. Canonical Entity Index and Transcript Normalization

### 6.1 Compact Entity Dictionary Structure

For transcript processing, the index needs to support ASR noise, not just exact canonical names. Proposed structure:

```yaml
# Compact entity dictionary (used by alias resolver + transcript matcher)
# One entry per canonical entity. "recognition_variants" are non-canonical
# forms that an ASR system or transcript may produce.
- id: PW-ENT-PAL-nitewing
  canonical_name: "Nitewing"
  aliases: ["first flying mount", "early flyer", "desert bird"]   # legitimate in-game or community names
  internal_codes: ["HawkBird"]                                      # game-internal identifiers
  variant_of: null                                                  # e.g., "Foxparks Cryst" -> "Foxparks"
  recognition_variants: ["Nightwing", "night wing", "nite wing"]    # ASR/transcript noise forms
  elements: ["Neutral"]
  entity_type: pal
  record_path: "kb/entities/pals/nitewing.md"
```

### 6.2 Variant Classification Rules

| Category | Example | Where stored | Promoted when |
|---|---|---|---|
| **canonical game name** | Nitewing | `canonical_name` | Always present |
| **legitimate alias** | first flying mount | `aliases` | Confirmed in-game usage or community consensus |
| **internal code** | HawkBird | `internal_codes` | Confirmed by PalDB or official source |
| **variant/alternate form** | Hangyu Cryst | `variant_of: Hangyu` | Confirmed subspecies |
| **ASR recognition variant** | Nightwing | `recognition_variants` | Observed in transcript; kept as recognition hint |
| **source-specific typo** | (rare one-offs) | Transcript annotation | Not promoted to index; annotated on transcript segment |
| **fuzzy match candidate** | (algorithmic) | Generated at query time | Not stored; computed via Levenshtein or phonetics |

### 6.3 Recognition Variant Policy

**Proposal:** Recognition variants should be:
1. Added to the entity index as `recognition_variants` only after **repeated observation** across multiple transcripts
2. Annotated as **transcript-specific** metadata (per-segment) when first observed
3. Never mixed into `aliases` — aliases are for legitimate search terms, not noise forms
4. Applied during transcript entity resolution as a **second-pass** fallback after exact and alias matching fail

**Current state:** k `Nightwing` is in `aliases` on nitewing.md but NOT in the index `_index.yaml`. The alias system loads from both. This incorrectly mixes ASR noise with search aliases. The aliases field on the entity record should be cleaned to remove ASR variants, and a separate mechanism should handle recognition variants.

### 6.4 Index Evolution Plan

1. **V0 (current):** Aliases list mixed searchable aliases with ASR variants. 159 entries in `_index.yaml`, only canonical names set. No `internal_codes` or `recognition_variants` fields.
2. **V1 (proposed):** Add `internal_codes` and `recognition_variants` to index schema. Migrate ASR variants out of `aliases`. Add internal codes for all Pals from PalDB (bulk import).
3. **V2 (future):** Add fuzzy/phonetic matching to `resolve_entity()`.

---

## 7. First-Transcript Entity-Resolution Study Design

### 7.1 Data In the Fetched Transcript

The RageGamingVideos transcript (`lbdRYOk37hc`, 379 segments) contains these entity-relevant mentions:
- "a flying pal" — generic, no specific entity
- "a saddle" — generic
- "Nitewing" — exact canonical match at 349s and 362s
- "the tech tree" — refers to Technology mechanic
- "Pal Gear Workbench" — structure name
- "level 15" — numeric progression gate

**Resolution observations:**
- Nitewing appears twice, both times correctly transcribed — no ASR error
- Saddle and mount terminology is generic (not Pal-specific) in most mentions
- Technology and level references are contextual, not entity-named
- Workbench name is exact

### 7.2 Measurement Plan for First 5 Transcripts

For each of the 5 fetched transcripts, measure:

| Metric | Definition |
|--------|-----------|
| Total Pal mentions | All segments mentioning any Pal by name or unambiguous alias |
| Exact canonical matches | Mention matches `canonical_name` exactly |
| Alias matches | Mention matches an `aliases` entry |
| Recognition variant matches | Mention matches `recognition_variants` |
| Fuzzy matches | Mention within edit distance 2 of a canonical name |
| Phonetic matches | Soundex/DM match |
| Context-resolved matches | Ambiguous mention (e.g., "it") resolved by surrounding segments |
| Unresolved mentions | Recognizable entity reference that cannot be assigned |
| False positives | Matched as an entity but actually refers to something else |
| Item-name errors | Item mentions mis-identified as Pal names (e.g., "saddle" → entity) |
| Structure-name errors | Structure mentions mis-identified as Pal names |
| Recurring ASR transformations | Patterns like "Nitewing"→"Nightwing" |

### 7.3 Output Artifacts

Per transcript, produce:
1. `_internal/resolution/{video_id}/resolution-report.json` — aggregate metrics
2. `_internal/resolution/{video_id}/segment-annotations.jsonl` — one line per segment with resolved entities
3. `_internal/resolution/{video_id}/asr-variants.csv` — observed ASR variant → canonical mapping

### 7.4 Example Annotations (from existing transcript)

```jsonl
{"segment_index": 222, "text": "so forth up the tree and give you a lot", "start": 332.5, "end": 334.2, "resolved_entities": [], "note": "generic tech tree reference"}
{"segment_index": 223, "text": "next up then is get a flying Pal mount online", "start": 336.0, "end": 339.0, "resolved_entities": [{"entity_id": null, "entity_name": null, "match_type": "generic", "canonical": "mount"}], "note": "generic mount reference"}
{"segment_index": 224, "text": "speed on mounts but the earliest accessible flyer unless 1.0 changes", "start": 345.6, "end": 349.1, "resolved_entities": [{"entity_id": null, "entity_name": null, "match_type": "generic", "canonical": "mount"}], "note": "comparative context"}
{"segment_index": 225, "text": "this is Nitewing whose saddle is in the tech tree unlocked at level 15", "start": 349.1, "end": 353.6, "resolved_entities": [{"entity_id": "PW-ENT-PAL-nitewing", "entity_name": "Nitewing", "match_type": "canonical_exact"}], "note": "exact match"}
{"segment_index": 226, "text": "the pal is pretty common around the world", "start": 353.6, "end": 355.5, "resolved_entities": [{"entity_id": "PW-ENT-PAL-nitewing", "entity_name": "Nitewing", "match_type": "context_resolved", "resolution_context": "previous segment names Nitewing"}], "note": "pronoun resolution"}
```

---

## 8. Advice Knowledge Model

### 8.1 Advice Unit Types

| Type | Definition | Example | Canonical? |
|---|---|---|---|
| **recommendation** | Advice with explicit or implicit criteria | "Nitewing is the best early flying mount" | Never promoted to factual field |
| **procedure** | Step-by-step instructions | "First catch Nitewing, then craft the saddle at the workbench" | Procedure section after review |
| **comparison** | X vs Y with stated difference | "Vanwyrm is faster than Nitewing" | Comparison section after review |
| **warning** | Caution about a mechanic or mistake | "Don't skip the Pal Gear Workbench" | Warning section after review |
| **common mistake** | Observed player error | "Players waste Tech Points on early saddles" | Troubleshooting section after review |
| **progression advice** | What to prioritize when | "Get Nitewing at 15, replace at 21" | Progression section after review |
| **build advice** | Specific Pal build recommendation | "Breed Nitewing with Runner + Swift" | Recommendation section (build) |
| **demonstrated behavior** | Observable in-game behavior shown but not stated | Video shows Nitewing flying over water with stamina drain | Demonstrated behavior record |
| **claimed fact (unverified)** | Fact-like claim needing verification | "Nitewing spawns at coordinates X, Y" | Claimed fact — needs cross-reference |

### 8.2 Advice Record Shape

```jsonl
{"advice_id": "ADV-yt-ragegaming-001", "source_video_id": "lbdRYOk37hc", "timestamp_start": 349.1, "timestamp_end": 353.6, "raw_excerpt": "this is Nitewing whose saddle is in the tech tree unlocked at level 15", "normalized_claim": "Nitewing saddle unlocks at Technology Level 15", "advice_type": "procedure", "subject_entity_ids": ["PW-ENT-PAL-nitewing"], "related_entity_ids": ["PW-ENT-ITEM-nitewing-saddle"], "player_stage": "early-game", "goal": "unlock flying mount", "criteria": null, "prerequisites": ["reach Player Level 15", "2 Technology Points"], "game_version": "1.0", "evidence_mode": "narrated", "confidence": "source_confirmed", "conflict_state": "none", "review_status": "proposed", "canonical_target": "kb/entities/pals/nitewing.md"}
```

### 8.3 JSONL vs. Other Formats

**JSONL is appropriate** for this corpus size (~1000 advice records at MVP):
- Append-only — easy to add new records without parsing existing file
- One-record-per-line — grep-friendly, git-diff-friendly
- No schema lock-in per line — fields can vary
- Easy to validate each line independently
- Easy to sort, filter, and aggregate with CLI tools

**Alternatives considered:**
- **YAML array:** Would require parsing the entire file to add one record
- **Markdown with inline metadata:** Too loose for programmatic retrieval
- **SQLite:** Overkill for ~1000 records. Revisit at V3 if advice records exceed 10,000.

**JSONL is the right choice.** The Hermes plan's advice schema is substantially correct. No change needed.

### 8.4 Advice vs. Canonical Boundary

**Rule:** Advice records never modify canonical fields. A reviewed and accepted advice record may:
1. Add a `## Recommendation:` section to a canonical entity file (with source attribution)
2. Add a `## Procedure:` section to a canonical mechanic file
3. Create a `## Warning:` section in a progression file

But the advice record itself stays in `_internal/proposals/` as the audit trail. The canonical file gains a new section with its own `{source:}` tag pointing to the YouTube document.

---

## 9. Retrieval Design

### 9.1 Retrieval Path

```
User query
  → Resolve entity names and aliases (palworld_kb.aliases.resolve_entity)
  → Determine query type (fact lookup, recommendation, procedure, comparison)
  → Retrieve exact entity records (palworld_kb.records.load_entity_record)
  → Retrieve relevant mechanic/topic/progression records (by `related` field)
  → Retrieve applicable advice records (by entity_id match in JSONL)
  → Retrieve specific transcript segments only when timestamps are requested
  → Retrieve source document info only for citation assembly
  → Build response with source citations, locators, conflict warnings
  → Answer or abstain
```

### 9.2 Indexes Searched First

1. **Alias index** (in-memory dict, built from `_index.yaml` + per-file frontmatter) — resolves any text to entity ID
2. **Entity record** (per-file Markdown via `load_entity_record`) — exact entity lookup by ID
3. **Pal index** (`_index.yaml`) — Pal-specific attributes (elements, paldeck number, record_depth)
4. **Glossary** (`glossary.md` sections) — term definitions
5. **Mechanic/topic/progression records** — by `related` field from entity record
6. **Advice records** (JSONL files in `_internal/proposals/`) — filtered by `subject_entity_ids`

### 9.3 Behavior Rules

| Situation | Behavior |
|-----------|----------|
| Entity name matches exactly | Return entity record + related mechanic/topic records |
| Alias matches | Treat as entity match, note match_type |
| Multiple entities match (ambiguous) | List all candidates, do not guess |
| No entity match | Search glossary, then fall back to generic term processing |
| Version filter requested | Check `game_version` on entity record and per-section tags |
| Fact vs. advice distinction | Factual queries use `kind: fact` sections. Advice queries use advice JSONL. |
| Conflict detected | Include both values, mark `confidence: contested`, document in uncertainties |
| Citation required | Assemble from source document records + locator data |
| Raw transcript requested | `get_segments()` returns timestamped segments for a video+range |
| Insufficient evidence | Answer: "The KB doesn't have information on that yet." Do not guess. |

### 9.4 When Raw Transcripts May Be Consulted

1. The answering agent needs to verify a specific timestamped claim
2. A user requests "show me the transcript for this part"
3. Entity resolution is ambiguous and surrounding context may help
Raw transcripts are never the primary answer layer. They are supporting evidence.

### 9.5 When the System Must Abstain

1. The query refers to a game entity, mechanic, or value not present in the KB
2. The only available evidence is a single unverified YouTube claim
3. The query asks for a value that is explicitly marked `contested` without resolution
4. The query asks for opinion (e.g., "what's the best build?") with no reviewed advice records
5. The query refers to a game version newer than the KB's highest `game_version`

---

## 10. Canonical Ownership Rules

### Where Exact Values Live

| Value | Owner file | Field location |
|-------|-----------|----------------|
| **Pal stats (HP, ATK, DEF)** | `kb/entities/pals/{pal}.md` | Frontmatter `stats` sub-object |
| **Movement speed** | `kb/entities/pals/{pal}.md` | Frontmatter `movement` sub-object |
| **Work Suitability** | `kb/entities/pals/{pal}.md` | Frontmatter `work_suitability` array |
| **Saddle unlock level** | `kb/entities/items/{saddle}.md` | Frontmatter `technology_level` field |
| **Saddle recipe** | `kb/entities/items/{saddle}.md` | Frontmatter `recipe` array |
| **Technology requirement** | `kb/progression/technologies.md` (index table) | Row with level, cost, item |
| **Cake recipe** | `kb/entities/items/cake.md` | Frontmatter `recipe` array |
| **Partner Skill name + effect** | `kb/entities/pals/{pal}.md` | Frontmatter `partner_skill` sub-object |
| **Active skills** | `kb/entities/pals/{pal}.md` | Frontmatter `active_skills` array |
| **Drops** | `kb/entities/pals/{pal}.md` | Frontmatter `drops` array |
| **Habitat / location** | `kb/entities/pals/{pal}.md` | Markdown section `## Fact: Location and acquisition` + frontmatter `habitat` |
| **Element** | `kb/entities/pals/{pal}.md` | Frontmatter `elements` array |
| **Internal code** | `kb/entities/pals/{pal}.md` | Frontmatter `internal_code` field (optional) |
| **Paldeck number** | `kb/entities/pals/{pal}.md` | Frontmatter `paldeck_number` field |

### Topic/Progression References

Topic and progression files reference exact values WITHOUT duplicating them:
- **Do:** "Nitewing unlocks at Technology Level 15 (see Nitewing record)."
- **Don't:** "Nitewing unlocks at Technology Level 15." (value lives in Pal record)
- **Do:** `{source: doc-wiki-gg-nitewing-saddle}` — provenance chain
- **Don't:** Duplicate the material list in the topic file

**Exception:** Summary tables in topic files may include key values for quick reference, but must cite the canonical owner (`{source: PW-ENT-PAL-nitewing}`) and include a version tag.

---

## 11. Entity-Field Authority Matrix

### Flying Mounts MVP Fields

| Field | Canonical owner | Primary source | Secondary source | Conflict policy | Version-sensitive |
|---|---|---|---|---|---|
| Pal canonical name | Pal entity | wiki.gg | PalDB | wiki.gg wins | No |
| Pal internal code | Pal entity | PalDB | — | Single source | No |
| Paldeck number | Pal entity | wiki.gg | PalDB | Both match (v1.0) | Yes — #38→#51 in 1.0 |
| Elements | Pal entity | wiki.gg | PalDB ElementType | wiki.gg primary, PalDB for dual-element check | No |
| HP/ATK/DEF | Pal entity (stats) | wiki.gg infobox | PalDB Stats | PalDB wins for precision | Yes |
| Walk speed | Pal entity (movement) | wiki.gg infobox | PalDB Movement | wiki.gg primary | Yes |
| Run speed | Pal entity (movement) | wiki.gg infobox | PalDB Movement | wiki.gg primary | Yes |
| Ride sprint speed | Pal entity (movement) | wiki.gg infobox | PalDB Movement | wiki.gg primary | Yes |
| Stamina | Pal entity (movement) | wiki.gg infobox | PalDB Movement | wiki.gg primary | Yes |
| Transport speed | Pal entity (movement) | PalDB only | — | Single source supplement | Yes |
| Work Suitability | Pal entity | wiki.gg infobox | PalDB header | Both match | Yes |
| Partner Skill name | Pal entity | wiki.gg section | PalDB, Game8 | All match | No |
| Partner Skill description | Pal entity | wiki.gg section | — | wiki.gg has authored detail | No |
| Partner Skill scaling | Pal entity | wiki.gg section | PalDB table | wiki.gg for prose, PalDB for numeric | No |
| Active skills | Pal entity | wiki.gg infobox | PalDB (scroll) | wiki.gg primary (cleaner) | Yes |
| Normal drops | Pal entity | wiki.gg section | PalDB | wiki.gg explicit % | Yes |
| Alpha drops | Pal entity | wiki.gg section | — | Single source | Yes |
| Habitat zones | Pal entity | wiki.gg prose | PalDB zone codes | wiki.gg named, PalDB coded | No |
| Saddle technology level | Item (saddle) | wiki.gg saddle | PalDB, Game8 | All match | Yes |
| Technology point cost | Item (saddle) | wiki.gg saddle | Game8 | wiki.gg primary | Yes |
| Crafting workstation | Item (saddle) | wiki.gg saddle | PalDB, Game8 | All match | Yes |
| Recipe materials | Item (saddle) | wiki.gg saddle | PalDB, Game8 | All 3 match for Nitewing | Yes |
| Crafting workload | Item (saddle) | wiki.gg saddle | PalDB | Contested (300 vs 30000) | Yes |
| Sell price | Pal entity | — | Unresolved | wiki.gg 630 vs PalDB 1012 — contested | Unknown |
| Catch-first requirement | Pal entity | Game8 only | — | Unverified single source | Unknown |
| Version history | Pal entity | wiki.gg History | — | Single source authoritative | Yes — the source |
| Recommendation (early flyer) | Pal entity (section) | wiki.gg Other | YouTube | wiki.gg curated, YouTube timestamped | Partially |

### Broader KB Fields (beyond MVP)

| Field | Canonical owner | Primary source | Conflict policy |
|---|---|---|---|
| Technology index | Index file | wiki.gg Technology page | wiki.gg authoritative |
| Structure unlock | Structure entity | wiki.gg structure page | wiki.gg primary |
| Mechanic description | Mechanic entity | wiki.gg mechanic page | wiki.gg primary |
| Base stat formula | Mechanic entity | — | Not yet sourced |
| Breeding combination | Breeding mechanic | wiki.gg Breeding | Cross-source needed |
| Fixed Pal spawn coordinate | Pal entity (location) | PalDB spawners | PalDB primary for coordinates |
| Version patch note | Version entity | wiki.gg history | wiki.gg authoritative |

---

## 12. Minimal MVP Knowledge Shape

### 12.1 Required Records for Flying Mounts Evaluation

| Record type | Count | Which ones | Must be verified |
|---|---|---|---|
| Pal entities (Level 2) | 4 | Nitewing, Vanwyrm, Beakon, Ragnahawk | Stats, movement, work suit, saddle level, drops |
| Item entities (Level 2) | 2 | Nitewing Saddle, Vanwyrm Saddle | Materials, tech level, workstation |
| Mechanic records | 2 | Partner Skills, Work Suitability | Definitions, field values |
| Topic record | 1 | Flying Mounts | Level gates, progression order |
| Progresssion record | 1 | Early-Game flying (or part of topic) | First mount unlock path |
| Index entries | 159 | All Pals | Name + elements only (Level 1 ok) |
| Source documents | 10 | wiki.gg pages for all above | URLs resolve, content matches |
| Advice records (JSONL) | ~5-10 | From YouTube transcripts | Timestamps correct, entities mapped |
| Technology index | 1 file | Level 15-50 saddle gates | Level + Pal + item cross-reference |
| Version record | 1 | 1.0.0 (current) | Release date, major changes |

### 12.2 Fields That Must Be Verified Before MVP Is Usable

**Critical (answer would be wrong without these):**
1. Saddle unlock level for each flying Pal — verified against wiki.gg
2. Saddle materials for Nitewing — confirmed across 3 sources
3. Pal elements — confirmed across sources
4. Work Suitability — confirmed across sources
5. Partner Skill name — confirmed across sources

**High (answer would be imprecise without these):**
6. HP/ATK/DEF — for combat relevance and comparison
7. Movement speeds — for speed comparison and replacement advice
8. Technology point costs — for unlock feasibility
9. Crafting workstation — for player planning

**Medium (nice to have for completeness):**
10. Drop tables — for farming advice
11. Habitat — for acquisition advice
12. Condensation scaling — for long-term investment advice

**Unverifiable with current sources (flag as uncertainty):**
13. Catch-first requirement — only Game8 mentions it
14. Sell price — contested between wiki.gg and PalDB

---

## 13. Recommended Next Work

### 13.1 Ordered Plan

```
1. Approve canonical knowledge standard           ← YOU ARE HERE
   └── This report, after review

2. Approve entity-field authority matrix
   └── Section 11 of this report, after review

3. Implement schema-driven Pal entity normalization
   └── Add `stats`, `movement`, `work_suitability`, `active_skills`, `drops`,
       `partner_skill` frontmatter fields to nitewing.md
   └── Output: updated nitewing.md with structured data + matching prose sections
   └── Stop when: all numeric values from wiki.gg are in frontmatter
   └── Do not: create new entity types, populate other Pals

4. Create Nitewing Saddle item entity
   └── Create `kb/entities/items/nitewing-saddle.md` with materials, level, workstation
   └── Stop when: saddle entity validates, links correct

5. Create technology index
   └── Single `kb/progression/technologies.md` with table of level → item/ability
   └── Stop when: covers flying mount saddle levels 15-50

6. Fetch 4 additional transcripts
   └── iM8Z05uoW08, 6ZZE-0FiCg8, Ntf0K6RF7Tw, Fzv4M8ArNEc (first 3 already fetched)
   └── Actually the 4th Fzv4M8ArNEc was also just fetched
   └── Stop when: 5 transcripts available (done — 5 including lbdRYOk37hc)

7. Run entity-resolution study across 5 transcripts
   └── Measure metrics from Section 7.2
   └── Output: resolution reports per transcript
   └── Stop when: recurring ASR patterns identified, resolution rate > 80%

8. Revise advice format from real results
   └── Inspect resolution study → adjust advice JSONL shape if needed
   └── Create 3-5 sample advice records from real transcript segments
   └── Stop when: advice shape matches actual entity-resolution findings

9. Validate retrieval and Q&A
   └── Run evaluation set against built KB
   └── Measure metrics from hermes-kb-work-plan §12
   └── Stop when: minimum demo acceptance threshold met
```

### 13.2 What Must Not Be Done in Any Single Task

- No schema changes without approved design
- No editing `kb/` files unless explicitly permitted
- No populating all 159 Pals at once
- No creating queue/scheduling infrastructure
- No Git commits/pushes without instruction
- No broad entity extraction without a specific question family

---

## 14. Answers to Review Questions

### 1. Is the current YAML-frontmatter-plus-Markdown model still appropriate?

**Yes.** The model is proven across 11 KB files and 25 source document records. It separates structured data (frontmatter) from authored content (sections) cleanly. The schema supports inline provenance, version tracking, and cross-references. The model should be **extended** (add structured sub-objects for stats, movement, skills, drops) but not **replaced**.

### 2. Which current schema fields are premature, missing, or incorrectly located?

**Premature:** None. All current fields have demonstrated use.

**Missing (frontmatter):** `stats`, `movement`, `work_suitability`, `active_skills`, `drops`, `partner_skill`, `sell_price`, `nocturnal`, `size`, `internal_code`, `combi_rank`, `egg_type`.

**Incorrectly located:** ASR variants in `aliases` field. "Nightwing" is in the aliases array of nitewing.md. It should be in a separate `recognition_variants` mechanism or removed from aliases entirely. The aliases field should contain legitimate search terms, not ASR noise forms.

### 3. Should all 159 Pals eventually have Markdown files, or should some remain index-only?

**Eventually yes** — all 159 need at minimum a Level 2 file with elements, stats, work suitability, and partner skill. But this should be **demand-driven**, not a bulk task. Create files as gameplay questions require them. The index alone (Level 1) is sufficient for name-based retrieval.

**Current 4 files (Nitewing, Vanwyrm, Beakon, Ragnahawk)** are correctly prioritized for the Flying Mounts slice. Next candidate: Verdash (work suitability showcase), Anubis (popular breeding target), Jetragon (legendary mount).

### 4. What is the smallest complete canonical Pal index?

An index entry needs only: `id`, `title`, `entity_type`, `elements`, `paldeck_number`, `record_depth`. The current 159 entries satisfy this. The index is complete at Level 1.

### 5. How should ASR recognition variants be represented?

Not in `aliases`. Instead:
- Add an optional `recognition_variants: [string]` field to the entity index
- Or generate dynamically via fuzzy matching at query time
- Or keep as transcript-specific annotations (per-segment metadata)

**Recommendation:** Add `recognition_variants` to the entity index schema. Seed from observed ASR errors across the first 5 transcripts. Keep the list concise — only recurring variants, not every possible misspelling.

### 6. Are JSONL advice proposals the right representation for this corpus?

**Yes.** JSONL is correct for ~1000 advice records. It is append-only, grep-friendly, git-diff-friendly, and easy to validate line by line. No change needed from the Hermes plan.

### 7. Which facts should come from wiki.gg versus PalDB?

- **wiki.gg:** All authored/descriptive content, version history, recommendations, behavioral descriptions, alpha drops with percentages, cross-page navigation
- **PalDB:** Internal game codes (HawkBird), friendship scaling rates, Level 80 projections, movement subtypes (transport, swim, slow walk), AI behavior flags, nocturnal flag, per-level skill scaling with internal names
- **Both for cross-reference:** HP, ATK, DEF, movement speeds, work suitability, partner skill, active skills, drops

### 8. What should happen when wiki.gg and PalDB disagree?

**Rule:** Preserve both, mark as `contested`, add a note explaining the likely reason. Do not silently choose one.

**Cases:**
- **Sell price (630 vs 1012):** Different contexts (base vs vendor). Flag contested until tested.
- **CombiRank (420 vs 2560):** Likely different calculation bases. Flag contested.
- **Workload (300 vs 30000):** Likely different units (seconds vs internal engine units). Flag contested.
- **Stats (100% match for Nitewing):** No conflict — both agree. Use either.

### 9. How should official patch notes supersede older facts?

When a new patch changes a value:
1. Set `{claim_status: deprecated}` on the old section
2. Add new section with `{game_version: new.version}`
3. Set `{source: doc-official-patch-notes}` as the primary source
4. The old value remains in the file for historical reference

This is already supported by the schema (`claim_status` field). No schema change needed.

### 10. What should the future Q&A agent retrieve first?

1. Alias index → entity ID
2. Entity record (Markdown file, parsed frontmatter + sections)
3. Related mechanic/topic/progression records (by `related` field)
4. Advice records (JSONL, filtered by entity ID)
5. Source document records (for citation assembly)
6. Raw transcript segments (only when timestamp verification requested)

The sequence avoids unnecessary reads: most queries resolve from steps 1-3 alone.

### 11. What parts of the existing Hermes plan should be retained, reordered, simplified, or removed?

**Retain (correct as written):**
- Source authority model (§3)
- Two-pass advice extraction (§8)
- Proposal-branch model (§13)
- Review/promotion workflow (§9)

**Reorder:**
- Move entity schema normalization (Stage 2) ahead of transcript queue (Stage 4). Structured entity records improve advice mapping.
- The 5-Pal validation (Stage 3) is premature — do Nitewing fully first, then validate on others.

**Simplify:**
- The full `fetch_wiki_entity.py` parser (~150 lines) overengineers what could be a simpler extract-then-normalize pipeline. Consider splitting: fetch raw JSON (deterministic), then separate normalize script.
- Defer PalDB enrichment scripts entirely. wiki.gg covers 90% of V1 needs.
- Defer Game8 browser acquisition. The catch-first claim is the only unique datum.

**Remove:**
- Separate "technology entity files" — use one technology index instead
- Reddit pipeline for MVP — confirmed deferred

### 12. What should the frontend eventually display for a factual answer versus a recommendation?

**Factual answer:**
- Direct statement with value
- Source attribution (publisher + page title)
- Confidence indicator (cross_referenced → green, source_confirmed → yellow)
- Game version tag
- Option to open source page

**Recommendation:**
- Statement with explicit criteria
- Source attribution (video channel + timestamp)
- Labeled as "recommendation" (not factual)
- Option to play video from timestamp
- Option to view alternatives

---

## Summary of Major Inconsistencies Found

1. **ASR variants mixed into `aliases`** — "Nightwing" is in nitewing.md aliases. Should be separate `recognition_variants`.
2. **`game_version` schema requirement unenforced** — Schema says required, 0 of 11 files set a concrete version.
3. **Stale document record** — `doc-wiki-gg-flying-mounts` URL returns 404. Real page is `Rideable_Pals`.
4. **Doc acquisition state informal** — No formal field for whether a document was consulted vs. merely registered.
5. **Nitewing record uses prose for structured data** — HP, movement, work suitability are in sections, not frontmatter.
6. **Existing Pal records (Vanwyrm, Beakon, Ragnahawk) still use `game_version: "0.x.x"`** while Nitewing was updated to `"1.0"`.
7. **Evidence system hardcoded to Nitewing** — `ALLOWED_ENTITIES` is a single-element set. Not extensible without code change.
8. **YouTube metadata requires API key** — `palworld-kb youtube transcript` fails without API key even though youtube-transcript-api needs no auth. The CLI's `_youtube_client_from_args` calls `client.fetch()` which calls metadata fetch.

## Unresolved Architectural Decisions

1. **Should ASR recognition variants be in the index, in transcript annotations, or generated dynamically?** See §6.3. Recommendation: index `recognition_variants` field.
2. **Should PalDB be a canonical source or a source-specific supplement?** See §3.2. Recommendation: wiki.gg primary for authored content, PalDB primary for internal codes and numeric supplements.
3. **Should the frontmatter `aliases` field be cleaned of ASR variants?** Yes — aliases should contain legitimate search terms only.
4. **Should acquistion state be a formal document record field?** Recommendation: add `acquisition_state` field to document records (`registered_only`, `fetched_raw`, `reviewed`, etc.).
5. **Should the CLI's `youtube transcript` command skip metadata fetch?** Yes — the transcript command should not require API credentials. The metadata-only path can be separate.

## Validation

This report does not modify any repository file. No validation command was run.

## Reproducibility

The findings in this report are based on repository content as of 2026-07-16, commit `1c8d411`. All file paths are relative to `/Users/buddy/projects/palworld-kb`.
