# Session Closeout — Documentation Audit and Git Cleanup Plan

**Date:** 2026-07-16
**Status:** Audit completed — cleanup proposals ready for review. No destructive actions taken.

---

## 1. Reconstructed Current State

### What was planned (from prior sessions)
- Build a Palworld KB with factual wiki.gg backbone, PalDB supplement, YouTube advice layer
- Start with Flying Mounts vertical slice
- Implement index-driven entity resolution
- Build wiki.gg acquisition pipeline
- Acquire all base Pals
- Validate transcript entity matching
- Evaluate QA readiness

### What was actually completed

| Work | Status | Evidence |
|------|--------|----------|
| Entity index (159 Pals) | ✅ Complete | `kb/entities/pals/_index.yaml` |
| Index-driven record resolution | ✅ Complete | `palworld_kb/records.py` — no hardcoded paths |
| Structured frontmatter fields | ✅ Complete | stats, movement, WS, mount, PS on 4 Pals |
| wiki.gg acquisition parser | ✅ Complete | `palworld_kb/acquisition/web/` — 3 modules |
| 10-Pal pilot | ✅ Complete | Verified 100% accuracy on 4 reviewed controls |
| 30-Pal trial | ✅ Complete | Zero warnings, stop conditions none triggered |
| **115 base Pal proposals** | ✅ **Complete** | `_internal/proposals/factual/wiki-gg-pal-all/` |
| Technology index generator | ✅ Complete | `scripts/generate_technology_index.py` |
| Mount mechanic record | ✅ Complete | `kb/mechanics/mounting.md` |
| Advice integration (6 records) | ✅ Complete | `kb/advice/flying-mounts.jsonl` |
| 23-question QA evaluation | ✅ Complete | 100% pass rate |
| Transcript Pal-name audit | ✅ Complete | `agent-reports/analysis/transcript-pal-name-audit.md` |
| Handoff entry in README | ✅ Complete | "Acquisition Handoff" section |
| Git commit + push | ✅ Complete | `44f2380` pushed to `origin/main` |
| 280 tests passing | ✅ Verified | `uv run python -m pytest tests/ -v` |
| Validator clean | ✅ Verified | 56 files pass |

### Authoritative decisions
- `docs/knowledge-flow-specification.md` is the authoritative architecture
- `docs/hermes-kb-work-plan.md` is partially superseded by it
- Saddle entity owns unlock level/recipe; Pal entity owns stats/movement
- Advice is separate from canonical facts (YouTube is not a fact source)
- `{source:}` always references a document record, never an entity ID
- Recognition variants are not canonical aliases
- No auto-promotion of unverified facts
- Category-batch ingestion over ad hoc or exhaustive

### Work that must not be repeated
- 115-Pal acquisition batch (already done)
- 30-Pal trial (already passed)
- 10-Pal pilot (already verified)
- Transcript Pal-name audit (already completed)
- Parser research and field follow-up (already implemented)
- All design decisions above are stable

---

## 2. Prior-Session Decisions That Remain Authoritative

| Decision | Source | Status |
|----------|--------|--------|
| `docs/knowledge-flow-specification.md` is architecture authority | AGENTS.md + doc header | ✅ Active |
| wiki.gg is primary factual backbone | knowledge-flow §2 | ✅ Active |
| YouTube is advice layer only | knowledge-flow §3 | ✅ Active |
| Saddle owns unlock; Pal owns stats | knowledge-flow §4 | ✅ Active |
| `{source:}` must be document record, not entity ID | knowledge-flow §4 | ✅ Active |
| Category-batch ingestion | acquisition-scaling-plan | ✅ Active |
| No medium-risk auto-promotion | wiki-gg-pal-parser-pilot | ✅ Active |
| Recognition variants are not aliases | knowledge-flow §8 | ✅ Active |
| Comparison stays within advice records | knowledge-flow §10 | ✅ Active |
| Case-insensitive matching for transcripts | transcript-pal-name-audit | ✅ Active |

---

## 3. Documentation Inventory and Classification

### Authoritative and current

