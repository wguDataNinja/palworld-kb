> **Superseded operational view.** The authoritative architecture is `docs/knowledge-flow-specification.md`; the current execution roadmap is [`docs/IMPLEMENTATION_ROADMAP_2026-07-24.md`](docs/IMPLEMENTATION_ROADMAP_2026-07-24.md). This file is retained as historical planning context and must not be used to classify current implementation status.
> This document expands the execution chunks for operational sequencing. It does not replace the approved 10-step sequence.

## Critique of Fast Codex

The fast roadmap is directionally good, but it blurs several important boundaries.

- **159 Pals vs 115 acquired proposals:** It assumes review decisions for the 115 acquired Pal proposals unblock promotion of all 159 Pals. That is not proven. The roadmap needs a gap step for the remaining 44 Pal index entries: acquire, mark deferred, or explicitly classify as index-only.
- **Bulk promotion is overstated:** “Promote all 159 Pals” should not be the next durable promise. The safer goal is “promote reviewed, dispositioned Pal records in batches.” Full canonical coverage depends on acquisition completeness and Buddy review.
- **Review methodology is missing:** Human review is named as a blocker, but the roadmap does not define the review rubric, disposition states, conflict policy, or minimum evidence needed for approval.
- **Source-only constraints need to be explicit:** The roadmap mentions a KB review UI but does not constrain it. This repo has no VPS runtime, no DB, no production deployment, and no user-facing web UI. Any review UX must be local, file-backed, CLI/TUI/static artifact, or explicitly deferred.
- **Cross-repo contract risk is underweighted:** `sts-workbench` depends on `palworld.cli.v1` and `palworld.evidence.v1`. CLI/schema changes need compatibility checks before they are treated as local-only work.
- **Architecture concerns are missing:** The roadmap should call out schema evolution, backward compatibility, source versioning, confidence calibration, source conflict handling, canonical/proposal separation, and derived-guide rules.
- **Too much parallel expansion too early:** Item/Structure/Location schemas, new acquisition sources, review UI, and evaluation can proceed only in bounded slices. Otherwise they compete with the actual bottleneck: reviewed canonical Pal content.
- **Evaluation is underspecified:** A Q&A evaluation harness should start with a small golden set tied to existing canonical records, not a broad benchmark that implies coverage the KB does not yet have.
- **Deferred sources need stronger gates:** Reddit, Game8, YouTube advice, and PalDB enrichment should remain gated until source authority, licensing/terms, provenance shape, and conflict handling are settled.
- **Completion criteria need statuses, not just content volume:** “All 159 Pal index entries have a definitive status” is good, but should distinguish canonical, proposal pending review, acquisition missing, deferred, rejected, and source-conflict hold.

# Repository Roadmap

## North Star

Palworld KB becomes a source-only, versioned, provenance-backed Markdown knowledge base where an agent can answer Palworld gameplay questions from reviewed canonical records, with explicit source traceability, confidence, and game/source version awareness.

The durable product is not a deployed app or database. It is a reviewed local knowledge corpus plus schemas, templates, CLI tooling, provenance records, and evaluation evidence that agents can search and cite during gameplay sessions.

## Current State

- 115 base Pal wiki.gg acquisitions are complete.
- The Pal index exists at `kb/entities/pals/_index.yaml` with 159 entries.
- Only a small subset of canonical entity records is populated: 4 Flying Mount Pal/saddle pairs, 2 item records, and supporting mechanic/topic/progression files.
- Knowledge flow specification is accepted architecture authority.
- Promotion foundation is implemented: versioned proposal, decision, manifest, and audit schemas; content-addressable snapshots; deterministic planner; atomic apply with rollback; append-only audit log.
- CLI has 11 promotion/review/snapshot commands.
- Test coverage is strong: 59 promotion acceptance tests and 339 total tests passing in the context packet.
- Provenance model exists from publisher to source document to KB claim.
- Source publisher and document records exist, but source coverage is still narrow.
- Active work is content quality review of acquired Pal proposals and human decisions for promotion.
- Bulk canonical promotion is blocked on Buddy review decisions and on clarifying the status of Pal index entries without reviewed proposals.
- KB review UI has not started and must remain source-only/local unless a separate authority changes scope.
- Reddit ingestion, Game8 acquisition, PalDB enrichment, and breeding/cake/base-building slices remain deferred.

## Dependency Map

