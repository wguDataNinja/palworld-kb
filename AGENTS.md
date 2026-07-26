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

- Every session must create a durable prompt and report. Use `session-<number>` directories.
- Durable prompts belong in `agent/inbox/session-<number>/`.
- Durable reports belong in `agent/reports/session-<number>/`.
- The templates in `agent/templates/` define the required fields.
- Update `agent/INDEX.md` with each new prompt and report.
- Run `python3 scripts/validate_agent_outputs.py` before closeout.
- `agent/` is operational evidence, not project authority. Authority remains with the documents identified in this file and the architecture specification.
- Durable reports must not be written only to ignored `_internal/` paths. `_internal/` remains for private logs, recordings, caches, sensitive diagnostics, and temporary outputs.
- Historical `agent-reports/` artifacts remain readable project material. Do not use `agent-reports/` for new task reports.
- Historical flat `agent/inbox/` and `agent/reports/` files (pre-Session-19) remain indexed as legacy artifacts.
- Significant implementation history belongs in `logs/agent-log.md`.
- Reports should describe evidence, reasoning, state, decisions, and remaining work.
- Reports should not silently become implementation authority until reviewed.
- `_inbox/` is private working material for knowledge drafts, never the durable prompt location.
- Detailed GPT session records belong in `_internal/logs/sessions/GPT-<number>.md`, separate from the journal and execution log.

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
- **Task-prompt location:** `agent/inbox/` for tracked agent sessions; `_inbox/` remains private working material for knowledge drafts
- **Task-result location:** `agent/reports/` for tracked agent-session evidence
- **Session record:** `logs/agent-log.md` (chronological, append-oriented)
- **Repository journal:** `agent-reports/SESSION_JOURNAL.md`
- **Canonical project authority:** `docs/knowledge-flow-specification.md`
- **Git writer:** OpenCode via explicit instruction (no autonomous Git operations)
- **Closeout requirements:** Result report in `agent/reports/session-<number>/`, journal entry in `agent-reports/SESSION_JOURNAL.md`, log entry in `logs/agent-log.md`, detailed session record in `_internal/logs/sessions/GPT-<number>.md`, Git commit if authorized

### Journal workflow

1. Before starting a new substantial task, write the journal entry supplied by GPT for the previous reviewed result.
2. Link the journal row to the previous result report.
3. Preserve GPT's acceptance status, summary, issues, and follow-up faithfully.
4. Write the final journal row during closeout when there is no next task.
5. Maintain detailed session records separately — the journal is a navigation summary.
6. Do not treat the journal as architecture or implementation authority.
7. Journal and report artifacts are tracked evidence. `_inbox/` prompt material is private and must not be staged.

### Task numbering rule

Every durable agent task within a session must receive the next sequential
two-digit task number (`01`, `02`, `03`, ...). The inbox prompt, report,
frontmatter (`task: NN`), INDEX entry, and all durable references must use
that same number. Do not create unnumbered task or report files.

### Workflow checklist

Agents must:

1. Read repository authority (AGENTS.md, docs/knowledge-flow-specification.md) before acting.
2. Identify the current session number.
3. Use `session-<number>` directory convention.
4. Apply the task numbering rule for every durable task.
5. Put durable prompts in `agent/inbox/session-<number>/`.
6. Put durable reports in `agent/reports/session-<number>/`.
7. Keep `_inbox/` private and separate from durable prompts.
8. Record GPT's review of the previous result in the journal before starting new substantial work.
9. Preserve report link, assessment summary, issues, follow-up, next task, and session-record link in each journal row.
10. Create a durable report for every substantial task.
11. Keep journals, reports, detailed session records, execution logs, canonical documents, and Git history distinct.
12. Write the final journal entry during session close when no next agent exists.
13. Run repository-native validation (`scripts/validate.py` and `scripts/validate_agent_outputs.py`).
14. Preserve unrelated dirty work; do not stage or commit it without explicit authorization.
15. Avoid claiming alignment without implementation and recent evidence.
16. Retain historical `agent-reports/` artifacts without using that directory for new task reports.

The `_inbox/` directory is private working material for knowledge drafts. It is never the sole durable record of a session. Tracked prompt artifacts use `agent/inbox/session-<number>/`.
