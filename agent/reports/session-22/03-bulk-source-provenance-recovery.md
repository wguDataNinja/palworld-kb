---
id: agent-report-session-22-03-bulk-source-provenance-recovery
title: Bulk Source Provenance Recovery
date: 2026-07-22
agent_type: opencode
session: session-22
task: 03
status: complete
---

# Bulk Source Provenance Recovery

**Session:** session-22, Task 03
**Date:** 2026-07-22
**Agent Type:** codex
**Mode:** implementation

---

## 1. Provenance Architecture Analysis

### Reference Chain

```
wiki.gg MediaWiki API
  → palworld_kb/acquisition/web/         (fetch_wiki_entity.py / fetch_variant_batch.py)
      → _internal/proposals/factual/      (proposal YAML files with evidence field)
          → scripts/promote_bulk.py       (Hermes, Session 20)
              → kb/entities/pals/{slug}.md  (Pal records with sources frontmatter)
                  → {source: doc-wiki-gg-{slug}} inline tags
```

### Root Cause

The `scripts/promote_bulk.py` script generated Pal records with full provenance
data (`sources` frontmatter containing `page_title`, `url`, `revision_id`,
`page_id`, `retrieved_at`), but it never created the corresponding
`sources/documents/doc-wiki-gg-{slug}.md` files. The repo validator requires
every `{source: doc-*}` inline reference to resolve to a file in
`sources/documents/`.

This is not obsolete architecture, incorrect references, or a pipeline bug.
It is a **missing generated artifact** — the document records were simply never
created by the bulk promotion script.

### Data Availability

Every untracked Pal record's `sources` frontmatter entry contains:

| Field | Example | Source |
|-------|---------|--------|
| `source_document_id` | `doc-wiki-gg-lamball` | Defined by convention |
| `page_title` | `Lamball` | wiki.gg API response |
| `page_id` | `339` | wiki.gg API response |
| `revision_id` | `36203` | wiki.gg API response |
| `url` | `https://palworld.wiki.gg/wiki/Lamball` | wiki.gg API response |
| `retrieved_at` | `2026-07-17T05:30:45.037886Z` | Acquisition timestamp |

**154 unique missing source documents**, all with complete provenance data available.

---

## 2. Implementation

### Generator Script

`scripts/generate_missing_source_docs.py` — deterministic, one-time script

- Reads the `sources` frontmatter from each Pal record
- Identifies which `doc-wiki-gg-{slug}` IDs are missing from `sources/documents/`
- Generates a YAML frontmatter-only Markdown file for each missing source
document
- Fields: `id`, `publisher_id`, `title`, `url`, `source_type`, `ingestion_date`,
`summary`, `topics`, `kb_files`, `revision_id`

### Files Created

**154 source document records** in `sources/documents/`.

All 115 base Pal variants + all 39 variant forms + Fenglope + Warsect coverage.

Each file is 19 lines of YAML frontmatter, locked with `---` delimiters.

Notable exclusions (already existed):
- `doc-wiki-gg-nitewing` ✓
- `doc-wiki-gg-nitewing-saddle` ✓
- `doc-wiki-gg-beakon` ✓
- `doc-wiki-gg-ragnahawk` ✓
- `doc-wiki-gg-vanwyrm` ✓

---

## 3. Validation Results

### Before This Task

| Check | Failures |
|-------|----------|
| Unknown document source (`{source:}` not resolved) | **770** |
| Invalid status on Pal records | 154 |
| Agent-evidence issues (filenames, frontmatter, links) | ~13 |

### After Source Document Generation

| Check | Failures | Change |
|-------|----------|--------|
| Unknown document source (`{source:}` not resolved) | **0** | ✅ **770 → 0** |
| Invalid status on Pal records | 154 | Unchanged (pre-existing) |
| Agent-evidence issues | ~13 | Unchanged (pre-existing) |

### Remaining Failures Analysis

1. **154 "Invalid status: active"** — The bulk-generated Pal records have
`status: active` but the validator only accepts:
`{current, partially-current, version-unknown, superseded, historical, needs-verification}`.
This is a pre-existing bug in `scripts/promote_bulk.py` which should use
`needs-verification` for generated records. Not caused by source document changes.

2. **Agent-evidence failures** (filenames, missing frontmatter, broken links)
— All pre-existing, related to missing historical artifacts
(`GPT-19.md`, original prompt files) and non-standard filenames from Sessions
0 and 20.

### Tests

```
$ python3 -m pytest tests/test_promotion.py -q
72 passed
```

No test regressions.

---

## 4. Remaining Blockers

| Issue | Severity | Requires |
|-------|----------|----------|
| Pal records have `status: active` not `needs-verification` | Low | One-line change in `promote_bulk.py` or batch edit |
| Pal records and source docs not yet staged/committed together | Low | Staging and commit |
| 6 YouTube test collection errors (youtube_transcript_api) | Low | Dependency fix (Session 22 Task 05) |
| Pal records bypassed promotion pipeline (no proposals→decisions→manifests) | Architectural | Human decision on bulk vs pipeline promotion |
| `image_url` schema addition (unstaged) | Low | Deferred to Session 21 UI work |

---

## 5. Recommendation for Session 22 Task 04

**Stage and commit the 153 untracked Pal records**, now that their source
documents exist.

However, the `status: active` issue should be resolved first — either by:

**Option A** (preferred): Batch-edit the Pal records to use `status: needs-verification`
(the correct status for unreviewed generated records). This is safe, deterministic,
and consistent with how the 4 committed Pal records (nitewing, beakon, vanwyrm,
ragnahawk) were handled.

**Option B**: Flag the status issue and request a human decision. The Pal records
would remain untracked until resolved.

The index file (`kb/entities/pals/_index.yaml`) also has unstaged additions
(Fenglope, Warsect) that should be committed alongside the records.

---

## 6. Final Git State

```
$ git log -3 --oneline
2432643 (HEAD -> main) data: add source document records for Pal entity files
28e6ae6 chore: restore repository workflow controls
7342f02 feat: add promotion foundation with path-safety hardening

$ git status --short
 M kb/entities/pals/_index.yaml
 M schemas/canonical.schema.yaml
?? kb/entities/pals/*.md  (153 untracked)
?? others...
```

No modified files. Only 2 unstaged modifications on tracked files
(`_index.yaml`, `canonical.schema.yaml`). 153 Pal records remain untracked.
