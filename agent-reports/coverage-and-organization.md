# Palworld KB — Coverage and Organization Report

Date: 2026-07-11
Purpose: Propose how to expand the KB from 10 canonical files to a baseline useful for real gameplay queries.

---

## 1. Current Repository Organization

### Top-level directory reasoning

**`_inbox/`** — Pre-canonical drafts. Subdirectories `discovered/` (raw finds) and `extracted/` (partially processed). Files here may lack frontmatter or use minimal YAML. Agents search `_inbox/` only when `kb/` has no match (`AGENTS.md:7`).

**`kb/`** — Canonical agent-facing knowledge. Every file must pass validation (`scripts/validate.py` checks required frontmatter, valid IDs, source references, confidence values). Subdirectories separate concerns:

| Path | `record_type` | Owns |
|------|--------------|------|
| `topics/` | `topic` | Broad gameplay subjects that span multiple entities/mechanics (flying mounts, cake production) |
| `mechanics/` | `mechanic` | How a specific game system works (breeding, capture mechanics, work suitability) |
| `progression/` | `progression` | Unlock paths, level gates, base building milestones |
| `entities/pals/` | `entity` (entity_type=pal) | Individual Pal facts (stats, element, drops, partner skill, habitat) |
| `entities/items/` | `entity` (entity_type=item) | Item facts (recipe, source, usage) |
| `entities/locations/` | `entity` (entity_type=location) | Location facts (biome, resources, dangers, fast travel) |
| `troubleshooting/` | `troubleshooting` | Common issues, bugs, known workarounds |
| `versions/` | `version` | Per-version change records and patch summaries |

The boundary between `topic` and `mechanic` is: topics are broad subjects for player decision-making ("which flying mount should I use?"), while mechanics explain how the game works ("breeding combines parent species via hidden breeding power values"). A `topic` may reference multiple `mechanic` files. A `progression` file describes unlock order and prerequisites.

Procedures live inline inside topic/mechanic files under `## Procedure:` headings. Recommendations live under `## Recommendation:` headings. Neither gets its own directory because both exist only in context of the subject they advise on.

**`sources/`** — Provenance records in two layers:

- `publishers/` — One file per publisher/channel (Pocketpair, wiki.gg, r/Palworld). Contains trust role, base URL, confidence in the publisher as a source.
- `documents/` — One file per specific page, video, or post. Links to its publisher via `publisher_id`. Contains `summary`, `topics`, `kb_files` (reverse links to KB claims).

The chain is: **KB claim** `{source: doc-wiki-gg-vanwyrm}` → **document** `doc-wiki-gg-vanwyrm.md` (has metadata, publisher_id) → **publisher** `publisher-wiki-gg.md` (has trust role). Validator enforces that every `{source: doc-*}` tag resolves to an existing document file (`scripts/validate.py:299-303`).

**`schemas/`** — `canonical.schema.yaml` documents all frontmatter fields and per-section inline tags. `publisher.schema.csv` and `document.schema.csv` define field requirements for source records. These are reference documents, not programmatic schemas (no JSON Schema validation).

**`templates/`** — Mustache-style Markdown scaffolds for creating new files. `entity.md` includes conditional blocks for `paldeck_number` and `element`. Every template includes placeholder inline tags (`{source: }`, `{confidence: }`, `{claim_status: active}`, `{verification_method: [wiki]}`).

**Generated indexes** — `kb/topics/_index.yaml` and `kb/entities/_index.yaml` provide fast ID-to-path lookup. Each entry includes `id`, `title`, `path`, `tags`, `game_version`, `status`. The main `index.md` provides a human-readable directory of all KB files. Agents use these before resorting to full-text search (`AGENTS.md:5-6`).

### How retrieval works

Three mechanisms:

1. **Frontmatter fields** (`aliases`, `tags`, `related`, `id`, `title`) — grep-searchable across files. `related` provides a cross-file graph without embeddings.
2. **Inline metadata** (`{source: doc-*}`, `{confidence: *}`, `{claim_status: *}`, `{verification_method: [*]}`, `{game_version: *}`) — searchable per claim, not just per file.
3. **Index files** (`_index.yaml`, `index.md`) — fast lookup without reading every file.

No database, vector store, or JSON index. The validator is a single Python script (`scripts/validate.py`, 12 checks, 40 files currently passing).

---

## 2. Current Coverage Audit

