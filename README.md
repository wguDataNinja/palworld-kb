# Palworld Knowledge Base

Current implementation sequencing and the STS integration boundary are defined
in [`docs/IMPLEMENTATION_ROADMAP_2026-07-24.md`](docs/IMPLEMENTATION_ROADMAP_2026-07-24.md)
and `../sts-workbench/docs/CROSS_REPOSITORY_CONTRACT.md`. The knowledge-flow
specification remains the canonical knowledge architecture authority.

A lightweight local Markdown knowledge base for Palworld gameplay information. Designed to be searched by AI agents during gameplay sessions.

See `docs/IMPLEMENTATION_ROADMAP_2026-07-24.md` for the current execution plan.

## Acquisition Handoff

The complete canonical Pal-name index has been acquired from wiki.gg and normalized into structured proposals.

**Location:**
- Machine-readable Pal list: `kb/entities/pals/_index.yaml` (159 entries)
- Full wiki.gg acquisition proposals: `_internal/proposals/factual/wiki-gg-pal-all/` (115 base Pal proposals)
- Acquisition report: `agent-reports/implementation/wiki-gg-pal-full-acquisition.md`

**Transcript entity matching:**
- Matching should use case-insensitive canonical-name lookup against the Pal index.
- No fuzzy matching is needed for the current transcript corpus (94% exact-match rate).
- Spelling aliases are evidence aids, not new canonical identities.
- Proposed transcript aliases: `_internal/proposals/aliases/pal-transcript-aliases.yaml`

---

## Repository Structure

- **`_inbox/`** — Raw, unprocessed, or partially reviewed material. Subdirectories:
  - `discovered/` — Newly found information, not yet categorized
  - `extracted/` — Partially processed notes from sources
- **`kb/`** — Canonical agent-facing knowledge. Reviewed and organized:
  - `topics/` — Broad gameplay topics (flying mounts, cake production)
  - `mechanics/` — Specific game mechanics (breeding, base building)
  - `progression/` — Progression guides and unlock paths
  - `entities/pals/` — Pal index (Level 1) and individual Pal data files (Level 2+)
  - `entities/items/` — Item data files
  - `entities/structures/` — Structure data files (buildable items like workstations and buildings)
  - `entities/locations/` — Location data files
  - `troubleshooting/` — Common issues and solutions
  - `versions/` — Version-specific change records
- **`sources/`** — Source provenance records:
  - `publishers/` — Publisher/channel records
  - `documents/` — Individual page, video, or document records
- **`schemas/`** — Frontmatter and field definitions
- **`templates/`** — Mustache-style Markdown templates for new files
- **`agent-reports/`** — Completed agent findings, state reports, ingestion records, and project decisions
- **`data/`** — Raw discovery and research artifacts (YouTube search results, etc.)
- **`palworld_kb/`** — Python package: CLI, acquisition, retrieval, advice, evidence, aliases
- **`scripts/`** — Utility and validation scripts (wiki.gg fetcher, evaluation runner, index generator)
- **`tests/`** — Test suite (280 tests across entities, retrieval, advice, acquisition, security)
- **`evals/`** — Q&A evaluation questions and results
- **`generated/`** — Derived indexes (technology unlocks, regenerated from canonical records)
- **`_internal/proposals/`** — Pre-canonical proposal records (factual acquisition, transcript aliases, advice studies)
- **`prompts/`** — Reusable agent task prompts and instructions

## Canonical vs Evidence

- **`kb/`** files are reviewed canonical knowledge. Agents should prefer these.
- **`_inbox/`** files are unprocessed drafts. Agents should search these only when canonical coverage is missing.
- **`_internal/proposals/`** contains pre-canonical proposals (factual acquisition, advice studies, aliases). These are not authoritative but represent the most current un-reviewed data.
- Every canonical file uses `{source: <source_id>}` tags per section to attribute claims.
- Source IDs reference records in `sources/publishers/`.

## Source Citation

Inline citation format: `{source: <doc-id>}` after a claim or section. Document IDs reference records in `sources/documents/`, which in turn link to publisher records in `sources/publishers/`.

Optional annotations:
- `{confidence: <value>}` — Per-section confidence (overrides file-level if present)
- `{game_version: <version>}` — Version-specific claim
- Section headings prefixed with type: `## Fact:`, `## Procedure:`, `## Recommendation:`, `## Anecdote:`, `## Open Question:`

### Provenance chain

```
Publisher (sources/publishers/)
    ↓
Document (sources/documents/) — specific page, video, or post
    ↓
KB claim (kb/) — inline {source: doc-id} tag
```