- Accepted knowledge-flow specification governs promotion, provenance, confidence, and canonical/proposal separation.
- Review rubric must exist before large review batches can be consistent.
- Each proposal needs a disposition before it can leave the review queue: accepted, rejected, deferred, needs source conflict decision, or needs acquisition repair.
- The 115 acquired proposals do not automatically cover all 159 Pal index entries; remaining entries need inventory and status classification.
- Bulk promotion depends on validated decisions, clean proposal manifests, intact provenance, snapshot verification, and rollback readiness.
- CLI/schema changes must preserve `palworld.cli.v1` and `palworld.evidence.v1` compatibility or intentionally update the cross-repo lock with `sts-workbench`.
- Q&A evaluation can start early only against canonical records; broad gameplay evaluation depends on broader canonical coverage.
- Item, Structure, and Location expansion can begin only as bounded schema/design slices unless it directly supports priority Q&A coverage.
- Review UX depends on settled review states and decision semantics; it must not imply a DB, VPS runtime, or production service.
- Deferred sources require source authority, provenance, conflict, and terms/scope decisions before ingestion work begins.

## Workstreams

1. Pal proposal review, disposition, and canonical promotion
2. Review policy, confidence rules, and source-conflict handling
3. Promotion CLI stability, compatibility, and regression coverage
4. Pal coverage gap closure for all 159 index entries
5. Minimal Q&A evaluation over reviewed canonical records
6. Bounded schema expansion for non-Pal entities
7. Local review ergonomics and operational tooling
8. Deferred enrichment source planning

## Execution Chunks

### Chunk 1: Define review rubric and disposition model

- Objective: Make human review repeatable before scaling promotion.
- Inputs: Knowledge-flow specification, proposal/decision schemas, existing proposals, source authority model.
- Outputs: Review checklist, disposition meanings, conflict-handling rules, minimum evidence requirements, confidence guidance.
- Dependencies: Buddy approval for review policy and decision authority.
- Validation: Apply rubric to a small representative proposal set and confirm decisions serialize through existing validation.
- Acceptance criteria: Reviewers can classify each proposal consistently without inventing per-file policy.

### Chunk 2: Inventory Pal coverage gap

- Objective: Reconcile 159 Pal index entries against the 115 acquired proposals and existing canonical records.
- Inputs: `kb/entities/pals/_index.yaml`, `_internal/proposals/`, canonical Pal records, manifests.
- Outputs: Status inventory for every Pal: canonical, proposal pending, missing acquisition, deferred, rejected, or conflict hold.
- Dependencies: Read-only inventory first; no promotion required.
- Validation: Index integrity check, proposal-to-index matching, duplicate/missing report.
- Acceptance criteria: The roadmap no longer treats 115 reviewed proposals as equivalent to 159 canonical Pals.

### Chunk 3: Promote reviewed Pal records in bounded batches

- Objective: Move approved Pal proposal content into canonical KB records safely.
- Inputs: Approved decisions, proposal manifests, snapshots, promotion planner, provenance records.
- Outputs: Canonical Pal records, audit entries, rollback-ready manifests, snapshot bindings.
- Dependencies: Completed review decisions for each batch.
- Validation: Proposal validation, decision validation, deterministic plan diff, apply, snapshot verify, rollback test on a bounded sample, full test suite.
- Acceptance criteria: Each promoted batch has intact provenance, schema-valid records, audit evidence, and a verified rollback path.

### Chunk 4: Stabilize CLI and cross-repo contracts

- Objective: Preserve the CLI/evidence contract relied on by downstream tooling.
- Inputs: Existing CLI commands, schemas, tests, `sts-workbench` compatibility lock.
- Outputs: Contract notes, regression tests, compatibility verification, explicit migration plan for any breaking change.
- Dependencies: No breaking schema or CLI behavior without high-reasoning approval.
- Validation: CLI acceptance tests, schema validation, compatibility check against locked contract.
- Acceptance criteria: Promotion work does not silently break `palworld.cli.v1` or `palworld.evidence.v1`.

### Chunk 5: Build minimal Q&A evaluation

- Objective: Measure whether canonical records can answer representative gameplay questions with provenance.
- Inputs: Canonical Pal records, mount mechanic record, source documents, confidence rules.
- Outputs: Small golden question set, expected evidence paths, answer-quality report format.
- Dependencies: Enough reviewed canonical records for a meaningful slice.
- Validation: Golden-question runs, provenance trace checks, confidence/version checks.
- Acceptance criteria: Evaluation proves what the KB can answer today and clearly marks coverage gaps.

### Chunk 6: Expand non-Pal entities only through bounded slices

- Objective: Add Items, Structures, and Locations only where they support priority gameplay questions or promoted Pal content.
- Inputs: Existing entity directories, schemas, templates, source authority model.
- Outputs: Small validated slices, not broad unfinished schema surfaces.
- Dependencies: Stable provenance and frontmatter conventions.
- Validation: Schema tests, sample records, index checks, source-to-claim lineage.
- Acceptance criteria: New entity types follow the same governance model without distracting from Pal canonicalization.