| Document | Location | Notes |
|----------|----------|-------|
| README.md | `/README.md` | Has Acquisition Handoff section. Needs minor updates for proposal paths. |
| AGENTS.md | `/AGENTS.md` | Current. References knowledge-flow.md. |
| knowledge-flow-specification.md | `/docs/knowledge-flow-specification.md` | **Single most important doc. Everything references this.** |
| mount mechanic record | `kb/mechanics/mounting.md` | Canonical factual record. |
| 115 Pal proposals | `_internal/proposals/factual/wiki-gg-pal-all/` | The deliverable. |
| technology index | `generated/indexes/technology-unlocks.yaml` | Generated, stable. |
| advice records | `kb/advice/flying-mounts.jsonl` | 6 reviewed records. |

### Current but incomplete

| Document | Location | What's missing |
|----------|----------|----------------|
| README.md section "Repository Structure" | `/README.md` | Missing entries for `palworld_kb/`, `evals/`, `generated/`, `_internal/proposals/`, `tests/`, `docs/` |
| README.md "Current Reality" table | `/README.md` | Test count (280) and validator count (56) out of date |
| AGENTS.md "Adding Knowledge" | `/AGENTS.md` | Doesn't mention proposal pipeline or wiki.gg parser |
| knowledge-flow-specification.md roadmap §18 | `docs/knowledge-flow-specification.md` | Step 1 "finalize ownership" done; step 2 "authority matrix" partial; steps 3-4 partially done; steps 5-10 not started |

### Stale

| Document | Location | Problem |
|----------|----------|---------|
| TODO.md | `/TODO.md` | **Entire file is historical reference.** The 16-phase plan was marked superseded in Session 11 but the file still exists at top level. A future agent could mistake it for current guidance. |
| index.md | `/index.md` | References old data. Needs update to include new records, advice, evals. |
| `docs/site-exploration-2026-07-15.md` | `/docs/` | Informational source study. Not harmful but not currently referenced. |

### Superseded

| Document | Location | Superseded by |
|----------|----------|---------------|
| docs/hermes-kb-work-plan.md | `/docs/` | knowledge-flow-specification.md (header already marks this) |
| Old 16-phase plan in TODO.md | `/TODO.md` | knowledge-flow-specification.md §18 |
| agent-reports/current-state.md | `/agent-reports/` | Multiple newer reports supersede the counts |
| agent-reports/coverage-and-organization.md | `/agent-reports/` | Older design proposal |

### Historical reference (keep as evidence)

| Document | Location | Why keep |
|----------|----------|----------|
| site-exploration-2026-07-15.md | `/docs/` | Source-shape analysis evidence |
| hermes-kb-work-plan.md | `/docs/` | Procedural detail (rate limits, branch naming) |
| All design reports | `/agent-reports/design/` | Design reasoning evidence |
| All implementation reports | `/agent-reports/implementation/` | Implementation history |
| Pilot proposals | `_internal/proposals/factual/wiki-gg-pal-pilot/` | 10-Pal pilot artifacts |
| Trial-30 proposals | `_internal/proposals/factual/wiki-gg-pal-trial-30/` | 30-Pal trial artifacts |

### Candidate for cleanup or demotion

| Document | Proposal |
|----------|----------|
| TODO.md | Demote to `_internal/` or add stronger superseded header. Remove 16-phase plan entirely. |
| index.md | Update or demote to reference only (`docs/` or remove). Current content is partially stale. |
| `docs/` directory | Currently gitignored. Works as intended. No change needed. |

---

## 4. Contradictions and Stale Guidance

| Contradiction | Location | Fix |
|---------------|----------|-----|
| TODO.md still says 16-phase plan at top level | `/TODO.md` | Header says superseded but file is too prominent. A future agent scanning the repo root will find this before finding knowledge-flow-specification.md. |
| `sources/documents/doc-wiki-gg-flying-mounts.md` still exists | `sources/documents/` | Already marked `superseded_by: doc-wiki-gg-rideable-pals`. Acceptable. |
| README.md "Source-type roles" table references "written guides" and "Reddit" as current | `README.md` | Written guide and Reddit acquisition are deferred. The table should note deferral. |
| AGENTS.md "Adding Knowledge" section references `_inbox/` only | `AGENTS.md` | Doesn't mention wiki.gg proposals or the review pipeline. |
| `current-state.md` says 45 files, 0 verified facts | `agent-reports/` | The repo now has 280 tests, 56 validator checks, 115 proposals, mounting mechanic, advice layer. That report is historical. |

---