| Category | Existing | Status |
|----------|----------|--------|
| Pal records | 4 (nitewing, vanwyrm, beakon, ragnahawk) | Sparse — only flying mounts |
| Item records | 2 (cake, palbox) | Sparse |
| Structure records | 0 | Absent |
| Location records | 0 (README.md placeholder only) | Absent |
| Mechanics records | 1 (breeding) | Extremely sparse |
| Progression records | 1 (base-building) | Extremely sparse |
| Topic records | 2 (flying-mounts, cake-production) | Sparse |
| Technology records | 0 | Absent |
| Partner Skill records | 0 | Absent |
| Passive Skill records | 0 | Absent |
| Active Skill records | 0 | Absent |
| Work Suitability definitions | 0 | Absent |
| Elements | 0 | Absent |
| Status effects | 0 | Absent |
| World settings | 0 | Absent |
| Bosses and towers | 0 | Absent |
| Regions and major locations | 0 | Absent |
| Source-document records | 15 | Adequate for current slice — all link to wiki.gg, Reddit, or YouTube |

Categories that are absent entirely: structures, locations, technology, Partner Skills, Passive Skills, Active Skills, Work Suitability, elements, status effects, world settings, bosses, towers, regions, dungeons.

---

## 3. Retrieval Expectations

For each query type, the file or index that should answer it:

| Query | Primary source | Why |
|-------|---------------|-----|
| "What is this Pal?" | `kb/entities/pals/{pal}.md` | Entity file owns Pal facts. Frontmatter has element, paldeck_number. Body has Partner Skill, drops, habitat. |
| "What does this game term mean?" | `kb/mechanics/{term}.md` | Mechanics file defines the term. If no standalone file, `kb/topics/_index.yaml` or `index.md` points to the file that covers it. |
| "What item is needed for this recipe?" | `kb/entities/items/{item}.md` → recipe section | Item file owns recipe and usage. Topic files may summarize but do not duplicate. |
| "What structure produces this item?" | `kb/entities/items/{item}.md` → production section, or `kb/entities/items/{structure}.md` | The item file lists how it's produced. The structure file (e.g., Cooking Pot) lists what it can produce. |
| "At what level does this unlock?" | Recorded in entity or technology file under `## Fact: Unlock` with `{game_version: x.y.z}`. Progression files aggregate unlock milestones. |
| "Which Pals have Mining?" | `_index.yaml` → search tags for `work-suitability-mining`. Or grep across entity files for `mining` in content. |
| "Which Pals are flying mounts?" | `kb/topics/flying-mounts.md` lists the set. Each Pal entity has `related: [PW-TOP-flying-mounts]` for reverse traversal. |
| "What does this passive skill do?" | `kb/mechanics/{skill-name}.md` or a grouped passive-skills reference file. |
| "Where is this region?" | `kb/entities/locations/{location}.md` — location entity with biome, resources, fast travel points. |
| "Is this advice factual or a recommendation?" | Section prefix (`## Fact:` vs `## Recommendation:`) + per-section `{confidence: *}` distinguish fact from advice. |

The key principle: **every lookup resolves in at most two grep passes**. First grep against `_index.yaml` or `aliases` to find the file, second grep inside the file for the specific claim.

---

## 4. Minimum Useful Baseline

Three record depths:

### Level 1 — Indexed stub

Purpose: name-based retrieval. Any agent that hears "Lamball" can find the record and answer "what is that?"

Required fields: `id`, `title`, `aliases`, `record_type`, `entity_type` (if entity), `game_version`, `status`, `confidence`, `last_reviewed`, `tags`, `sources`, one `## Fact: Overview` section with a one-sentence definition.

Example:
```yaml
id: PW-ENT-PAL-lamball
title: "Lamball"
aliases: [wool pal, early game pal, starting pal]
record_type: entity
entity_type: pal
game_version: "0.x.x"
status: needs-verification
confidence: unverified
```

Followed by a single `## Fact: Overview` paragraph. That's it. No drops, no skills, no habitat.

**Used for**: Every Pal that isn't in an active vertical slice, every item not yet enriched.

### Level 2 — Factual record

Adds: `element`, `paldeck_number`, `related`, `last_verified`, structured `## Fact:` sections for drops, Partner Skill, Work Suitability, habitat, unlock level.

**Used for**: Pals involved in active gameplay topics (flying mounts, breeding). Items with recipes. Structures with construction requirements.

