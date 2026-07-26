# Palworld KB Response to STS Workbench Handoff

> **Historical response; superseded for integration authority.** See
> `/Users/buddy/projects/STS_PALWORLD_STRONG_CODEX_REVIEW.md`,
> `docs/IMPLEMENTATION_ROADMAP_2026-07-24.md`, and
> `../sts-workbench/docs/CROSS_REPOSITORY_CONTRACT.md`. This response's claim
> that no code changes were needed and its treatment of progression handlers as
> internal while they were capability-advertised are no longer current.

**Date:** 2026-07-24
**From:** Palworld Knowledge Base (commit `b9a64e1`)
**To:** STS Workbench (commit `7bb6acd`)
**Reference:** `sts-workbench/HANDOFF.md`

## Purpose

This document verifies and responds to the STS Workbench integration handoff.

- **STS** owns orchestration, interaction, communication, presentation, audio,
  browser behavior, artifacts, and request lifecycle.
- **Palworld KB** owns bounded domain knowledge, canonical entity identity,
  deterministic domain operations, evidence, citations, and explicit unsupported
  or ambiguous states.

## Verification Summary

| Category | Count |
|----------|-------|
| Claims verified without qualification | 10 |
| Claims verified with qualification | 3 |
| Previously undocumented items | 1 |
| Inaccurate claims | 0 |
| Unresolved questions | 1 |

The handoff is accurate and well-researched. Qualifications are minor.

## Supported Operations

### Stable operations (compatibility-supported)

| Operation | Contract | Stability |
|-----------|----------|-----------|
| `health` | `palworld.cli.v1` | Stable — returns repository status |
| `capabilities` | `palworld.cli.v1` | Stable — returns operation list |
| `resolve_entity` | `palworld.cli.v1` | Stable — entity lookup |
| `get_entity` | `palworld.cli.v1` | Stable — full record access |
| `get_source` | `palworld.cli.v1` | Stable — source document lookup |
| `get_transcript_segment` | `palworld.cli.v1` | Stable — transcript retrieval |
| `answer_flight_unlock` | `palworld.cli.v1` / `palworld.evidence.v1` | Stable — Nitewing flight unlock evidence |

**Stability meaning:** Breaking changes increment the contract version.
Backward-compatible additions (new operations, new optional fields) do not.

### Operations NOT in the STS contract

`progression_assess`, `progression_plan`, `progression_next` exist in the
allowed operations list but are **internal/experimental**. Do not call them
without a compatibility lock update.

## Canonical Entity Identity

- **Authoritative identifier:** `PW-ENT-PAL-{slug}` (e.g., `PW-ENT-PAL-nitewing`)
- **Display name:** `title` field — human-readable, localized, not guaranteed
  to be unique (two Pals could have same title under different IDs)
- **Aliases:** Supported via `aliases` array in index and frontmatter; single
  alias may map to multiple entities (ambiguity)
- **Ambiguity behavior:** `resolve_entity` returns `match_type: "ambiguous"`
  with a list of candidates when a term matches multiple entities
- **Future multi-entity:** New operations that accept entity references should
  accept the canonical ID. Future multiple-entity payloads should use a JSON
  array of `{entity_id, title}` objects
- **ID stability:** Canonical entity IDs are stable within a game version.
  They may be added (new Pals) but existing IDs will not be reassigned or
  removed through KB rebuilds.

## Stable JSON Fields

### Guaranteed contract fields (all responses)

- `contract_version` — Always `palworld.cli.v1` for CLI, `palworld.evidence.v1` for evidence
- `status` — `"ok"` or `"error"`
- `request_id` — Echoes input
- `operation` — Echoes input (on error responses)

### Conditionally present

- `result` — Present on success, absent on error
- `error` — Present on error, absent on success (see Error Model)

### resolve_entity result fields

All fields shown below are stable:
- `raw_text`, `matched_text`, `canonical_title`, `entity_id`, `match_type`,
  `ambiguity`, `unresolved_terms`

### answer_flight_unlock result fields

All fields from the `palworld.evidence.v1` schema are stable:
- `contract_version`, `request_id`, `query_family`, `interpreted_question`,
  `entity`, `answerability`, `findings`, `citations`, `artifacts`,
  `uncertainties`, `native_assessment`

### Internal fields (STS should NOT persist)

