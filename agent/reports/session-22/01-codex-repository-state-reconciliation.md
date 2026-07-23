---
id: agent-report-session-22-01-repository-state-reconciliation
title: Repository State Reconciliation
date: 2026-07-22
agent_type: codex
session: session-22
task: 01
status: complete
---

# Repository State Reconciliation — Palworld KB

**Session:** session-22, Task 01
**Date:** 2026-07-22
**Agent Type:** codex
**Mode:** recovery (no mutations to Git index, stash, or working tree)
**Objective:** Produce a verifiable, separable map of the repository's current state and a safe recovery sequence.

---

## 1. Objective and Boundaries

### Objective
Convert the current mixed, partially staged, partially stashed, and partially validated working tree into a factual, separable set of work packages with a clear recovery sequence.

### Boundaries (not done)
- No product work begun
- No stash applied or dropped
- No Git index changes
- No commits
- No file restoration or deletion
- No dependency installation or upgrade
- No roadmap rewrites
- No provenance documents fabricated
- No validation weakened

---

## 2. Starting Git and Stash State

### Branch and HEAD
```
Branch: main (also chunk/pal-coverage-inventory)
HEAD:   004e9968135aa778b3f8f7d71defe83d5ba2b25c
Parent: origin/main (no divergence)
Reflog: 5 commits behind origin, no upstream divergence
```

### Recent Commits (newest first)
| Hash | Date | Author | Message |
|------|------|--------|---------|
| `004e996` | 2026-07-18 | wguDataNinja | docs: adopt repository work journal conventions |
| `89a843d` | 2026-07-17 | wguDataNinja | docs: update agent log with closeout entry, update architecture roadmap to post-acquisition state |
| `3991fba` | 2026-07-17 | wguDataNinja | chore: repository documentation reconciliation |
| `44f2380` | 2026-07-17 | wguDataNinja | feat: complete Pal factual acquisition and verification |
| `1c8d411` | 2026-07-14 | wguDataNinja | feat: initial palworld kb publication |

### Submodule State
None configured.

### Stash State
```
1 stash entry:
  stash@{0}: On main: pre-orchestration-dirty-state
  Base commit: 004e996 (same as HEAD)
  Files: AGENTS.md, TODO.md, logs/agent-log.md, scripts/validate.py
  Nature: Session 19 workflow-remediation changes (NOT promotion code)
```

### Changed Files Summary

| Category | Count | Nature |
|----------|-------|--------|
| Staged new files | 38 | All additions (A), no modifications |
| Unstaged modifications | 9 | Working-tree changes to staged and tracked files |
| Partially staged | 6 | Staged version differs from working tree |
| Untracked | ~212 | Bulk Pal records, variant proposals, scripts, reports |

---

## 3. Full Changed-File Classification

### Classification Legend

```
PROMOTION_FOUNDATION     — Original promotion pipeline (schemas, planner, apply, CLI, tests)
HERMES_PATH_SAFETY       — path_safety.py and its integration into promotion modules
HERMES_SESSION_REPORT    — Session 20/21 evidence artifacts (prompts, reports, provenance reconstruction)
BULK_PAL_ACQUISITION     — 153 untracked canonical Pal records created by Hermes scripts
VARIANT_PROPOSALS        — 43 untracked variant-form proposals + variant-batch-summary.yaml
HERMES_SCRIPTS           — Bulk-generation scripts (add_index_entries, fetch_variant_batch, promote_bulk, promote_pilot)
SESSION_19_WORKFLOW      — Stash-only files: AGENTS.md, TODO.md, logs/agent-log.md, scripts/validate.py changes
SESSION_21_UI            — image_url schema addition, llm-ui-composition design doc, palworld-integration-roadmap
ROADMAP_OR_GOVERNANCE    — ROADMAP.md, conflicting/unstaged governance changes
VALIDATION               — scripts/validate_agent_outputs.py (staged)
GENERATED_RUNTIME        — generated/indexes/technology-unlocks.yaml
AGENT_EVIDENCE           — agent/INDEX.md, agent/README.md, agent/templates/ (staged)
MISSING_ARTIFACT         — Referenced in INDEX.md but not found on disk
YOUTUBE_ENV              — youtube_transcript_api version mismatch (environment, not code)
```

### Per-File Classification

#### Staged files (38)

