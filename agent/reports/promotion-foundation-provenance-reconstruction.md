## Retrospective Reconstruction — Canonical Promotion Foundation

**Status:** Retrospective reconstruction (not original task documentation)
**Date:** 2026-07-22
**Author:** Hermes Agent

### Original task prompt NOT FOUND

The original task prompt (`agent/inbox/2026-07-17-codex-promotion-foundation.md`) does not exist in the repository. The staged `agent/INDEX.md` references it by path, but the file was never created or was not preserved.

### Original result report NOT FOUND

The original result report (`agent/reports/2026-07-17-codex-promotion-foundation.md`) does not exist in the repository. The staged `agent/INDEX.md` references it by path, but the file was never created or was not preserved.

### Sources of evidence used

| Source | Location | What it provides |
|--------|----------|-----------------|
| agent-log.md | `logs/agent-log.md` (committed in HEAD) | Session 20 entry: "Promotion pipeline source code restored from stash and proven (59 tests passing)" |
| SESSION_JOURNAL.md | `agent-reports/SESSION_JOURNAL.md` (untracked) | Row for unnumbered 2026-07-17 task: "Implemented and validated the promotion foundation: versioned schemas, snapshot retention, deterministic planner/diff, atomic apply/rollback, CLI, pilot fixtures, 59 tests." Assessment: "CONDITIONAL GREEN LIGHT FOR PILOT" with note "GPT acceptance not yet recorded" |
| Session 20 retrospective | `agent/reports/session-20/00-orchestration-experiment-retrospective.md` (untracked) | Confirms pipeline was "restored from stash" during Session 20. Lists all 9 modules, 4 schemas, 59 tests as existing artifacts. |
| Stash TODO.md changes | `stash@{0}` | Lists completed promotion foundation features: versioned schemas, validators, snapshot retention, deterministic planner, diff generation, decision gating, stale-target rejection, atomic apply with rollback, audit log, CLI with 10 commands, pilot fixtures, 59 tests. |
| Implementation code | `palworld_kb/promotion/` (staged) | The actual implemented code from which requirements can be inferred |

### Facts known about the task

| Property | Value |
|---|---|
| **Date** | 2026-07-17 (unnumbered session, later associated with Session 19) |
| **Agent** | Codex (GPT) |
| **Scope** | Canonical promotion pipeline: schemas, validator, planner, apply/rollback, snapshot retention, audit, CLI, test fixtures |
| **Validation** | "59 tests passing" at creation; 59 test_foundation tests pass at discovery |
| **Acceptance status** | Journal says "CONDITIONAL GREEN LIGHT FOR PILOT" but notes "GPT acceptance not yet recorded" |
| **Pipeline provenance** | Code was "restored from stash" during Session 20, meaning it was created in an earlier session, stashed, then rediscovered. |

### Requirements inferred from implementation (not documented in any surviving task artifact)

| Requirement | Inferred from |
|---|---|
| Versioned schemas with proposal.v1, decision.v1, manifest.v1, audit.v1 | schema_version constants in schemas.py |
| Content-addressable snapshot integrity (sha256:hex format) | compute_hash() in schemas.py |
| Review-decision gating (only accepted decisions can plan) | plan() in planner.py |
| Stale-target detection via hash preconditions | plan() and apply_manifest() checks |
| Deterministic planner (same inputs → same manifest) | Hash-ordered operations in plan() |
| Append-only audit log with linked-head chain | audit.py |
| Atomic apply with before-image backup | apply.py |
| Rollback with conflict detection and inverse operations | rollback_manifest() in apply.py |
| Field-level diff for human review | diff.py |
| CLI with 10+ subcommands | promotion_cli.py |

### Requirements NOT recoverable

No surviving document defines:
- The intended batch size for promotion
- Whether the pipeline should integrate with the main `palworld-kb` CLI
- Whether source document creation should be part of promotion
- The expected review workflow (how decisions flow from reviewer to pipeline)
- Whether bulk promotion should be allowed in any form
- The exact acceptance criteria beyond "59 tests passing"

### Validation history

- At creation (2026-07-17): "59 tests passing" per journal
- At Session 20 discovery (2026-07-19): "59 tests restored, all passing" per agent-log
- At P0-B review (2026-07-22): 59 promotion tests pass; 338/339 total tests pass (1 failure = uv not in PATH)
- After P0-C corrections (2026-07-22): 72 promotion tests pass (13 new tests added for path safety, multi-op, dry-run)

### Formal acceptance

**Still pending.** The journal assessment "CONDITIONAL GREEN LIGHT FOR PILOT" is the closest to acceptance but was never formalized. The condition ("workflow remediation required before product work can proceed") was addressed by Session 19 workflow remediation (stashed) but that remediation was never applied to the working tree.

### References

- [Session 20 retrospective](session-20/00-orchestration-experiment-retrospective.md) — describes pipeline "restored from stash"
- [SESSION_JOURNAL.md](../../agent-reports/SESSION_JOURNAL.md) — row for unnumbered 2026-07-17 task
- [Agent log](../../logs/agent-log.md) — Session 20 entry describing pipeline state
