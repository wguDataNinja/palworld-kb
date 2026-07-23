---
id: agent-prompt-session-21-01-codex-roadmap-vision-cross-repo-review
title: Roadmap clarification, cross-repo alignment, and vision capability assessment
date: 2026-07-21
agent_type: codex
status: complete
repository: palworld-kb
session: session-21
task: 01
report: ../../reports/session-21/01-codex-roadmap-vision-cross-repo-review.md
mode: investigation
---

# Objective

Clarify the V1 roadmap scope, verify cross-repo alignment with sts-workbench, assess wiki.gg visual assets for pal_spec UI design, test vision capabilities, and document documentation conventions.

# Read first

- `AGENTS.md`
- `docs/palworld-integration-roadmap.md`
- `docs/knowledge-flow-specification.md`
- `agent-reports/design/factual-acquisition-and-scaling-plan.md`
- `../sts-workbench/ROADMAP.md`
- `../sts-workbench/TODO.md`
- `../sts-workbench/v1/contracts/palworld-evidence-v1.schema.json`
- `../sts-workbench/v1/client/src/components/ArtifactRenderer.tsx`

# Constraints

- No Git writes without explicit authorization
- No schema modifications beyond documented additions
- Roadmap is the planning authority — supersedes §18 in knowledge-flow-specification
- vision subagent type is the working path for image analysis (read-image tool is broken)

# Required deliverables

1. Clarify what data is in Scope A (Pals, items, structures, mechanics)
2. Map cross-repo dependencies between palworld-kb Phase 1 and sts-workbench Chunks 1–11
3. Assess wiki.gg visual assets for pal_spec viewer UI design
4. Test and document vision capabilities (read-image vs vision subagent)
5. Create session-21 documentation (prompt, report, INDEX, log)
6. Add image_url field to canonical schema