## 5. Proposed Document Updates

| File | Action | Reason | Before close? |
|------|--------|--------|---------------|
| TODO.md | Add strong "HISTORICAL REFERENCE — DO NOT USE" header at top. Move to `_internal/` or keep but add explicit cross-link to knowledge-flow-specification.md §18 as the active roadmap. | Prevents future agents from following stale plans. | ✅ Yes |
| index.md | Either update with current entity/record counts or add a note referencing AGENTS.md and knowledge-flow-specification.md as the authoritative navigation. | Stale counts confuse agents. | ✅ Yes |
| agent-reports/current-state.md | Add a header noting it's historical (from 2026-07-11) and link to newer reports. | Prevents use of stale counts. | Optional |
| README.md | Update test/validator counts. Add `evals/`, `generated/`, `_internal/proposals/` to repository structure. | Accuracy. | ✅ Yes |
| AGENTS.md | Add wiki.gg proposal pipeline to "Adding Knowledge" section. | Missing workflow. | ✅ Yes |

---

## 6. Proposed Roadmap and TODO Update

### Current state vs TODO.md plan

The TODO.md 16-phase plan was designed when the KB had:
- 0 verified facts
- 45 files
- No wiki.gg parser
- No proposals
- No advice

The repo now has:
- 115 base Pal proposals
- 280 tests
- 4 canonical Flying Mount entities
- 4 saddle entities
- Mounting mechanic
- Advice records
- QA evaluation
- Transcript audit

**The 16-phase plan is entirely superseded.** It should be replaced with:

### Recommended next milestone sequence (post-acquisition)

1. **Proposal review and canonical promotion** — Review the 115 base Pal proposals. Promote manually reviewed records to `kb/entities/pals/` with proper frontmatter, `{source:}` tags, version, and provenance. This is the critical gate between "acquired data" and "canonical knowledge."

2. **Provenance retention design** — Ensure that promoted records retain per-field provenance linking back to the wiki.gg source document and revision ID.

3. **Conflict handling** — Decide how PalDB enrichment intersects with wiki.gg data. Build the conflict detection mechanism.

4. **Batch review workflow** — Establish the review/promote/rollback workflow for batches rather than individual Pals.

5. **Vanwyrm saddle entity creation** — Following the Nitewing Saddle pattern, create Vanwyrm Saddle, Beakon Saddle, Ragnahawk Saddle entities with structured frontmatter.

6. **All saddle item acquisition** — After saddle entities are well-defined, acquire remaining saddle/gear items from wiki.gg.

7. **Expand advice layer** — Process additional YouTube transcripts for the Flying Mounts slice.

### Explicitly deferred
- Reddit ingestion (no timeline)
- Game8 acquisition (no timeline)
- PalDB enrichment scripts (no timeline)
- Full 159-Pal canonical promotion (blocked on review workflow design)

---

## 7. Current Git State

| Check | Result |
|-------|--------|
| Working branch | `main` |
| Remote | `origin` → `github.com/wguDataNinja/palworld-kb.git` |
| Upstream tracked | Yes — `origin/main` |
| Uncommitted changes | 1 file: `logs/agent-log.md` |
| Staged changes | None |
| Untracked files (non-ignored) | None |
| Commits ahead of remote | 0 (pushed) |
| Last commit | `44f2380` — on both local and remote |
| `_internal/raw/` ignored? | ✅ Yes — in `.gitignore` |
| Stale local branches | None (single branch) |
| Local commits since last push | 0 |
| Working tree differs from origin/main? | Only `logs/agent-log.md` |

This is a clean state. The only uncommitted file is the agent log, which is expected mid-session.

---

## 8. Proposed Git Cleanup Plan

### Safe housekeeping (no review needed)

| Action | Reason | Risk | Rollback |
|--------|--------|------|----------|
| Commit `logs/agent-log.md` | Standard session close | None | `git revert` |
| `git fetch --prune origin` | Remove stale remote refs | None | N/A |

### Requires review

| Action | Reason | Risk |
|--------|--------|------|
| Remove stale `index.md` or mark it historical | Stale counts mislead agents | Low — AGENTS.md is the real entry point |
| Move TODO.md to `_internal/` or add stronger historical header | Prevents misuse of superseded plan | Low — header-only change |
| Delete old `_internal/proposals/factual/wiki-gg-pal-pilot/` and `trial-30/` proposals | Duplicated by `pal-all/` | Low — but keep for historical evidence |
| Remove old `agent-reports/current-state.md` | Stale data | Low — but keep for evidence |

