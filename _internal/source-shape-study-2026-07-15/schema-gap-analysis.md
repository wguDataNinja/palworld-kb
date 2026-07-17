# Schema-Gap Analysis

Compares current Palworld KB schema against observations from real source pages.
Does not edit canonical files.

## Fields Already Supported

- `id`, `title`, `aliases`, `record_type`, `entity_type`, `paldeck_number` — present in schema
- `elements` — present as array, PalDB shows dual-element support (`ElementType1` + `ElementType2`)
- `game_version`, `status`, `confidence`, `last_reviewed`, `last_verified` — present
- `related`, `sources`, `superseded_by`, `tags` — present
- `record_depth` — Level 1-3 model is solid
- Inline per-section tags (`{source:}`, `{confidence:}`, `{claim_status:}`, `{verification_method:}`) — present

## Fields Supported Only in Prose (Not First-Class)

| Field | Currently | Should be |
|-------|-----------|-----------|
| HP, ATK, DEF, Work Speed | Written in prose sections | Structured stats fields in entity frontmatter |
| Movement speeds | Written in prose | Structured movement fields |
| Sell price | Written in prose | Structured field |
| Work Suitability levels | Written in prose | Structured array field |
| Active skills by level | Written in prose | Structured array or separate record type |
| Drops with % chances | Written in prose | Structured array |
| Technology level + point cost | Written in prose | Structured field or relationship |
| Recipe materials | Written in prose | Structured ingredient list |
| Partner Skill scaling | Written in prose | Structured sub-table |

## Missing First-Class Fields

### Entity (Pal) record
- `stats: {hp, attack, defense, work_speed, food, support}` — numeric sub-object
- `movement: {walk, run, ride_sprint, stamina, transport, swim}` — numeric sub-object
- `work_suitability: [{type, level}]` — array of type+level pairs
- `active_skills: [{level, name, element, ct, power, effect, exclusive}]` — array
- `passive_skills: [string]` — array
- `drops: [{item, quantity_min, quantity_max, probability, boss_only}]` — array
- `partner_skill: {name, description, scaling: [{condensation_level, bonus}]}`
- `sell_price: integer`
- `capture_rate: number`
- `male_probability: integer`
- `combi_rank: integer`
- `egg_type: string`
- `internal_code: string` (debatable — may be source-specific metadata)
- `nocturnal: boolean`
- `size: string` (S/M/L)

### Missing Entity Types

| Entity Type | Evidence | Priority |
|-------------|----------|----------|
| **Technology** | wiki.gg Technology page + PalDB tech numbers + Game8 unlock guides | HIGH — gates all progression |
| **Structure** | wiki.gg Pal Gear Workbench page, Palbox page | HIGH — crafting requires workstations |
| **Recipe / Crafting** | wiki.gg infobox tables "requires X of Y" | HIGH — core gameplay loop |
| **Active Skill** | wiki.gg per-Pal tables, PalDB per-Pal tables | MEDIUM — could stay on Pal record |
| **Location / Biome** | wiki.gg habitat maps, PalDB zone coordinates | MEDIUM |

### Missing Indexes

| Index | Evidence | Priority |
|-------|----------|----------|
| Work Suitability types (12 types) | wiki.gg page, PalDB filter buttons | HIGH — cross-cutting concept |
| Elements (9 types) | wiki.gg categories, PalDB element filters | HIGH — cross-cutting concept |
| Technology levels | wiki.gg Technology page | HIGH |
| Structures | wiki.gg pages exist, no KB index | MEDIUM |

### Missing Relationship Representation

| Relationship | Current state | Needed |
|-------------|--------------|--------|
| Pal → Technology (gate) | Not represented | Pal entity field + Technology entity |
| Technology → Structure (craft at) | Not represented | Cross-entity link |
| Recipe → Ingredients | Not modeled | Recipe entity or embedded model |
| Drops → Items | Not modeled | Drop table on Pal entity |
| Version → changes | Not connected | Version entity linking to affected entities |
| Comparisons / advice | Not connected to entities | Advice attachment model |

## Fields That Should Remain Source-Specific

These appear on only one source and belong in source metadata, not canonical records:

- PalDB internal game fields: `BPClass`, `EnemyMaxHPRate`, `EnemyReceiveDamageRate`, `MeshCapsuleHalfHeight`, `MeshCapsuleRadius`, `ViewingDistance`, `ViewingAngle`, `HearingRate`, `BiologicalGrade`, `Predator`, `Edible`, `StatusResistUpRate`, `FullStomachDecreaseRate`, `FoodAmount`, `CombiDuplicatePriority`, `BattleBGM`
- wiki.gg: `category` tags (e.g. "Pages_using_Tabber_parser_tag")
- Game8: review scores, tier list positions

## Fields That Should Not Be Ingested

- Purely internal engine values unless needed for KB purposes (e.g. capsule dimensions for collision — not useful for players)
- Advertising or navigation content
- User-generated comments
- Page metadata (revision IDs, template lists)

## Technology as First-Class Entity

The Technology concept is the most important missing piece. It appears across all three sources:
- wiki.gg: dedicated Technology page with sections
- PalDB: `TechnologyXX` label on every Pal page (e.g. Technology15, Technology21)
- Game8: dedicated unlock guides

Technology is the progression gate for: saddles, weapons, structures, base upgrades.
A Technology entity would have: name, level_required, point_cost, ancient_points_required, unlocks (list of items/structures), workstation_required, category (Pal Gear, Base, Weapons, etc.)

## Structures as First-Class Entity

Structures are a named entity type in the schema (`entity_type: structure`) but the index exists empty. Pages observed: Pal Gear Workbench, Palbox. These have dedicated wiki.gg pages with infobox tables showing materials, unlock level, and function. Structures should be populated as entities.

## Active Skills Modeling

Two approaches:

1. **Embedded array on Pal entity**: `active_skills: [{level, name, element, ct, power, status_effect, chance, exclusive}]` — simpler, sufficient for V1
2. **Separate ActiveSkill entity type**: allows cross-referencing (e.g. "which Pals learn Pal Blast?") — more powerful but higher schema cost

Recommendation: start with embedded array (approach 1) for V1, add cross-referencing in V2.
