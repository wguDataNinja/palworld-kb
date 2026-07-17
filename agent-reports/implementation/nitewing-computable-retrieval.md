# Nitewing Computable Retrieval — Implementation Report

**Date:** 2026-07-16
**Status:** Nitewing and Nitewing Saddle now support deterministic retrieval without Markdown parsing

---

## 1. Structured Fields Added

### Nitewing (`kb/entities/pals/nitewing.md`)

| Frontmatter field | Type | Content |
|-------------------|------|---------|
| `stats` | object | `hp: 100`, `attack: 95`, `defense: 80` |
| `movement` | object | `walk_speed: 150`, `run_speed: 600`, `ride_sprint_speed: 750`, `stamina: 100` |
| `work_suitability` | array | `[{type: Gathering, level: 2}]` |
| `active_skills` | array | 7 skills with name, unlock_level, element, power |
| `drops` | object | `normal: [...]`, `alpha: [...]` with item, min, max, probability |
| `partner_skill.required_item_id` | string | `PW-ENT-ITEM-nitewing-saddle` |
| `mounting_mechanic_id` | string | `PW-MECH-mounting` |

### Nitewing Saddle (`kb/entities/items/nitewing-saddle.md`)

| Frontmatter field | Type | Content |
|-------------------|------|---------|
| `item_category` | string | `saddle` |
| `pal_id` | string | `PW-ENT-PAL-nitewing` |
| `technology` | object | `unlock_level: 15`, `point_cost: 2`, `technology_type: regular` |
| `crafting` | object | `workstation_id: Pal Gear Workbench`, `recipe: [...]` (5 materials) |
| `function` | object | `enables_mount_for: [PW-ENT-PAL-nitewing]` |
| `mounting_mechanic_id` | string | `PW-MECH-mounting` |

## 2. Prose Duplication Policy

**Structured frontmatter field owns the exact value.** The Markdown section explains and provides context but references the structured field rather than being independently maintained. Each prose section now includes a sentence noting that the values are also available as structured fields.

Future normalization policy:
- Add the exact value to frontmatter first.
- Write the prose section as human-readable explanation.
- The prose section may include a brief note saying "also available as structured frontmatter."
- Never edit the structured field and the prose value independently — the frontmatter field is the source of truth for computation.

## 3. Mount Mechanic Record

Created `kb/mechanics/mounting.md` (`PW-MECH-mounting`):

- Defines the five-step mount prerequisite chain:
  1. Pal must be rideable (`mount.rideable: true`)
  2. Saddle must be unlocked (technology level gate)
  3. Saddle must be crafted (workstation + materials)
  4. Player must acquire the Pal
  5. Player must have the crafted item
- Documents the three-state predicate model (true/false/unknown)
- Lists unresolved details (catch-first requirement, technology visibility)
- Links to Nitewing, Nitewing Saddle, glossary, and Flying Mounts topic
- Both entity records now link to this mechanic record via `mounting_mechanic_id`

## 4. Player-State Predicate Model

Defined in `palworld_kb/retrieval.py`:

| Predicate | KB source | State |
|-----------|-----------|-------|
| `pal_is_rideable` | `mount.rideable` from entity frontmatter | True/false |
| `meets_level_prerequisite` | Computed: `player_level >= technology.unlock_level` | True/false |
| `technology_unlocked` | Depends on player's Technology Point allocation | **Unknown** |
| `saddle_crafted` | Depends on player's inventory | **Unknown** |
| `pal_acquired` | Depends on player's Palbox | **Unknown** |
| `mount_usable` | Composite of all above | **Unknown** when any player-state predicate is unknown |

Missing player-state values return `"unknown"` — not `true` or `false`. This prevents the KB from fabricating usability.

## 5. Technology Index

Created at `generated/indexes/technology-unlocks.yaml`.

**Status:** Generated artifact — not a canonical owner. The index is derived from entity records and references `PW-ENT-ITEM-nitewing-saddle` as the canonical owner via `field_path: technology.unlock_level`.

Currently covers only Level 15 (Nitewing Saddle). Designed to be extended as more entities gain structured technology fields.

## 6. Provenance Approach

Structured field provenance works through the existing `{source:}` tag system:
- The entity record's `sources` frontmatter lists all source documents
- Each section's `{source:}` tag provides per-field provenance
- `load_entity_record()` returns both the structured fields and the `source_ids`
- Source documents resolve through the existing publisher → document chain

