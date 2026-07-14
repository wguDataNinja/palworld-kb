# Palworld KB — Current State Report

Date: 2026-07-11
Purpose: An accurate description of the actual repository state, not an aspirational design.

---

## A. Project Goal

Build a lightweight local Markdown knowledge base that an AI agent can search during Palworld gameplay to answer questions about game terms, mechanics, progression, Pals, items, locations, procedures, and practical recommendations — while preserving enough source and version information to flag uncertainty or outdated advice.

The KB sources information from:

- Current website and wiki facts
- A game glossary and entity index
- Selected YouTube guidance (planned)
- Selected Reddit discoveries, advice, bug reports, and community testing (planned)
- Source and version awareness
- Distinctions between fact, procedure, recommendation, anecdote, and uncertainty

---

## B. What Is Complete

### Canonical KB files

| Category | Count | Status |
|----------|-------|--------|
| Topic files (`kb/topics/`) | 2 | Populated but unverified. `flying-mounts.md`, `cake-production.md`. |
| Mechanic files (`kb/mechanics/`) | 2 | 1 populated but unverified (`breeding.md`), 1 placeholder (`glossary.md`). |
| Progression files (`kb/progression/`) | 1 | Populated but unverified (`base-building.md`). |
| Pal entity files (`kb/entities/pals/`) | 4 | Populated but unverified (`nitewing.md`, `vanwyrm.md`, `beakon.md`, `ragnahawk.md`). All record_depth 2. |
| Item entity files (`kb/entities/items/`) | 2 | Populated but unverified (`cake.md`, `palbox.md`). Both record_depth 2. |
| Structure entity files (`kb/entities/structures/`) | 0 | Structural only — index exists, no entries. |
| Location entity files (`kb/entities/locations/`) | 0 | Placeholder README only. |
| Troubleshooting files (`kb/troubleshooting/`) | 0 | Placeholder README only. |
| Version files (`kb/versions/`) | 0 | Placeholder README only. |

**All 11 Markdown files have `status: needs-verification` and `confidence: unverified`. Every factual is unconfirmed. No last_verified dates are set.**

### Pal index

`kb/entities/pals/_index.yaml` contains **159 Level 1 index entries** (111 base species + 48 variants). Each entry has:

- ID, title, elements, paldeck_number, game_version (unknown), status (needs-verification), confidence (unverified), source_ids, path (null), record_depth (1), tags.

No Markdown files exist for 155 of these 159 entries. They are discoverable by name but have zero factual content beyond their element and Paldeck number.

**Four Pals (nitewing, vanwyrm, beakon, ragnahawk) have both an index entry and a Level 2 Markdown file.** Those files contain prose overviews, saddle unlock claims, and recommendations — all unverified.

### Source publishers

`sources/publishers/` — **15 publisher records**. Complete for the initial set: Pocketpair, Steam, wiki.gg, Game8, Polygon, GameSpot, Dot Esports, Pro Game Guides, Gameranx, Deltia's Gaming, r/Palworld, Wikily, PalDB, HostedGG, The Pal Professor. Each has frontmatter with ID, title, URL, publisher_type, and confidence. No publisher discovered since initial seeding.

### Source documents

`sources/documents/` — **17 document records**. 15 per-Pal wiki.gg documents from the initial vertical slice, plus 2 dataset-level documents (wiki.gg Palpedia, PalDB Pals list). All are correct in format. The 15 per-Pal documents were created during initial scaffolding and should be reviewed: they reference individual wiki pages that may or may not have been consulted for claims.

### Indexes

| Index file | Status |
|------------|--------|
| `kb/entities/_index.yaml` | Partial — 6 Level 2 entries (4 pals, 2 items) |
| `kb/entities/pals/_index.yaml` | Complete — 159 Level 1 entries |
| `kb/topics/_index.yaml` | Complete — 2 entries |
| `kb/mechanics/_index.yaml` | Complete — 2 entries |
| `kb/progression/_index.yaml` | Complete — 1 entry |
| `kb/structures/_index.yaml` | Structural — empty list |
| `kb/troubleshooting/_index.yaml` | Structural — empty list |
| `kb/versions/_index.yaml` | Structural — empty list |
| `index.md` (root) | Outdated — covers only existing Level 2 files, not the 159 Pal index entries |

### Templates

`templates/` — **6 Mustache-style templates**: `topic.md`, `entity.md`, `publisher.md`, `document.md`, `inbox.md`, `version.md`. All include placeholders for inline metadata tags (`{source}`, `{confidence}`, `{claim_status}`, `{verification_method}`). Entity template supports conditional Pal-specific fields.

### Schemas

`schemas/` — **3 files**: `canonical.schema.yaml` (all frontmatter fields + inline tag values), `publisher.schema.csv`, `document.schema.csv`. The canonical schema documents 20+ frontmatter fields and 5 per-section tag types.

### Validation

`scripts/validate.py` — **13 checks** across 43 files (11 KB, 15 publisher, 17 document). Checks: publisher records, document records, KB frontmatter, index path validation, duplicate IDs, KB source references, confidence tags, superseded_by resolution, claim_status tags, verification_method tags, internal links, section type prefixes, game version tags.