### Chunk 7: Improve acquisition normalization

- Objective: Reduce manual cleanup for approved sources while preserving provenance.
- Inputs: Existing wiki.gg acquisition outputs, source records, proposal schemas, fixtures.
- Outputs: Deterministic normalization helpers, replay fixtures, cleaner proposal generation.
- Dependencies: Agreement on source-specific normalization rules.
- Validation: Fixture replay, stable diffs, proposal validation, provenance checks.
- Acceptance criteria: Re-running acquisition produces predictable proposals with minimal hand cleanup.

### Chunk 8: Decide review UX shape

- Objective: Determine whether review remains CLI-only or gets a local source-only helper.
- Inputs: Review rubric, decision schema, proposal records, current CLI behavior.
- Outputs: UX decision, local-only implementation plan if approved, or explicit deferral.
- Dependencies: Buddy decision on whether UI is worth building before more promotion.
- Validation: Real proposal review trial, decision serialization, audit fidelity check.
- Acceptance criteria: Any review helper improves review throughput without adding DB, VPS runtime, deployment, or user-facing web scope.

### Chunk 9: Stage deferred enrichment slices

- Objective: Prepare future source/content expansions without mixing them into the core promotion path.
- Inputs: Reddit, Game8, PalDB, YouTube, breeding, cake, and base-building candidates.
- Outputs: One-page bounded plans or explicit deferrals for each slice.
- Dependencies: Buddy priority decisions; source authority and conflict policy.
- Validation: Scope review, source authority review, schema feasibility check.
- Acceptance criteria: Deferred work has clear gates and does not block Pal canonicalization.

## High Reasoning Gates

- Approve review rubric and disposition states.
- Decide how to handle the 44 Pal index entries not covered by the 115 acquired proposals.
- Accept, reject, or defer contentious source claims.
- Define confidence calibration when sources conflict or when source freshness is uncertain.
- Decide whether canonical promotion should proceed before all Pal proposals are reviewed, and if so, batch boundaries.
- Approve any breaking change to schemas, CLI behavior, or downstream evidence contracts.
- Decide whether review UX is needed before additional promotion, and constrain it to source-only/local operation.
- Approve schema expansion for Items, Structures, and Locations.
- Decide priority and admissibility of deferred sources: PalDB, Game8, YouTube, Reddit.
- Approve Q&A evaluation methodology and minimum passing expectations.

## Agent Assignment Model

- OpenCode: Proposal inventory, schema validation, CLI maintenance, fixture creation, bounded acquisition normalization, tests, documentation updates.
- Strong Codex: Review rubric, source conflict policy, confidence calibration, schema evolution, cross-repo contract decisions, evaluation methodology.
- Buddy: Review approvals, disputed claim decisions, ingestion priorities, review UI decision, evaluation acceptance, promotion authorization.
- Hermes or read-only inspector: Inventory checks, drift detection, source/proposal/canonical status summaries, test/report verification. No writes unless separately authorized.

## Completion Criteria

- Every Pal index entry has an explicit status: canonical, proposal pending review, acquisition missing, deferred, rejected, or conflict hold.
- Reviewed Pal proposals are promoted in validated batches with intact provenance and rollback evidence.
- Rejected and deferred claims remain traceable through decisions or review notes.
- Canonical records preserve publisher-to-document-to-claim lineage.
- CLI, schema validation, snapshot verification, rollback, and decision validation remain green.
- `palworld.cli.v1` and `palworld.evidence.v1` compatibility is preserved or intentionally migrated.
- A repeatable human review workflow exists, even if CLI-only.
- Q&A evaluation exists for at least one representative canonical slice and reports both answer quality and coverage gaps.
- Non-Pal entity expansion exists only where validated by bounded slices.
- Deferred enrichment sources have explicit gates and do not block the core canonical path.

## Risks

- Human review remains the main bottleneck and can stall canonical coverage.
- Treating 115 acquired proposals as full 159-Pal coverage can create false completeness.
- Source conflicts can produce inconsistent canonical claims without a review rubric and confidence policy.
- Schema drift or CLI changes can break downstream `sts-workbench` assumptions.
- Review UI work can become accidental product/UI scope despite the source-only constraint.
- New entity/source work can fragment effort before Pal canonicalization is stable.
- Q&A evaluation can overstate capability if it is not tied strictly to canonical reviewed records.
- Provenance, source version, or confidence metadata loss would undermine the KB’s core trust model.
- Deferred sources, especially Reddit and YouTube, can introduce advice/opinion claims that conflict with the fact-derived-guide architecture.
