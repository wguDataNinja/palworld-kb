---
id: agent-report-session-23-09-documentation-audit
title: Full Documentation Audit — Session 23–25 Post-Completion
date: 2026-07-24
agent_type: opencode
session: session-23
task: 09
status: complete
---

# Full Documentation Audit — Session 23–25 Post-Completion

Audits every meaningful documentation file against the completed work of
sessions 23–25 and the newer visual-evidence design discussion.

---

## 1. Current Authority Documents

These documents remain accurate and should be treated as the authoritative
hierarchy (in descending order):

| Rank | Document | Role | Status |
|------|----------|------|--------|
| 1 | `docs/knowledge-flow-specification.md` | Architecture authority — source roles, fact/advice separation, retrieval | ✅ Keep unchanged |
| 2 | `../sts-workbench/docs/CROSS_REPOSITORY_CONTRACT.md` | Cross-repository integration contract (ownership, boundaries, compatibility policy) | ✅ Keep (STS-owned) |
| 3 | `docs/IMPLEMENTATION_ROADMAP_2026-07-24.md` | Current operational roadmap — gate-based execution plan | ✅ Keep unchanged |
| 4 | `AGENTS.md` | Agent operating rules, search order, answering rules, reporting discipline | ✅ Keep unchanged |
| 5 | `palworld_kb/README.md` | Public CLI surface, contract versions, supported operations, installation | ✅ Keep unchanged (most current operational doc) |

---

## 2. Documents Requiring Updates

### 2.1 `README.md` (root)

**Status:** UPDATE — many sections reference pre-Session-23 state.

**Stale sections:**

- **Lines 29–55 (Repository Structure):** Correct directory structure but
  omits that `kb/topics/` now has 6 files (combat-preparation-planning.md,
  player-progression-planning.md, base-operations-planning.md, etc.), not 2.
  The directory listing is stable enough to keep as-is — it describes the
  *intended* structure, not a file count.

- **Lines 90–108 (Confidence Values, Claim Status, Verification Methods):**
  Accurate but could reference the more current `AGENTS.md` sections.

- **Lines 134–152 (Record Depth, Status Values):** Still accurate.

- **Lines 332–349 (Current Reality table):** **Significantly stale.**
  Claims "12 entity files + 3 mechanic records + 2 topic files" (now ~20+,
  6 mechanics, 6 topics). Claims "Cake/Base-Building vertical slices"
  deferred — all three exist. Claims "280 tests" — now 568.

- **Lines 351–360 (What does not yet exist):** Stale. "Breeding/Cake/Base-
  Building vertical slices" now exist. "Entity records for locations" still
  true. Add "Equipment item records" and "Encounter evidence hardening."

- **Lines 412–425 (Technology as emerging index):** Describes progression
  relationship in future tense. This now exists as an implemented planner
  (`palworld_kb/progression/`) with a published knowledge product.

- **Lines 430–466 (Research Status table):** Stale. "Technology as progression
  index" was "research observation" — now implemented. "LLM-driven UI
  composition" is undocumented research not in this table.

- **Lines 468–482 (Validation):** Says `uv run pytest tests/ -v` — should
  also mention `python3 scripts/validate.py` and the test count (568).

**Proposed edits:**
1. Update Current Reality tables to reflect 568 tests, 6 topics, 5+ domain planners.
2. Replace "What does not yet exist" with current gap list.
3. Update Research Status table.
4. Add a "See `docs/IMPLEMENTATION_ROADMAP_2026-07-24.md` for current execution plan" reference at top.

### 2.2 `ROADMAP.md`

**Status:** ALREADY SUPERSEDED — the banner at line 1 correctly points to
`docs/IMPLEMENTATION_ROADMAP_2026-07-24.md`. No content changes needed.
This is a historical document.

### 2.3 `STS_HANDOFF_RESPONSE.md`

**Status:** ALREADY SUPERSEDED — the banner (lines 3–8) correctly references
the Cross Repository Contract and implementation roadmap. The remainder remains
useful as a contract-detail reference. No edits needed.

### 2.4 `docs/palworld-integration-roadmap.md`

**Status:** DEMOTE TO ARCHIVE.

**Problems:**
- Claims `docs/knowledge-flow-specification.md` §18 is "now replaced by this
  two-phase plan" — superseded by `docs/IMPLEMENTATION_ROADMAP_2026-07-24.md`.
