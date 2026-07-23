# Task 01 — Pal Coverage Gap Inventory

## Read first

- `AGENTS.md` — specifically: Reporting Discipline, Adding Knowledge, Git Policy, Work Tracking, Journal workflow
- `ROADMAP.md` — Chunk 2 definition
- `docs/knowledge-flow-specification.md` — architecture authority, source roles, canonical/proposal separation
- `kb/entities/pals/_index.yaml` — current Pal index (161 entries)
- `_internal/proposals/factual/wiki-gg-pal-all/` — acquired proposals directory

## Objective

Produce a status inventory for every Pal index entry, reconciling the 161 index entries against the 115+ acquired wiki.gg proposals and existing canonical records. Answer: what state is each Pal in?

## Context

The roadmap assumes 159 index entries and 115 acquired proposals. Verified reality: **161 index entries**, **159 proposal yamls**, **4 existing canonical records**. The gap between "we have proposals" and "we have canonical coverage" must be explicit before promotion work can be scoped. This task does NOT promote or modify any files — it's a read-only survey.

## Scope

Allowed:
- Read `_index.yaml` (161 entries)
- Read `_internal/proposals/factual/wiki-gg-pal-all/` (159 proposal yamls)
- Read existing `kb/entities/pals/*.md` files to determine canonical status
- Write one result report to `agent/reports/session-0/01-pal-coverage-inventory.md`
- Run `python3 scripts/validate_agent_outputs.py` after report is written
- Append a log entry to `logs/agent-log.md`

## Do Not

| Gate source | Constraint | Rationale |
|---|---|---|
| AGENTS.md L123-126 | Do NOT promote any proposal to canonical | Requires human review first |
| AGENTS.md L137-138 | Do NOT re-fetch or re-normalize base Pals | Acquisition is complete |
| AGENTS.md L142 | Do NOT commit anything | Git write requires explicit instruction |
| AGENTS.md L85-89 | Do NOT invent stats, values, or drop rates | Content discipline rule |
| AGENTS.md L111-113 | Do NOT write report only to `_internal/` | Must be in `agent/reports/` for durability |
| Ivy portfolio work protocol | Do NOT modify `_index.yaml`, proposals, or canonical records | Read-only task |

## Validation

1. Report must list every index entry with its status category
2. Status categories: `canonical`, `proposal_pending_review`, `acquisition_missing`, `deferred`, `rejected`, `conflict_hold`, `unclassified`
3. Inclusion counts must sum to 161
4. `python3 scripts/validate_agent_outputs.py` must pass
5. Report must be at `agent/reports/session-0/01-pal-coverage-inventory.md`
6. Log entry must be appended to `logs/agent-log.md`

## Result Report

Write to `agent/reports/session-0/01-pal-coverage-inventory.md` with:

- **Session:** 0
- **Task:** 01 — Pal coverage inventory
- **Repository:** palworld-kb
- **Prompt source:** `agent/inbox/session-0/01-pal-coverage-inventory.md`
- **Status:** Completed / Partial / Blocked
- **Objective:** As stated above
- **Sources inspected:** Files and directories examined
- **Changes made:** None — read-only. Report and log only.
- **Validation:** Results of validator script, inclusion count check
- **Findings:** Per-Pal status breakdown, summary table, notable gaps
- **Assumptions:** Any uncertainties about classification
- **Blockers:** What stopped full completion
- **Git state:** Current branch + SHA, noting that no files were changed
- **Next handoff:** Recommended next task based on findings

## Delegation

Target agent: OpenCode (plan mode first pass)

## After Completion

Hermes will:
1. Verify the report exists and contains required fields
2. Re-run validator to confirm pass
3. Check scope fidelity — no files modified outside allowed set
4. Append a PENDING_GPT_REVIEW journal row to `agent-reports/SESSION_JOURNAL.md`
5. Surface findings as a checkpoint

Do NOT skip delegation. Do NOT write the report yourself.