### Level 3 — Enriched record

Adds: `## Procedure:` sections, `## Recommendation:` sections, `## Anecdote:` sections, `{verification_method: [*]}`, comparisons with related entities, multi-source synthesis.

**Used for**: Subject-matter topic files (flying-mounts.md, breeding.md). Pals that are frequently compared (Jetragon vs Frostallion). No Pal starts at Level 3.

### Minimum baseline

To be broadly useful, the KB needs:

- **All current Pals at Level 1.** An agent can answer "what is X?" for any Pal by exact name.
- **All current items, structures, and technologies at Level 1.** Same reason.
- **A terminology glossary** covering mechanics, skills, elements, and world settings at Level 1.
- **Active vertical slices at Level 2–3** (flying mounts, breeding, base building, cake production).

This is roughly what "Indexed stub" + "topic-first enrichment" means.

---

## 5. Proposed Category Coverage

### Pals and Pal variants

One file per Pal species (not per variant). Variants (e.g., Vanwyrm Cryst, Ice Reptyro) get their own file if they have unique drops, habitat, or Partner Skills. The file frontmatter notes `variant_of: PW-ENT-PAL-vanwyrm` or similar.

- **Format**: One Markdown file per Pal in `kb/entities/pals/`.
- **Records expected**: Approximately 160 (current Pal count — exact number to be sourced from the official Paldeck or wiki.gg during implementation).
- **Minimum fields**: `id`, `title`, `aliases`, `record_type`, `entity_type`, `game_version`, `status`, `confidence`, `last_reviewed`, `tags`.
- **Primary factual source**: wiki.gg (most complete, community-maintained, cross-referenced against in-game Paldeck).
- **Version verification**: Mark all `game_version: "0.x.x"` and `status: needs-verification` initially. Update when a specific version is confirmed.

### Elements

One file per element in `kb/mechanics/` (e.g., `element-fire.md`, `element-dark.md`). Contains: strengths/weaknesses, associated Pals list (by reference), visual/environmental traits.

- **Format**: One file per element, `record_type: mechanic`.
- **Records expected**: 9 (Neutral, Fire, Water, Electric, Grass, Ice, Ground, Dark, Dragon).
- **Minimum fields**: `id`, `title`, `aliases`, `record_type`, `status`, `confidence`, `last_reviewed`, `tags`.
- **Primary source**: wiki.gg or official documentation.

### Work Suitabilities

One grouped reference file: `kb/mechanics/work-suitability.md`. Definitive list of all work types with descriptions and a table of which Pals have each type. Not one file per work type.

- **Format**: Single grouped file, `record_type: mechanic`.
- **Records expected**: 1 file covering ~12 work types (Planting, Watering, Handiwork, Gathering, Mining, Lumbering, Farming, Transport, Cooling, Electricity, Medicine, Generating).
- **Minimum fields**: Table of work types + examples. Pal-level data lives in each Pal's entity file.
- **Primary source**: wiki.gg.

### Partner Skills

One grouped reference file: `kb/mechanics/partner-skills.md`. Describes what Partner Skills are, how they work mechanically, and categories (mount, combat, gathering, transport, etc.). Individual Partner Skill details live in each Pal's entity file.

- **Format**: Single grouped file + per-Pal detail in entity files.
- **Records expected**: 1 mechanics file + per-Pal entries.
- **Primary source**: wiki.gg.

### Passive Skills

One grouped reference file: `kb/mechanics/passive-skills.md`. Table of all passive skills with effects, rarity tiers, and breeding inheritance notes.

- **Format**: Single grouped file (table-heavy). Individual passives do not get standalone files.
- **Records expected**: 1 file covering ~50+ passives.
- **Primary source**: wiki.gg or community-compiled tables.

### Active Skills

One grouped reference file: `kb/mechanics/active-skills.md`. Categories (by element), damage formulas, cooldown mechanics, CT (charge time) explanation. Individual skill details may live grouped here rather than per-file.

- **Format**: Single grouped file.
- **Records expected**: 1 file.
- **Primary source**: wiki.gg.

### Items

Level 1: one file per item category in `kb/entities/items/` for important items. Less important items covered only by `_index.yaml` entries (see section 7 for threshold).

