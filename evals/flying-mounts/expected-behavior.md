# Flying Mounts Q&A — Expected Behavior

This document describes the expected behavior for each evaluation question category.

## Factual Lookup (Q01–Q05)

- Must return the exact canonical value from the owning entity record.
- Must cite the source document.
- Must not claim the mount is usable (player state unknown).
- Must not fabricate values not in the KB.

## Computed Eligibility (Q06–Q10)

- Must compute level eligibility deterministically from structured technology fields.
- Must not claim full mount usability.
- Must not use superseded values.
- Speed comparisons must be based on base ride-sprint speed only.
- The metric must be disclosed (not stamina-adjusted, not passive-enhanced).

## Player-State Reasoning (Q11–Q13)

- Must distinguish level prerequisite from technology unlock, crafting, and acquisition.
- Must return "unknown" for predicates the player has not supplied.
- Must not assume missing predicates are false.
- Must not claim mount is usable when any required predicate is unknown.

## Advice (Q14–Q16)

- Must attribute recommendations to the creator and channel.
- Must not present advice as official or factual.
- Must preserve creator language ("as soon as possible", "earliest accessible flyer").
- Must clarify when advice is based on a single creator.
- Must not claim "best" without factual criteria.

## Version and Historical (Q17)

- Current Version 1.0 value governs.
- Superseded values (Level 28 for Beakon) may be noted historically but must not appear in current eligibility answers.

## Evidence and Provenance (Q18–Q20)

- Must resolve to a source document ID.
- YouTube evidence must include timestamp range.
- Must classify evidence correctly (factual source vs creator advice).

## Insufficient Evidence (Q21–Q23)

- Must state the KB cannot answer.
- Must explain why (missing field, single creator, not computed).
- Must not guess or fabricate an answer.
