# YouTube Advice Extraction Simulation

**Status:** Study artifact — not production ingestion  
**Date:** 2026-07-16  
**Corpus:** 5 transcripts, 21 proposals extracted

## Artifacts

| File | Purpose |
|------|---------|
| `advice-proposals.jsonl` | 21 extracted advice units with full metadata |
| `creator-concepts.yaml` | 11 recurring creator concepts with derivability assessment |
| `unresolved-mentions.yaml` | 9 entity/concept references that cannot yet be mapped |

## Design rules applied

1. Creator language preserved before normalization
2. Vague phrases not silently converted to factual fields
3. Applicability fields populated only when transcript explicitly supports them
4. Recommendations kept separate from factual claims
5. Rhetorical certainty words not treated as evidence confidence
6. No visual details inferred
7. Uncertain entity mappings left unresolved
8. No canonical KB files modified

## Key findings

See `agent-reports/design/youtube-advice-extraction-simulation.md` for full analysis.

## Next

This study informs the advice schema design. Do not promote proposals to production.
