# Factual Acquisition and Scaling Plan

**Date:** 2026-07-16
**Status:** Design recommendation — not implementation authority until approved

---

## Part 1 — Reconstruct the Proven Workflow

### Production workflow for one Pal/saddle pair (Nitewing → Vanwyrm → Beakon → Ragnahawk)

| Stage | Input | Output | Component | Deterministic? | Regenerable? | Review needed | Failure modes | Current status |
|-------|-------|--------|-----------|---------------|--------------|---------------|--------------|----------------|
| 1. Entity index maintained | Paldex list, wiki.gg Palpedia | `_index.yaml` entries | Manual/generated | No (name mapping manual) | Yes (from sources) | Low | Wrong paldeck numbers, missing variants | Done (159 entries, 4 populated) |
| 2. Missing-field inventory | Target schema + index | Field gap list | Human/agent | No — interpretive | No | Yes | Incomplete inventory | Done per-Pal ad hoc |
| 3. Source selection | Field gap list | Source URL list | Human/agent | No — interpretive | No | Medium | Choosing wrong source | Done per-Pal |
| 4. Source acquisition | URL, page title | Raw JSON (API) or rendered HTML (browser) | `webfetch` or MediaWiki API | Yes | Yes (re-fetch) | No | Cloudflare, 404s, JS-rendered | **Manual per page** — 13 wiki.gg pages captured once |
| 5. Raw evidence capture | API response | `_internal/raw/wiki-gg/{slug}.json` | Fetch script | Yes | Yes | No | Missing sections, truncated | **Not automated** — needs `fetch_wiki_entity.py` |
| 6. Normalization proposal | Raw HTML, field matrix | Structured frontmatter + prose | Human/agent | No — interpretive | No | Yes | Misattributed source, flattened distinct fields | **Manual** — written by OpenCode |
| 7. Conflict detection | Two sources, same field | Contested note | Human/agent | No | No | Yes | Missed conflict, false conflict | **Manual** — checked during writing |
| 8. Review | Proposal record | Approved record | Human/agent | No | No | Gate | Incorrect values promoted | **Manual** — no formal review branch |
| 9. Canonical promotion | Reviewed record | `kb/` Markdown file | Human | No | No | Gate | Schema drift, duplicate values | **Manual** — written directly to `kb/` |
| 10. Index regeneration | All canonical records | `generated/indexes/` | `generate_technology_index.py` | **Yes** | **Yes** | No | Missing entities, wrong field_path | **Automated** — script exists |
| 11. Retrieval tests | Entity records | `tests/test_retrieval.py` | Human + pytest | Yes | Yes | Low | Missing coverage | **Manual** — tests written per entity |
| 12. Q&A evaluation | Canonical records + advice | `evals/flying-mounts/` | `run_evaluation.py` | **Yes** | **Yes** | No | Misaligned expectations | **Automated** — runner exists |

### Key finding: 4 of 12 stages are already automated

**Automated (safe to run without human in loop):**
- Source acquisition (MediaWiki API — deterministic, no browser needed)
- Index regeneration (technology unlocks)
- Retrieval tests (pytest, deterministic)
- Q&A evaluation (deterministic runner)

**Manual but could be automated:**
- Raw HTML → structured field parser (wiki.gg infobox → YAML frontmatter)
- Index entry generation (from parsed frontmatter)
- Source-document record creation (from parsed page metadata)

**Must remain interpretive (human/agent review):**
- Field gap identification (requires knowledge of question families)
- Source selection (requires understanding of source authority)
- Conflict detection (requires semantic understanding of field meaning)
- Normalization (requires understanding of game semantics)
- Canonical promotion (requires review approval)

---

## Part 2 — Inventory the Factual Corpus

