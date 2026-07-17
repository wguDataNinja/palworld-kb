# Source-Shape Study — 2026-07-15

**Purpose:** Inspect real Palworld source pages to understand data structure,
access patterns, and schema gaps before redesigning the KB ingestion pipeline.

**Not implementation authority.** See `source-analysis.md` for full findings.

## Contents

| Artifact | Description |
|----------|-------------|
| `manifest.csv` | All 17 saved pages with URLs, methods, hashes |
| `field-matrix.csv` | 60 fields compared across wiki.gg, PalDB, Game8 |
| `relationship-matrix.csv` | 17 cross-entity relationships identified |
| `schema-gap-analysis.md` | Current schema vs observed data gaps |
| `source-analysis.md` | Full 20-section analysis report |
| `pages/wiki-gg/` | Per-page raw HTML, normalized text, metadata |
| `pages/paldb/` | Per-page structured data JSON + normalized text |
| `raw/` | Raw MediaWiki API responses (JSON) |

## Key Conclusions

1. **wiki.gg via MediaWiki API** is the correct primary acquisition path —
   no browser needed, returns full structured content for all page types.
2. **PalDB** fills specific numeric gaps (movement speeds, internal codes,
   level-80 projections) — selective browser use only.
3. **Game8** provides opinion content — procedures, rankings, caveats —
   not suitable for canonical fact fields.
4. **Technology** is the most important missing first-class entity.
5. **No source provides a glossary** — must be built from cross-cutting concepts.
6. The next recommended task: implement a wiki.gg API fetcher script.

## Safety Confirmed

- ✅ No canonical KB files edited
- ✅ No schema changes
- ✅ No source registry updates
- ✅ No credentials saved
- ✅ No Git writes
- ✅ No LLM extraction
- ✅ No bulk scraping beyond study scope