## Version Annotations

- `game_version` in frontmatter: the documented game version
- Per-section `{game_version: x.y.z}` for version-specific statements
- `superseded_by` frontmatter field links to newer entries when information is outdated
- `status: superseded` marks replaced content

## Per-Section Inline Tags

Every claim section should include these inline tags:

| Tag | Purpose | Example |
|-----|---------|---------|
| `{source: <doc-id>}` | Document supporting the claim | `{source: doc-wiki-gg-vanwyrm}` |
| `{confidence: <value>}` | Confidence in this claim | `{confidence: cross_referenced}` |
| `{game_version: x.y.z}` | Version this claim applies to | `{game_version: 0.3.4}` |
| `{claim_status: <value>}` | Lifecycle status of the claim | `{claim_status: active}` |
| `{verification_method: [...]}` | How the claim was verified | `{verification_method: [wiki]}` |

## Confidence Values

| Value | Meaning |
|-------|---------|
| `unverified` | Not yet checked against sources |
| `source_confirmed` | Confirmed from a single source |
| `cross_referenced` | Matches multiple independent sources |
| `contested` | Conflicting information exists |

## Claim Status Values

| Value | Meaning |
|-------|---------|
| `active` | Currently applicable (default) |
| `superseded` | Replaced by a newer claim |
| `deprecated` | No longer applicable, no replacement needed |
| `experimental` | Tentative, may change |
| `disputed` | Conflicting evidence, not resolved |

## Verification Methods

| Method | Meaning |
|--------|---------|
| `official` | Patch notes or developer statement |
| `wiki` | Community wiki (wiki.gg etc.) |
| `direct-test` | Personally tested in-game |
| `community-testing` | Reproduced by multiple community members |
| `reddit-consensus` | Broad agreement on r/Palworld |
| `youtube-guide` | Documented in a YouTube guide |
| `inferred` | Reasonable inference from known mechanics |

## Record Depth

| Value | Meaning |
|-------|---------|
| 1 | Indexed stub. Listed in `_index.yaml` with `path: null`. No Markdown file. Supports name-based retrieval. |
| 2 | Factual record. Has a Markdown file with structured facts, source attribution, and inline metadata. |
| 3 | Enriched record. Adds procedures, recommendations, comparisons, multi-source synthesis. |

## Status Values

| Value | Meaning |
|-------|---------|
| `current` | Accurate for the specified game version |
| `partially-current` | Some information may be outdated |
| `version-unknown` | Game version not recorded |
| `superseded` | Replaced by a newer entry |
| `historical` | Permanently outdated, kept for reference |
| `needs-verification` | Not yet reviewed against sources |

## Fact vs Recommendation vs Anecdote

- **Fact** (`## Fact:`): Verifiable gameplay claim with source attribution
- **Procedure** (`## Procedure:`): Step-by-step instructions
- **Recommendation** (`## Recommendation:`): Advice based on specific criteria, must state criteria
- **Anecdote** (`## Anecdote:`): Personal observation or community report, not written as fact
- **Open Question** (`## Open Question:`): Unresolved or unknown aspect

## Agent Search Instructions

1. Search `kb/` first using full-text Markdown search
2. Prefer current-version information
3. Distinguish facts, procedures, recommendations, anecdotes, and open questions
4. Give the practical gameplay answer first
5. Mention uncertainty when version or evidence is unclear
6. Cite source IDs for disputed, specific, or version-sensitive claims
7. Surface conflicts rather than silently resolving them
8. Search `_inbox/` only when canonical coverage is missing
9. Do not treat one Reddit comment as definitive evidence
10. Do not invent missing game values

## Aliases Policy

Aliases must be supported alternate names, abbreviations, former names, spelling variants, or consistently observed community shorthand. Do not invent descriptive aliases such as "wool pal" or "early-game pal."

Use `tags` for descriptive concepts. Empty `aliases` arrays are allowed.

## Adding New Knowledge

### wiki.gg factual data (deterministic pipeline)

1. Run `scripts/fetch_wiki_entity.py <page-title>` — fetches, parses, and generates a proposal
2. Review the proposal at `_internal/proposals/factual/wiki-gg-pal-all/{slug}.yaml`
3. Promote to canonical `kb/` record after review
4. Regenerate indexes with `scripts/generate_technology_index.py`

### Manual knowledge

1. Create a draft in `_inbox/discovered/` with whatever detail is available
2. Add per-section `{source: <doc-id>}` tags and `{confidence: <value>}` tags
3. Ensure referenced document records exist in `sources/documents/`
4. When reviewed: add frontmatter, move to appropriate `kb/` directory, set `record_depth`