| Category | Record count | Source | Shape consistency | Version sensitivity | Parsing complexity | Conflict likelihood | Q&A value | Schema supports? | New schema needed? |
|----------|-------------|--------|-------------------|---------------------|-------------------|---------------------|-----------|------------------|--------------------|
| Pals (base) | ~111 | wiki.gg, PalDB | High (all pal pages identical) | Low (names stable) | Low — infobox parsing | Low | **Critical** | ✅ Level 1 | No |
| Pal variants | ~48 | wiki.gg, PalDB | High (same as base) | Low | Low | Low | Medium | ✅ Level 1 | No |
| Pal stats (HP/ATK/DEF) | 111 | wiki.gg infobox | High (always present) | Medium (per patch) | Low — infobox key-value | Low (sources match) | High | ✅ Frontmatter exists | No |
| Movement | 111 | wiki.gg infobox | High (4 core fields) | Medium | Low — infobox table | Low | **Critical** (mount comparisons) | ✅ Frontmatter exists | No |
| Work Suitability | 111 | wiki.gg infobox | High (12 types, ~2 per Pal) | Medium | Low — icon/level pairs | Low | High | ✅ Frontmatter exists | No |
| Partner Skills | 111 | wiki.gg section | Medium (prose + table) | Low (name stable) | Medium — section parsing | Low | High | ✅ Frontmatter exists | No |
| Active skills | 111 | wiki.gg infobox | High (by-level table) | Medium (skill changes) | Medium — table parsing | Low | Medium (combat niche) | ✅ Frontmatter exists | No |
| Drops | 111 | wiki.gg section | High (table format) | Medium (per patch) | Low — table parsing | Medium | High (farming) | ✅ Frontmatter exists | No |
| Mount relationships | ~30 | wiki.gg Rideable Pals | High (table) | Low | Low | Low | **Critical** | ✅ Frontmatter exists | No |
| Saddles/gear items | ~80 | wiki.gg | Medium (item pages vary) | Medium | Low — infobox | Low (sources match Nitewing) | High | ✅ Frontmatter exists | No |
| Technologies | ~200 (tech tree entries) | wiki.gg Technology page | High (category listing) | Medium | Medium — page structure | Low | **Critical** (progression) | ⚠️ Partial (index only) | Technology index schema |
| Structures | ~15 | wiki.gg | Medium | Medium | Medium | Low | Medium | ❌ Index empty | Structure entity fields |
| Recipes | ~100 (implicit in items) | wiki.gg infobox | High (table format) | Medium | Low | Low | High | ✅ Embedded in items | No |
| Items/materials | ~200 | wiki.gg | Varies | Low | Medium | Low | Medium | ❌ No item index for most | No (grouped index) |
| Elements (9) | 9 | wiki.gg, PalDB | High (enum) | Low | Low | Low | High | ⚠️ Partial (referenced) | Element mechanic record |
| Passive skills | ~100 | PalDB, wiki.gg | Low (scattered) | High (1.0 rework) | High | High | Medium | ❌ Not modeled | Passive skill entity |
| Locations | ~15 | wiki.gg | Low | Low | High | Low | Low (KB context) | ❌ Index empty | Location entity |
| Bosses | ~30 | wiki.gg | Medium | Medium | Medium | Low | Medium | ❌ Not modeled | Boss/toughness entity |
| Mechanics | ~8 | wiki.gg | Varies | Medium | High (prose) | Low | High | ✅ Partial (breeding, mounting) | Mounting done |
| Version records | ~10 patches | wiki.gg history | Medium | N/A | Low | Low | Medium | ❌ Index not created | Version entity |

### Total estimate for broad factual backbone

| Scope | Entities | Fields | Raw wiki.gg API calls | Estimated raw data | Normalized records |
|-------|----------|--------|-----------------------|-------------------|--------------------|
| Min factual backbone | 111 Pal + 80 items + 15 structures + 9 elements + 8 mechanics | ~15 per entity | ~220 | ~5 MB HTML | ~220 Markdown files |
| Broad gameplay corpus | + variants (48) + bosses (30) + technologies (~200) + locations (15) | All fields | ~300 | ~8 MB HTML | ~400 Markdown files + index |
| Exhaustive mirror | Everything | All source fields | ~500 | ~15 MB HTML | Not useful |

---

## Part 3 — Source Acquisition Capabilities

### wiki.gg (MediaWiki API)