- **Format**: One file per standalone item or grouped file for low-importance items.
- **Records expected**: ~40–60 item files for important items (spheres, materials, consumables, key items, ammo, spheres).
- **Primary source**: wiki.gg.

### Ingredients and food

One file per food item with recipe and effect (e.g., `cake.md`, `berry.md`). Grouped file for all cooking recipes.

- **Format**: Mix — important foods get standalone entity files; minor foods may be grouped.
- **Records expected**: ~10–15 important foods as standalone files.
- **Primary source**: wiki.gg.

### Resources and materials

Level 1 stubs for each material (ore, coal, sulfur, quartz, ingot, paldium fragment, etc.) in `kb/entities/items/`. Each file answers "what is this?" and "what produces it?"

- **Format**: One file per material.
- **Records expected**: ~20–30 materials.
- **Primary source**: wiki.gg.

### Pal Spheres

One file per sphere tier (Pal Sphere, Mega Sphere, Giga Sphere, Ultra Sphere, Legendary Sphere) in `kb/entities/items/`. Each file includes unlock level, materials, capture power.

- **Format**: One file per sphere.
- **Records expected**: 5 files.
- **Primary source**: wiki.gg.

### Saddles and key items

Entity files for each saddle (as Pal-specific item) and key items (Palbox, Grappling Gun, Shield, etc.). Saddle details may live inside the Pal's entity file if the saddle has no standalone recipe.

- **Format**: Saddle info in `Pal file → ## Fact: Saddle unlock`. Standalone item files for non-Pal items.
- **Records expected**: ~10–15 key item files.
- **Primary source**: wiki.gg.

### Weapons and armor categories

One grouped file per category (`kb/entities/items/weapons.md`, `kb/entities/items/armor.md`). Tables of all items in category with stats, materials, unlock levels.

- **Format**: Grouped files, not per-item.
- **Records expected**: 3–5 category files.
- **Primary source**: wiki.gg.

### Structures

One file per work station or building in `kb/entities/items/` (record_type: entity, entity_type: item). Each file includes unlock level, materials, function, which Pals can operate it.

- **Format**: One file per structure for important structures (Breeding Farm, Incubator, Mill, Cooking Pot, Electric Kitchen, Refrigerator, etc.).
- **Records expected**: ~20–30 structure files.
- **Primary source**: wiki.gg.

### Technologies

One grouped reference file: `kb/progression/technologies.md`. Describes the technology system (ancient vs regular tech, technology points, level gates). Important technology unlocks may have inline descriptions. Full per-technology detail lives in each entity/structure file.

- **Format**: Single progression file + inline unlock info in entity files.
- **Records expected**: 1 progression file + per-entity unlock facts.
- **Primary source**: wiki.gg + in-game technology menu.

### Recipes

Recipes are owned by their output item's entity file. Topic files may summarize but do not duplicate. The `## Fact: Recipe` section in an item file is the canonical location.

- **Format**: Per-output-item. Cooking and crafting recipes are not split.
- **Records expected**: Embedded in each item/structure file.
- **Primary source**: wiki.gg.

### Mechanics and terminology

One file per game mechanic in `kb/mechanics/`. Terms that don't warrant a standalone file go into a grouped glossary file: `kb/mechanics/glossary.md`.

- **Format**: One file per mechanic (capture, breeding, work-suitability, temperature, night-cycle, etc.) + one glossary for minor terms.
- **Records expected**: ~15–20 mechanic files + 1 glossary.
- **Primary source**: wiki.gg for mechanical explanations.

### Regions and major locations

One file per region or major landmark in `kb/entities/locations/`. Each file includes: biome type, resources present, alpha spawns, fast travel points, danger level, connected regions.

- **Format**: One file per region.
- **Records expected**: ~10–15 region files.
- **Primary source**: wiki.gg maps section or community atlas.

### Bosses, towers, and dungeons

One file per tower/boss in `kb/entities/locations/` or `kb/topics/`. Each file includes boss mechanics, recommended level, rewards, location.

- **Format**: One file per major boss encounter + one grouped dungeon mechanics file.
- **Records expected**: ~15 boss/tower files.
- **Primary source**: wiki.gg + official patch notes.

### World settings

One or two grouped files in `kb/mechanics/` covering custom game settings (egg hatch speed, damage multipliers, spawn rates, etc.).

- **Format**: Grouped file(s).
- **Records expected**: 1–2 files.
- **Primary source**: In-game settings menu (most authoritative) + wiki.