### Acquisition is complete for base Pals

The 115 base Pal wiki.gg acquisition is **complete and should not be repeated**. New factual work should focus on proposal review and canonical promotion, not re-acquisition.

## Superseding Outdated Knowledge

1. Set `status: superseded` on the old file
2. Set `superseded_by: <new-file-id>` to reference the replacement
3. Create the new file with `status: current`
4. Old files remain in git history for reference

## Patterns Reused from Reference Repositories

This KB adapts patterns from two prior projects:
- **SJC_intel**: YAML frontmatter, ID conventions, source citation blocks, `superseded_by` versioning, tracked entity pattern
- **reckless_ben**: Mustache Markdown templates, CSV field schemas, pre-canonical vs canonical separation (`_inbox/` vs `kb/`), simplified confidence handling

---

## Source Acquisition Philosophy

This KB uses **bounded acquisition** rather than broad crawling. Source material is acquired to support specific question families, not for general game coverage.

### Principles

- **Curated sources, not crawled corpora.** Every source is selected for its relevance to a defined question family. No broad web crawling, no generic ingestion pipelines.
- **Question-driven acquisition.** Source material is collected to answer specific question families (see Vertical Slices below), not to archive the entire game's internet presence.
- **Source-specific strategies.** Wiki.gg pages are fetched and extracted differently from YouTube transcripts, which differ from Reddit posts. One acquisition method does not serve all source types.
- **Provenance from the beginning.** Every acquired source records publisher, document ID, fetch date, and locator metadata at acquisition time — not retrofitted later.
- **Reuse proven methods.** Existing acquisition workflows from sibling projects (traderie PRAW pipeline for Reddit, reckless_ben transcript workflow for YouTube) are preferred over building new infrastructure.
- **No giant generic pipeline.** Palworld does not need an IdleHacking-style detector registry or broad Discord capture system. Bounded questions, explicit queries, and curated source lists replace general classification.
- **Acquire only what supports V1.** The first corpus targets approximately: canonical entity data, selected wiki pages, fewer than 100 YouTube transcripts, a few hundred curated Reddit posts, and 20–30 glossary terms. This is not a commitment to universal coverage.

### Source-type roles

The authoritative source authority model is in `docs/knowledge-flow-specification.md` §2.

| Source type | Owns | Acquisition method |
|---|---|---|
| Official / patch notes | Version baseline, authoritative values | Manual URL registration, fetch, extract |
| wiki.gg | Primary player-facing factual backbone | MediaWiki API (no browser) |
| PalDB | Structured numeric supplement, internal codes | Hermes browser (JS-rendered) |
| Written guides | Procedures, recommendations | Curated URL list, extract |
| YouTube | Recommendations, procedures, comparisons, warnings, heuristics | Repo-local metadata + transcript client with provenance |
| Reddit | Community observations, bugs, workarounds, contested recommendations | PRAW-based post/comment fetch (deferred beyond MVP) |
| Direct testing | Verified factual ground truth | Manual entry after in-game verification |

### YouTube acquisition subsystem

Palworld KB now owns a repo-local YouTube acquisition stack under `palworld_kb/acquisition/youtube/`. It does not depend at runtime on a sibling `yt-video-analysis` checkout.

Credentials stay local:

- commit `.env.example`
- keep `.env`, `.env.local`, `credentials.json`, `tokens.json`, and `client_secret*.json` out of Git
- load a local key from `YOUTUBE_API_KEY`, `YT_API_KEY`, or `YT_API_CONFIG_PATH`

Quickstart:

1. Clone `palworld-kb`
2. `uv sync`
3. `cp .env.example .env`
4. Populate your local YouTube credentials
5. Run `uv run palworld-kb youtube health`
6. Fetch metadata or a transcript with `uv run palworld-kb youtube fetch <video-id>`
7. Validate the artifact with `uv run python scripts/sources/youtube/validate_transcript.py <video-id> --data-dir <output-dir>`

Supported commands:

- `uv run palworld-kb youtube health`
- `uv run palworld-kb youtube metadata <video-id>`
- `uv run palworld-kb youtube transcript <video-id>`
- `uv run palworld-kb youtube fetch <video-id>`

Output artifacts:

- `metadata_raw.json`
- `metadata.json`
- `raw.json`
- `normalized.json`
- `provenance.json`
- `_fetch_summary.json`