- Describes Phase 1 (canonical ingestion) and Phase 2 (STS integration) as
  sequential — the actual work was parallel.
- References LLM-driven UI composition and six view types that are speculative.
- **283 lines of speculative design and superseded sequencing** still live
  at the `docs/` root, where a future agent would treat it as current guidance.

### 2.5 `docs/design/llm-ui-composition.md`

**Status:** RESEARCH — correctly placed in `docs/design/`. However, it is not
listed in any design-status table and has no frontmatter or status label.

### 2.6 `index.md`

**Status:** UPDATE — only covers pre-Session-23 content (4 flying mounts, 2 topics,
2 mechanics). Missing:
- Breeding system (PW-MECH-breeding exists but not linked as implemented)
- Base operations planner knowledge product
- Combat preparation planner knowledge product
- Player progression planning knowledge product
- Session 23–25 report references

### 2.7 `TODO.md`

**Status:** UPDATE — says "Breeding/Cake/Base-Building vertical slices (not
started)" — all three exist. Only covers promotion foundation (pre-Session-23).
Should either be removed (roadmap is the planning authority) or updated.

### 2.8 `agent/INDEX.md`

**Status:** UPDATE — missing Session 24 and 25 prompt/report references.
Currently dirty — will be committed with other uncommitted evidence.

### 2.9 `logs/agent-log.md`

**Status:** UPDATE — missing Session 24 and 25 entries. Currently dirty.

---

## 3. Documents to Archive or Demote

| Document | Destination | Rationale |
|----------|------------|-----------|
| `docs/palworld-integration-roadmap.md` | `docs/archive/` | Superseded two-phase plan; refers to LLM UI composition as approved scope |
| `TODO.md` | Remove or replace | Stale; says breeding/cake/base-building "not started" |
| `docs/hermes-kb-work-plan.md` | `docs/archive/` | Pre-knowledge-flow spec, historical only |
| `docs/site-exploration-2026-07-15.md` | `docs/archive/` | Time-specific site exploration notes |

Keep unchanged but with superseded banners:
- `ROADMAP.md` — Already has banner
- `STS_HANDOFF_RESPONSE.md` — Already has banner
- `README.md` root — Needs update, not archive

---

## 4. Missing Documents

### 4.1 `docs/VISUAL_EVIDENCE_RESEARCH.md`

**NEEDED.** The visual-evidence discussion introduced substantial new ideas
(Pal summary cards, item cards, recipe cards, comparison views, multi-card
layouts, source HTML vs. structured JSON vs. normalized cards, licensing/open
questions) that have no documented home. Currently they exist only in
conversation.

**Do not merge into authoritative specs until architecture is chosen.**

### 4.2 Current capability matrix

**PARTIALLY EXISTS.** `palworld_kb/README.md` lists 7 operations but does not
cross-reference evidence quality (which operations have verified source docs,
which are heuristic). A capability matrix mapping operation → evidence quality
→ stability → STS lock status would prevent integration surprises.

### 4.3 Source/provenance policy

**PARTIALLY EXISTS.** `docs/knowledge-flow-specification.md` §2 covers source
authority. `AGENTS.md` covers per-section tags. But there is no consolidated
document answering "what sources are retained, what are their license terms,
and what attribution is required." This matters for visual evidence (wiki.gg
image hotlinking).

### 4.4 Visual-artifact contract proposal

**DO NOT CREATE YET.** Premature until architecture is selected.

### 4.5 Current repository handoff

**EXISTS** as `STS_HANDOFF_RESPONSE.md` (superseded) and
`../sts-workbench/docs/CROSS_REPOSITORY_CONTRACT.md` (current). No new
handoff needed.

---

## 5. Contradictions Found

