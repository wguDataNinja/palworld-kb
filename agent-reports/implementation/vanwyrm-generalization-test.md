# Vanwyrm Generalization Test — Implementation Report

**Date:** 2026-07-16
**Status:** Nitewing model generalized to Vanwyrm without schema changes

---

## 1. Pre-Cleanup: Three Consistency Fixes

### Fix 1: Technology index cleaned

**Removed:** `workstation`, `recipe_summary`, and all other duplicated exact values from `generated/indexes/technology-unlocks.yaml`.

**Remaining fields per unlock entry:**
```yaml
- entity_id: PW-ENT-ITEM-nitewing-saddle
  entity_title: Nitewing Saddle
  field_path: technology.unlock_level
  type: saddle
  pal_id: PW-ENT-PAL-nitewing
```

**Test added:** `test_no_recipe_in_index` — proves the index contains no `recipe_summary` field.

### Fix 2: Workstation identity corrected

**Before:**
```yaml
crafting:
  workstation_id: Pal Gear Workbench   # display name used as ID
```

**After:**
```yaml
crafting:
  workstation_id: null                  # no canonical structure entity yet
  workstation_name: Pal Gear Workbench  # display name
```

Applied to both Nitewing Saddle and Vanwyrm Saddle. Four tests added verifying `workstation_id` is `null` and `workstation_name` is the display name for both saddles.

**Future:** When a Pal Gear Workbench entity exists, `workstation_id` would become `PW-ENT-STRUCT-pal-gear-workbench`.

### Fix 3: Attack-stat semantics reviewed

**Evidence:**
| Source | Field | Value | Notes |
|--------|-------|-------|-------|
| wiki.gg Nitewing | Attack | 95 | Single player-facing stat |
| PalDB Nitewing | Attack | 95 | Match — same field |
| PalDB Nitewing | MeleeAttack | 100 | Separate internal field |
| PalDB Nitewing | Friendship_ShotAttack | 2.7 | Friendship scaling rate, not a base stat |

**Decision:** Keep single `attack: 95` as the canonical player-facing value. `MeleeAttack` is an internal PalDB field measuring something different. `ShotAttack` in PalDB is a friendship scaling rate (2.7), not a base stat. The wiki.gg "Attack" value corresponds to PalDB's "Attack" (95), not "MeleeAttack" (100).

**Vanwyrm:** wiki.gg Attack is 115. No separate melee/shot values on wiki.gg.

---

## 2. Generalization: Did the Nitewing Model Work Unchanged?

**Yes — zero schema changes required.**

| Component | Nitewing | Vanwyrm | Same code? |
|-----------|----------|---------|------------|
| `load_entity_record` | Returns structured fields | Returns structured fields | Yes — generic |
| `get_movement()` | Walk 150, Run 600, Sprint 750 | Walk 350, Run 700, Sprint 850 | Yes — generic |
| `get_stats()` | HP 100, ATK 95, DEF 80 | HP 90, ATK 115, DEF 90 | Yes — generic |
| `get_mount_info()` | required_item_id | required_item_id | Yes — generic |
| `get_technology()` | unlock_level 15 | unlock_level 21 | Yes — generic |
| `get_crafting()` | 5 materials | 5 materials (Flame Organ vs Cloth) | Yes — generic |
| `check_level_eligibility()` | Level gate check | Level gate check | Yes — generic |
| `get_mount_usability()` | 3-state predicates | 3-state predicates | Yes — generic |
| `mounting_mechanic_id` | PW-MECH-mounting | PW-MECH-mounting | Yes — generic |

## 3. New Fields or Exceptions Required

**None.** Vanwyrm used the exact same frontmatter fields as Nitewing:
- `stats` (with `hp`, `attack`, `defense`)
- `movement` (with `walk_speed`, `run_speed`, `ride_sprint_speed`, `stamina`)
- `work_suitability` (with `type` and `level`)
- `mount` (with `rideable`, `mount_type`, `required_item_id`, `required_item_name`)
- `partner_skill` (with `name`, `description`, `required_item_id`)
- `drops` (with `normal` and `alpha`)
- `internal_codes`
- `mounting_mechanic_id`

The only structural difference: Vanwyrm has 2 work suitabilities (Kindling Lv 2, Transporting Lv 3) vs Nitewing's 1 (Gathering Lv 2). The array format handles this without change.

## 4. Source Conflicts

