# AGENTS — Palworld Knowledge Base

## Search Order

1. Search `kb/` first using full-text Markdown search across titles, aliases, tags, and body text.
2. Use `index.md` and `_index.yaml` files in topic/entity directories to find relevant files.
3. Prefer `kb/` files with `status: current` over `status: superseded` or `status: needs-verification`.
4. Search `_inbox/` only when no canonical file covers the question.

## Answering Rules

1. Give the practical gameplay answer first, then supporting details.
2. Distinguish fact types explicitly in answers:
   - **Factual** (`confidence: cross_referenced` or `source_confirmed`): present as known information.
   - **Recommendation** (section type `## Recommendation:`): state the criteria the recommendation is based on.
   - **Anecdote** (section type `## Anecdote:`): preface with "Players report..." or "Unverified, but...".
   - **Open Question** (section type `## Open Question:`): state that this is not yet known.
3. Cite source IDs from per-section `{source: <doc-id>}` tags for disputed, specific, or version-sensitive claims. Source tags reference `sources/documents/` records, which in turn link to `sources/publishers/` records. Follow the chain: KB claim → document → publisher.
4. If `status: superseded` or `superseded_by` is set, alert the user and link to the newer entry.
5. Surface conflicts rather than silently resolving them — present both sides and note the disagreement.
6. Mention uncertainty when game version or evidence quality is unclear.

## Confidence in Answers

- `cross_referenced`: Confident — consistent across multiple sources.
- `source_confirmed`: Confident the source exists, less confident in accuracy.
- `unverified` or `contested`: Explicitly note the uncertainty.

## Claim Status

Per-section `{claim_status: <value>}` indicates a claim's lifecycle — distinct from confidence. A claim can be high-confidence (many people confirmed it) but deprecated (a patch changed it).

- `active`: Currently applicable (default)
- `superseded`: Replaced by a newer claim
- `deprecated`: No longer applicable, no replacement
- `experimental`: Tentative, may change
- `disputed`: Conflicting evidence exists

## Verification Method

Per-section `{verification_method: [method1, method2]}` records how a claim was verified:

- `official`: Patch notes or developer statement
- `wiki`: Community wiki (wiki.gg etc.)
- `direct-test`: Personally tested in-game
- `community-testing`: Reproduced by multiple players
- `reddit-consensus`: Broad r/Palworld agreement
- `youtube-guide`: Documented in a guide video
- `inferred`: Reasonable inference from known mechanics

## Version Handling

- Check `game_version` in frontmatter to see what version the file covers.
- Per-section `{game_version: x.y.z}` tags indicate version-specific claims.
- Alert the user if a file is superseded or outdated.
- Do not treat version-unknown claims as current without verification.

## Content Discipline

- Do not invent missing game values, levels, recipes, stats, or drop rates.
- Do not treat one Reddit comment or anecdotal post as definitive evidence.
- Do not silently resolve conflicting information — present both sides.
- Do not treat discourse or commentary sources as factual without cross-referencing.
- When uncertain, say so clearly.

## File Conventions

- Every canonical file must have complete YAML frontmatter.
- Required frontmatter fields: `id`, `title`, `record_type`, `status`, `confidence`, `record_depth`, `last_reviewed`.
- Section headings should include the type prefix: `## Fact:`, `## Procedure:`, `## Recommendation:`, `## Anecdote:`, `## Open Question:`.
- Every section should have a `{source: <doc-id>}` tag referencing a document in `sources/documents/`.
- Every section should have a `{confidence: value}` tag indicating per-section confidence.
- Per-section `{claim_status: <value>}` and `{verification_method: [method1]}` are optional but encouraged.
- Version-specific sections should include `{game_version: x.y.z}`.

## Record Depth

- **Level 1** — Index-only record. No Markdown file. Listed in `_index.yaml` with `path: null` and `record_depth: 1`. Use for name-based discoverability only.
- **Level 2** — Factual record. Has a Markdown file with structured facts, `sources`, and per-section tags.
- **Level 3** — Enriched record. Has procedures, recommendations, multi-source synthesis.

See `schemas/canonical.schema.yaml` for all available fields per record type.

## Reporting Discipline

- Reusable instructions and task prompts belong under `prompts/`.
- Completed agent findings, status reports, and ingestion records belong under `agent-reports/`.
- Significant implementation history belongs in `logs/agent-log.md`.
- Reports should describe evidence, reasoning, state, decisions, and remaining work.
- Reports should not silently become implementation authority until reviewed.

## Adding Knowledge

1. Draft in `_inbox/discovered/` or `_inbox/extracted/` with source notes.
2. Add per-section `{source: <doc-id>}` tags referencing document IDs in `sources/documents/`, and `{confidence: value}` tags per claim.
3. When ready for review: add frontmatter, move to `kb/`, update `status` to `needs-verification`, set `record_depth`.
4. After verification against sources: update `confidence` and `status` appropriately.

## Git Policy

- Do not commit unless explicitly instructed.
- Conventional commit prefixes: `feat:`, `fix:`, `docs:`, `chore:`, `data:`.
- Never commit secrets, `.env`, or credentials.
