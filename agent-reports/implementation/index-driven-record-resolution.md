# Index-Driven Record Resolution — Implementation Report

**Date:** 2026-07-16
**Status:** Entity record resolution is now index-driven. No hardcoded path list needed.

---

## 1. Prior Behavior (Hardcoded)

Before this change, `palworld_kb/records.py` had:

```python
ALLOWED_ENTITY_PATHS = {
    "nitewing": "kb/entities/pals/nitewing.md",
    "nitewing-saddle": "kb/entities/items/nitewing-saddle.md",
    "vanwyrm": "kb/entities/pals/vanwyrm.md",
    "vanwyrm-saddle": "kb/entities/items/vanwyrm-saddle.md",
}
```

Every new entity required a manual entry here. The `_entity_id_to_slug` function extracted a slug from the entity ID (e.g., `PW-ENT-PAL-nitewing` → `nitewing`) and looked it up in this dict. This would not scale to 159+ entities.

## 2. New Resolution Flow

```
Entity ID (e.g., PW-ENT-PAL-nitewing)
  → load_all_entity_indexes()
    → scans kb/entities/pals/_index.yaml
    → scans kb/entities/items/_index.yaml
    → scans kb/entities/structures/_index.yaml (if exists)
    → scans kb/entities/locations/_index.yaml (if exists)
    → validates no duplicate IDs across indexes
  → find_index_entry(entity_id)
    → returns index entry with {id, title, path, record_depth, _index_dir}
  → resolve_entity_path(entity_id)
    → constructs path using _index_dir + path from entry
    → validates: no absolute paths, no directory traversal
    → validates: resolved path stays inside kb/entities/
    → returns full filesystem path
  → load_entity_record(entity_id)
    → if path is None and record_depth==1: return Lightweight Level 1 record
    → if path resolves to existing file: parse and return full record
    → if path resolves to non-existent file: raise RepositoryDataInvalid
    → if not in any index: return None (entity not found)
```

## 3. Canonical Indexes Used

| Index | Location | Purpose |
|-------|----------|---------|
| Pal index | `kb/entities/pals/_index.yaml` | 159 entries, Level 1 + Level 2 paths |
| Items index | `kb/entities/items/_index.yaml` | **Created** — cake, palbox, nitewing-saddle, vanwyrm-saddle |
| Structures index | `kb/entities/structures/_index.yaml` | Exists but empty — ready for future use |
| Locations index | `kb/entities/locations/_index.yaml` | Does not exist — silently skipped |

## 4. Level 1 vs Level 2 Behavior

| Entity | record_depth | path | load_entity_record returns |
|--------|-------------|------|---------------------------|
| Nitewing | 2 | nitewing.md | Full record with sections, stats, movement, etc. |
| Lamball | 1 | null | Lightweight: `{id, title, record_depth:1, has_full_record: False}` |
| Unknown ID | — | — | `None` |

The `answer_flight_unlock` function explicitly checks `has_full_record` and returns a clear error for Level 1 entities.

## 5. Security Boundaries

| Check | Location | Behavior |
|-------|----------|----------|
| Absolute paths in index | `_validate_index_path` | Raises `RepositoryDataInvalid` |
| `..` traversal in index paths | `_validate_index_path` | Raises `RepositoryDataInvalid` |
| Resolved path outside `kb/entities/` | `resolve_entity_path` | Raises `RepositoryDataInvalid` |
| Non-existent indexed path | `load_entity_record` | Raises `RepositoryDataInvalid` |
| Caller-supplied path | — | Not accepted — paths come only from validated indexes |
| Duplicate entity ID across indexes | `load_all_entity_indexes` | Raises `RepositoryDataInvalid` with both index locations |

## 6. Technology-Index Generation

Created `scripts/generate_technology_index.py`:

1. Scans all canonical entity records through the index-driven resolver
2. Finds entities with `technology.unlock_level` in frontmatter
3. Outputs only retrieval pointers: `entity_id`, `entity_title`, `field_path`, `type`, `pal_id`
4. Sorts deterministically by level then entity_id
5. No recipe quantities, workstation names, or other owned facts duplicated
6. Validated byte-for-byte deterministic across two runs