### Do not do automatically

| Action | Why |
|--------|-----|
| Force-push | Would change public history |
| Rebase shared history | Others may have pulled |
| Delete branches | Only `main` exists |
| Remove evidence artifacts | Reports are audit trail |
| Alter canonical records | Schema not finalized |
| Delete proposal files | Review not completed |
| Move `docs/` files | `docs/` is gitignored; content is accessible |

---

## 9. Recommended Target Documentation Structure

After cleanup:

```
Top-level (what an agent sees first):
├── AGENTS.md           — Agent contract, search order, answering rules
├── README.md           — Repo structure, acquisition handoff, source roles
├── docs/
│   ├── knowledge-flow-specification.md  — AUTHORITATIVE ARCHITECTURE
│   ├── hermes-kb-work-plan.md           — Partially superseded (procedural reference)
│   └── site-exploration-2026-07-15.md   — Source study (historical)
├── TODO.md             — MUST be clearly marked as historical or removed

Agent-facing:
├── AGENTS.md           — Search, answering, confidence, version
├── kb/                 — Canonical knowledge
├── generated/          — Derived indexes
├── sources/            — Provenance records
├── palworld_kb/        — Retrieval and analysis code

Implementation evidence:
├── agent-reports/
│   ├── design/         — Architecture decisions
│   ├── implementation/ — What was built and why
│   ├── evaluation/     — QA results
│   └── analysis/       — Corpus and data analysis
├── _internal/
│   ├── proposals/
│   │   ├── factual/    — Acquisition proposals
│   │   ├── aliases/    — Transcript aliases
│   │   └── studies/    — YouTube advice study
│   └── source-shape-study-2026-07-15/  — Source analysis (historical)

Validation:
├── tests/              — 280 tests (growing)
├── evals/              — QA evaluation questions
├── scripts/validate.py — Repository validator

Not tracked:
└── _internal/raw/      — Raw API responses (gitignored, regenerable)
```

---

## 10. Risks and Unresolved Questions

| Risk | Mitigation |
|------|------------|
| Future agent finds TODO.md before knowledge-flow.md | Add stronger header to TODO.md or move it |
| Proposal review workflow not yet designed | Identified as next milestone |
| 115 proposals could sit unreviewed | Review design should be the immediate next task |
| PalDB enrichment not started | Deferred — not blocking |
| Game8 not evaluated for unique value | Deferred — not blocking |
| Dual `_index.yaml` files (pals vs entities) | Known issue — need consolidation design |
| Stale document record for flying-mounts URL | Already marked superseded |

---

## 11. Exact Recommended Next Task

**Task:** "Canonical promotion design for base Pal proposals"

**Purpose:** Design and implement the review pipeline that moves wiki.gg proposals from `_internal/proposals/factual/wiki-gg-pal-all/` into canonical `kb/entities/pals/` records.

**Scope:**
1. Define what a promoted Pal record looks like (frontmatter + sections)
2. Design the review workflow (batch reviews, field-level auto-promotion, conflict flags)
3. Build a proposal-to-canonical promoter script
4. Validate promoted records against the existing 4 canonical Pals
5. Promote 10-20 representative Pals as a pilot
6. Document the promotion workflow in AGENTS.md

**Non-goals:**
- No new acquisition
- No PalDB enrichment
- No advice processing
- No YouTube fetching
- No schema changes

---

## 12. Summary for Buddy

**Repo state:** Clean. 1 uncommitted file (`logs/agent-log.md`). 280 tests pass. 56 validator checks pass. 115 base Pal proposals ready for review.

**Docs problem:** TODO.md still exists at top level with a superseded 16-phase plan. It needs demotion or a stronger historical marker. `index.md` has stale counts. `README.md` repository structure section is incomplete.

**Git state:** Clean single branch (`main`) pushed to `origin`. No stale branches or untracked files. `_internal/raw/` correctly gitignored.

**Recommended next work:** Design the proposal-to-canonical promotion workflow. The acquisition pipeline is built and validated. The next bottleneck is moving 115 proposals into canonical `kb/` records with review discipline.