### Multiplayer and server terminology

One grouped file in `kb/mechanics/` covering dedicated server setup, guild system, Pal trading, multiplayer settings.

- **Format**: Single grouped file.
- **Records expected**: 1 file.
- **Primary source**: Official server documentation + community guides.

### Troubleshooting terms

Individual entries in `kb/troubleshooting/` for known issues (Pal stuck in geometry, server not connecting, save corruption, mod installation). Each file has cause + workaround + source.

- **Format**: One file per issue.
- **Records expected**: ~10–15 files, growing with discovered issues.
- **Primary source**: r/Palworld, official bug reports.

---

## 6. Every-Pal Index

### Obtaining the complete Pal list

During implementation, the complete list will be obtained from **wiki.gg's Pal list page** (`https://palworld.wiki.gg/wiki/Pals`). This is the most complete and up-to-date public list. The wiki also provides Paldeck numbers, element types, and variants.

The game version will be confirmed by checking the wiki's version notice banner and the game's build number displayed in the title screen.

### Variants, forms, raid versions, bosses

- **Pal variants** (Vanwyrm Cryst, Ice Reptyro, etc.) get their own entity file with `alias` referencing the base Pal and `variant_of: PW-ENT-PAL-{base}` in frontmatter (field not yet in schema — do not add without demonstrated need; use `aliases` and `related` instead).
- **Raid bosses** (Bellanoir, Libero, etc.) get entity files with `entity_type: pal` and a tag `raid-boss`.
- **Tower bosses** get entity files under `entities/pals/` with tag `tower-boss`.
- **Alpha Pals** (named overworld bosses) are noted in the base Pal's file under `## Fact: Alpha spawn` rather than having separate files, unless they have unique drops or behavior.

### Preventing duplicate/alternate names

Aliases in frontmatter catch alternate names (e.g., `aliases: [chicken pal, egg layer]` for Chikipi). Validator flags empty alias lists (`scripts/validate.py:262-263`). The `_index.yaml` aggregate indexes are checked during creation — if two entries have aliases that overlap, the conflict is caught during review.

### Do all Pals need individual Markdown files immediately?

**No.** The implementation approach is:

1. **Create `_index.yaml` entries** for all ~160 Pals first. These are lightweight entries with ID, title, aliases, type, game_version, status. No Markdown file required.
2. **Create Level 1 Markdown files** for Pals in the first ingestion target (Flying Mounts vertical slice). Extend to other Pals as they become relevant to gameplay topics.
3. **Promote to Level 2/3** as the Pal becomes part of an active topic.

This means a Pal can be discoverable (in the index) long before it has a rich file. The `_index.yaml` acts as the authoritative list of "these are all the Pals."

### Lightweight Pal record (Level 1 stub)

```yaml
# In _index.yaml:
- id: PW-ENT-PAL-lamball
  title: "Lamball"
  type: pal
  path: pals/lamball.md  # may not exist yet
  tags: [pal, early-game, neutral]
  game_version: "0.x.x"
  status: needs-verification
```

```markdown
# When the Markdown file exists:
---
id: PW-ENT-PAL-lamball
title: "Lamball"
aliases: [wool pal, sheep pal]
record_type: entity
entity_type: pal
game_version: "0.x.x"
status: needs-verification
confidence: unverified
last_reviewed: 2026-07-11
last_verified:
related: []
sources: [doc-wiki-gg-lamball]
tags: [pal, early-game, neutral]
---

## Fact: Overview
{source: doc-wiki-gg-lamball}
{confidence: unverified}

Lamball is a Neutral-type Pal found in the starting area. It produces Wool at the Ranch.
```

### Later enrichment

