# wiki.gg Full Base-Pal Acquisition — Implementation Report

**Date:** 2026-07-16
**Status:** 115 base Pal proposals generated. Parser validated across ~116 pages. One missing page (Haelet — doesn't exist on wiki.gg).

---

## Summary

| Metric | Value |
|--------|-------|
| Pages requested | 116 |
| Pages fetched | 115 (99.1%) |
| Pages parsed | 115 (100% of fetched) |
| Proposals generated | 115 |
| Parser warnings | 0 total across all 115 pages |
| Fetch failures | 1 (Haelet — missing page in wiki.gg) |
| 12-type Work Suitability | 115/115 (100%) |
| Partner Skill extracted | 115/115 (100%) |
| Stats + movement | 115/115 (100%) |
| Controlled-field accuracy | 28/28 (100% against 4 reviewed records) |

## Artifacts

- Raw snapshots: `_internal/raw/wiki-gg/pal-all/{slug}/` (not committed — regenerable)
- Proposals: `_internal/proposals/factual/wiki-gg-pal-all/{slug}.yaml` (115 files, committed)
- Trial-30 raw: `_internal/raw/wiki-gg/trial-30/` (not committed)
- Trial-30 proposals: `_internal/proposals/factual/wiki-gg-pal-trial-30/` (30 files, committed)

## Validation

- `uv run python -m pytest tests/ -v` — **280 passed** (0 failed)
- `uv run python scripts/validate.py` — **56 files, ALL CHECKS PASSED**

## Transcript Entity Matching

See `agent-reports/analysis/transcript-pal-name-audit.md` for the detailed audit.
Key finding: 94% exact match rate across 5 transcripts. No fuzzy matching needed.