| File | Classification | Notes |
|------|---------------|-------|
| `agent/INDEX.md` | **AGENT_EVIDENCE** | Also has unstaged modifications (sessions 20-21 entries) |
| `agent/README.md` | **AGENT_EVIDENCE** | Pure staged addition |
| `agent/templates/PROMPT.md` | **AGENT_EVIDENCE** | Pure staged addition |
| `agent/templates/REPORT.md` | **AGENT_EVIDENCE** | Pure staged addition |
| `palworld_kb/promotion/__init__.py` | **PROMOTION_FOUNDATION** | Empty init, pure staged |
| `palworld_kb/promotion/apply.py` | **PROMOTION_FOUNDATION** + **HERMES_PATH_SAFETY** | Staged: original 378 lines. Working tree: 468 lines (path-safety additions) |
| `palworld_kb/promotion/audit.py` | **PROMOTION_FOUNDATION** | Pure staged (no working-tree diff) |
| `palworld_kb/promotion/diff.py` | **PROMOTION_FOUNDATION** | Pure staged (no working-tree diff) |
| `palworld_kb/promotion/planner.py` | **PROMOTION_FOUNDATION** + **HERMES_PATH_SAFETY** | Staged: 216 lines. Working tree: +14 lines path-safety |
| `palworld_kb/promotion/promotion_cli.py` | **PROMOTION_FOUNDATION** + **HERMES_PATH_SAFETY** | Staged: 456 lines. Working tree: +30 lines path-safety |
| `palworld_kb/promotion/schemas.py` | **PROMOTION_FOUNDATION** | Pure staged |
| `palworld_kb/promotion/snapshot.py` | **PROMOTION_FOUNDATION** + **HERMES_PATH_SAFETY** | Staged: 175 lines. Working tree: +22 lines path-safety |
| `palworld_kb/promotion/validator.py` | **PROMOTION_FOUNDATION** | Pure staged |
| `schemas/audit-record.schema.yaml` | **PROMOTION_FOUNDATION** | Pure staged |
| `schemas/promotion-manifest.schema.yaml` | **PROMOTION_FOUNDATION** | Pure staged |
| `schemas/proposal.schema.yaml` | **PROMOTION_FOUNDATION** | Pure staged |
| `schemas/review-decision.schema.yaml` | **PROMOTION_FOUNDATION** | Pure staged |
| `scripts/validate_agent_outputs.py` | **VALIDATION** | Pure staged (agent output validator, created by Session 19) |
| `tests/fixtures/promotion/__init__.py` | **PROMOTION_FOUNDATION** | Pure staged |
| `tests/fixtures/promotion/canonical/*` (2 files) | **PROMOTION_FOUNDATION** | Pure staged |
| `tests/fixtures/promotion/decisions/*` (5 files) | **PROMOTION_FOUNDATION** | Pure staged |
| `tests/fixtures/promotion/proposals/*` (7 files) | **PROMOTION_FOUNDATION** | Pure staged |
| `tests/fixtures/promotion/snapshot-manifest.yaml` | **PROMOTION_FOUNDATION** | Pure staged |
| `tests/fixtures/promotion/snapshots/*` (2 files) | **PROMOTION_FOUNDATION** | Pure staged |
| `tests/test_promotion.py` | **PROMOTION_FOUNDATION** + **HERMES_PATH_SAFETY** | Staged: 1004 lines (59 tests). Working tree: 1180 lines (72 tests, +13 path-safety tests) |

#### Unstaged modifications (9)

| File | Classification | Notes |
|------|---------------|-------|
| `agent/INDEX.md` | **AGENT_EVIDENCE** | Sessions 20-21 additions to staged base |
| `kb/entities/pals/_index.yaml` | **BULK_PAL_ACQUISITION** | Fenglope/Warsect added (159→161 entries) |
| `logs/agent-log.md` | **HERMES_SESSION_REPORT** | Sessions 20-21 log entries |
| `palworld_kb/promotion/apply.py` | **HERMES_PATH_SAFETY** | 113 additions on top of staged |
| `palworld_kb/promotion/planner.py` | **HERMES_PATH_SAFETY** | 14 additions on top of staged |
| `palworld_kb/promotion/promotion_cli.py` | **HERMES_PATH_SAFETY** | 30 additions on top of staged |
| `palworld_kb/promotion/snapshot.py` | **HERMES_PATH_SAFETY** | 22 additions on top of staged |
| `schemas/canonical.schema.yaml` | **SESSION_21_UI** | image_url field added |
| `tests/test_promotion.py` | **HERMES_PATH_SAFETY** | 13 new tests (194 additions) on top of staged |

#### Untracked files (highlights)

| Group | Count | Classification | Notes |
|-------|-------|---------------|-------|
| `kb/entities/pals/*.md` | 153 | **BULK_PAL_ACQUISITION** | Hermes bulk generation. All reference non-existent source docs |
| `palworld_kb/promotion/path_safety.py` | 1 | **HERMES_PATH_SAFETY** | Core path-safety module, never staged |
| `_internal/proposals/factual/wiki-gg-pal-all/*.yaml` | 43 | **VARIANT_PROPOSALS** | 43 variant-form proposals, 1 batch summary |
| `scripts/add_index_entries.py` | 1 | **HERMES_SCRIPTS** | Utility |
| `scripts/fetch_variant_batch.py` | 1 | **HERMES_SCRIPTS** | 43-variant acquisition script |
| `scripts/promote_pilot.py` | 1 | **HERMES_SCRIPTS** | 10-record pilot promotion |
| `scripts/promote_bulk.py` | 1 | **HERMES_SCRIPTS** | 144-record bulk promotion |
| `agent-reports/SESSION_JOURNAL.md` | 1 | **HERMES_SESSION_REPORT** | Journal with Session 20 row |
| `agent/inbox/session-20/` | ~1 | **HERMES_SESSION_REPORT** | Task packet |
| `agent/inbox/session-21/` | ~1 | **HERMES_SESSION_REPORT** | Task packet |
| `agent/reports/session-20/` | ~2 | **HERMES_SESSION_REPORT** | Retrospective + inventory |
| `agent/reports/session-21/` | ~1 | **HERMES_SESSION_REPORT** | Roadmap/vision review |
| `agent/reports/promotion-foundation-*.md` | 1 | **HERMES_SESSION_REPORT** | Provenance reconstruction |
| `ROADMAP.md` | 1 | **ROADMAP_OR_GOVERNANCE** | Root-level critique/expansion |
| `generated/indexes/technology-unlocks.yaml` | 1 | **GENERATED_RUNTIME** | Regenerable index |

#### Stash-only files (stash@{0}, base commit 004e996)

| File | Classification | Nature of Change |
|------|---------------|------------------|
| `AGENTS.md` | **SESSION_19_WORKFLOW** | Adds session-number convention, workflow checklist, private _inbox_ policy |
| `TODO.md` | **SESSION_19_WORKFLOW** | Rewrites TODO to "Promotion Foundation Phase Complete" |
| `logs/agent-log.md` | **SESSION_19_WORKFLOW** | Adds Session 19 workflow remediation entry |
| `scripts/validate.py` | **SESSION_19_WORKFLOW** | Adds call to validate_agent_outputs |

#### Missing artifacts (referenced but not on disk)

