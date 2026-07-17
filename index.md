# Palworld Knowledge Base — Index

## Architecture

The authoritative architecture is `docs/knowledge-flow-specification.md`.
Agent behavior is documented in `AGENTS.md`.

## Flying Mounts Slice (complete)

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
| [PW-TOP-cake-production](kb/topics/cake-production.md) | Cake Production | crafting, breeding, cooking |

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
