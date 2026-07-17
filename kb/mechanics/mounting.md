---
id: PW-MECH-mounting
title: "Mount Mechanics"
aliases: [mounting, rideable pals, saddles, pal gear mounting]
record_type: mechanic
game_version: "1.0"
status: needs-verification
confidence: source_confirmed
last_reviewed: 2026-07-16
last_verified:
record_depth: 2
related: [PW-ENT-PAL-nitewing, PW-ENT-ITEM-nitewing-saddle, PW-MECH-glossary, PW-TOP-flying-mounts]
sources: [doc-wiki-gg-rideable-pals, doc-wiki-gg-nitewing-saddle]
superseded_by:
tags: [mounts, rideable, saddles, pal-gear]
---

## Overview

This record defines the cross-cutting mechanic rule that rideable Pals require their corresponding saddle or Pal Gear to be unlocked and crafted before mounting. It is not an entity record — it is the mechanic rule that all mount entities reference.

{source: doc-wiki-gg-rideable-pals}
{confidence: source_confirmed}

## Fact: Mount prerequisite chain
{game_version: 1.0}
{source: doc-wiki-gg-rideable-pals}
{confidence: source_confirmed}

To ride a mountable Pal, the player must satisfy the following chain of prerequisites:

1. **The Pal must be rideable.** The Pal's entity record must have `mount.rideable: true` with a `mount.mount_type` (ground, flying, swimming, glider).
2. **The corresponding saddle or Pal Gear must be unlocked.** This is gated by the player's Technology Level. The required item's entity record holds the `technology.unlock_level` and `technology.point_cost`.
3. **The required item must be crafted.** The item entity record holds the `crafting.workstation_id` and `crafting.recipe[]`.
4. **The player must acquire the Pal.** This may involve catching, breeding, purchasing, or receiving the Pal.
5. **The player must have the crafted item in their inventory.** Once crafted, Pal Gear applies permanently to the Pal.

### Player-state predicates

Each prerequisite has a known game-system value (canonical fact) but depends on player state (not tracked in the KB). The KB can answer:

| Predicate | KB answer | Depends on player state? |
|-----------|-----------|--------------------------|
| Is the Pal rideable? | Canonical fact (`mount.rideable`) | No |
| What level is required? | Canonical fact (`technology.unlock_level`) | No |
| What materials are needed? | Canonical fact (`crafting.recipe`) | No |
| What workstation is needed? | Canonical fact (`crafting.workstation_id`) | No |
| Does the player meet the level requirement? | Computed from player level vs unlock_level | Yes — player level |
| Is the technology unlocked? | Unknown — depends on player's Technology Point allocation | Yes |
| Is the saddle crafted? | Unknown — depends on player's inventory | Yes |
| Is the Pal acquired? | Unknown — depends on player's Palbox | Yes |
| Is the mount usable? | Unknown — depends on all of the above | Yes |

### Three-state rule

When a predicate depends on player state, the KB returns `unknown` rather than assuming `true` or `false`. The player (or a frontend) must supply the missing state.

{source: doc-wiki-gg-nitewing-saddle}
{confidence: source_confirmed}

## Fact: Unresolved details
{game_version: 1.0}
{confidence: unverified}

The following mounting-related details are not yet confirmed across sources:

- **Catch-first requirement:** Game8 states the saddle technology requires catching Nitewing before it appears in the Tech Tree. Not independently verified {source: doc-game8-nitewing-saddle}.
- **Technology visibility conditions:** It is not confirmed whether the technology appears before acquiring the Pal, or only after.

## See also

- [Flying Mounts](../topics/flying-mounts.md) — topic-level progression guide
- [Saddle entry in Glossary](glossary.md) — general saddle definition
- Nitewing (`PW-ENT-PAL-nitewing`) — first flying mount example
- Nitewing Saddle (`PW-ENT-ITEM-nitewing-saddle`) — saddle item example