- `native_assessment` — Contains record-status metadata that may change with
  KB rebuilds. Safe for display but not for persistence as authoritative
  metadata.
- `ingested_at`, `retrieved_at` — Ingestion timestamps; informational, not
  guaranteed to be stable across rebuilds.
- `artifact_id` values — May change between KB builds (derived from source
  IDs, not content-addressed hashes).

### Deprecated fields

None currently.

## Error Model

Complete error states from `palworld_kb/errors.py`:

| Error code | Exit code | When | Retryable |
|-----------|-----------|------|-----------|
| `malformed_json` | 2 (invalid request) | Request is not valid JSON | No |
| `request_too_large` | 2 | Request exceeds 64KB | No |
| `unsupported_contract_version` | 2 | Unknown contract version | No |
| `unsupported_operation` | 3 | Operation not in allowed list | No |
| `invalid_input` | 2 | Schema validation failed | No |
| `invalid_identifier` | 2 | Entity/source ID fails pattern | No |
| `forbidden_input` | 2 | Path-like input detected | No |
| `entity_not_found` | 4 | Entity ID not in index | No |
| `source_not_found` | 4 | Source doc not found | No |
| `transcript_not_found` | 4 | Video transcript not found | No |
| `ambiguous_entity` | 4 | Multi-match in alias resolution | No |
| `repository_data_invalid` | 5 | Corrupted or inconsistent KB data | No |
| `internal_error` | 70 | Unexpected internal failure | No |

Error response shape:

```json
{
  "contract_version": "palworld.cli.v1",
  "status": "error",
  "request_id": "...",
  "operation": "...",
  "error": {
    "code": "unsupported_operation",
    "message": "Unsupported operation: invalid_op",
    "retryable": false
  }
}
```

## Citation Stability

- **Citation IDs are stable across KB rebuilds within the same game version.**
  They are derived from the source document ID (e.g., `cite.wiki.saddle` →
  `doc-wiki-gg-nitewing-saddle`), not from content hashes.
- **Fields safe to persist:** `citation_id`, `source_id`, `source_type`,
  `title`, `publisher`, `excerpt`, `external_url`, `artifact_id`
- **Fields safe to display to users:** `title`, `publisher`, `excerpt`,
  `external_url`, `locator` (heading or timestamp)
- **Fields STS should treat as internal:** `ingested_at`, `retrieved_at`
- **Source-location references are safe:** `external_url` fields are public
  wiki/YouTube URLs, not local paths.

## Evidence Metadata

### Safe user-facing fields

- `finding_id`, `kind`, `statement` — Core evidence content
- `required_in_response` — Whether STS must include this finding in output
- `answerability.status` and `answerability.summary` — Overall answer quality
- `uncertainties.message` and `uncertainties.severity` — Caveats and warnings

### Internal provenance fields

- `native_assessment.record_status` and `native_assessment.record_confidence` —
  KB internal quality metadata. Safe to display but should not be authoritative.
- `native_assessment.game_version` — Informational.

### Confidence semantics

- `cross_referenced`: Consistent across multiple independent sources
- `source_confirmed`: Single trusted source supports the claim
- `unverified`: Not yet confirmed against primary sources
- `contested`: Conflicting evidence exists

### Retained-source expectations

Every citation references a source document that should have a corresponding
record in `sources/documents/`. If a source document is missing, the
`answer_flight_unlock` operation will raise `repository_data_invalid`.

### Fields that may expose local paths

**None.** All `external_url` fields use public URLs. The `locator` fields
use public references (headings, timestamps, record sections). No local
filesystem paths appear in any evidence response.

## Contract Versioning

Breaking changes that require a `palworld.cli.v1` → `palworld.cli.v2`
increment:

- Removing or renaming a field in the request or response JSON
- Changing the meaning of an existing field
- Adding a new required request field (new optional fields are backward-compatible)
- Changing error behavior or error codes
- Changing entity ID semantics or format
- Changing citation ID stability guarantees

Breaking changes that require a `palworld.evidence.v1` →
`palworld.evidence.v2` increment:

- All of the above, applied to the evidence response shape
- Removing or renaming finding kind values
- Changing the answerability status enum

## Capability Discovery

- **Listing operations:** `capabilities` operation — returns operation names
  only, no per-operation schemas
