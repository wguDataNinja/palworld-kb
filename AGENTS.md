# AGENTS — Palworld Knowledge Base

## Architecture Authority

The authoritative architecture document is `docs/knowledge-flow-specification.md`. It defines source roles, canonical vs. advice separation, retrieval behavior, and the approved roadmap.

## Search Order

1. Resolve entity names, aliases, recognition terms, and generic subjects.
2. Retrieve exact canonical facts (entity records, mechanic records, technology index).
3. Apply version and prerequisite filters.
4. Compute factual answers where possible (e.g., fastest mount at a given level).
5. Retrieve relevant advice records (recommendations, comparisons, warnings).
6. Preserve creator language and source provenance.
7. Surface conflict or uncertainty.
8. Answer or abstain.
9. Search `_inbox/` only when no canonical file covers the question.

## Question-Type Routing

| Question type | Answers from | Example |
|---------------|-------------|---------|
| "Can I...?" — eligibility | Canonical facts (level, tech, recipe) | "Can I unlock Nitewing at level 14?" |
| "What is...?" — definition | Canonical record | "What is Nitewing's Partner Skill?" |
| "Which is...?" — measurable comparison | Computed from facts | "Which mount is fastest below level 30?" |
| "Should I...?" — judgment | Advice records | "Should I prioritize stamina over work speed?" |
| "Is X worth...?" — value | Advice records | "Is the Nitewing Saddle worth rushing?" |
| "What's the best...?" — goal-relative | Advice records + computed facts | "What's the best early base Pal?" |

## Answering Rules

1. Give the practical gameplay answer first, then supporting details.
2. Distinguish fact types explicitly in answers:
   - **Factual** (`confidence: cross_referenced` or `source_confirmed`): present as known information.
   - **Recommendation** (section type `## Recommendation:`): state the criteria the recommendation is based on.
   - **Anecdote** (section type `## Anecdote:`): preface with "Players report..." or "Unverified, but...".
   - **Advice** (from YouTube or community): label the creator and state the reasoning, do not present as factual.
   - **Open Question** (section type `## Open Question:`): state that this is not yet known.
3. Cite source IDs from per-section `{source: <doc-id>}` tags for disputed, specific, or version-sensitive claims. Source tags reference `sources/documents/` records, which in turn link to `sources/publishers/` records. Follow the chain: KB claim → document → publisher.
4. If `status: superseded` or `superseded_by` is set, alert the user and link to the newer entry.
5. Surface conflicts rather than silently resolving them — present both sides and note the disagreement.
6. Mention uncertainty when game version or evidence quality is unclear.
7. Facts answer "can," "what," and measurable "which" questions. Advice answers "should," "worth," "priority," and experiential questions.
8. Canonical facts override unsupported creator factual claims.
9. Contradictory advice may coexist — surface both sides.
10. Raw transcripts are consulted only when normalized advice is insufficient.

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

### wiki.gg factual data (deterministic pipeline)

1. Run `scripts/fetch_wiki_entity.py <page-title>` — fetches, parses, and generates a proposal
2. Review the proposal at `_internal/proposals/factual/wiki-gg-pal-all/{slug}.yaml`
3. Promote to canonical `kb/` record after review
4. Regenerate indexes with `scripts/generate_technology_index.py`

### Manual knowledge

1. Draft in `_inbox/discovered/` or `_inbox/extracted/` with source notes.
2. Add per-section `{source: <doc-id>}` tags referencing document IDs in `sources/documents/`, and `{confidence: value}` tags per claim.
3. When ready for review: add frontmatter, move to `kb/`, update `status` to `needs-verification`, set `record_depth`.
4. After verification against sources: update `confidence` and `status` appropriately.

### Acquisition completeness

The 115 base Pal wiki.gg acquisition is **complete**. Do not re-fetch or re-normalize base Pals. Focus new work on:
- Proposal review and canonical promotion
- Advice extraction from existing transcripts
- New vertical slices (Breeding, Cake, Base Building)
- PalDB enrichment (deferred — not yet started)

## Git Policy

- Do not commit unless explicitly instructed.
- Conventional commit prefixes: `feat:`, `fix:`, `docs:`, `chore:`, `data:`.
- Never commit secrets, `.env`, or credentials.

## Work Tracking

Palworld KB follows the Ivy portfolio work protocol (`docs/REPOSITORY_WORK_PROTOCOL.md` at ivy-control-vps) with local path conventions:

- **Governing protocol:** Ivy portfolio work protocol
- **Current planning authority:** `docs/knowledge-flow-specification.md` (architecture + roadmap)
- **Task-prompt location:** `_inbox/` (discovered/, extracted/ subdirectories)
- **Task-result location:** `agent-reports/` (subdirectories by type: design/, implementation/, analysis/, evaluation/, ingestion/, decisions/)
- **Session record:** `logs/agent-log.md` (chronological, append-oriented)
- **Canonical project authority:** `docs/knowledge-flow-specification.md`
- **Git writer:** OpenCode via explicit instruction (no autonomous Git operations)
- **Closeout requirements:** Result report in `agent-reports/`, log entry in `logs/agent-log.md`, Git commit if authorized

The `_inbox/` directory is git-ignored. Task prompts are private working material and are never committed.