**Access method:** `api.php?action=parse&page=TITLE&format=json`
**Tested:** 13 pages, all returned full content
**Available data:** Rendered HTML, sections, categories, templates, images, external links, revision ID
**Not yet tested:** Cargo API (`action=cargoquery` — errored once), raw wikitext (`action=raw`)

**Key capability:** **Category enumeration works.** `/wiki/Category:Pals` lists all Pal pages. This means every Pal page can be discovered deterministically.

**Limitations:**
- Rendered HTML, not structured JSON — infobox uses `druid-infobox` CSS classes with `pi-data` labels
- 25+ templates per page — CSS selector approach needed
- Cloudflare on browser access, but API endpoint accessible during testing
- Cargo tables would provide cleaner access but may need known table names

**Rate limits:** Unknown. Conservative 1-2 requests/second recommended.

### PalDB (paldb.cc)

**Access method:** Hermes browser (JS-rendered)
**Tested:** 3 pages, all rendered fully
**Available data:** 50+ labeled fields including internal IDs, movement subtypes, AI flags, friendship rates
**Hidden API:** Not found — 49 script tags inspected, no `__NUXT__`/`__NEXT_DATA__` detected

**Key limitation:** Browser-based. Each page requires ~3-5 seconds to render. 160 pages = ~8-13 minutes. Not prohibitive but not as clean as an API.

**Best strategy:** Selectively enrich only fields that wiki.gg doesn't provide (internal codes, friendship rates, AI flags). Don't ingest every PalDB field.

### Official sources

Pocketpair server guide (`tech.palworldgame.com/`) — covers server setup only. No gameplay data.
Patch notes — not yet captured. Would need manual registration.

---

## Part 4 — Field Acquisition Matrix

| Entity type | Field | Canonical owner | Primary source | Secondary source | Acquisition method | Parser status | Review need | Version-sensitive |
|-------------|-------|----------------|---------------|------------------|-------------------|--------------|------------|-------------------|
| Pal | canonical name | Pal entity | wiki.gg | PalDB | API infobox | Not built | Auto | No |
| Pal | aliases | Pal entity | wiki.gg redirects | — | API | Not built | Auto | No |
| Pal | paldeck_number | Pal entity | wiki.gg | PalDB ZukanIndex | API infobox | Not built | Auto | Yes (1.0 changes) |
| Pal | elements | Pal entity | wiki.gg | PalDB ElementType | API infobox | Not built | Auto | No |
| Pal | stats (HP/ATK/DEF) | Pal entity | wiki.gg | PalDB | API infobox | Not built | Low | Yes |
| Pal | movement (4 core) | Pal entity | wiki.gg | PalDB | API infobox | Not built | Low | Yes |
| Pal | work_suitability | Pal entity | wiki.gg | PalDB header | API infobox | Not built | Low | Yes |
| Pal | partner_skill | Pal entity | wiki.gg | PalDB | API section | Not built | Low | No |
| Pal | active_skills | Pal entity | wiki.gg | PalDB | API infobox table | Not built | Medium | Yes |
| Pal | drops | Pal entity | wiki.gg | PalDB | API section table | Not built | Low | Yes |
| Pal | internal_codes | Pal entity | PalDB | — | Hermes browser | Not built | Low | No |
| Pal | mount capability | Pal entity | wiki.gg Rideable Pals | PalDB | API | Not built | Low | No |
| Pal | habitat | Pal entity | wiki.gg | PalDB | API prose | Not built | Medium | Yes |
| Item (saddle) | technology level | Saddle item | wiki.gg | PalDB, Game8 | API infobox | Not built | Low | Yes |
| Item (saddle) | recipe | Saddle item | wiki.gg | PalDB, Game8 | API infobox table | Not built | Low | Yes |
| Item (saddle) | workstation | Saddle item | wiki.gg | — | API infobox | Not built | Low | Yes |
| Item (saddle) | point_cost | Saddle item | wiki.gg | Game8 | API infobox | Not built | Low | Yes |
| Structure | unlock_level | Structure entity | wiki.gg | — | API infobox | Not built | Medium | Yes |
| Structure | recipe | Structure entity | wiki.gg | — | API infobox | Not built | Medium | Yes |
| Mechanic | definition | Mechanic record | wiki.gg | — | API prose | Not built | High | No |

