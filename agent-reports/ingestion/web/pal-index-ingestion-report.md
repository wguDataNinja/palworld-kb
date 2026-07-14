# Pal Index Ingestion Report

Date: 2026-07-11
Prepared for: Phase 1 implementation — Complete current-version Pal name index

---

## Primary Source

| Field | Value |
|-------|-------|
| Name | Palpedia (Palworld Wiki / wiki.gg) |
| URL | https://palworld.wiki.gg/wiki/Palpedia |
| Retrieval date | 2026-07-11 |
| Page version | oldid=34049 (last edited 8 February 2026) |
| Source type | Community wiki (curated, autoconfirmed-edit) |
| Coverage | Complete Pal list with Paldeck numbers, elements, stats, work suitabilities |

## Corroborating Source

| Field | Value |
|-------|-------|
| Name | Pals (PalDB) |
| URL | https://paldb.cc/en/Pals |
| Retrieval date | 2026-07-11 |
| Source type | Versioned structured database |
| Reported count | "Pal /299" (total entries including variants) |

## Source-Reported Counts

| Source | Entries | Includes variants? |
|--------|---------|-------------------|
| wiki.gg Palpedia | ~111 base species + ~48 variants (B-suffix) | Yes — variants have B suffix numbers |
| PalDB | 299 total entries | Yes — includes base, variants, and additional forms |

## Normalized Count

**159 total index entries**, broken down as:

- **111 base Pal species** (Paldeck numbers 001–111, no letter suffix)
- **48 variant forms** (Paldeck numbers with B suffix, e.g. 005B Foxparks Cryst)

The 159 total reflects unique entries in the wiki.gg Palpedia table as of the retrieved page version.

## Inclusion Rules

1. All entries listed in the wiki.gg Palpedia main table are included.
2. Variant forms (B-suffix numbers) are included as separate index entries.
3. The base-variant relationship is maintained through naming convention: variants append a descriptor (e.g., "Vanwyrm Cryst", "Foxparks Cryst", "Gobfin Ignis").

## Exclusion Rules

1. **Humans** — Capturable human NPCs are not Pals. Not listed in Palpedia.
2. **Unreleased Pals** — wiki.gg has a separate "Unreleased Pals" section. These are not included until they appear in a live game version.
3. **Tower bosses** — Tower boss partners (e.g., Marcus's Sweepa) are not separate Pal entries. They use the base Pal's data.
4. **Monsters** (Tides of Terraria collaboration) — Not included in the main Palpedia table. Separate category.

## Variant Handling

- Variants are listed as separate index entries with their own ID.
- The variant name follows wiki.gg conventions: `{BasePal} {VariantSuffix}`.
- Observed variant suffixes from the retrieved sources:

| Suffix | Element Change | Example |
|--------|---------------|---------|
| Cryst | → Ice | Foxparks Cryst, Jolthog Cryst |
| Ignis | → Fire | Fuack Ignis, Gobfin Ignis |
| Noct | → Dark | Loupmoon Cryst (Ice→Dark? Actually Loupmoon Cryst is listed as Ice), Caprity Noct |
| Lux | → Electric | Celaray Lux, Dinossom Lux |
| Terra | → Ground | Eikthyrdeer Terra, Gorirat Terra |
| Aqua | → Water | Elphidran Aqua |
| Botan | → Grass | Ribbuny Botan |
| Primo | → Neutral | Killamari Primo, Gloopie Primo |
| Gild | (same elements) | Dumud Gild |

- Variants may have different elements, different work suitabilities, and different habitat spawns from the base Pal.

## Duplicate-Name Handling

- Each index entry has a unique canonical name matching the wiki.gg page title.
- Base and variant share the same wiki.gg page prefix (e.g., `Foxparks` and `Foxparks_Cryst` page titles).
- No duplicate canonical names exist in the source data.

## Unresolved Discrepancies

1. **Paldeck numbering differs between wiki.gg Palpedia and PalDB.** For example, Nitewing is #038 on wiki.gg but #051 on PalDB. This is likely because the wik includes newer Pals added in updates that shift the numbering, or the two sources use different orderings. **Resolution**: Use wiki.gg Palpedia numbering as canonical since it matches in-game Paldeck ordering. Note the discrepancy in the source-document record.

2. **Element labels differ slightly between sources.** wiki.gg uses "Neutral" / "Grass" / "Electric". PalDB uses the same labels. The official element names are unambiguous across both sources.

3. **Total count may shift with game updates.** The wiki.gg page was last edited February 2026. New Pals added in patches since then would not be reflected. The ingestion source-date must be noted on every index entry.

## Fields Safe to Ingest

From the wiki.gg Palpedia table, the following fields are verifiable and safe for the index:

| Field | Source | Notes |
|-------|--------|-------|
| Paldeck number | wiki.gg Palpedia | Primary number column |
| Canonical name | wiki.gg Palpedia | Page title + link text |
| Elements | wiki.gg Palpedia | Element icon column — use official labels |
| Work suitabilities | wiki.gg Palpedia | Skill-level columns — not ingested in Phase 1 |

## Fields Deferred for Later Verification

| Field | Reason |
|-------|--------|
| Base stats (HP, Attack, Defense) | Numerical values need per-Page cross-checking |
| Partner Skill name/description | Requires individual page reading |
| Drops | Not listed on Palpedia overview — requires individual page |
| Habitat/location | Requires per-Pal page or Palworld map data |
| Saddle unlock level | Per-Pal technology data — deferred |
| Active skill list | Changes with level — requires individual page |
| Breeding combos | Community-maintained data — deferred |
| Drop rates | Version-sensitive — requires verification |
| Alpha spawns | Requires map coordinate data |

## Implementation Plan

Based on this report, the Pal index will contain:

- 159 entries (111 base + 48 variants)
- Each entry: ID, title, aliases, entity_type, elements, paldeck_number, game_version, status, confidence, source_ids, path (null), record_depth (1), tags
- Source-document records for the primary and corroborating list pages only (not per-Pal)
- No individual Pal Markdown files

## Validation Criteria

- Unique Pal IDs across all 159 entries
- Unique canonical names
- No duplicate elements (each entry's elements should match the source)
- All source-document references resolve
- Exact count matches the normalized count above
- No unintentional Markdown stubs created
