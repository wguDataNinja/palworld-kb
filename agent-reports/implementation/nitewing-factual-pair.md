# Nitewing Factual Pair — Implementation Report

**Date:** 2026-07-16
**Status:** First complete factual ownership chain implemented

---

## Files Created

| File | Purpose |
|------|---------|
| `kb/entities/items/nitewing-saddle.md` | Nitewing Saddle item entity (first canonical saddle record) |

## Files Changed

| File | Change |
|------|--------|
| `kb/entities/pals/nitewing.md` | Added structured frontmatter fields; renamed saddle section to "Saddle requirement" linking to saddle entity; added Stats, Movement, Work Suitability, Active Skills, Drops, Version History sections |
| `kb/entities/pals/_index.yaml` | Updated Nitewing entry: paldeck "51", game_version "1.0", path set, record_depth 2 |
| `kb/entities/_index.yaml` | Added Nitewing Saddle entry; updated Nitewing game_version and depth |
| `palworld_kb/records.py` | Added nitewing-saddle to ALLOWED_ENTITY_PATHS; extended `_entity_id_to_slug` for ITEM prefix |
| `fixtures/evidence-nitewing-flight-unlock.md` | Updated canonical ownership chain; marked YouTube as corroborating advice only |
| `tests/test_records.py` | Updated saddle section test name; added 3 tests for saddle entity loading and sections |

## Fields Added to Nitewing (Frontmatter)

| Field | Value | Source |
|-------|-------|--------|
| `paldeck_number` | "51" (not 38) | doc-wiki-gg-nitewing |
| `elements` | [Neutral] | doc-wiki-gg-nitewing |
| `mount.rideable` | true | doc-wiki-gg-nitewing |
| `mount.mount_type` | flying | doc-wiki-gg-nitewing |
| `mount.required_item_id` | PW-ENT-ITEM-nitewing-saddle | doc-wiki-gg-nitewing |
| `mount.required_item_name` | Nitewing Saddle | doc-wiki-gg-nitewing |
| `partner_skill.name` | Travel Companion | doc-wiki-gg-nitewing |
| `partner_skill.description` | Can be ridden as a flying mount... | doc-wiki-gg-nitewing |
| `partner_skill.unlocks_mount` | true | doc-wiki-gg-nitewing |
| `internal_codes` | [HawkBird] | doc-paldb-nitewing |

## Fields Added via Markdown Sections