**All 13 checks pass on 43 files.**

### Reports

| Report | Location | Status |
|--------|----------|--------|
| Coverage and organization | `agent-reports/coverage-and-organization.md` | Approved. Proposes 8-phase expansion with 3 record depths. |
| Pal index ingestion | `agent-reports/ingestion/web/pal-index-ingestion-report.md` | Implementation complete (159 entries). Documents sourcing methodology and discrepancies. |
| YouTube video triage | `agent-reports/ingestion/youtube/video-triage-report.md` | Complete. 61 videos classified, 6 recommended for first transcript batch. |

### Logs

`logs/agent-log.md` — **6 entries** covering all sessions from repository creation through YouTube triage.

---

## C. What Is Not Complete

| Area | Status |
|------|--------|
| Complete current Pal index | **Entry-level complete (159 entries), but no factual content** for 155/159 Pals |
| Game terminology glossary | Placeholder only (`glossary.md`). No terms defined. |
| Item coverage | 2 items, ~40-60 needed |
| Structure coverage | 0 structures, ~20-30 needed |
| Technology coverage | 0 records |
| Location coverage | 0 records |
| Verified Version 1.0 facts | **Zero.** All 11 Markdown files are `status: needs-verification`, `confidence: unverified`. |
| YouTube transcript ingestion | Not started. 61-video triage complete, 6-video batch recommended. |
| Reddit post/comment ingestion | Not started. No Reddit data collected. |
| Prompt-based LLM extraction | No extraction prompts written. |
| Canonical normalization of advice | No advice content normalized. |
| Q&A evaluation | No test questions defined. |

**The KB has broad but shallow discoverability (159 names in the index). It has almost no depth.** The 11 Markdown files with prose contain useful structure but zero verified facts.

---

## D. Current Source State

| Source category | Publisher record? | Document record? | Discovery artifact? | Transcript? | Normalized claims? |
|----------------|-----------------|-----------------|------------------|------------|-------------------|
| Official (Pocketpair) | Yes | 0 | No | N/A | 0 |
| wiki.gg | Yes | 17 | No | N/A | All unverified |
| PalDB (database) | Yes | 1 | No | N/A | Index-level only |
| Written guides (Game8, PGG, etc.) | Yes (7) | 0 | No | N/A | 0 |
| YouTube | Yes (2) | 0 | 1 search JSON | 0 | 0 |
| Reddit | Yes | 0 | No | N/A | 0 |
| Direct testing | Not registered | 0 | No | N/A | 0 |

15 publisher records exist. 17 document records exist. Only 1 discovery artifact exists (YouTube search results). No transcripts, no extracted claims, no verified claims.

---

## E. Current YouTube State

**Discovery artifact**: One broad `palworld` search-results JSON was supplied and saved to `data/discovery/youtube/2026-07-11_palworld-search-results.json`. It contained 61 visible videos.

**Triage**: All 61 videos were classified in `agent-reports/ingestion/youtube/video-triage-report.md`. Classification breakdown: 12 high-priority, 13 medium, 36 skip/low. 16 entertainment videos skipped entirely. 7 older guides flagged for version verification.

**First batch recommended**: 6 videos (~2 hours total), all Version 1.0-explicit, covering breeding, new Pals, passive skills, base rework, and work suitability.

**No transcript fetches have begun.** Transcript fetching is deliberately not started until targeted discovery and channel-level searches are reviewed.

**Working hypothesis**: Specialized Palworld channels with multiple focused videos may provide more value than selecting isolated videos from broad search results. Channel-level review should precede transcript fetching.

**Next discovery strategy**:
1. Review additional targeted search-result JSON files (supplied manually).
2. Identify high-value channels.
3. Run channel-focused searches.
4. Score videos for topic coverage, current-version relevance, specialization, demonstration quality, and transcript yield.
5. Build an approximately 100-video candidate set (planning target, not rigid quota).
6. Divide into transcript-fetch priority tiers.
7. Start with a small batch and inspect transcript and extraction quality before committing to the full set.

---

## F. Proposed YouTube Processing Sequence

```
search-result JSON
    ↓
channel and video discovery records
    ↓
video triage and scoring
    ↓
selected-video manifest
    ↓
slow/fetches/min transcript fetch (yt-video-analysis workflow, adapted from reckless_ben)
    ↓
transcript quality review
    ↓
prompt-based LLM extraction
    ↓
reviewed advice/procedure records
    ↓
canonical KB integration
```

The final canonical YouTube-derived KB format should not be frozen until initial transcript and LLM-extraction results have been reviewed.

Provisional extracted units (subject to revision after first sample):

- Recommendations
- Procedures
- Claimed facts
- Comparisons
- Warnings
- Version notes
- Demonstrated behavior
- Timestamps
- Criteria behind advice

---

## G. Current Reddit State

**No Reddit data has been collected.** A taxonomy has been produced from an initial r/Palworld feed snapshot (referenced in an earlier session but not saved as a discovery artifact).