### Parser status: all are "not built" except the manual process used for 4 Pals.

---

## Part 5 — Batch-Strategy Options

### Option A — Ad hoc (question-driven)
**Verdict: Rejected for primary acquisition.**

| Aspect | Assessment |
|--------|-----------|
| Simplicity | High — ask, find, fetch, normalize |
| Time to usefulness | Low — each question requires full cycle |
| Consistency risk | High — different normalization for each Pal |
| Repeated research cost | High — re-answering the same source questions |
| Comparison risk | High — can't compute "fastest mount at level X" if only 4 are normalized |
| Agentic Q&A suitability | Low — agent will often hit "entity not found" |

### Option B — Category batches (recommended)
**Verdict: Best fit for this project.**

| Aspect | Assessment |
|--------|-----------|
| Review size | Manageable (30-80 records per batch) |
| Source consistency | High within category (all Pal pages identical) |
| Testability | High — batch-specific retrieval tests |
| Stop between categories | Clean — categories are independent |
| Usefulness before completion | High — each batch enables new question families |

**Proposed batch order:**
1. All 111 base Pals (stats, movement, work suit, partner skill)
2. All ~80 saddles and Pal Gear items
3. All ~15 structures
4. All ~200 technologies
5. Remaining items, locations, mechanics

### Option C — Broad factual ingestion
**Verdict: Rejected for now.**

| Aspect | Assessment |
|--------|-----------|
| Record volume | ~400+ files |
| Raw capture size | ~8 MB HTML — small |
| Parser complexity | Medium — 4-5 distinct page shapes |
| Review burden | **High** — ~400 files to review |
| Failure isolation | Poor — one parser bug corrupts many records |
| Conflict volume | ~low — sources agree on most fields |
| Version risk | Medium — bulk would need re-fetch on patch |
| Validator support | Partial — validate.py exists, no field-type checking |
| Risk of low-value data | Medium — agent rarely needs all 159 Pal stats |

The review burden is the blocker. 400 files × 5 minutes each = 33 hours of review.

---

## Part 6 — Define "Get It All"

### Scope A: Minimum factual backbone (recommended)
- 111 base Pals at Level 2 with identity, elements, stats, movement, work suit, partner skill
- 80 saddle/gear items with technology level and recipe
- 15 structures with unlock level and recipe
- Mount mechanic record (exists)
- Technology index (exists)
- Total: ~210 entity records
- This is enough to answer: *What Pals exist? What stats do they have? What can they do? What unlocks at each level?*

### Scope B: Broad gameplay corpus (future)
- Adds 48 variants, active skills, drops, habitats, locations, boss data
- Adds passive skills (high uncertainty — 1.0 rework)
- Total: ~400 entity records
- This enables: *What does Pal X drop? Where do I find Pal Y? What skills does Z learn?*

### Scope C: Exhaustive source mirror (not needed)
- Attempts to preserve every PalDB internal field, every Game8 tier list, every wiki.gg template
- Maximum value of ~15 MB of data
- High maintenance, low agentic value

---

## Part 7 — Proposed Ingestion Architecture

```
Input (manifest of page titles to acquire)
  ↓
[Stage 1] Fetch wiki.gg API → raw JSON → _internal/raw/wiki-gg/{slug}.json
  ↓
[Stage 2] Parse infobox → structured YAML → _internal/normalized/wiki-gg/{slug}.yaml
  ↓
[Stage 3] Parse sections → normalized Markdown → _internal/normalized/wiki-gg/{slug}-sections.md
  ↓
[Stage 4] Validate field types + required fields → pass/fail
  ↓
[Stage 5] Compare with PalDB (selective enrichment) → conflict report
  ↓
[Stage 6] Review batch → approve/reject per record or per field group
  ↓
[Stage 7] Promote → write kb/ entity file + update indexes
  ↓
[Stage 8] Regenerate derived indexes → technology-unlocks.yaml
  ↓
[Stage 9] Run retrieval tests + Q&A evaluation
```

### Proposed artifact locations