| Field | wiki.gg | PalDB | Resolution |
|-------|---------|-------|------------|
| Vanwyrm HP | 90 | Not fetched | wiki.gg primary |
| Vanwyrm ATK | 115 | Not fetched | wiki.gg primary |
| Vanwyrm DEF | 90 | Not fetched | wiki.gg primary |
| Vanwyrm Ride Sprint | 850 | 850 | Match |
| Vanwyrm Internal Code | N/A | BirdDragon | PalDB supplement |
| Vanwyrm Saddle Level 21 | wiki.gg page | Rideable Pals page | Both match |
| Vanwyrm Saddle materials | Leather 20, Flame Organ 10, Ingot 15, Fiber 30, Paldium Fragment 20 | Not fetched | wiki.gg primary |

## 5. Values Omitted

| Value | Reason |
|-------|--------|
| Vanwyrm active skills | Not fetched from wiki.gg — no source-shape snapshot available. Deferred. |
| Vanwyrm alpha drops | Not fetched — only normal drops confirmed from source-shape study. |
| Vanwyrm habitat/location | Not fetched — deferred. |
| Vanwyrm Saddle internal code (skill ID) | Not fetched from PalDB. |

## 6. Retrieval Functions Reused

**12/12 functions reused without modification:**
`get_movement`, `get_stats`, `get_work_suitability`, `get_mount_info`, `get_technology`, `get_crafting`, `get_active_skills` (Vanwyrm has none structured yet), `get_drops`, `check_level_eligibility`, `get_mount_usability`, `get_technology_index`, `get_unlocks_at_level`

## 7. Technology-Index Behavior

The index now contains both saddles:
- Level 15 → `PW-ENT-ITEM-nitewing-saddle`
- Level 21 → `PW-ENT-ITEM-vanwyrm-saddle`

Both are retrieval pointers only — no recipe or workstation values duplicated.

Tests verify:
- `get_unlocks_at_level(18)` returns only Nitewing Saddle
- `get_unlocks_at_level(21)` returns both
- Index has no `recipe_summary` field

## 8. Computed Comparison Examples

```python
# Level 18: which mounts qualify by level?
Nitewing (Level 15): QUALIFIES
Vanwyrm (Level 21): does not qualify

# Which mount is faster?
Nitewing: 750
Vanwyrm:  850
Faster:   Vanwyrm
```

Both computed from structured frontmatter fields with provenance.

## 9. Schema Changes Avoided or Required

**Schema changes avoided:**
- No new fields needed on the schema
- No changes to `canonical.schema.yaml`
- No changes to `records.py` beyond adding path entries
- No changes to `retrieval.py`
- No changes to `evidence.py` or `contracts.py`

**Changes required (routine, not architectural):**
- `palworld_kb/records.py`: Added `vanwyrm` and `vanwyrm-saddle` to `ALLOWED_ENTITY_PATHS`
- `generated/indexes/technology-unlocks.yaml`: Added Level 21 entry

## 10. Ready to Scale to Beakon and Ragnahawk?

**Yes.** The pattern is:
1. Fetch wiki.gg page for data
2. Create entity record with structured frontmatter
3. Create saddle entity with technology, crafting, function
4. Add entity path to `records.py`
5. Add level to technology index
6. Tests already cover the generic functions

No architectural changes are needed. Beakon (Level 28) and Ragnahawk (Level 37) would follow the same steps.

## 11. Validation

- `uv run python -m pytest tests/ -v` — **196 passed**, 0 failed (25 new Vanwyrm + generalization tests)
- `uv run python scripts/validate.py` — **54 files, ALL CHECKS PASSED**

## 12. Files Changed

| File | Change |
|------|--------|
| `generated/indexes/technology-unlocks.yaml` | Removed recipe_summary/workstation; added Level 21 Vanwyrm |
| `kb/entities/items/nitewing-saddle.md` | `workstation_id` → `null`; added `workstation_name` |
| `kb/entities/pals/vanwyrm.md` | Full rewrite: structured frontmatter + provenance sections |
| `kb/entities/items/vanwyrm-saddle.md` | New file: structured fields + provenance sections |
| `palworld_kb/records.py` | Added vanwyrm and vanwyrm-saddle to ALLOWED_ENTITY_PATHS |
| `tests/test_retrieval.py` | Fixed workstation test; added 25 Vanwyrm/generalization tests |

## 13. Next Task

**Beakon and Ragnahawk** — both can follow the same pattern. Or move to Step 6 (advice extraction contract from the 21-record study) if the factual layer is considered sufficiently validated.