Git ignores repo-local transcript dumps under `data/raw/youtube/transcripts/` by default. Use compact sanitized fixtures under `tests/fixtures/youtube/transcripts/` for deterministic tests.

### What this philosophy excludes

- General web crawling
- Broad unbounded subreddit ingestion
- Automatic classifier-based content discovery
- Discord or live-chat capture
- Large-scale LLM extraction without human review

---

## Vertical Slice Philosophy

V1 knowledge is organized around **vertical slices** — complete end-to-end question families — rather than broad horizontal coverage of the entire game.

### What a vertical slice includes

For each selected question family, the KB acquires and verifies:

- **Entities** — the Pals, items, structures, locations, or technologies involved
- **Canonical facts** — verified values with source citations and locators
- **Community evidence** — relevant Reddit posts and YouTube transcripts
- **Citations** — document-level provenance with locators for the supporting region
- **Artifacts** — source pages, transcript segments, and records that the evidence viewer can display
- **Progression context** — unlock levels, prerequisites, and version applicability
- **Version context** — which game version each claim applies to

### Reference: Flying Mounts

Flying Mounts is the primary reference slice. It covers approximately:

- **Entities:** Nitewing, Vanwyrm, Beakon, Ragnahawk (4 Pal files)
- **Canonical facts:** Saddle unlock levels, crafting requirements, element types, Partner Skills, mount roles
- **Community evidence:** Mount-ranking Reddit posts, YouTube flying-mount guides
- **Citations:** wiki.gg document records for each Pal, Reddit post records, YouTube video records
- **Artifacts:** wiki.gg pages, YouTube transcripts with timestamps
- **Progression:** Saddle technology unlock order, level gates
- **Version context:** Version 1.0 applicability (unverified until sources are fetched)

Other V1 slices will follow the same pattern: Cake Production, Breeding, Base Building, Work Suitability, Pal Locations, and Resource Acquisition.

### Why slices, not horizontal coverage

- End-to-end validation of the evidence pipeline before scaling
- Clear stop conditions (slice is complete, not "game coverage is done")
- Prevents unbounded scope expansion into general game ingestion
- Each slice exercises different source types and evidence categories

---

## Current Reality

The KB has completed multiple domain planners and a unified progression planner.
Current operational roadmap: `docs/IMPLEMENTATION_ROADMAP_2026-07-24.md`.

### What exists

| Asset | Count | Status |
|------|------|--------|
| Pal name index | 159 entries (111 base + 48 variants) | Complete at Level 1 |
| Canonical Markdown files | 158 Pal records + 8 item records + 6 topic files + 6 mechanic/progression files | Level 2+ records for all 158 Pals, flying mounts enriched at Level 3 |
| Source publisher records | 16 publishers | Registered |
| Source document records | 180 documents | All Pal records have provenance |
| Domain planners | 5 planners | Mount conflict, breeding, base operations, combat preparation, unified progression |
| Public CLI operations | 7 operations | `palworld.cli.v1` and `palworld.evidence.v1` contracts |
| YouTube transcripts | 5 transcripts, 6 reviewed advice records | Advice integrated for Flying Mounts |
| Q&A evaluation | 23 questions, 100% pass rate | Flying Mounts slice validated |
| Repository tests | 568 tests | All passing |
| Repository validator | ALL CHECKS PASSED | Structural validation clean |

### What does not yet exist

- Promoted canonical Pal records for the 115 base Pals (proposals exist, review pending)
- Encounter evidence hardening (16 encounters are needs-verification)
- Equipment/armor/weapon canonical item records (heuristic only)
- Ground mount canonicalization
- Acquisition routes / location data
- YouTube advice expansion (§18 Step 5 of knowledge-flow spec)
- Version drift detection

---

## Knowledge Indexes

Beyond the existing directory structure, the following conceptual indexes organize the KB. Some exist partially; others are future candidates.

### Existing indexes

| Index | Location | Status |
|---|---|---|
| Pal (entity) | `kb/entities/pals/_index.yaml` | 159 entries, Level 1 |
| Topics | `kb/topics/_index.yaml` | 2 entries |
| Mechanics | `kb/mechanics/_index.yaml` | 2 entries |
| Progression | `kb/progression/_index.yaml` | 1 entry |
| Items (entity) | `kb/entities/items/` | 2 files, no index |
| Publishers | `sources/publishers/` | 15 records |
| Documents | `sources/documents/` | 17 records |

### Technology (emerging first-class index)