| Artifact | Location | Format | Tracked? |
|----------|----------|--------|----------|
| Raw API responses | `_internal/raw/wiki-gg/{slug}.json` | JSON | No (large, regenerable) |
| Normalized proposals | `_internal/normalized/wiki-gg/{slug}.yaml` | YAML | No (proposals) |
| Conflict reports | `_internal/proposals/factual/{batch}/conflicts.yaml` | YAML | Yes (review artifact) |
| Canonical entity files | `kb/entities/pals/{slug}.md` | Markdown | Yes (the deliverable) |
| Item entity files | `kb/entities/items/{slug}.md` | Markdown | Yes |
| Pal index | `kb/entities/pals/_index.yaml` | YAML | Yes |
| Item index | `kb/entities/items/_index.yaml` | YAML | Yes |
| Technology index | `generated/indexes/technology-unlocks.yaml` | YAML | Yes (regenerated) |

---

## Part 8 — Raw Snapshot Policy

**Retain:**
- API JSON response — single `_internal/raw/wiki-gg/{slug}.json` per page
- Revision ID (embedded in API response) — enables change detection
- Page URL — provenance chain
- Retrieval timestamp — embedded in `meta.json` alongside
- Content hash — for change detection

**Do not retain:**
- Screenshots (not needed for text-based factual data)
- Rendered HTML separate from API JSON (the JSON contains the rendered HTML)
- Wikitext (not needed if API-parsed HTML suffices — revisit if Cargo access works)

**Retention policy:** Keep until next re-fetch. Previous snapshots may be deleted or archived. The authoritative source is the live wiki.gg page; the snapshot is a processing cache.

---

## Part 9 — Parser and Normalizer Boundaries

| Component | Responsibility | Implementation | Deterministic? | Error handling |
|-----------|---------------|----------------|---------------|----------------|
| **Source parser** | Read wiki.gg API JSON → extract infobox key-value pairs + section arrays | Python, CSS selectors (`druid-infobox .pi-data`) | ✅ Yes | Skip unrecognized sections; log parse warnings |
| **Normalizer** | Map wiki.gg field names → canonical YAML frontmatter structure | Python, field-name mapping table | ✅ Yes | Default `null` for missing fields; skip unparseable values |
| **Conflict resolver** | Compare normalized wiki.gg vs PalDB → mark contested | Python, automated comparison | ✅ Yes (detection) / ❌ No (resolution) | Flag all differences; never silently choose |
| **Promoter** | Write reviewed normalized data → canonical Markdown file | Python, YAML → Markdown template + section body | ✅ Yes (template) / ❌ No (review gate) | Fail on missing required fields |
| **Generator** | Build derived indexes from canonical frontmatter | `generate_technology_index.py` | ✅ Yes | Skip entities without technology fields |

### Deterministic vs interpretive split

**Deterministic Python (safe to automate):**
- Fetching wiki.gg API JSON
- Parsing infobox (key-value extraction with `pi-data` selectors)
- Validating field types (integer, string, array)
- Comparing wiki.gg vs PalDB values
- Generating Markdown files from templates
- Regenerating indexes

**Requires GPT/OpenCode review:**
- Field semantics (what does "Attack" mean on this Pal?)
- Source selection (wiki.gg vs PalDB for contested fields)
- Prose section authorship (overview, recommendations)
- Conflict resolution (is this a real conflict or measurement difference?)
- Version applicability (is this value current?)
- Domain-specific interpretation is capture rate meaningful for gameplay?)

---

## Part 10 — Review Model at Scale

### Risk tiers

| Tier | Fields | Source agreement | Auto-promote? | Review |
|------|--------|-----------------|---------------|--------|
| **Low** | Name, paldeck number, elements, item category, rarity | Both sources agree in all tested cases | **Yes — auto** | Spot-check 5% |
| **Medium** | Stats (HP/ATK/DEF), movement, work suit, recipe, tech level | Both sources agree for Nitewing/Vanwyrm | **Yes — auto** when sources match; flag when they differ | Diff report |
| **Higher** | Active skills (power values vary), drops (probability), passive skills | Known discrepancies (workload 300 vs 30000) | **No** — require human review | Per-field review |
| **High** | Version applicability, contested fields, runtime behavior | No single source authoritative | **No** — require human review | Individual review |