| Contradiction | Files Involved | Resolution |
|--------------|----------------|------------|
| "Breeding/Cake/Base-Building not started" vs. all three implemented | `TODO.md` line 38 vs. `kb/` content | TODO.md is stale |
| "12 entity files" vs. ~20 actual | `README.md` line 339 vs. actual file count | Update README.md |
| "280 tests" vs. 568 actual | `README.md` line 347 vs. test output | Update README.md |
| "Two-phase plan supersedes §18" vs. IMPLEMENTATION_ROADMAP supersedes both | `docs/palworld-integration-roadmap.md` line 5 vs. `docs/IMPLEMENTATION_ROADMAP_2026-07-24.md` | Archive palworld-integration-roadmap.md |
| Progression described as "emerging concept / research observation" vs. fully implemented | `README.md` line 448 vs. `palworld_kb/progression/` | Update README.md |
| Entity count claimed differently across documents | README.md (159), ROADMAP.md (159), palworld-integration-roadmap.md (111 base + 48 variants) | ROADMAP.md has 159; integration roadmap has 159 split differently — both are consistent if you understand the split |
| Progression operations as "internal/experimental" in STS_HANDOFF_RESPONSE vs. being capability-advertised in `palworld_kb/cli.py` | `STS_HANDOFF_RESPONSE.md` line 57 vs. `palworld_kb/cli.py` line 36–38 | Session 25 fixed this: they are now rejected as unsupported_operation. The STS_HANDOFF_RESPONSE.md superseded banner addresses this. |

---

## 6. Proposed Documentation Hierarchy

```
docs/knowledge-flow-specification.md          ← ARCHITECTURE AUTHORITY
├── AGENTS.md                                 ← AGENT BEHAVIOR
├── docs/IMPLEMENTATION_ROADMAP_2026-07-24.md  ← CURRENT ROADMAP
├── ../sts-workbench/docs/CROSS_REPOSITORY_CONTRACT.md  ← INTEGRATION CONTRACT
├── palworld_kb/README.md                     ← PUBLIC CLI SURFACE
├── docs/VISUAL_EVIDENCE_RESEARCH.md (NEW)     ← VISUAL RESEARCH (separate from spec)
├── docs/design/                               ← RESEARCH & DESIGN
│   ├── llm-ui-composition.md                 ← speculative, no authority
│   └── ... (future visual evidence notes)
├── docs/archive/                              ← SUPERSEDED DOCUMENTS
│   ├── palworld-integration-roadmap.md
│   ├── hermes-kb-work-plan.md
│   └── site-exploration-2026-07-15.md
├── ROADMAP.md                                ← HISTORICAL (banner present)
├── STS_HANDOFF_RESPONSE.md                   ← HISTORICAL (banner present)
└── agent/                                     ← OPERATIONAL EVIDENCE (not authority)
```

Key rules:
- `docs/` root = current approved guidance only
- `docs/design/` = speculative research, no execution authority
- `docs/archive/` = superseded documents preserved for history
- `agent/` = operational evidence, not project authority (unchanged)

---

## 7. Recommended Cleanup Order

| Priority | Action | Depends on |
|----------|--------|------------|
| P0 | Archive `docs/palworld-integration-roadmap.md` to `docs/archive/` | None |
| P1 | Create `docs/VISUAL_EVIDENCE_RESEARCH.md` with current speculative ideas (see §8) | Approval to treat as research |
| P2 | Update `README.md` root — Current Reality table, gap list, test count | P0 (reduces confusion) |
| P3 | Update `index.md` with Session 23–25 content | None |
| P4 | Stub/update `TODO.md` or add "see IMPLEMENTATION_ROADMAP" banner | None |
| P5 | Commit Session 24–25 evidence files | None |
| P6 | Add `docs/archive/` directory and migrate | P0 |
| P7 | Archive `docs/hermes-kb-work-plan.md`, `docs/site-exploration-2026-07-15.md` | P6 |
| P8 | Update `agent/INDEX.md`, `logs/agent-log.md` for Session 24–25 | P5 |

---

## 8. Proposed Outline for `docs/VISUAL_EVIDENCE_RESEARCH.md`