When a Level 1 Pal is promoted, the existing `id` stays unchanged. New sections (## Fact: Drops, ## Fact: Partner Skill, etc.) are appended to the body. The `_index.yaml` entry already exists — no ID migration needed.

---

## 7. Items and Terminology Strategy

Two risks: thousands of empty files, or major terms undiscoverable.

### Threshold for standalone entity file

A standalone `kb/entities/items/{item}.md` file is created when the item is:

1. **Craftable** — has a recipe (materials + unlock level)
2. **Functional** — does something meaningful (enables an action, produces something)
3. **Tradeable or gatherable** — appears in a known farming route

Items that don't meet this threshold (e.g., generic monster drops like "Bone," "Leather," "Paldium Fragment") are grouped by category in a single `kb/entities/items/materials.md` file with a table of all gatherable resources and their sources.

### Threshold for grouped glossary entry

A term goes into `kb/mechanics/glossary.md` rather than getting its own file when:

1. It is a single-sentence concept (e.g., "Technology Points," "Capture Power")
2. It has no unlock level, recipe, or structured data
3. It is a system name rather than a gameplay element

Example glossary entries:

- **Technology Points**: Currency used to unlock technologies as you level up. Earned by gaining experience.
- **Capture Power**: The capture effectiveness of a Pal Sphere, influenced by sphere tier, Pal HP%, and status effects.

### Threshold for structured index-only entry

A game term that does not yet have any KB file gets listed in `_index.yaml` with a null path and `status: needs-verification`. This ensures it is discoverable by ID during retrieval without requiring a file.

---

## 8. Canonical Ownership and Duplication

### Where exact values live

| Fact type | Owned by | Example file |
|-----------|----------|-------------|
| Pal element | Pal entity file frontmatter `element:` | `nitewing.md` → `element: [flying]` |
| Pal Partner Skill | Pal entity file `## Fact: Partner Skill` | `nitewing.md` → "Nitewing's Partner Skill is..." |
| Pal Work Suitability | Pal entity file `## Fact: Work Suitability` | `nitewing.md` → `gathering: 2` |
| Pal drops | Pal entity file `## Fact: Drops` | `nitewing.md` → "Nitewing drops Leather, Fiber" |
| Saddle recipe | Pal or item entity file (whoever has recipe data) | Owned by the Pal file or a shared item file |
| Recipe ingredients | Output item entity file `## Fact: Recipe` | `cake.md` → "5 Flour, 8 Berries..." |
| Structure function | Structure entity file `## Fact: Function` | `palbox.md` → "Defines base radius..." |
| Unlock level | Entity file `## Fact: Unlock` with `{game_version}` | `nitewing.md` → "Technology Level 15" |
| Mechanical explanation | Mechanics file | `breeding.md` → species inheritance rules |
| Comparison/recommendation | Topic file under `## Recommendation:` | `flying-mounts.md` → early mount choice |

### Rule

Topic files may **reference** exact values via relative links but must not **duplicate** them. For example, `flying-mounts.md` shows saddle material tables as a summary, but those values are sourced from the individual Pal entity files. If a value changes, it changes in the entity file, not the topic file.

In practice, topic files may include inline tables for readability (which is acceptable for a lightweight KB), but the entity file remains the canonical fact. A comment or `{source: doc-entity-file}` tag can clarify where the data originates.

---

## 9. Source and Verification Plan

### Factual-source order (for canonical factual values)

1. **Official patch notes** (Pocketpair/Steam) — highest authority for version changes. Source type: `official`.
2. **Official documentation** (Steam page, Pocketpair website) — authoritative for high-level design. Typically sparse.
3. **wiki.gg** — most complete structured data for Pal stats, recipes, elements, drops. Community-verified. Source type: `wiki`.
4. **Versioned structured databases** (PalDB, pals.cc) — useful for cross-referencing numerical data. Source type: `database`.

### Procedures

- **wiki.gg** — step-by-step instructions (how to breed, how to set up a base).
- **Written guides** (Pro Game Guides, Game8, Polygon) — better flow and context than raw wiki data.
- **YouTube guides** (Deltia's Gaming, The Pal Professor) — best for visual procedures.

### Recommendations

- **Written guides** and **YouTube** — these explicitly give advice. Must state criteria. Source type: `guide` or `youtuber`.
- **Not sourced from wiki.gg** — wiki.gg avoids subjective content.

### Anecdotes and emerging issues

- **r/Palworld** — active bug reports, farming strategies, build showcases. Source type: `community`.
- **YouTube** — early-access patch coverage, new feature demonstrations.
- Must be marked `{confidence: contested}` or `{confidence: unverified}` and prefixed with `## Anecdote:`.

### Verification methods by section

| Section type | Typical verification method |
|-------------|---------------------------|
| `## Fact:` | `official`, `wiki`, `direct-test` |
| `## Procedure:` | `wiki`, `youtube-guide`, `direct-test` |
| `## Recommendation:` | `wiki` (for base facts), `reddit-consensus`, `youtube-guide` |
| `## Anecdote:` | `reddit-consensus`, `community-testing` |
| `## Open Question:` | No verification — marks uncertainty |

---

## 10. Proposed Implementation Phases

### Phase 1: Complete terminology and category indexes

Build `_index.yaml` entries for every Pal, item category, mechanic, element, skill type, location, and game term. No Markdown files yet — just index entries.

- **Scope**: All ~160 Pals, ~20 mechanics terms, ~9 elements, ~12 work types, ~50 passives (grouped), ~40 item categories.
- **Deliverables**: Updated `kb/topics/_index.yaml`, `kb/entities/_index.yaml`. New `_index.yaml` files for `kb/mechanics/`, `kb/progression/`, `kb/troubleshooting/`, `kb/versions/`.
- **Validation**: `python3 scripts/validate.py` — update validator to check index-only entries (entries without files).
- **Stopping condition**: Every major game term is listed in at least one index. No file needed yet.

### Phase 2: Complete Level 1 Pal coverage

Create Level 1 stub Markdown files for all ~160 Pals. Each file has frontmatter + one `## Fact: Overview` paragraph + one `{source: doc-wiki-gg-{pal}}` document record.

- **Scope**: ~160 entity files, ~160 document records.
- **Deliverables**: All Pals in `kb/entities/pals/` at Level 1. Updated `_index.yaml` to point to files.
- **Validation**: `python3 scripts/validate.py` — all 160+ files pass. No broken links. All source references resolve.
- **Stopping condition**: An agent can name any Pal and find its file.

### Phase 3: Add major items, structures, technologies, and recipes

Level 1 stubs for important items (spheres, materials, food), structures (work stations, buildings), and technologies. One glossary file for terms.

- **Scope**: ~60 item files, ~25 structure files, ~1 glossary file, ~30 document records.
- **Deliverables**: Covered items listed in `_index.yaml`. Each with frontmatter + one definition.
- **Validation**: Same as Phase 2.
- **Stopping condition**: Every item in a crafting recipe has a discoverable file.

### Phase 4: Enrich Flying Mounts vertical slice

Promote the 4 mount Pals, flying-mounts topic, mount mechanics, and saddle items to Level 2–3.

- **Scope**: Promote nitewing, vanwyrm, beakon, ragnahawk to Level 2+. Enrich flying-mounts.md with verified saddle unlocks and comparisons. Add mount mechanics file. Enrich saddle item records.
- **Deliverables**: Verified factual claims with `{confidence: cross_referenced}`, `{verification_method: [wiki, official]}`, and specific `{game_version}`.
- **Validation**: All claims have source + confidence + verification_method. `last_verified:` dates set.
- **Stopping condition**: The Flying Mounts slice is the "gold standard" reference implementation.

### Phase 5: Add advice from written guides

Add `## Recommendation:` sections to topic files based on published guides (Pro Game Guides, Game8, Polygon). Mark with `{confidence: source_confirmed}` and `{verification_method: [wiki]}`.

- **Scope**: Topic files gain recommendation sections. New document records for guide pages.
- **Deliverables**: ~20–30 recommendation sections across topics.
- **Validation**: Every recommendation states its criteria. Every recommendation has a source.
- **Stopping condition**: Agents can distinguish factual data from curated advice.

### Phase 6: Add demonstrated procedures from YouTube

Add `## Procedure:` sections to mechanic and topic files based on YouTube guides (Deltia's Gaming, The Pal Professor).

- **Scope**: Breeding procedure, base setup procedure, cake farm procedure.
- **Deliverables**: Step-by-step instructions with source attribution.
- **Validation**: Procedures are reproducible. Sources documented.
- **Stopping condition**: Common gameplay tasks have documented procedures.

### Phase 7: Add Reddit observations and troubleshooting

Add `## Anecdote:` sections and trouble shooting files based on community reports.

- **Scope**: `kb/troubleshooting/` files for known issues. Anecdotal observations in topic files.
- **Deliverables**: ~10–15 troubleshooting files.
- **Validation**: All anecdotes are clearly marked. No anecdote is written as fact.
- **Stopping condition**: Known gameplay issues have documented workarounds.

### Phase 8: Expand based on real gameplay questions

After Phases 1–7, stop planned ingestion. Instead, answer real gameplay session questions. Each unanswered question drives a targeted ingestion.

- **Scope**: Ad-hoc. Whatever the player asks about.
- **Deliverables**: Answers + any new KB files or enrichments needed.
- **Validation**: The KB can answer the question. Source references exist.
- **Stopping condition**: Player stops having unanswered questions.

---

## 11. Risks and Simplifications

| Risk | Control |
|------|---------|
| Outdated Early Access data | Mark all entries `status: needs-verification` initially. Include `game_version` inline with every claim. Update only when a specific patch changes a value. |
| Bulk generation from one unreliable source | Cross-reference wiki.gg values against PalDB or official patch notes before marking `confidence: cross_referenced`. Phase 1 and 2 are Level 1 only (unverified). |
| Unsupported aliases | Validator warns on empty alias lists. Manual review during Level 1 creation. Reddit/YouTube names added as aliases later, not upfront. |
| Duplicated facts | Enforce canonical ownership: entity file owns Pal facts, mechanic file owns system facts. Topic files summarize but do not duplicate. Validator could add a "duplicate fact" check in future but is not needed at current scale. |
| Empty stub proliferation | Level 1 stubs are acceptable and useful (name-based retrieval). The stopping condition prevents creating stubs with no purpose. |
| Treating rankings as facts | Always use `## Recommendation:` prefix. Always state criteria. Never write "X is the best" as a `## Fact:`. |
| Overengineering retrieval | No databases, vectors, or JSON indices. Indexes are YAML files. The validator is 435 lines. Retrieval is grep + `_index.yaml` lookup. This scales to 1000+ files without architectural change. |
| Mirroring source prose instead of normalizing knowledge | Templates enforce structured sections. Inline tags force attribution. Skipping source prose and writing original normalized facts is an implementation discipline, not a technical problem. |

---

## 12. Recommendation

### Target structure

The repository structure is correct as-is. No new top-level directories are needed. The existing `kb/entities/pals/`, `kb/entities/items/`, `kb/mechanics/`, `kb/topics/`, and `kb/progression/` directories can absorb all proposed categories.

The only structural addition needed: a `kb/mechanics/glossary.md` file for minor terms that don't warrant standalone files, and populated `_index.yaml` files in every `kb/` subdirectory that currently lacks one (`kb/mechanics/_index.yaml`, `kb/progression/_index.yaml`, `kb/troubleshooting/_index.yaml`, `kb/versions/_index.yaml`).

### First implementation phase

**Phase 1: Complete terminology and category indexes**, followed immediately by **Phase 2: Complete Level 1 Pal coverage**.

These two phases produce the most valuable outcome (every Pal discoverable) with the lowest risk (no factual claims, just names and aliases). They pass the validator trivially. They enable retrieval before enrichment.

### Files expected to be created or changed

- New: `kb/mechanics/_index.yaml`
- New: `kb/mechanics/glossary.md`
- New: `kb/progression/_index.yaml`
- New: `kb/troubleshooting/_index.yaml`
- New: `kb/versions/_index.yaml`
- Updated: `kb/entities/_index.yaml` (add all ~160 Pal entries)
- Updated: `kb/topics/_index.yaml` (add remaining topic entries)
- New: ~160 `kb/entities/pals/{pal}.md` Level 1 stub files
- New: ~160 `sources/documents/doc-wiki-gg-{pal}.md` document records
- Existing: `index.md` updated to reflect new files
- No changes to: `schemas/`, `templates/`, `scripts/validate.py` (schema is frozen)

### Deliberately out of scope

- Items, structures, technologies, recipes at Level 2+ (Phase 3)
- Any recommendation or procedure content (Phases 5–7)
- Flying Mounts enrichment (Phase 4 — wait until indexes and Level 1 stubs are complete first)
- Variant Pal files (not needed until the variant is part of an active topic)
- Any changes to the schema or validator
- Web-fetching or automated ingestion (all data sourced manually via wiki.gg browsing and official patch notes)

### Decision requiring external approval

Whether Phase 1 (indexes only) should publish Pal entries to `_index.yaml` without creating corresponding Markdown files, or whether every index entry should immediately have a Level 1 stub file.

**Recommendation**: Create both simultaneously. A Phase 1 Pal entry in `_index.yaml` without a `.md` file would require validator changes to accept null-path entries. Level 1 stubs are so minimal (frontmatter + one paragraph + one document record) that creating them at the same time as the index entry adds negligible overhead and avoids index-vs-file inconsistency.