- **Retrieving schemas:** `get_entity` returns entity-level schemas but not
  operation-level schemas
- **Contract version:** In `health` response and `contract_version` field
- **No capability metadata operation exists**

### Recommended improvement

The smallest useful addition would be an `operation_schema` endpoint that
returns the JSON Schema for a named operation. This is not required for the
current integration but would reduce coupling.

## Unsupported and Experimental Areas

- **Progression planner operations** (`progression_assess`, `progression_plan`,
  `progression_next`) — experimental, no STS lock coverage
- **YouTube acquisition** (`youtube health`, `youtube fetch`, etc.) — internal
  tooling, not for STS consumption
- **Promotion CLI** (`proposal-validate`, `plan`, `apply`, `rollback`, etc.) —
  internal tooling
- **Generated files** (`generated/indexes/`) — regenerable artifacts, not stable
  for STS dependency
- **Encounter evidence** — all 16 encounters are `needs-verification`
- **Equipment recommendations** — heuristic tier estimates, no canonical records

## Next Smallest Useful Operation

### Recommended: `resolve_encounter`

**Why:** The encounter model is the smallest domain with complete structure
(level, elements, location, capturable, repeatable). It has a clear evidence
output shape similar to `answer_flight_unlock` and can reuse the evidence
contract. It requires no new schemas — the existing evidence response format
with findings, citations, artifacts, and uncertainties applies directly.

**Why not alternatives:**
- **Mount comparison** — Requires interpolation of Pal entity data and item
  records; larger scope
- **Breeding plan** — Requires the breeding engine; computationally bounded
  but architecturally complex
- **Base workforce** — Requires the workforce planner; multiple input parameters
- **Progression planner** — Experimental, uses multiple planners, larger surface area

**Recommendation:** After evidence quality hardening on encounters (acquiring
retained source documents for the 16 existing records), expose a
`resolve_encounter` operation that returns the encounter's evidence package.
This is a bounded addition: one new file, one new operation name, zero new
schemas.

## Unsafe Coupling Review

| Risk | Assessment | Mitigation |
|------|-----------|------------|
| Exact commit dependence | Low — lock is informational, not blocking | Use `commit_drift: warn_only` |
| Local path assumptions | None — `scripts/query.py` works from repo root | Verify CWD invariant |
| Subprocess command construction | Low — STS controls the command string | Validate before execution |
| Parsing prose instead of JSON | None — STS validates JSON | Schema validation in place |
| Persistence of internal citation IDs | Low — STS should not persist `artifact_id` | Document as internal |
| Reliance on generated filenames | None — STS uses operations, not file paths | |
| Reliance on unstable canonical ordering | None — all outputs are deterministically sorted | |
| Assuming one entity match | Low — `resolve_entity` returns ambiguity | STS handles `ambiguous` match_type |
| Assuming all findings have identical shape | None — findings vary by kind (fact, recommendation, unresolved) | Schema handles all kinds |

## Compatibility Policy Response

- **Locked commit `f94a618`:** Supported and verified
- **Clean-worktree compatibility:** Reproducible (verified at both commits)
- **Lock update triggers:** Contract version change OR evidence schema change
- **Schema vs exact-commit:** Schema compatibility should dominate. The
  current policy (contract_mismatch: hard_fail, commit_drift: warn_only) is
  correct.
- **Validation after Palworld changes:** STS should run its full acceptance
  suite (`acceptance-v1.sh`) and verify deterministic output for all 7
  locked operations.

## Integration Recommendation

**CURRENT_INTEGRATION_ACCEPTABLE_WITH_CORRECTIONS**

The current integration is stable and correct at the locked commit. Two
minor corrections:

1. The compatibility lock should document that the 3 progression operations
   exist but are intentionally excluded from the contract.
2. The handoff should note that Nitewing's canonical record status is
   `needs-verification` and evidence confidence reflects this.

No code changes are required in either repository.

## Requested Next Review

The next step is a bounded two-document integration review using:

- `/Users/buddy/projects/sts-workbench/HANDOFF.md`
- `/Users/buddy/projects/palworld-kb/STS_HANDOFF_RESPONSE.md`

After review, the next implementation task (if approved) would be:

1. Acquire retained source documents for the 16 encounter records
2. Expose `resolve_encounter` operation
3. Update the compatibility lock
4. Add STS adapter for the new operation