**No broad Reddit comment fetching has begun.**

**Collection target**: approximately 1,000 recent posts from r/Palworld and any other relevant subreddits discovered during research.

**Constraint**: Post retrieval and comment retrieval are separate stages. Most posts will not receive a comment fetch. Relevant posts will receive at most one PRAW comment-tree page fetch per post unless a later report justifies an exception. Reddit API access should remain minimal, deliberate, and slow.

**Next Reddit sequence**:
1. Identify relevant Palworld subreddits.
2. Collect approximately 1,000 recent post records with metadata and post bodies where available.
3. Classify posts by topic, intent, knowledge value, version relevance, and likely comment value.
4. Select only posts where comments are likely to add reproduction details, corrections, methods, evidence, or useful advice.
5. Fetch one page of the comment tree per selected post using the existing PRAW method.
6. Review the resulting data before finalizing the Reddit LLM extraction and canonical KB format.

---

## H. Proposed Reddit Processing Sequence

```
recent post metadata/body collection
    ↓
post taxonomy and scoring
    ↓
relevant-post selection
    ↓
one slow PRAW comment fetch per selected post
    ↓
comment-tree quality review
    ↓
prompt-based LLM extraction
    ↓
evidence classification
    ↓
canonical KB integration
```

Final Reddit normalization should be decided after inspecting actual post and comment data.

Provisional extracted units:

- Bug reports
- Workarounds
- Reproducible tests
- Procedures
- Recommendations
- Community consensus
- Anecdotes
- Open questions
- Contradictions
- Current-patch observations

---

## I. Web, Wiki, and Factual Baseline

The website, official, wiki, and structured-database layer should establish:

- Canonical Pal names (159 entries in index — complete)
- Game terminology (placeholder only)
- Glossary definitions (placeholder only)
- Entity relationships (sparse — `related` field on 10 files only)
- Current recipes (0 verified)
- Unlocks (0 verified)
- Structures (0 entries)
- Mechanics (1 file, unverified)
- Version changes (0 records)

**What has actually been ingested**:
- 159 Pal names and elements (from wiki.gg Palpedia, unverified)
- 4 Pal Markdown files with unverified prose
- 2 item Markdown files with unverified claims
- 1 mechanic Markdown file with unverified breeding claims
- 1 progression Markdown file with unverified base-building claims
- 2 topic Markdown files with unverified summaries and recommendations

**What is only planned**:
- Every verified factual value
- Every recipe, unlock level, structure, location, and technology
- The complete game glossary

---

## J. Integration Strategy

Layered knowledge model:

```
Official/wiki/structured facts
        ↓
Canonical glossary and entities
        ↓
Written-guide and YouTube procedures/recommendations
        ↓
Reddit discoveries, testing, bugs, and community advice
        ↓
Version-aware normalized KB
        ↓
Gameplay Q&A
```

YouTube and Reddit content should reference canonical terms instead of creating competing names and duplicate factual records. A YouTube guide that mentions "Vanwyrm" should link to `PW-ENT-PAL-vanwyrm` rather than embedding duplicate Vanwyrm facts.

---

## K. Q&A Readiness Criteria

The KB is broadly useful when:

1. Most encountered Pal and game terms resolve to canonical records (currently: names resolve, but content does not exist for 155/159 Pals).
2. Current Version 1.0 factual values are available for common gameplay questions (currently: zero).
3. Recommendations are clearly separated from facts (structural support exists, but no verified facts exist to contrast with).
4. YouTube procedures and advice retain timestamps and source records (no transcripts ingested yet).
5. Reddit claims retain post/comment provenance and evidence classification (no Reddit data collected yet).
6. Conflicting or uncertain claims remain visible (structural support exists in confidence and claim_status tags).
7. Agents can answer common questions from canonical files without repeatedly searching raw transcripts or comment trees (currently: no).
8. A representative gameplay-question test set passes (no test set defined).

**Current readiness**: Structural foundation is sound. Retrieval from indexes works. But almost no factual content exists. The KB is ready for content ingestion, not for gameplay Q&A.

---

## L. Immediate Next Steps

1. **Finish the verified factual taxonomy and complete Pal-name index.** (Complete — the Pal index is at Level 1. No further indexing needed until enrichment begins.)

2. **Ingest the next few manually supplied targeted YouTube search-result JSON files.** Await delivery of targeted search results for: flying mounts, base building, breeding, cake production, work suitability, passive skills.

3. **Produce a channel-level YouTube discovery and selection report.** After reviewing targeted search results, identify high-value channels and score video candidates before any transcript fetch.

4. **Gather the recent Reddit post dataset without fetching comments.** Collect approximately 1,000 recent r/Palworld post records. Classify by topic. Select candidates for comment fetching. Do not fetch comments during this phase.

5. **Review actual YouTube transcript samples and Reddit post data before freezing their final extraction formats.** Do not commit to a specific LLM extraction prompt or canonical KB format for YouTube or Reddit content until real samples have been inspected.