| Section | Values | Source |
|---------|--------|--------|
| Stats | HP 100, ATK 95, DEF 80 | doc-wiki-gg-nitewing, doc-paldb-nitewing |
| Movement | Walk 150, Run 600, Ride Sprint 750, Stamina 100 | doc-wiki-gg-nitewing, doc-paldb-nitewing |
| Work Suitability | Gathering Lv 2 | doc-wiki-gg-nitewing |
| Active Skills | 7 skills (Lv1-Lv50) with power values | doc-wiki-gg-nitewing |
| Drops | Leather 1-3 (100%); Alpha: Ancient Parts, Leather, Plume, Ring | doc-wiki-gg-nitewing |
| Version History | 1.0 (#38→#51), 0.2.4.0, 0.1.2.0 | doc-wiki-gg-nitewing |

## Fields Added to Nitewing Saddle (Frontmatter)

| Field | Value | Source |
|-------|-------|--------|
| `record_type` | entity | N/A |
| `entity_type` | item | N/A |
| `game_version` | "1.0" | doc-wiki-gg-nitewing-saddle |

All saddle factual values (level, cost, materials, workstation) are in Markdown sections with `{source:}` tags.

## Canonical Ownership Decisions

| Fact | Canonical Owner | Rationale |
|------|----------------|-----------|
| Saddle technology level (15) | PW-ENT-ITEM-nitewing-saddle | Saddle entity owns its unlock requirements |
| Technology Point cost (2) | PW-ENT-ITEM-nitewing-saddle | Same |
| Workstation (Pal Gear Workbench) | PW-ENT-ITEM-nitewing-saddle | Crafting data lives with recipe |
| Recipe materials | PW-ENT-ITEM-nitewing-saddle | Same |
| Stats (HP, ATK, DEF) | PW-ENT-PAL-nitewing | Pal entity owns its stats |
| Movement values | PW-ENT-PAL-nitewing | Pal entity owns its movement |
| Work Suitability | PW-ENT-PAL-nitewing | Pal entity owns its work types |
| Partner Skill | PW-ENT-PAL-nitewing | Pal entity owns its skill |
| Active skills | PW-ENT-PAL-nitewing | Pal entity owns its skill list |
| Mount capability | PW-ENT-PAL-nitewing | Establishes *that* it can be a mount; saddle entity owns *how* to unlock it |

## Sources Used

| Source Document | How Used |
|----------------|----------|
| `doc-wiki-gg-nitewing` | Primary for stats, movement, work suitability, skills, drops, partner skill, habitat |
| `doc-wiki-gg-nitewing-saddle` | Primary for saddle technology level, point cost, recipe, workstation |
| `doc-wiki-gg-rideable-pals` | Corroborates "first flying mount" and Level 15 |
| `doc-paldb-nitewing` | Corroborates stats, movement; provides internal code HawkBird |
| `doc-paldb-nitewing-saddle` | Corroborates technology level, materials; provides SkillUnlock_HawkBird |
| `doc-game8-nitewing` | Purchase price (6,300 Gold) — single source, flagged |
| `doc-game8-nitewing-saddle` | Catch-first requirement — flagged as unverified |

## Evidence Locators

| Claim | Locator |
|-------|---------|
| Saddle Technology Level 15 | `doc-wiki-gg-nitewing-saddle` heading "Technology Information" |
| Recipe materials | `doc-wiki-gg-nitewing-saddle` heading "Crafting" |
| HP 100, ATK 95, DEF 80 | `doc-wiki-gg-nitewing` infobox "Core Stats" |
| Ride Sprint Speed 750 | `doc-wiki-gg-nitewing` infobox "Movement Stats" |
| Gathering Lv 2 | `doc-wiki-gg-nitewing` infobox "Work Suitability" |
| Partner Skill Travel Companion | `doc-wiki-gg-nitewing` heading "Partner Skill" |
| Internal code HawkBird | `doc-paldb-nitewing` header "Code" |

## Conflicts Encountered

| Field | wiki.gg | PalDB | Status |
|-------|---------|-------|--------|
| Paldeck number | #051 | ZukanIndex 51 | Match — #051 is correct post-1.0 |
| HP | 100 | 100 | Match |
| ATK | 95 | 95 | Match |
| DEF | 80 | 80 | Match |
| Ride Sprint Speed | 750 | 750 | Match |
| Workload | 300 | 30000 | Contested — likely different units |
| Sell price | 630 | 1012 Gold | Contested — different context? |
| Work Speed | Not in infobox | 100 | PalDB supplement only |

## Fields Intentionally Omitted

| Field | Reason |
|-------|--------|
| `stats.work_speed` | Only in PalDB, not wiki.gg. PalDB supplement not yet promoted to canonical |
| `stats.support` | Only in PalDB. Internal value, not player-facing |
| `stats.rarity` | Only in PalDB (Rarity 3). Not confirmed by wiki.gg |
| `movement.transport_speed` | PalDB-only (450). May be useful but not in wiki.gg |
| `movement.swim_speed` | PalDB-only (600). Same |
| `combi_rank` | wiki.gg 420 vs PalDB 2560 — contested scale |
| `capture_rate` | PalDB-only (1.0) |
| `male_probability` | PalDB-only (50%) |
| `egg_type` | PalDB-only (Common Egg) |
| `size` | wiki.gg says "Large", PalDB says "M" — different conventions |
| Active skill CT/power | PalDB has more detail but wiki.gg powers differ from PalDB. Not cross-checked |

## Version Decisions

| Entity | Version | Basis |
|--------|---------|-------|
| Nitewing | "1.0" | wiki.gg history confirms Paldeck change in 1.0; sources consulted are current |
| Nitewing Saddle | "1.0" | wiki.gg saddle page labels 1.0; sources consulted are current |

Per-section `{game_version: 1.0}` tags applied to all factual sections.

## Retrieval Behaviors Added

1. **Resolve Nitewing by canonical ID** — `load_entity_record("PW-ENT-PAL-nitewing")` → returns populated record
2. **Resolve Nitewing Saddle by ID** — `load_entity_record("PW-ENT-ITEM-nitewing-saddle")` → returns populated record
3. **Retrieve movement values** — From sections and/or structured frontmatter
4. **Retrieve Work Suitability** — From section and/or structured frontmatter
5. **Retrieve required saddle** — From `mount.required_item_id` frontmatter
6. **Retrieve saddle unlock level** — From saddle entity section
7. **Retrieve workstation** — From saddle entity "Crafting" section
8. **Retrieve recipe** — From saddle entity "Crafting" section with material table
9. **Level eligibility** — Computable from saddle technology level >= 15
10. **Level prerequisite vs crafting** — Distinction is clear: saddle entity owns the unlock; Pal entity owns the mount capability
11. **Provenance** — Every section has `{source:}` tags; every frontmatter field references consulted sources
12. **Contested values** — Workload discrepancy documented in saddle entity; PalDB supplement values noted

## Questions Now Answerable

- What is Nitewing? — Paldeck #051, Neutral, early-game flying Pal
- Can Nitewing be ridden? — Yes, as a flying mount via Partner Skill Travel Companion
- What gear is required? — Nitewing Saddle (PW-ENT-ITEM-nitewing-saddle)
- At what Technology Level does the saddle unlock? — Level 15
- What materials are required? — Leather 20, Cloth 10, Ingot 15, Fiber 20, Paldium Fragment 20
- Which workstation crafts it? — Pal Gear Workbench
- What are Nitewing's movement values? — Walk 150, Run 600, Ride Sprint 750, Stamina 100
- What Work Suitabilities does Nitewing have? — Gathering Lv 2
- What are Nitewing's stats? — HP 100, ATK 95, DEF 80
- What Partner Skill does Nitewing have? — Travel Companion
- What drops does Nitewing have? — Leather (normal); Ancient Parts, Leather, Plume, Ring (alpha)
- Which exact record owns each value? — Documented in the canonical ownership table above
- Which source supports each claim? — Every section and frontmatter field has `{source:}` references

## Questions Still Not Answerable

- What is the crafting time/workload? — Contested (300 vs 30000)
- Is the catch-first requirement real? — Unverified single-source claim from Game8
- What is Nitewing's sell price? — Contested (630 vs 1012)
- What is the exact speed ranking among flying mounts? — Requires cross-Pal comparison
- Is Nitewing truly the "first flying mount" or just the "first commonly accessible" one? — wiki.gg says "first"; may need qualification
- What Pal replaces Nitewing at what level? — Recommendation exists but not a computable rule

## Remaining Schema Pressure

- No structured `stats` sub-object in frontmatter (values live in prose sections)
- No structured `movement` sub-object in frontmatter
- No structured `active_skills` array in frontmatter
- No structured `drops` array in frontmatter
- `mount` and `partner_skill` frontmatter fields were added but the schema (`canonical.schema.yaml`) does not define them yet
- The Pal index `_index.yaml` and entity index `_index.yaml` use different formats and have different game_version values — mismatch remains

## Validation

- `uv run python -m pytest tests/ -v` — 144 passed, 0 failed
- `uv run python scripts/validate.py` — 52 files, ALL CHECKS PASSED

## Recommended Next Task

**Step 5:** Produce one complete reviewed Flying Mounts entity pair (Nitewing + Nitewing Saddle) by:
1. Running the three CLI commands that demonstrate retrieval: resolve Nitewing, resolve saddle, check unlock level
2. Verifying the evidence chain works end-to-end
3. Optionally adding `stats`, `movement`, `work_suitability`, `active_skills`, `drops` as frontmatter sub-objects to complete the structured data model
4. Then expanding to Vanwyrm and Vanwyrm Saddle following the same pattern
