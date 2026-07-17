---
id: fixture-yt-nitewing-flight-unlock
title: "Nitewing Flight Unlock — Evidence Fixture"
record_type: entity
entity_type: pal
game_version: "1.0"
status: needs-verification
confidence: unverified
record_depth: 2
last_reviewed: 2026-07-12
related: [PW-ENT-PAL-nitewing, PW-TOP-flying-mounts]
sources: [doc-yt-ragegaming-day1-guide, doc-wiki-gg-nitewing, doc-wiki-gg-nitewing-saddle, doc-wiki-gg-rideable-pals, doc-paldb-nitewing, doc-paldb-nitewing-saddle, doc-game8-nitewing, doc-game8-nitewing-saddle]
tags: [fixture, evidence, flying-mounts, nitewing]
---

# Evidence Fixture: When Can I Fly Nitewing?

This fixture demonstrates multi-source evidence for the question "When can I fly Nitewing?"
Claims are classified by source type and authority. No claim is promoted to canonical truth without review.

## Question

When can I fly Nitewing?

## Primary Evidence

For the gating fact (flight requires saddle at Technology Level 15), the strongest evidence is:

**wiki.gg Nitewing Saddle page** — Required Level 15, Point Cost 2, craftable at Pal Gear Workbench.
[View page](https://palworld.wiki.gg/wiki/Nitewing_Saddle)

**Canonical owner:** `PW-ENT-ITEM-nitewing-saddle` (the saddle entity owns the technology level, point cost, and recipe)

This is supported by:
- **PalDB Nitewing Saddle**: Technology 15, code SkillUnlock_HawkBird
- **wiki.gg Rideable Pals**: "Nitewing is the first Flying Mount available to the Player, with the Technology for its required Pal Gear unlocked at Level 15"
- **Game8 Nitewing Saddle**: Unlocks at level 15, 2 Technology Points, Pal Gear Workbench
- **YouTube (RageGamingVideos)**: Timestamped transcript corroborates Level 15 (corroborating advice only — not primary fact evidence)

## Evidence Summary

### Canonical ownership chain

```
PW-ENT-PAL-nitewing (Nitewing)
  → mount: requires PW-ENT-ITEM-nitewing-saddle
  → partner_skill: Travel Companion (enables flying)
  
PW-ENT-ITEM-nitewing-saddle (Nitewing Saddle)
  → technology: Level 15, 2 Technology Points
  → crafting: Pal Gear Workbench
  → recipe: Leather 20, Cloth 10, Ingot 15, Fiber 20, Paldium Fragment 20
  
PW-MECH-mount-mechanics (Mount Mechanics)
  → general rule: rideable Pal requires its saddle/gear to be crafted
```

### Canonical/reference candidates (multi-source, structured data)

| Claim | Canonical owner | Sources | Agreement |
|-------|----------------|---------|-----------|
| Nitewing is a flyable mount | PW-ENT-PAL-nitewing | wiki.gg, PalDB, Game8, YouTube | All agree |
| Partner Skill: Travel Companion | PW-ENT-PAL-nitewing | wiki.gg, PalDB, Game8 | All agree |
| Nitewing Saddle required | PW-ENT-ITEM-nitewing-saddle | wiki.gg, PalDB, Game8, YouTube | All agree |
| Saddle at Technology Level 15 | PW-ENT-ITEM-nitewing-saddle | wiki.gg, PalDB, Game8, YouTube | All agree |
| Costs 2 Technology Points | PW-ENT-ITEM-nitewing-saddle | wiki.gg, PalDB, Game8 | All agree |
| Crafted at Pal Gear Workbench | PW-ENT-ITEM-nitewing-saddle | wiki.gg, PalDB, Game8 | All agree |
| Materials: Leather 20, Cloth 10, Ingot 15, Fiber 20, Paldium Fragment 20 | PW-ENT-ITEM-nitewing-saddle | wiki.gg, PalDB, Game8 | All agree |
| Internal code: HawkBird | PW-ENT-PAL-nitewing | PalDB | Single source |
| Saddle tech ID: SkillUnlock_HawkBird | PW-ENT-ITEM-nitewing-saddle | PalDB | Single source |
| Nitewing is the slowest flying Pal | PW-ENT-PAL-nitewing | wiki.gg | Single wiki claim |

### Guide evidence

| Claim | Sources | Type |
|-------|---------|------|
| "First flying mount" / earliest accessible flyer | wiki.gg, wiki.gg Rideable Pals, YouTube | Progression claim |
| "Great early-game exploration mount" | wiki.gg | Recommendation |
| "Nitewing is a great early-game exploration mount, being the first flying mount the player is able to unlock" | wiki.gg Nitewing page | Wiki recommendation |
| D-tier flying mount | Game8 | Editorial ranking |
| Purchase for 6,300 Gold base | Game8 | Guide data |

### YouTube transcript evidence (timestamped)

| Timestamp | Text | Supports |
|-----------|------|----------|
| [5:45](https://www.youtube.com/watch?v=lbdRYOk37hc&t=345s) | "the earliest accessible flyer, unless 1.0 changes this, is Nitewing" | Earliest flyer |
| [5:49](https://www.youtube.com/watch?v=lbdRYOk37hc&t=349s) | "whose saddle is in the tech tree unlocked at level 15" | Saddle level |
| [5:53](https://www.youtube.com/watch?v=lbdRYOk37hc&t=353s) | "The pal is pretty common around the world" | Location availability |

All three YouTube claims are corroborated by wiki.gg. The Level 15 claim is corroborated by all four web sources.

## Required Distinctions

- **Catching vs. Flying**: Nitewing can be caught as soon as the player reaches its habitat (Windswept Hills, Sea Breeze Archipelago, Forgotten Island, Desiccated Dunes) {source: doc-wiki-gg-nitewing}. Flying requires crafting the Nitewing Saddle at the Pal Gear Workbench.
- **Saddle Unlock**: The Nitewing Saddle technology requires Player Level 15 and 2 Technology Points {source: doc-wiki-gg-nitewing-saddle}.
- **Catch-first visibility**: Game8 states the saddle unlocks "at level 15 if you've caught Nitewing," suggesting catch-first may be required for technology visibility {source: doc-game8-nitewing-saddle}. Not independently confirmed — wiki.gg and PalDB do not explicitly state this requirement.
- **Crafting Materials**: Leather x20, Cloth x10, Ingot x15, Fiber x20, Paldium Fragment x20 {source: doc-wiki-gg-nitewing-saddle, doc-paldb-nitewing-saddle, doc-game8-nitewing-saddle}.
- **Workload**: 300 (wiki.gg) or 30000 (PalDB — possibly different units) {source: doc-wiki-gg-nitewing-saddle, doc-paldb-nitewing-saddle}.
- **Game Version**: All evidence is Version 1.0 or later. Wiki.gg notes Paldeck number changed from #38 to #51 in Version 1.0.

## Uncertainty

- **Catch-first requirement**: Not confirmed across all sources. Only Game8 explicitly mentions it.
- **"First flying mount"**: wiki.gg says "the first flying mount the player is able to unlock" while YouTube qualifies with "unless 1.0 changes this." Rushoar (ground mount) is available at Level 6 — Nitewing is specifically the first *flying* mount.
- **Workload discrepancy**: Wiki.gg says 300, PalDB says 30000. May be different measurement units or a data error.
- **Speed data**: Wiki.gg gives Riding Sprint Speed 750, PalDB confirms 750. Run Speed 600. Stamina 100. These values need verification.
- **Location spawn ranges**: PalDB provides specific level ranges per spawn region that are not on wiki.gg.

## Review Status

- **Web pages acquired**: 6 (wiki.gg Nitewing, Nitewing Saddle, Rideable Pals; PalDB Nitewing, Nitewing Saddle; Game8 Nitewing, Nitewing Saddle)
- **Saddle page acquired**: Yes (wiki.gg, PalDB, Game8)
- **Transcript acquired**: Yes (2026-07-12, RageGamingVideos)
- **Timestamps preserved**: Yes
- **Sources agree**: Level 15 saddle unlock is consistent across all sources
- **Canonical status**: Not canonical — needs verification pass
- **Next step**: Verify crafting workload unit discrepancy. Confirm catch-first requirement.
