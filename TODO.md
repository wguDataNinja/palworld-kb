# Palworld KB — Promotion Foundation Phase Complete

The repository now has a complete promotion foundation for canonical ingestion.

## Current State

The 115 base Pal acquisition is **complete**. The **promotion foundation** is now implemented and validated.

### Completed promotion foundation

- ✅ Versioned schemas: proposal.v1, decision.v1, manifest.v1, audit.v1
- ✅ Schema validators for all four record types
- ✅ Raw snapshot retention manifest with content-addressable hashing
- ✅ Snapshot binding and hash verification (prevents promotion on missing/mismatched snapshots)
- ✅ Deterministic promotion planner (repeated plan === identical output)
- ✅ Human-readable field-level diff generation
- ✅ Accept/reject/defer decision gating (only accepted decisions can plan)
- ✅ Stale-target rejection (hash preconditions)
- ✅ Missing/unbound snapshot rejection
- ✅ Atomic apply with before/after hash capture
- ✅ Backup-based failure recovery
- ✅ Manifest-driven rollback with conflict detection
- ✅ Append-only audit log with linked-head chain
- ✅ CLI: `proposal-validate`, `proposal-diff`, `plan`, `apply`, `rollback`, `history`, `snapshot-verify`, `snapshot-bind`, `validate-decision`
- ✅ Pilot fixture set (10 proposals, 5 decisions, canonical pre-states, raw snapshots, snapshot manifest)
- ✅ 59 promotion acceptance tests (339 total, all passing)
- ✅ Dry-run produces no mutations
- ✅ Idempotent reruns (same manifest applied twice succeeds)
- ✅ No bulk promotion capability (pilot-bounded)

### Explicitly deferred

- Bulk canonical promotion (all 159 Pals) — blocked on human review decisions
- KB review UI — separate task
- Reddit ingestion (no timeline)
- Game8 acquisition (no timeline)
- PalDB enrichment scripts (no timeline)
- Breeding/Cake/Base-Building vertical slices (not started)

---

## Superseded 16-Phase Plan (Historical Reference)

The content below is the original 16-phase plan from earlier project planning. It is preserved for historical reference only and does not represent current guidance.

Palworld KB — Remaining Plan to Agent-Ready Q&A

Operating principle

Build the KB in layers:

Verified factual baseline
→ canonical glossary and entity relationships
→ written-guide procedures
→ selected YouTube advice and demonstrations
→ selected Reddit discoveries and troubleshooting
→ normalized canonical knowledge
→ Q&A evaluation

Raw sources are evidence. Canonical Markdown is what the gameplay agent should normally answer from.

Do not let YouTube transcripts, Reddit posts, or wiki pages become the final answer layer by themselves.

[The complete original 16-phase plan follows below, unmodified.]