```
# Visual Evidence Research — Palworld KB

**Status:** Research observations. Not an approved architecture or implementation plan.

## Purpose
Explore how Palworld KB could expose structured visual evidence for use by
the STS Workbench browser UI.

## Ownership boundary (unchanged)
- Palworld KB: domain truth, source normalization, evidence provenance,
  available visual artifacts (public image URLs, structured data)
- STS Workbench: rendering, layout, presentation, user interaction

## Visual types under consideration
- Pal summary card (image, element, stats, work suit, partner skill, mount)
- Item card (image, category, recipe, tech level)
- Armor card (defense, element resist, set bonuses)
- Weapon card (attack, element, ammo)
- Recipe card / recipe collection (materials grid, workbench)
- Movement statistics table
- Drops table
- Breeding information card
- Technology unlock tree

## Design approaches — no architecture selected
1. Source HTML reuse (proxy/embed existing wiki.gg card HTML)
   - Pros: minimal Palworld change
   - Cons: CSP, CORS, hotlinking, layout control, attribution
2. Structured source JSON (extract existing wiki.gg infobox → serve as JSON)
   - Pros: clean data, reusable
   - Cons: extraction pipeline, schema design, version tracking
3. Project-owned normalized cards (Palworld KB defines canonical card schema)
   - Pros: full control, stable contract
   - Cons: schema maintenance, data duplication
4. Hybrid (structured source JSON + project-owned presentation hints)

## Layout considerations
- Single card
- Two-card comparison (e.g., side-by side pal_spec)
- Multi-card grid (e.g., recipe collection)
- Vertical scroll (e.g., unlock timeline)

## Open questions
- Licensing and attribution for wiki.gg images
- Asset reuse terms (hotlinking, caching, redistribution)
- CSP and CORS constraints from palworld.wiki.gg
- Source stability (URL patterns, image naming conventions)
- Whether palworld.gg is a better source (visually compact, regular)
- Hermes feasibility: navigate source sites, inspect DOM/network,
  identify structured JSON or stable selectors, validate extraction

## Hermes role (proposed)
- Navigate wiki.gg and palworld.gg
- Inspect DOM structure and network calls
- Identify inline JSON-LD, infobox templates, or API responses
- Document stable CSS selectors or data attributes
- Validate extraction approaches against a sample of 5–10 Pals

## Next steps
1. Select architecture approach (requires human decision on licensing/scope)
2. If Hermes investigation approved: bounded investigation of 5 Pal pages
3. If structured data approach: propose schema addition to canonical record
4. If HTML reuse approach: verify CSP/CORS with wiki.gg operators

## Non-goals
- No UI implementation (belongs in STS)
- No rendering or layout design (belongs in STS)
- No asset hosting or proxy (belongs in STS or is out of scope)
```

---

## 9. Changes to Commit Before Hermes Investigation

Before any Hermes browsing or visual-evidence investigation begins, the
following should be committed to ensure a clean, understood starting state:

| File | Action | Reason |
|------|--------|--------|
| `agent/reports/session-24/01-strong-codex-cross-repo-review.md` | Commit | Uncommitted session evidence |
| `agent/reports/session-25/01-architectural-hardening.md` | Commit | Uncommitted session evidence |
| `agent/inbox/session-24/01-strong-codex-cross-repo-review.md` | Commit | Uncommitted prompt |
| `agent/inbox/session-25/01-architectural-hardening.md` | Commit | Uncommitted prompt |
| `_internal/logs/sessions/` | Commit if intentional, or .gitignore | Unexpected tracking — verify intent |
| `agent/INDEX.md` | Update + commit | Missing Session 24–25 entries |
| `logs/agent-log.md` | Update + commit | Missing Session 24–25 entries |
| `agent-reports/SESSION_JOURNAL.md` | Update + commit | Missing Session 24–25 entries |
| `palworld_kb/cli.py` | Commit (already modified) | Session 25 changes |
| `tests/test_cli.py` | Commit (already modified) | Session 25 changes |
| `README.md` | Update + commit | Stale Current Reality table |
| `.gitignore` | Verify `_internal/logs/` is gitignored | Prevents accidental staging |

**Do not** commit any visual-evidence research or speculative design before
the architecture approach is selected and the `docs/VISUAL_EVIDENCE_RESEARCH.md`
outline is reviewed.

---

## 10. Ownership Boundary Reminder

The discussions explored where visual evidence should live. The boundary is
unchanged from the Cross Repository Contract:

| Layer | Owner | Examples |
|-------|-------|----------|
| Domain truth | Palworld KB | Pal stats, elements, recipes, image URLs |
| Source normalization | Palworld KB | wiki.gg extract → canonical field |
| Evidence provenance | Palworld KB | Source ID, locator, confidence |
| Available visual artifacts | Palworld KB | Public image URLs, structured JSON |
| Rendering | STS Workbench | CSS layout, responsive design |
| Layout | STS Workbench | Card, comparison, grid |
| Presentation logic | STS Workbench | Animation, theming, accessibility |
| User interaction | STS Workbench | Click, hover, scroll, keyboard |

Palworld KB provides the **data** for visual evidence.
STS Workbench provides the **display** of visual evidence.
Neither should cross this boundary.