| Path | Referenced by | Status |
|------|---------------|--------|
| `agent/inbox/2026-07-17-codex-promotion-foundation.md` | Staged agent/INDEX.md | **MISSING** |
| `agent/reports/2026-07-17-codex-promotion-foundation.md` | Staged agent/INDEX.md | **MISSING** |
| `agent/inbox/2026-07-17-codex-ui-ingestion-readiness-review.md` | Staged agent/INDEX.md | **MISSING** |
| `agent/reports/2026-07-17-codex-ui-ingestion-readiness-review.md` | Staged agent/INDEX.md | **MISSING** |
| `agent/inbox/2026-07-18-codex-palworld-workflow-readiness-audit.md` | Staged agent/INDEX.md | **MISSING** |
| `agent/reports/2026-07-18-codex-palworld-workflow-readiness-audit.md` | Staged agent/INDEX.md | **MISSING** |
| `agent/inbox/session-19/` files | Staged agent/INDEX.md | **MISSING** (directories don't exist) |
| `agent/reports/session-19/` files | Staged agent/INDEX.md | **MISSING** (directories don't exist) |

---

## 4. Work-Package Reconstruction

### Package 1: Session 19 Workflow Remediation

| Property | Value |
|----------|-------|
| **Files** | `AGENTS.md`, `TODO.md`, `logs/agent-log.md`, `scripts/validate.py` |
| **Git state** | Stash only (stash@{0}), base commit 004e996 |
| **Dependencies** | None |
| **Tests** | None directly (agend output validator added) |
| **Report/prompt evidence** | Referenced in agent/INDEX.md as Session 19, artifacts missing from disk |
| **Internally complete** | Yes — the 4 files form a self-consistent workflow-remediation package |
| **Commitable independently** | Yes — can be committed from stash as a single chore commit |
| **Prerequisite to acceptance** | None — it's independent of promotion or acquisition work |
| **Risk** | Overwrites current AGENTS.md/TODO.md/logs/agent-log.md if applied blindly |

### Package 2: Promotion Foundation (original)

| Property | Value |
|----------|-------|
| **Files** | 30 files: `palworld_kb/promotion/` (9 modules), `schemas/*.schema.yaml` (4), `tests/fixtures/promotion/` (14), `tests/test_promotion.py` (staged version) |
| **Git state** | Staged (new additions), plus `scripts/validate_agent_outputs.py` at staged version |
| **Dependencies** | None external |
| **Tests** | 59 original tests (staged version), 72 with path-safety additions (working tree) |
| **Report/prompt evidence** | Agent log Session 20 entry, journal row, provenance reconstruction report. Original prompt/report missing. |
| **Internally complete** | Yes — schemas, validator, planner, apply, rollback, audit, CLI, fixtures, tests all present |
| **Commitable independently** | Yes — but only with the staged version (no path-safety). If path-safety is wanted, it needs the working-tree version |
| **Prerequisite to acceptance** | Path-safety hardening is strongly recommended before committing |

### Package 3: Hermes Path-Safety Hardening

| Property | Value |
|----------|-------|
| **Files** | `palworld_kb/promotion/path_safety.py` (untracked), modifications to `apply.py`, `planner.py`, `promotion_cli.py`, `snapshot.py`, `tests/test_promotion.py` |
| **Git state** | Unstaged modifications on top of staged files, plus untracked `path_safety.py` |
| **Dependencies** | Package 2 (promotion foundation) — it hardens existing code |
| **Tests** | 13 additional tests: 6 path-safety tests, 6 multi-op failure tests, 1 non-mutation test |
| **Internally complete** | Yes — all path operations in promotion pipeline use `resolve_safe_path` |
| **Commitable independently** | No — depends on Package 2 being committed first or simultaneously |
| **Prerequisite to acceptance** | None — verified working (72/72 tests pass) |

### Package 4: Hermes Provenance Reconstruction

| Property | Value |
|----------|-------|
| **Files** | `agent/reports/promotion-foundation-provenance-reconstruction.md` |
| **Git state** | Untracked |
| **Dependencies** | None |
| **Internally complete** | Yes — documents what is known and what is missing |
| **Commitable independently** | Yes — pure documentation |

### Package 5: Bulk Pal Records (153 untracked records)

| Property | Value |
|----------|-------|
| **Files** | 153 `kb/entities/pals/*.md` files, plus `kb/entities/pals/_index.yaml` modification (Fenglope, Warsect) |
| **Git state** | Untracked, plus unstaged index change |
| **Generator** | `scripts/promote_bulk.py` (Hermes) — batch-converts proposals to canonical records |
| **Source docs** | Each references `doc-wiki-gg-{slug}` — 154 unique source docs that do NOT exist |
| **Validator status** | Causes 770 "unknown document source" validation failures |
| **Proposals exist** | Yes — all 115 base Pal proposals are committed. 43 variant proposals are untracked. |
| **Proposal format mismatch** | Proposals use `evidence` structure; records use `{source:}` inline tags |
| **Commitable independently** | **No** — blocked on 154 missing source documents |
| **Disposition** | **HUMAN_DECISION_REQUIRED** |

### Package 6: Variant Proposals

| Property | Value |
|----------|-------|
| **Files** | 43 variant YAML proposals + 1 variant-batch-summary.yaml |
| **Git state** | Untracked |
| **Generator** | `scripts/fetch_variant_batch.py` (Hermes) |
| **Schema validity** | Appears consistent with proposal schema (field_counts of 7 per file) |
| **Source linkage** | References wiki.gg pages for variant Pal forms |
| **Snapshot linkage** | Unknown — batch summary does not indicate snapshot creation |
| **Target entities** | Variant Pal records in `kb/` (some of the 153 untracked ones also exist) |
| **Commitable independently** | Theoretically yes — as proposals they need source docs and decisions |
| **Disposition** | **HUMAN_DECISION_REQUIRED** — depends on what happens to Package 5 |

### Package 7: Session 21 UI/Schema Work

| Property | Value |
|----------|-------|
| **Files** | `schemas/canonical.schema.yaml` (unstaged image_url change), `docs/design/llm-ui-composition.md`, `docs/palworld-integration-roadmap.md` |
| **Git state** | Untracked design docs; unstaged schema change |
| **Dependencies** | None on implementation |
| **Tests** | None added |
| **Conflict with authority** | Schemas §18 does not include UI phase. image_url is for pal_spec renderer not yet built. |
| **Commitable independently** | Yes — as a docs/schema commit, but requires review |
| **Disposition** | **HUMAN_DECISION_REQUIRED** — whether to track scope-expansion separately |

### Package 8: Roadmap/Governance Changes

| Property | Value |
|----------|-------|
| **Files** | `ROADMAP.md` (root level, untracked) |
| **Git state** | Untracked |
| **Relationship to authority** | ROADMAP.md expands §18 with 9 execution chunks. Partially overlaps, partially extends. |
| **Commitable independently** | Yes — as operational guidance |
| **Disposition** | **KEEP_AS_DERIVED_ROADMAP** — needs a header pointing to §18 as authority |

### Package 9: YouTube Compatibility Repair

| Property | Value |
|----------|-------|
| **Files** | `palworld_kb/acquisition/youtube/transcripts.py` (code imports IpBlocked/RequestBlocked) |
| **Git state** | Tracked (committed) — the code already exists in HEAD |
| **Environment** | Installed youtube-transcript-api v0.6.2; pyproject.toml declares >=1.2.3 |
| **Failure** | `IpBlocked` and `RequestBlocked` don't exist in v0.6.2 — only in >=1.x |
| **Tests affected** | 6 test modules fail collection |
| **Fix** | Upgrade the package OR add compatibility imports |

---

## 5. Partially Staged File Analysis

### File: `agent/INDEX.md`

| Version | Lines | Content |
|---------|-------|---------|
| HEAD | N/A | Does not exist (file is new) |
| Staged | 27 | Historical flat artifacts (pre-19) + Session 19 entries only |
| Working tree | 48 | Adds Sessions 20 and 21 entries on top of staged |

**Owner:** Staged = SESSION_19_WORKFLOW. Working tree additions = HERMES_SESSION_REPORT.
**Safe strategy:** Stage the working tree version (it contains all entries including the historical references).

### File: `palworld_kb/promotion/apply.py`

| Version | Lines | Content |
|---------|-------|---------|
| HEAD | N/A | Does not exist (file is new) |
| Staged | 378 | Original promotion apply — bare os.path.join for paths, no integrity check, no single-target enforcement |
| Working tree | 468 | +113 lines: `resolve_safe_path`, `verify_file_integrity`, backup_path on `_update_canonical_frontmatter`, single-target enforcement, per-operation try/except with backup restore |

**Owner:** Staged = PROMOTION_FOUNDATION. Working tree = HERMES_PATH_SAFETY (fully supersedes).
**Safe strategy:** The staged version is obsolete. When committing, use the working-tree version. The staged version should NOT be committed as-is.

### File: `palworld_kb/promotion/planner.py`

| Version | Lines | Content |
|---------|-------|---------|
| HEAD | N/A | Does not exist |
| Staged | 216 | Original planner with os.path.join |
| Working tree | 230 | +14 lines: resolve_safe_path in _load_counter, _increment_counter, plan() |

**Owner:** Staged = PROMOTION_FOUNDATION. Working tree = HERMES_PATH_SAFETY (fully supersedes).
**Safe strategy:** Use working-tree version.

### File: `palworld_kb/promotion/promotion_cli.py`

| Version | Lines | Content |
|---------|-------|---------|
| HEAD | N/A | Does not exist |
| Staged | 456 | Original CLI with os.path.join |
| Working tree | 486 | +30 lines: resolve_safe_path in cmd_proposal_diff, cmd_promotion_plan, output_dir handling |

**Owner:** Staged = PROMOTION_FOUNDATION. Working tree = HERMES_PATH_SAFETY (fully supersedes).
**Safe strategy:** Use working-tree version.

### File: `palworld_kb/promotion/snapshot.py`

| Version | Lines | Content |
|---------|-------|---------|
| HEAD | N/A | Does not exist |
| Staged | 175 | Original snapshot with os.path.join |
| Working tree | 197 | +22 lines: resolve_safe_path in load_snapshot_manifest, save_snapshot_manifest, verify_snapshot_hash, bind_proposal_to_snapshot |

**Owner:** Staged = PROMOTION_FOUNDATION. Working tree = HERMES_PATH_SAFETY (fully supersedes).
**Safe strategy:** Use working-tree version.

### File: `tests/test_promotion.py`

| Version | Lines | Tests |
|---------|-------|-------|
| HEAD | N/A | Does not exist |
| Staged | 1004 | 59 tests (classes 1-16) |
| Working tree | 1180 | 72 tests (+13: TestPathSafety x6, TestMultiOpFailure x6, TestNonMutationGuarantee x1) |

**Owner:** Staged = PROMOTION_FOUNDATION. Working tree = HERMES_PATH_SAFETY (fully supersedes).
**Safe strategy:** Use working-tree version.

### Summary: All partially staged files have staged versions superseded by working-tree versions. The working tree always represents the safer, more complete code.

---

## 6. Stash Analysis

### Exact Contents (stash@{0})

```
Base commit: 004e9968135aa778b3f8f7d71defe83d5ba2b25c
Files:
  M AGENTS.md           — Workflow checklist, session-number convention, _inbox_ policy
  M TODO.md             — Rewritten to "Promotion Foundation Phase Complete"
  M logs/agent-log.md   — Session 19 workflow remediation entry (Jul 18)
  M scripts/validate.py — Calls validate_agent_outputs at end of validation
```

### Conflict Analysis

| File | Stash version | Current working tree | Conflict |
|------|---------------|---------------------|----------|
| `AGENTS.md` | Adds workflow checklist, session-number convention, updated reporting discipline | Matches HEAD (committed version, 173 lines) | Stash has additive changes that don't exist in working tree. No conflict — they can be applied. |
| `TODO.md` | Rewrites to "Promotion Foundation Phase Complete" with promotion feature checklist | Matches HEAD (archived "Historical Plan") | Stash version describes completed promotion foundation. If promotion is not yet committed, this would be premature. No textual conflict but semantic mismatch. |
| `logs/agent-log.md` | Adds Session 19 entry | Has Sessions 20 and 21 entries (from Hermes) | Sequential conflict: if stash is applied after the Hermes entries, the Session 19 log entry would appear after Session 21. Minor ordering issue, not a merge conflict. |
| `scripts/validate.py` | Adds `import validate_agent_outputs` call at end | Matches HEAD (without that call) | Simple additive change. No conflict. |

### Disposition: **APPLY_SELECTIVELY**

Rationale:
- `AGENTS.md` changes are beneficial and do not conflict with Hermes additions (the staged agent/INDEX.md already references session-number convention)
- `scripts/validate.py` change is beneficial and non-conflicting
- `logs/agent-log.md` change should be applied but rewritten to reflect actual chronology
- `TODO.md` change is premature to apply now (promotion foundation is not yet committed to main)

---

## 7. Bulk Pal Provenance Analysis

### Record Inventory

| Metric | Value |
|--------|-------|
| Untracked Pal .md files in `kb/entities/pals/` | **153** |
| Tracked Pal .md files in `kb/entities/pals/` | **5** (beakon, nitewing, ragnahawk, vanwyrm + _index.yaml) |
| Tracked Pal _index.yaml entries | **159** (grew to 161 with Fenglope/Warsect unstaged) |
| Unique missing source documents referenced | **154** (`doc-wiki-gg-{slug}`) |
| Existing wiki.gg document records | **12** (5 for Pal entities + 7 for topics/mechanics) |
| Inline source references in untracked records | **770** failures in validator |
| Proposal files matching Pal slugs | **115 tracked** (base) + **43 untracked** (variants) |

### Generator Provenance

The records were created by `scripts/promote_bulk.py` (Hermes agent, Session 20). This script:
1. Reads proposals from `_internal/proposals/factual/wiki-gg-pal-all/{slug}.yaml`
2. Converts proposal data (elements, stats, movement, work suitability, etc.) into YAML frontmatter
3. Writes to `kb/entities/pals/{slug}.md`
4. Adds inline `{source: doc-wiki-gg-{slug}}` tags for each field
5. Does NOT create corresponding `sources/documents/doc-wiki-gg-{slug}.md` files

### Risk Assessment

The records contain accurate data extracted from wiki.gg (through the acquisition pipeline), but they are **not safe to commit** as-is because:
1. Every source reference points to a non-existent document
2. The repo validator fails (770 errors)
3. No human review has been performed
4. The records bypass the promotion pipeline (no proposals→decision→manifest→apply flow)
5. `image_url` field from Session 21 is not populated (shouldn't be a blocker)

### Disposition: **QUARANTINE_PENDING_PROVENANCE**

Before these records can be considered canonical:
1. Source documents must be created for each Pal (`sources/documents/doc-wiki-gg-{slug}.md`)
2. Source documents need at minimum: publisher ID, page URL, revision ID, retrieval date
3. Records should pass through the promotion pipeline (at minimum: proposal validated, decision made, manifest planned and applied)
4. Alternately: a bulk document generator could create placeholder source doc records from the proposal's `sources` section

---

## 8. Variant Proposal Analysis

### Inventory

| Metric | Value |
|--------|-------|
| Untracked variant proposals | **43** YAML files |
| Batch summary | `variant-batch-summary.yaml` |
| Failed acquisitions | **2** (45 attempted, 43 succeeded — matches agent log) |
| Generator | `scripts/fetch_variant_batch.py` (Hermes, Session 20) |
| Base proposals committed | 115 (from Session 18 original acquisition) |

### Schema Validity

The 7-field-count variant proposals appear structurally consistent with the committed base proposals. They use the `evidence` structure with `source_label`, `raw_value`, `revision_id`, `source_page` fields.

### Dependencies

The variant proposals are independent of the untracked canonical Pal records. Variant proposals in `_internal/proposals/` could be committed without committing the corresponding canonical records in `kb/`. However:
- They reference variant slug paths that don't exist as canonical records yet
- They have no snapshot bindings in the promotion snapshot manifest
- They cannot be promoted under current rules (no decisions, no snapshot bindings)

### Disposition: **HUMAN_DECISION_REQUIRED**

Options:
1. Commit proposals as-is (they are draft artifacts, not canonical)
2. Keep untracked until workflow remediation is applied
3. Generate source document records alongside them
4. Discard and regenerate through the proper pipeline

---

## 9. YouTube Compatibility Diagnosis

### Root Cause

The file `palworld_kb/acquisition/youtube/transcripts.py` (committed in HEAD) imports:

```python
from youtube_transcript_api import (
    CouldNotRetrieveTranscript,
    InvalidVideoId,
    IpBlocked,        # <-- does not exist in v0.6.2
    NoTranscriptFound,
    RequestBlocked,   # <-- does not exist in v0.6.2
)
```

The project requires `youtube-transcript-api>=1.2.3` in `pyproject.toml`, but the installed version is **0.6.2** (via pip3). The `IpBlocked` and `RequestBlocked` exceptions were added in version 1.x.

### Available exceptions in v0.6.2

```
CookiePathInvalid, CookiesInvalid, CouldNotRetrieveTranscript,
FailedToCreateConsentCookie, InvalidVideoId, NoTranscriptAvailable,
NoTranscriptFound, NotTranslatable, TooManyRequests, Transcript,
TranscriptList, TranscriptsDisabled, TranslationLanguageNotAvailable,
VideoUnavailable, YouTubeRequestFailed, YouTubeTranscriptApi
```

### Affected test modules (6 collection errors)

1. `tests/acquisition/youtube/test_cli.py`
2. `tests/acquisition/youtube/test_client.py`
3. `tests/acquisition/youtube/test_transcripts.py`
4. `tests/test_evidence_integrity.py`
5. `tests/test_flight_unlock.py`
6. `tests/test_transcripts.py`

### Recommended Fix

**Smallest durable repair:** Add a compatibility shim in `transcripts.py` that catches the ImportError and aliases the exception:

```python
try:
    from youtube_transcript_api import IpBlocked, RequestBlocked
except ImportError:
    # youtube-transcript-api < 1.0 compatibility
    IpBlocked = type("IpBlocked", (Exception,), {})
    RequestBlocked = type("RequestBlocked", (Exception,), {})
```

This makes the code work with both v0.6.2 and v1.x+ without upgrading.

### The `uv` environment issue

The project uses `uv` for virtual environment management (`uv sync` creates `.venv`), but the tests are running against the system Python. This is an environmental setup issue — running `uv run pytest` instead of `python3 -m pytest` would use the correct venv with the declared dependency versions. The `uv` command was not found in PATH, suggesting the `.venv` is not activated or `uv` is not installed. The real fix is to use `uv run pytest` after `uv sync`.

### Disposition: Code fix is optional if `uv` is used; otherwise the compatibility shim is the right solution for system-Python usage.

---

## 10. Roadmap Authority Analysis

### Document Roles

| Document | Status | Authority | Role |
|----------|--------|-----------|------|
| `docs/knowledge-flow-specification.md §18` | Committed (HEAD) | **Authoritative** | Defines 10-step post-acquisition roadmap. Active. |
| `ROADMAP.md` | Untracked (root level) | **Operational view** | Critique + expansion of §18 into 9 execution chunks. Created by Hermes Session 21? |
| `TODO.md` | Committed (HEAD) | **Archived** | Historical reference only. Points to §18. |
| `AGENTS.md` | Committed (HEAD) | **Operational rules** | Points to §18 as authority. Does not define roadmap. |

### ROADMAP.md Assessment

ROADMAP.md (153 lines visible, 190 total) contains:
1. A "Critique of Fast Codex" section criticizing vague planning — this is meta-commentary
2. A "Repository Roadmap" section with North Star, Current State, Workstreams (8), and Execution Chunks (9)
3. High Reasoning Gates, Agent Assignment Model, Completion Criteria, Risks

The Execution Chunks overlap with §18 but extend them:
- §18: 5 steps (design, pilot 10-20, saddles, conflict, advice)
- ROADMAP.md: 9 chunks (review rubric, coverage inventory, promote batches, stabilize CLI, evaluation, entity expansion, acquisition normalization, review UX, deferred work)

**The two documents are not in conflict** — ROADMAP.md is more detailed and operational. §18 is the approved, concise authority. ROADMAP.md can be a derived operational view.

### Session 21 Additions

Session 21 created:
- `docs/palworld-integration-roadmap.md` — cross-repo dependency map with sts-workbench
- `docs/design/llm-ui-composition.md` — UI architecture (Phase 2 work)
- `schemas/canonical.schema.yaml` — `image_url` field addition
- `agent/reports/session-21/01-codex-roadmap-vision-cross-repo-review.md`

These were not approved as roadmap changes — they were documented as analysis and design. The `image_url` field was not reviewed as a schema change.

### Disposition: **KEEP_AS_DERIVED_ROADMAP**

ROADMAP.md should:
1. Add a header: "See `docs/knowledge-flow-specification.md §18` for the authoritative roadmap"
2. Be kept as operational guidance for execution chunk sequencing
3. Be updated when §18 is updated

This document does not currently have that header — it implicitly assumes authority.

---

## 11. `image_url` Schema Assessment

### Delta

```yaml
image_url:
  type: string (URL)
  description: >
    Required when entity_type is "pal". URL to the Pal's icon image.
    Use the wiki.gg canonical URL pattern:
    https://palworld.wiki.gg/images/{pal_name}_icon.png
    Used by the pal_spec renderer in the STS evidence viewer.
  required: false
  example: "https://palworld.wiki.gg/images/Nitewing_icon.png"
```

### Assessment

| Concern | Finding |
|---------|---------|
| Intended consumer | STS `pal_spec` renderer (UI viewer, not yet built) |
| Records needing it | 158 Pal records (none populated) |
| Migration required | Yes — backfill for all existing and future Pal records |
| Validator covered | No — validators don't check image_url |
| Tests covered | No |
| Schema freeze | violated — §19 of knowledge-flow-specification says "Schema is frozen" |
| Session ownership | Session 21 UI work, separate from promotion foundation |

### Disposition: **DEFER**

The `image_url` field should NOT be committed with the promotion foundation. It belongs to a future UI phase. It should be:
1. Moved to a separate branch or deferred
2. Only committed after the schema freeze is explicitly lifted
3. Added with corresponding validator and test updates

---

## 12. Promotion Runtime-Directory Assessment

### Relevant Paths

| Path | Created by | When |
|------|-----------|------|
| `_internal/promotion/` | Various promotion modules | Runtime (first call) |
| `_internal/promotion/snapshot-manifest.yaml` | `snapshot.py` `save_snapshot_manifest()` | On snapshot binding |
| `_internal/promotion/manifest_counter.yaml` | `planner.py` `_increment_counter()` | On first plan |
| `_internal/promotion/manifests/` | `apply.py` `apply_manifest()` | On apply |
| `_internal/promotion/backups/` | `apply.py` `BACKUP_DIR` | On apply |
| `_internal/promotion/audit_log.yaml` | `audit.py` `append_audit_record()` | On first audit |
| `_internal/promotion/audit_counter.yaml` | `audit.py` `AuditCounter.next_id()` | On first audit |

### Assessment

| Concern | Finding |
|---------|---------|
| Absence before runtime intentional | Yes — directories are created via `os.makedirs(dir_path, exist_ok=True)` |
| Created atomically | No — but this is acceptable for file-backed runtime state |
| Placeholder files needed | No — first operation creates directories and initial state |
| Paths ignored correctly | `.gitignore` ignores `_internal/raw/` but NOT `_internal/promotion/` |
| Tests use temp dirs | Yes — `_setup_test_environment()` creates an isolated temp directory |
| Counter/audit/manifest storage safe | Yes — `os.makedirs(exist_ok=True)` handles missing parents |

### Disposition: **ACCEPTABLE AS-IS**

The runtime behavior is correct. However, `.gitignore` should be updated to ignore `_internal/promotion/` since these are runtime artifacts, not source material. This would prevent accidental staging of generated audit logs and manifest files.

---

## 13. Validation Results

### Test Suite: Promotion Tests Only

```
$ python3 -m pytest tests/test_promotion.py -q
72 passed in 0.64s
```

Result: **ALL PASS** — no code defects in promotion pipeline.

### Test Suite: All Tests

```
$ python3 -m pytest tests/ -q
276 tests collected, 6 errors
```

**6 COLLECTION ERRORS** — all from the same cause: `youtube_transcript_api` version mismatch (see §9).

| Failing module | Cause | Classification |
|----------------|-------|---------------|
| `tests/acquisition/youtube/test_cli.py` | `IpBlocked` import error | **Environment** |
| `tests/acquisition/youtube/test_client.py` | `IpBlocked` import error | **Environment** |
| `tests/acquisition/youtube/test_transcripts.py` | `IpBlocked` import error | **Environment** |
| `tests/test_evidence_integrity.py` | `IpBlocked` import error | **Environment** |
| `tests/test_flight_unlock.py` | `IpBlocked` import error | **Environment** |
| `tests/test_transcripts.py` | `IpBlocked` import error | **Environment** |

No code-defect test failures. All 6 are environmental.

### Validator: `scripts/validate.py`

| Check | Result |
|-------|--------|
| Frontmatter parsing (170 KB files) | ALL PASS |
| Publisher records (16) | ALL PASS |
| Document records (24) | ALL PASS |
| Section counts | ALL PASS |
| Confidence tags | ALL PASS |
| **Unknown document source** | **770 FAILURES on untracked Pal records** |
| Superseded_by resolution | PASS |
| claim_status tags | PASS |
| verification_method tags | PASS |
| Internal links | PASS |
| Section prefixes | PASS |
| Game version tags | PASS |

**Result:** 1 FAILURE DETECTED (aggregate code). The only failures are "unknown document source" from untracked Pal records (see §7).

### Whitespace/Formatting

```
$ git diff --cached --check
exit: 0
```

No whitespace errors in staged files.

---

## 14. Risks of Applying, Staging, or Committing the Current Tree As-Is

### Risk 1: Mixed Commit Would Merge Unrelated Work
If the current staged index were committed, it would combine:
- Promotion foundation code (30 files)
- Agent evidence files (agent/INDEX.md, README.md, templates/)
- Agent workflow validator (scripts/validate_agent_outputs.py)

These belong in separate commits. The staged index cannot be committed as-is.

### Risk 2: Staged Promotion Code Lacks Safety Hardening
The staged version of `apply.py`, `planner.py`, `promotion_cli.py`, `snapshot.py`, and `test_promotion.py` does not include path-safety checks. Committing the staged versions would create a less-secure baseline. The working-tree versions (with path-safety) are strictly better.

### Risk 3: 153 Untracked Pal Records Bloat and Break Validation
If any of the untracked Pal records were staged, the validator would fail with 770 errors. They cannot enter the index until source documents exist.

### Risk 4: Stash Application Overwrites Later Log Entries
Applying `stash@{0}` would write `logs/agent-log.md` changes that would need manual reconciliation with the Session 20/21 entries already present in the working tree.

### Risk 5: Stale `image_url` Schema
If `schemas/canonical.schema.yaml` is committed with the `image_url` field but no records populate it, the schema is technically ahead of implementation. Not a breaking risk, but a quality concern.

---

## 15. Recovery Sequence

The following ordered tasks will bring the repository to a clean, separable, validated state.

### Task 1: Separate Staged Index and Create Promotion Commit

| Property | Value |
|----------|-------|
| **Session** | session-22, Task 02 |
| **Objective** | Create a clean commit containing promotion foundation + path-safety hardening, without agent evidence files |
| **Files in scope** | All `palworld_kb/promotion/*.py` (with working-tree versions), `schemas/audit-record.schema.yaml`, `schemas/promotion-manifest.schema.yaml`, `schemas/proposal.schema.yaml`, `schemas/review-decision.schema.yaml`, all `tests/fixtures/promotion/*`, `tests/test_promotion.py` (working-tree version) |
| **Prerequisite** | None |
| **Acceptance gate** | `python3 -m pytest tests/test_promotion.py -q` passes (72/72), `git diff --cached --check` passes |
| **May commit** | Yes — `feat: canonical promotion foundation with path-safety hardening` |
| **Human review** | Recommended before pushing |

**Procedure:**
```bash
# 1. Unstage everything
git reset HEAD

# 2. Stage promotion files with working-tree versions (path-safety included)
git add palworld_kb/promotion/ schemas/audit-record.schema.yaml \
        schemas/promotion-manifest.schema.yaml schemas/proposal.schema.yaml \
        schemas/review-decision.schema.yaml tests/fixtures/promotion/ \
        tests/test_promotion.py

# 3. Commit
git commit -m "feat: canonical promotion foundation with path-safety hardening"
```

### Task 2: Commit Agent Evidence Separately

| Property | Value |
|----------|-------|
| **Session** | session-22, Task 03 |
| **Objective** | Commit agent workflow files as a separate docs/chore commit |
| **Files in scope** | `agent/INDEX.md` (working-tree version), `agent/README.md`, `agent/templates/`, `scripts/validate_agent_outputs.py` |
| **Prerequisite** | Task 1 |
| **Acceptance gate** | `python3 scripts/validate_agent_outputs.py` passes |
| **May commit** | Yes — `chore: agent workflow evidence and validation` |
| **Human review** | Optional |

```bash
git add agent/ scripts/validate_agent_outputs.py
git commit -m "chore: agent workflow evidence and validation"
```

### Task 3: Apply Stashed Workflow Remediation

| Property | Value |
|----------|-------|
| **Session** | session-22, Task 04 |
| **Objective** | Apply Session 19 workflow-remediation changes from stash, reconciling log-chronology |
| **Files in scope** | `AGENTS.md`, `TODO.md`, `logs/agent-log.md`, `scripts/validate.py` |
| **Prerequisite** | Task 1, Task 2 |
| **Acceptance gate** | AGENTS.md has session-number convention, `scripts/validate.py` calls `validate_agent_outputs`, log chronology is preserved |
| **May commit** | Yes — `chore: apply session 19 workflow remediation` |
| **Human review** | Recommended |

**Procedure:**
```bash
# Apply AGENTS.md changes (no conflicts)
git checkout stash@{0} -- AGENTS.md

# Apply scripts/validate.py changes (no conflicts)
git checkout stash@{0} -- scripts/validate.py

# Reconstruct TODO.md manually or apply and edit
git checkout stash@{0} -- TODO.md
# Then edit TODO.md to reflect current state (promotion foundation committed)

# Manually append Session 19 log entry in correct chronological position
# (before Session 20/21 entries)

git add AGENTS.md TODO.md logs/agent-log.md scripts/validate.py
git commit -m "chore: apply session 19 workflow remediation"
```

### Task 4: Fix YouTube Test Collection

| Property | Value |
|----------|-------|
| **Session** | session-22, Task 05 |
| **Objective** | Make `transcripts.py` compatible with installed youtube-transcript-api v0.6.2 |
| **Files in scope** | `palworld_kb/acquisition/youtube/transcripts.py` |
| **Prerequisite** | None (can run in parallel with Tasks 1-3) |
| **Acceptance gate** | `python3 -m pytest tests/ -q` shows 0 collection errors |
| **May commit** | Yes — `fix: youtube-transcript-api compatibility for v0.6.2` |
| **Human review** | Optional |

**Fix:** Add try/except compatibility shim for `IpBlocked` and `RequestBlocked` imports.

### Task 5: Generate Missing Source Documents for Bulk Pal Records

| Property | Value |
|----------|-------|
| **Session** | session-22, Task 06 |
| **Objective** | Create `sources/documents/doc-wiki-gg-{slug}.md` for all 154 missing Pal source docs |
| **Files in scope** | 154 new `sources/documents/doc-wiki-gg-{slug}.md` files |
| **Prerequisite** | Task 1 |
| **Acceptance gate** | `python3 scripts/validate.py` passes (0 failures) |
| **May commit** | Yes — `data: add wiki.gg source document records for Pal proposals` |
| **Human review** | Recommended — verify document accuracy |

**Procedure:** Write a script that reads each Pal's proposal from `_internal/proposals/` and generates a minimal source document record with publisher ID (wiki-gg), page URL, revision ID, and retrieval date. The proposal's `sources` section contains all needed data.

### Task 6: Commit Bulk Pal Records (or Quarantine)

| Property | Value |
|----------|-------|
| **Session** | session-22, Task 07 |
| **Objective** | Commit untracked Pal records now that source documents exist |
| **Files in scope** | 153 `kb/entities/pals/*.md` files, `kb/entities/pals/_index.yaml` |
| **Prerequisite** | Task 5 |
| **Acceptance gate** | `python3 scripts/validate.py` passes (0 failures) |
| **May commit** | Yes — `data: add canonical Pal entity records (153 Pals)` |
| **Human review** | Strongly recommended — these are Level 2 factual records |

### Task 7: Reconcile ROADMAP.md

| Property | Value |
|----------|-------|
| **Session** | session-22, Task 08 |
| **Objective** | Add authority-reference header to ROADMAP.md |
| **Files in scope** | `ROADMAP.md` |
| **Prerequisite** | None |
| **Acceptance gate** | ROADMAP.md explicitly points to §18 as authority |
| **May commit** | Yes — `docs: reconcile ROADMAP.md with authoritative spec` |
| **Human review** | Recommended |

### Task 8: Final Validation and Publication

| Property | Value |
|----------|-------|
| **Session** | session-22, Task 09 |
| **Objective** | Run full test suite, validator, and push if authorized |
| **Prerequisite** | Tasks 1-7 |
| **Acceptance gate** | All tests pass, validator passes, git status clean |
| **May commit** | Only if authorized |
| **Human review** | Required |

---

## 16. Recommended Next Task

**Task 1 from the recovery sequence:** Separate the staged index and create a clean promotion commit containing only promotion foundation files with path-safety hardening.

This is the highest-priority task because:
1. It resolves the mixed-index problem (Agent B files mixed with promotion)
2. It creates the correct baseline for all subsequent work
3. It gives the promotion pipeline a valid committed home
4. It unblocks the stash-application workflow (Task 3)
5. It clears the way for bulk-record handling (Tasks 5-6)

---

## 17. Readiness State

**READY_FOR_RECOVERY**

The repository can be recovered through the 8-task sequence in §15. No code is lost. No data is corrupt. The state is messy but fully recoverable through deterministic, separable operations.

The critical decision points requiring human input:
1. Whether path-safety hardening should be part of the promotion commit or separate
2. Whether 153 bulk Pal records are wanted (and if so, whether source docs should be generated)
3. Whether ROADMAP.md should be committed as derived guidance

---

## 18. Final Git State (Confirming No Mutation)

```
Branch: main
HEAD:   004e9968135aa778b3f8f7d71defe83d5ba2b25c
Staged: unchanged (38 files as captured in §2)
Unstaged: unchanged (9 files as captured in §2)
Stash:  unchanged (1 entry, 4 files)
Untracked: unchanged (~212 files)
```

**No files were modified, staged, unstaged, committed, pushed, stashed, popped, restored, or deleted during this assessment.**

---

*Report generated as `agent/reports/session-22/01-codex-repository-state-reconciliation.md`*