```bash
uv run python scripts/generate_technology_index.py
```

## 7. Vanwyrm Integration Audit

| Required record | Status | Evidence |
|----------------|--------|----------|
| PW-ENT-PAL-vanwyrm | ✅ Structured frontmatter, path set | Pal index vanwyrm.md entry |
| PW-ENT-ITEM-vanwyrm-saddle | ✅ Created | Items index vanwyrm-saddle.md |
| Pal index entry updated | ✅ path set, record_depth 2, version 1.0 | `kb/entities/pals/_index.yaml` |
| Items index | ✅ Created | `kb/entities/items/_index.yaml` |
| Combined entity index | ⚠️ Exists but derived from sub-indexes; not used for resolution | `kb/entities/_index.yaml` |
| Related relationships | ✅ Vanwyrm → Vanwyrm Saddle, Mounting mechanic | Frontmatter |
| Generated technology index | ✅ Level 21 entry added by generator | `generated/indexes/technology-unlocks.yaml` |
| Source-document references | ✅ doc-wiki-gg-vanwyrm | Frontmatter sources |
| Mounting mechanic links | ✅ PW-MECH-mounting on both entities | mounting_mechanic_id |

**Omissions found and corrected:**
- Vanwyrm Pal index entry still had `path: null` and `record_depth: 1` and `game_version: unknown` — updated to match its actual Level 2 record.
- No items `_index.yaml` existed — created with cake, palbox, Nitewing Saddle, Vanwyrm Saddle entries.

**Note on combined entity index:** `kb/entities/_index.yaml` exists but has a different structure from the sub-indexes. It is not used by the resolver. It can be deprecated or regenerated from the sub-indexes in a future task.

## 8. Tests Added

| # | Test | What it proves |
|---|------|----------------|
| 1 | Nitewing resolves without hardcoded path | Uses `_validate_entity_exists` + `load_entity_record` via index |
| 2 | Vanwyrm resolves without hardcoded path | Same for second Pal |
| 3 | Nitewing Saddle resolves from item index | Items loaded correctly |
| 4 | Vanwyrm Saddle resolves from item index | Same for second item |
| 5 | Lamball resolves as Level 1 indexed entity | `has_full_record: False` — no broken path |
| 6 | Technology index regenerates deterministically | Byte-for-byte identical |
| 7 | Index contains Levels 15 and 21 | Both saddles present |
| 8 | Index contains only retrieval pointers | No `recipe_summary` or workstation values |

All 196 existing tests also pass, confirming backward compatibility with the new resolver.

## 9. Can Another Pal Now Be Added Without Editing Loader Code?

**Yes.** Adding a new Pal requires:
1. Create the entity Markdown file in `kb/entities/pals/`
2. Add or update the entry in `kb/entities/pals/_index.yaml`
3. No changes to `palworld_kb/records.py`

Adding a new saddle or item requires:
1. Create the item Markdown file in `kb/entities/items/`
2. Add entry in `kb/entities/items/_index.yaml`
3. No changes to `palworld_kb/records.py`

The technology index must be regenerated to include new technology entries:
```bash
uv run python scripts/generate_technology_index.py
```

## 10. Validation

- `uv run python -m pytest tests/ -v` — **196 passed**, 0 failed
- `uv run python scripts/validate.py` — **54 files, ALL CHECKS PASSED**
- Technology index regenerated twice — **byte-for-byte identical**
- Technology index contains 2 levels (15, 21), 2 entries — **retrieval pointers only**

## 11. Next Task

**Beakon and Ragnahawk normalization** — both can follow the Nitewing/Vanwyrm pattern. Steps:
1. Fetch wiki.gg pages for Beakon, Ragnahawk, Beakon Saddle, Ragnahawk Saddle
2. Create entity files with structured frontmatter
3. Add index entries to `kb/entities/pals/_index.yaml` and `kb/entities/items/_index.yaml`
4. Regenerate technology index
5. No code changes needed in `palworld_kb/`
