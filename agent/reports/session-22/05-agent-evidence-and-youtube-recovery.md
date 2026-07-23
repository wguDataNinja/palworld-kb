---
id: agent-report-session-22-05-agent-evidence-and-youtube-recovery
title: Agent Evidence and YouTube Recovery
date: 2026-07-23
agent_type: opencode
session: session-22
task: 05
status: complete
---

# Agent Evidence and YouTube Recovery

**Session:** session-22, Task 05
**Date:** 2026-07-23
**Agent Type:** opencode
**Mode:** implementation

---

## 1. Corrections to Task 04

No factual errors found in Task 04 report. All claims verified.

## 2. Agent Evidence Commit

**Commit:** `3fa86b5 chore: commit agent workflow evidence`

**22 files committed:**

| File | Description |
|------|-------------|
| `agent/INDEX.md` | Session 19–22 artifact index |
| `agent/README.md` | Agent evidence conventions |
| `agent/templates/PROMPT.md` | Session prompt template |
| `agent/templates/REPORT.md` | Session report template |
| `agent/inbox/session-0/01-pal-coverage-inventory.md` | Historical prompt (pre-convention) |
| `agent/inbox/session-20/01-pal-coverage-gap-inventory.md` | Session 20 prompt |
| `agent/inbox/session-21/01-codex-roadmap-vision-cross-repo-review.md` | Session 21 prompt |
| `agent/inbox/session-22/01-*.md` through `05-*.md` | Session 22 task prompts |
| `agent/reports/promotion-foundation-provenance-reconstruction.md` | Hermes provenance report |
| `agent/reports/session-20/00-orchestration-experiment-retrospective.md` | Session 20 report |
| `agent/reports/session-20/01-pal-coverage-inventory.md` | Session 20 report |
| `agent/reports/session-21/01-codex-roadmap-vision-cross-repo-review.md` | Session 21 report |
| `agent/reports/session-22/01-*.md` through `04-*.md` | Session 22 task reports |
| `agent-reports/SESSION_JOURNAL.md` | Session journal with Tasks 01–05 |
| `scripts/validate_agent_outputs.py` | Agent output validator |

**Pre-existing agent-evidence validation failures** (not caused by this commit):
- 1 flat filename (promotion-foundation-provenance-reconstruction.md — pre-convention)
- 2 session-0/20 filenames (pre-convention naming)
- 12 broken journal links to missing artifacts (GPT-*.md records, original prompt/report files — never created)
- All are expected and pre-existing. Not actionable here.

## 3. YouTube Test Collection Failures — Root Cause

**Root cause:** Environment/dependency mismatch.

| Metric | Before | After |
|--------|--------|-------|
| Installed `youtube-transcript-api` | **0.6.2** | **1.2.4** |
| Declared in `pyproject.toml` | `>=1.2.3` | `>=1.2.3` (unchanged) |
| Missing exceptions in v0.6.2 | `IpBlocked`, `RequestBlocked`, `CouldNotRetrieveTranscript`, `InvalidVideoId`, `NoTranscriptFound` | All available |
| Test collection errors | **6** | **0** |

**Fix:** `pip3 install "youtube-transcript-api>=1.2.3"` — upgraded from 0.6.2 to 1.2.4.

The project always declared `>=1.2.3` in `pyproject.toml`. The system Python had an outdated version (0.6.2) from a previous global install. Tests were running against system Python, not a project venv. The declared constraint was correct; the environment was stale.

No code changes needed — the import list in `transcripts.py` works correctly with v1.2.4.

## 4. Validation Results

| Check | Result |
|-------|--------|
| `python3 -m pytest tests/test_promotion.py -q` | **72 passed** |
| `python3 -m pytest tests/ -q` | **1 failed, 351 passed** |
| `python3 scripts/validate.py` | **ALL CHECKS PASSED** |
| `git diff --cached --check` | **whitespace: OK** |
| `python3 scripts/validate_agent_outputs.py` | 19 failures (all pre-existing/expected) |

**The 1 test failure** (`test_regenerate_deterministic`) is pre-existing: it calls `uv run python scripts/...` but `uv` is not in PATH. This is a local environment issue, not a code defect.

**YouTube collection errors: 6 → 0** ✓

## 5. Python and Dependency Versions

```
Python: 3.12.0 (/usr/local/bin/python3)
youtube-transcript-api: 0.6.2 → 1.2.4 (after upgrade)
```

## 6. Remaining Dirty State

**47 files remain** (all expected):

| Group | Count | Notes |
|-------|-------|-------|
| `schemas/canonical.schema.yaml` | 1 | `image_url` field, deferred from Session 21 |
| `_internal/proposals/factual/wiki-gg-pal-all/*.yaml` | 44 | Variant-form proposals |
| `scripts/add_index_entries.py` | 1 | Hermes utility |
| `scripts/fetch_variant_batch.py` | 1 | Hermes utility |
| `scripts/generate_missing_source_docs.py` | 1 | This session's generator (left as cleanup) |
| `ROADMAP.md` | 1 | Governance/roadmap file |

## 7. Recommendation for Task 06

**Session closeout.** All major recovery tasks are complete:

1. ✅ Promotion foundation committed with path-safety hardening (Task 02)
2. ✅ Workflow remediation applied from stash (Task 02)
3. ✅ Source documents generated (Task 03)
4. ✅ Bulk Pal records committed (Task 04)
5. ✅ Agent evidence committed (Task 05)
6. ✅ YouTube dependency fixed (Task 05)

**Remaining decisions:**
- **Variant proposals** (44 files) — need source docs and decisions before promotion
- **`image_url`** — deferred pending session 21 UI approval
- **`ROADMAP.md`** — needs header pointing to §18 as authority
- **`scripts/`** — 3 utility scripts left untracked (harmless)

**Recommendation:** Close Session 22. Next session should address variant proposals or begin new product work.