**Player Level is only the coarse progression axis. The Technology Tree is the operational progression system** — it determines what the player can actually build, craft, automate, equip, and ride. Technology is therefore expected to become one of the primary navigation and relationship indexes for the KB, alongside entities and mechanics.

The progression relationship is:

```
Player Level
    ↓
Technology unlocks
    ↓
Structures
    ↓
Recipes
    ↓
Capabilities
    ↓
Gameplay
```

Additional gates beyond player level:

- **Technology Points** — limit how many technologies can be unlocked at each level
- **Ancient Technology Points** — separate progression track for advanced items
- **Pal ownership** — some unlocks require specific Pals
- **Crafting dependencies** — structures and items require earlier technologies
- **Work Suitability** — some structures require Pals with specific work skills
- **Resource chains** — advanced recipes require materials from earlier processing steps

Technology is not designed simply as another topic. It crosscuts entities (saddle technology unlocks riding a specific Pal), structures (technology unlocks the workbench), items (technology unlocks the recipe), and progression (technology gates what the player can do at each level).

No technology records exist yet. The design is conceptual.

### Candidate future indexes

| Index | Why it matters | Current state |
|---|---|---|
| **Technology by Level** | Answer "what unlocks at level X?" and "what should I unlock next?" | Not started |
| **Technology by Capability** | Answer "how do I unlock flight?" or "what tech gives me better crafting?" | Not started |
| **Pal Equipment** | Which Pals can equip which saddles, weapons, or accessories | Not started |
| **Progression Milestones** | Key level gates, base counts, and capability unlocks | Partially in progression/ |
| **Work Suitability** | Which Pals have which work skills; what each skill enables | Not started |
| **Versions** | Per-version change records and patch summaries | Index exists, empty |
| **Glossary** | Game terminology, abbreviations, and community shorthand | Placeholder |
| **Locations** | Regions, biomes, fast-travel points, resource areas | Not started |
| **Resources** | Where to find each resource, what it is used for | Not started |

These indexes are **candidate designs**, not implementation commitments. They will be created when a question family requires them.

---

## Research Status

The repository uses explicit status labels so contributors can distinguish design stages at a glance:

| Stage | Meaning | Where recorded |
|---|---|---|
| **Research observation** | Preliminary finding from exploration; not yet a design proposal | `data/`, `agent-reports/`, research artifacts |
| **Candidate design** | A proposed approach that has not been accepted or rejected | README.md "candidate" sections, agent-reports |
| **Accepted design** | A decision that the project has adopted | README.md (core sections), schemas, AGENTS.md |
| **Implemented** | Present in the repository and passing validation | `kb/`, `sources/`, `scripts/` |

### Current design status of key topics

| Topic | Status | Notes |
|---|---|---|
| Schema and file conventions | **Accepted design** | Frozen after Session 3 |
| Source acquisition philosophy | **Accepted design** | Knowledge-flow spec §2 controls |
| Domain planners (breeding, base, combat, progression) | **Implemented** | 5 planners across all domains |
| Cross-repository contract | **Accepted design** | Defined in `../sts-workbench/docs/CROSS_REPOSITORY_CONTRACT.md` |
| Visual evidence research | **Research observation** | Documented in `docs/VISUAL_EVIDENCE_RESEARCH.md` — no architecture selected |
| LLM-driven UI composition | **Research observation** | Notes archived in `docs/archive/palworld-integration-roadmap.md` |
| YouTube acquisition method | **Implemented** | Repo-local metadata/transcript acquisition with provenance |
| Reddit / Game8 / PalDB enrichment | **Deferred** | No timeline

### Research artifacts

The following files contain research observations that informed but are not part of the accepted design:

- `agent-reports/coverage-and-organization.md` — Coverage audit and 8-phase implementation proposal
- `agent-reports/current-state.md` — Current state inventory as of 2026-07-11
- `agent-reports/ingestion/web/pal-index-ingestion-report.md` — Pal index sourcing methodology
- `agent-reports/ingestion/youtube/video-triage-report.md` — YouTube video classification and seed plan
- `data/discovery/youtube/2026-07-11_palworld-search-results.json` — Raw YouTube search results
- Cross-project design recovery notes in the local STS workbench outbox
- V1 source acquisition discovery notes in the local STS workbench outbox
- Preliminary source exploration findings in the local STS workbench

These contain time-specific inventories, counts, and observations. Do not treat them as current state without verifying against the repository.

## Validation

```bash
# Install dependencies
uv sync

# Run all tests (568 total)
uv run pytest tests/ -v

# Structural validation
uv run python scripts/validate.py

# Or with system Python and venv
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest tests/ -v
```
