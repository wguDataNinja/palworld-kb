# Palworld KB — Historical Plan (Archived)

> **⚠️ ARCHIVED — This document contains a superseded 16-phase plan from an earlier project stage.**
>
> **Do not use this as current guidance.**
>
> The authoritative roadmap is in `docs/knowledge-flow-specification.md` §18.
> The current repository state and acquisition handoff are in `README.md`.

---

## Current Roadmap (Post-Acquisition)

The 115 base Pal acquisition is **complete**. The next phase is **canonical promotion design**.

### Immediate next milestone

1. **Design proposal-to-canonical promotion workflow** — Define how reviewed proposals become `kb/` records while preserving provenance, review history, and rollback capability.
2. **Promote 10-20 representative Pals** as a pilot of the promotion workflow.
3. **Create Vanwyrm/Beakon/Ragnahawk saddle entities** following the Nitewing Saddle pattern.
4. **Build conflict detection** between wiki.gg and PalDB for numeric fields.
5. **Expand advice layer** with additional YouTube transcripts.

### Explicitly deferred

- Reddit ingestion (no timeline)
- Game8 acquisition (no timeline)
- PalDB enrichment scripts (no timeline)
- All 159 Pal canonical promotion (blocked on review workflow)
- Breeding/Cake/Base-Building vertical slices (not started)

### Completed

- ✅ Entity index (159 entries, Level 1)
- ✅ Index-driven record resolution
- ✅ 4 Flying Mount Pal/saddle pairs (structured frontmatter)
- ✅ Mount mechanic record
- ✅ wiki.gg acquisition pipeline (client, parser, normalizer)
- ✅ 115 base Pal proposals
- ✅ Technology index generator
- ✅ Advice integration (6 reviewed records, Flying Mounts)
- ✅ 23-question Q&A evaluation (100% pass)
- ✅ Transcript Pal-name audit
- ✅ 280 tests passing, validator clean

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