### Review workflow per batch

1. **Parse → normalize** (deterministic) → write proposal files
2. **Auto-check:** Compare wiki.gg vs PalDB; mark fields as `agree` or `contested`
3. **Generate diff report:** Show only fields that changed from previous version
4. **Human reviews:** Per-field group review of contested values (not every value)
5. **Batch summary:** One-page summary showing entity count, field count, conflict count, auto-promoted count, flagged count
6. **Promote:** Write approved entities to `kb/` in one coordinated batch

This reduces review from "read every field of 210 files" to "review ~50-80 contested fields across a batch."

---

## Part 11 — Validation Requirements

### Current validator coverage (`scripts/validate.py`)
| Check | Status |
|-------|--------|
| Publisher frontmatter | ✅ |
| Document frontmatter | ✅ |
| KB file frontmatter | ✅ |
| Duplicate IDs | ✅ |
| Source-document references | ✅ |
| Confidence tags | ✅ |
| Claim status tags | ✅ |
| Internal link integrity | ✅ |
| Section type prefixes | ✅ |
| Game version tags | ✅ |

### Missing validation (needed for bulk ingestion)
| Check | Needed for | Implementation |
|-------|-----------|----------------|
| Field-type validation | Ensure stats are integers, arrays have correct shape | Add to `validate.py` |
| Relationship resolution | Ensure `required_item_id` resolves to an indexed entity | New check |
| Recipe ingredient resolution | Ensure recipe items are referenced correctly | New check |
| Canonical ownership verification | Ensure no duplicated values in topics | New check |
| Technology-index integrity | Ensure every saddle entity has an index entry | Already in generator |
| Q&A regression | Re-run `run_evaluation.py` | Manual step |
| PalDB conflict detection | Compare parsed wiki.gg fields against PalDB | New script |

---

## Part 12 — Cost and Operational Assessment

### Scope A: Minimum factual backbone (~210 entities)

| Resource | Estimate | Basis |
|----------|----------|-------|
| wiki.gg API calls | ~220 | 111 Pal + 80 items + 15 structures + 15 mechanics/tech |
| API runtime | ~5 minutes | 220 calls × 1.5s avg (conservative pacing) |
| Raw data size | ~5-8 MB | API JSON responses |
| Normalized YAML | ~3-5 MB | Parsed proposals |
| Canonical Markdown | ~2-4 MB | ~210 files |
| **Parser development** | **~300-500 lines** | One generic wiki.gg page parser + per-type normalizer |
| **Review time** | **~60-90 minutes** | Spot-check 5% of auto-promoted + all contested fields |
| Failure rate (worst case) | ~5-10% | Pages with unusual templates, missing sections |
| Rate limiting | Conservative 1 req/s | No observed rate-limiting during testing; safe default |

### Key judgment: The review burden is manageable (~1-2 hours for 210 entities) because auto-promotion handles low-risk fields and medium-risk fields where sources agree.

---

## Part 13 — Next-Slice Recommendation

### Candidate comparison

| Slice | New relationships | Mechanic novelty | Recipe deps | Computed value | Source availability | Schema pressure | Rating |
|-------|-------------------|-----------------|-------------|----------------|-------------------|-----------------|--------|
| **Breeding** | Pal ↔ egg, Pal ↔ Pal (combos) | Inheritance, egg types | Cake (item) | "What Pal breeds X?" "What egg type?" | wiki.gg Breeding page, PalDB, YouTube | **High** — new entity relationships not yet modeled | ⭐⭐ |
| **Cake production** | Item ↔ recipe, item ↔ workstation | Production chain | Multiple items | "How do I make cake?" "What ingredients?" | wiki.gg Cake + ingredient pages, Game8 | Medium — recipe model exists but unpopulated | ⭐⭐⭐ |
| **Base building** | Structure ↔ technology, structure ↔ materials | Base limits, Pal assignment | Structures | "What can I build at level X?" | wiki.gg Base building, Structure pages | Medium — structure index empty | ⭐⭐ |
| **Work Suitability** | Pal ↔ work type (many-to-many) | Work mechanics | Structures | "Best Pal for task X?" | wiki.gg Work Suitability page, PalDB | Medium — existing schema supports | ⭐⭐⭐⭐ |

