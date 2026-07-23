---
id: agent-prompt-session-23-07-build-unified-player-progression-planner
title: Build Unified Player Progression Planner
date: 2026-07-23
agent_type: opencode
session: session-23
task: 07
status: complete_with_data_gaps
---

Build a deterministic, source-backed Unified Player Progression Planner
that accepts a player's current state and recommends the highest-value
next actions across all existing domain systems (breeding, base, combat,
mounts, technologies, items, facilities, encounters).

Must orchestrate rather than duplicate domain logic. Player state is
serializable with partial/complete/goal-specific input modes. Actions
form a dependency graph with confidence-aware ranking. Supports 6
optimization modes, bounded multi-step planning, and CLI/JSON output.

Also resolve all Task 06 quality gaps (5th combat optimization mode,
encounter evidence audit, coordinate precision, equipment labeling, guide
regeneration) and integrate progression operations into the query API.

Report: agent/reports/session-23/07-build-unified-player-progression-planner.md