Provenance per structured field is at the section level (one `{source:}` covers all values in a section). Finer granularity would require per-field `{source:}` tags, which is a future enhancement.

## 7. Retrieval Operations Added

All in `palworld_kb/retrieval.py`:

| Function | Returns |
|----------|---------|
| `get_movement(entity_id)` | Structured movement dict or None |
| `get_stats(entity_id)` | Structured stats dict or None |
| `get_work_suitability(entity_id)` | Work suitability array or None |
| `get_mount_info(entity_id)` | Mount info dict or None |
| `get_technology(entity_id)` | Technology dict or None |
| `get_crafting(entity_id)` | Crafting dict or None |
| `get_active_skills(entity_id)` | Active skills array or None |
| `get_drops(entity_id)` | Drops dict or None |
| `check_level_eligibility(entity_id, player_level)` | Eligibility dict with three-state predicates |
| `get_mount_usability(entity_id, player_level=)` | Complete usability assessment |
| `get_technology_index()` | All technology level entries |
| `get_unlocks_at_level(player_level)` | Filtered unlocks for a given level |

## 8. Tests Added

31 new tests in `tests/test_retrieval.py`, covering:

- 9 structured field tests (stats, movement, work suit, mount info, skills, drops, saddle tech, saddle crafting, mechanic IDs)
- 8 eligibility tests (Level 12 fails, Level 15 passes, Level 18 passes, prerequisite ≠ crafted, missing state = unknown, Level 12 usability unknown, Level 18 usability unknown, non-mount entity)
- 5 technology index tests (index has level 15, points to saddle entity, Level 12 empty, Level 15 includes saddle, Level 18 includes saddle)
- 4 provenance tests (movement source, saddle tech source, document resolves, mechanic record exists)

Plus 1 updated test name in `test_records.py`.

## 9. Schema Friction Still Unresolved

| Issue | Impact |
|-------|--------|
| `canonical.schema.yaml` does not define `stats`, `movement`, `work_suitability`, `active_skills`, `drops`, `mount`, `partner_skill`, `technology`, `crafting`, `function`, or `mounting_mechanic_id` | Structured fields work at the code level but are not documented in the schema. Validation does not catch missing fields. |
| `supereeded_by` typo in nitewing.md (should be `superseded_by`) | Schema field name mismatch — validator doesn't catch it because the field is optional |
| Vendor `sources/` and `source_ids` field name inconsistency | Frontmatter uses `sources`, code reads `sources` |
| Two `_index.yaml` formats (pals/_index.yaml vs entities/_index.yaml) | Different structures, different game_version values — maintenance burden |
| Technology index is manually maintained | The index at `generated/indexes/` must be updated manually when entities gain technology fields. A generation script is the obvious next step. |

## 10. Can Another Mounted Pal Follow the Same Pattern?

**Yes, mechanically.** Vanwyrm would need:
1. `stats`, `movement`, `work_suitability`, `mount`, `active_skills`, `drops` frontmatter
2. A Vanwyrm Saddle entity with `technology`, `crafting`, `function` frontmatter
3. Both linking to `PW-MECH-mounting` via `mounting_mechanic_id`
4. A technology index entry for Level 21

No schema changes are needed — the frontmatter fields are parsed by YAML, not validated against a schema. The code in `records.py` already returns these fields. The `retrieval.py` functions are entity-type agnostic (they work on any entity ID).

## 11. Validation

- `uv run python -m pytest tests/ -v` — **171 passed**, 0 failed (31 new tests)
- `uv run python scripts/validate.py` — **53 files, ALL CHECKS PASSED**

## 12. Next Task

**Step 5 (expanded):** Create the Vanwyrm + Vanwyrm Saddle factual pair following the Nitewing pattern. This is the first test of whether the Nitewing structure generalizes. It requires:
1. Fetching Vanwyrm and Vanwyrm Saddle wiki.gg pages
2. Adding structured frontmatter to `kb/entities/pals/vanwyrm.md`
3. Creating `kb/entities/items/vanwyrm-saddle.md`
4. Adding Level 21 to the technology index
5. Adding retrieval tests
6. Verifying cross-Pal eligibility queries work

This should reveal whether any schema changes are needed before expanding to all 4 flying mounts.