### Recommended: Work Suitability

**Reasoning:**
1. Structurally simplest — no new entity types needed. The `work_suitability` frontmatter array already exists.
2. Cross-Pal queries are naturally computed: "which Pals have Mining Lv 3?" filters an array across 111 records.
3. Source availability is excellent — wiki.gg Work Suitability page lists all 12 types; every Pal page has work suitability in the infobox.
4. Directly useful for advice integration — YouTube creators frequently recommend Pals "for base work."
5. Schema already supports it — no new fields needed.

**Not choosing Breeding yet** because it requires the most new schema work (breeding combination model, egg types, passive inheritance). That schema design should be informed by actual source inspection.

**Not choosing Cake Production yet** because it depends on Breeding as its primary use case.

---

## Part 14 — Decision Report

### 1. Recommended strategy
**Option B — Category batches, starting with Scope A (minimum factual backbone).**

### 2. Selected corpus scope
**Scope A — Minimum factual backbone.** 111 base Pals (identity, stats, movement, work suit, partner skill) + all saddle items (technology level, recipe) + all structures (unlock level, recipe). Parser development and batch review before expanding to variants, active skills, drops, and habitats.

### 3. Source-by-source acquisition workflow
- **wiki.gg:** MediaWiki API → raw JSON → infobox parser → normalizer → proposal → review → promote
- **PalDB:** Selective browser enrichment of internal codes and contested fields — only after wiki.gg pass
- **Official:** Patch notes registered manually; not part of bulk pass
- **Game8:** Deferred (not needed for Scope A)
- **YouTube:** Separate advice pipeline (existing)
- **Reddit:** Deferred

### 4. Field acquisition matrix (see Part 4)

### 5. Raw snapshot policy (see Part 8)

### 6. Proposal and review workflow (see Part 10)

### 7. Validation gates (see Part 11)

### 8. Estimated operation size and cost
~220 wiki.gg API calls, ~5 minutes runtime, ~5-8 MB raw data, ~1-2 hours review. Entirely feasible in one or two OpenCode sessions.

### 9. Recommended next vertical slice
**Work Suitability** — cross-Pal queries, no new schema, directly useful for advice.

### 10. Should broad factual acquisition begin now?
**Yes, for Scope A (minimum factual backbone), subject to:**
1. Approve this plan.
2. Build the wiki.gg infobox parser script.
3. Run a 10-Pal pilot to validate parser accuracy.
4. Run batch review.
5. Scale to all 111 base Pals.

**Do not begin Scope B (broad gameplay corpus) until Scope A is complete and validated.**

### 11. Exact first implementation task
**Task: "Build wiki.gg infobox parser and run 10-Pal pilot"**

Scope:
1. Create `scripts/fetch_wiki_entity.py` that:
   - Takes a wiki.gg page title
   - Calls `api.php?action=parse` (reuses existing approach)
   - Saves raw JSON to `_internal/raw/wiki-gg/{slug}.json`
   - Parses rendered HTML infobox using `druid-infobox` CSS classes
   - Extracts: stats, movement, work_suitability, partner_skill, paldeck_number, elements, sell_price, size
   - Writes normalized YAML to `_internal/normalized/wiki-gg/{slug}.yaml`
2. Test on 10 Pals covering: single-element, dual-element, worker, mount, flying
3. Validate extracted values against the 4 existing manual records (Nitewing, Vanwyrm, Beakon, Ragnahawk)
4. Report parser accuracy: which fields parsed correctly, which needed manual correction
5. Do not write to `kb/` — proposals only

### 12. Stop conditions
- Parser accuracy < 90% on 10-Pal pilot → stop and redesign
- > 20% of fields contested within wiki.gg alone (not cross-source) → stop and investigate template variance
- Review burden exceeds 2 hours for a single batch → split batch further
- Any schema gap discovered that requires new fields → stop and design before proceeding
