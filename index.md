# Palworld Knowledge Base — Index

## Architecture

The authoritative architecture is `docs/knowledge-flow-specification.md`.
Agent behavior is documented in `AGENTS.md`.
Current execution roadmap: `docs/IMPLEMENTATION_ROADMAP_2026-07-24.md`.

## Flying Mounts Slice (reference)

The Flying Mounts vertical slice is the reference implementation. It includes 4 Pals, 4 saddles, mounting mechanics, advice, and Q&A evaluation.

| Entity | ID | Saddle | Level | Sprint |
|--------|----|--------|-------|--------|
| Nitewing | PW-ENT-PAL-nitewing | PW-ENT-ITEM-nitewing-saddle | 15 | 750 |
| Vanwyrm | PW-ENT-PAL-vanwyrm | PW-ENT-ITEM-vanwyrm-saddle | 21 | 850 |
| Beakon | PW-ENT-PAL-beakon | PW-ENT-ITEM-beakon-saddle | 34 | 1200 |
| Ragnahawk | PW-ENT-PAL-ragnahawk | PW-ENT-ITEM-ragnahawk-saddle | 37 | 1300 |

## Topics

| ID | Title | Tags |
|----|-------|------|
| [PW-TOP-flying-mounts](kb/topics/flying-mounts.md) | Flying Mounts | movement, pals, mounts |
| [PW-TOP-breeding-and-cake](kb/topics/breeding-and-cake.md) | Breeding and Cake | breeding, pals, cooking |
| [PW-TOP-cake-production](kb/topics/cake-production.md) | Cake Production | crafting, breeding, cooking |
| [PW-TOP-base-operations-planning](kb/topics/base-operations-planning.md) | Base Operations Planning | base, workforce, production |
| [PW-TOP-combat-preparation-planning](kb/topics/combat-preparation-planning.md) | Combat Preparation Planning | combat, elements, encounters |
| [PW-TOP-player-progression-planning](kb/topics/player-progression-planning.md) | Player Progression Planning | progression, planning, orchestration |

## Mechanics

| ID | Title | Tags |
|----|-------|------|
| [PW-MECH-mounting](kb/mechanics/mounting.md) | Mount Mechanics | mounts, rideable, saddles |
| [PW-MECH-breeding](kb/mechanics/breeding.md) | Breeding | breeding, pals, eggs |
| [PW-MECH-glossary](kb/mechanics/glossary.md) | Game Terminology Glossary | mechanics, glossary, terminology |

## Progression

| ID | Title | Tags |
|----|-------|------|
| [PW-PROC-base-building](kb/progression/base-building.md) | Base Building and Relocation | building, bases, palbox |

## Domain Planners

| Module | Purpose |
|--------|---------|
| `palworld_kb/combat/` | Elemental matchups, encounter records, team planning, preparation checklists |
| `palworld_kb/base/` | Work suitability, workforce planning, production chains, roster gap analysis |
| `palworld_kb/breeding/` | Breeding power engine, path planning, Cake production |
| `palworld_kb/progression/` | Unified next-action planning across all domains |

## Public CLI (7 operations)

`palworld.cli.v1`: health, capabilities, resolve_entity, get_entity, get_source,
get_transcript_segment, answer_flight_unlock. See `palworld_kb/README.md`.

## Entities — Pals

| ID | Title | Record depth |
|----|-------|:------------:|
| [PW-ENT-PAL-nitewing](kb/entities/pals/nitewing.md) | Nitewing | Level 2 |
| [PW-ENT-PAL-vanwyrm](kb/entities/pals/vanwyrm.md) | Vanwyrm | Level 2 |
| [PW-ENT-PAL-beakon](kb/entities/pals/beakon.md) | Beakon | Level 2 |
| [PW-ENT-PAL-ragnahawk](kb/entities/pals/ragnahawk.md) | Ragnahawk | Level 2 |

All 159 Pal species have index entries in `kb/entities/pals/_index.yaml`. 115 base Pal proposals await review at `_internal/proposals/factual/wiki-gg-pal-all/`.

## Entities — Items

| ID | Title | Tags |
|----|-------|------|
| [PW-ENT-ITEM-cake](kb/entities/items/cake.md) | Cake | item, consumable, breeding |
| [PW-ENT-ITEM-palbox](kb/entities/items/palbox.md) | Palbox | item, structure, base |
| [PW-ENT-ITEM-nitewing-saddle](kb/entities/items/nitewing-saddle.md) | Nitewing Saddle | item, saddle, pal-gear |
| [PW-ENT-ITEM-vanwyrm-saddle](kb/entities/items/vanwyrm-saddle.md) | Vanwyrm Saddle | item, saddle, pal-gear |
| [PW-ENT-ITEM-beakon-saddle](kb/entities/items/beakon-saddle.md) | Beakon Saddle | item, saddle, pal-gear |
| [PW-ENT-ITEM-ragnahawk-saddle](kb/entities/items/ragnahawk-saddle.md) | Ragnahawk Saddle | item, saddle, pal-gear |

## Advice

| Topic | Records | Location |
|-------|---------|----------|
| Flying Mounts | 6 reviewed | `kb/advice/flying-mounts.jsonl` |

## Evaluation

| Slice | Questions | Pass rate | Location |
|-------|-----------|:---------:|----------|
| Flying Mounts | 23 | 100% | `evals/flying-mounts/` |

## Publishers

See `sources/publishers/` — 16 publisher records.

## Documents

See `sources/documents/` — 25 document records.

## Key Reports

- [Knowledge Flow Specification](docs/knowledge-flow-specification.md) — authoritative architecture
- [Full Acquisition Report](agent-reports/implementation/wiki-gg-pal-full-acquisition.md) — 115 base Pal proposals
- [Transcript Pal-Name Audit](agent-reports/analysis/transcript-pal-name-audit.md) — entity matching analysis
- [Q&A Evaluation](agent-reports/evaluation/flying-mounts-qa-evaluation.md) — slice validation
