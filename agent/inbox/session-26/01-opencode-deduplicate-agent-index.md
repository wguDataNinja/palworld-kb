---
id: agent-prompt-session-26-01-opencode-deduplicate-agent-index
title: Deduplicate agent/INDEX.md
date: 2026-07-25
agent_type: opencode
status: active
repository: palworld-kb
session: session-26
task: 01
report: ../../reports/session-26/01-opencode-deduplicate-agent-index.md
mode: implementation
---

# Task: Deduplicate agent/INDEX.md

## Objective

Remove the duplicate Session 24 and Session 25 entries in `agent/INDEX.md`.
The file currently has two identical blocks for each session, which will
cause `scripts/validate_agent_outputs.py` to report broken or ambiguous
links. After deduplication, run validation to confirm the file is clean.

## Why this task is currently useful

The implementation roadmap (`docs/IMPLEMENTATION_ROADMAP_2026-07-24.md`) lists
"Repair historical operational-report/index validation failures as routine
documentation work" as a safe-to-delegate data/verification task (item 6 of
the Data and verification work section). The duplicate INDEX.md entries are
a concrete instance of that category — small, bounded, and independently
verifiable.

## Repository and working directory

- **Repository:** `/Users/buddy/projects/palworld-kb`
- **Working directory:** `/Users/buddy/projects/palworld-kb`

## Authority documents to read

1. `AGENTS.md` — agent rules, file conventions, workflow
2. `docs/knowledge-flow-specification.md` — architecture authority
3. `agent/INDEX.md` — the file to be edited (read first to understand the
   current layout)

Read these before making any changes.

## Exact scope

Edit only `agent/INDEX.md`.

Remove the second occurrence of each duplicate session section. The line
numbers below are orientation aids only — identify the duplicates by
section headings and identical content rather than relying strictly on
line numbers.

- **Session 24** — second occurrence (duplicate of the first Session 24
  block). Keep the first occurrence and remove the second.
- **Session 25** — second occurrence (duplicate of the first Session 25
  block). Keep the first occurrence and remove the second.

After removing the duplicates, ensure the remaining single entries for
Sessions 24 and 25 point to the correct file paths (verify they match what
actually exists on disk in `agent/inbox/session-24/`,
`agent/inbox/session-25/`, `agent/reports/session-24/`,
`agent/reports/session-25/`).

## Files or areas allowed to change

- `agent/INDEX.md` — remove duplicate sections, verify link paths
- Creation of `agent/reports/session-26/01-opencode-deduplicate-agent-index.md`
  (the required result report)

## Files or areas that must not change

Do not modify any other existing file in the repository. Do not create new
files except the required result report at
`agent/reports/session-26/01-opencode-deduplicate-agent-index.md`.
Do not modify the content or structure of the first occurrence of each
session section unless a link path is broken — and if a link is broken,
report it as a finding rather than silently correcting it to a non-existent
target.

Do not touch:
- `AGENTS.md`
- `ROADMAP.md`
- `TODO.md`
- `_inbox/` or `_internal/`
- Any `kb/`, `tests/`, `scripts/`, `docs/`, `sources/`, `palworld_kb/` file
- The dirty working-tree files listed in `git status --short --branch`
  (these are pre-existing session artifacts, not part of this task)

## Implementation requirements

1. Read `AGENTS.md` and `docs/knowledge-flow-specification.md` first.
2. Read `agent/INDEX.md` to understand the current structure.
3. Identify the duplicate Session 24 and Session 25 blocks by comparing
   the file contents. The second Session 24 block starts after the first
   Session 25 block and the second Session 25 block comes after that.
4. Remove the second occurrence of each. The correct final state should
   have exactly one Session 24 entry and one Session 25 entry.
5. Verify all remaining links point to files that actually exist on disk.
   If any link in the kept entries is broken, report it in the result
   report — do not create files to satisfy broken links.
6. Run `python3 scripts/validate_agent_outputs.py` to confirm the INDEX
   passes validation.

## Validation commands

```bash
# Run from repository root (/Users/buddy/projects/palworld-kb)

# 1. Check for whitespace/formatting issues
git diff --check

# 2. Run the agent-outputs validation (checks INDEX.md references)
python3 scripts/validate_agent_outputs.py

# 3. Run the full repository validation
python3 scripts/validate.py

# 4. Confirm only agent/INDEX.md was modified
git diff --name-only
```

All validation must pass with zero errors.

## Git and safety constraints

- Do not stage, commit, push, merge, deploy, or create any branch.
- Do not modify any file outside the allowed scope.
- Do not delete or modify untracked files.
- Preserve all pre-existing dirty working-tree state.
- If `scripts/validate_agent_outputs.py` or `scripts/validate.py` fails for
  reasons unrelated to this task (pre-existing failures), report them in
  the result report as pre-existing conditions but do not attempt to fix
  them unless they are within the exact scope above.

## Stop conditions

Stop and report if:

- The file does not contain duplicate Session 24/25 blocks (the issue
  was already fixed by another agent).
- Removing duplicates would leave the INDEX in a worse state than before.
- Validation fails for reasons you cannot fix within the allowed scope.
- You encounter a broken link in the kept entries that cannot be resolved
  by simple path correction (e.g., the target file genuinely does not exist).

## Required deliverables

### 1. Corrected `agent/INDEX.md`

The file with duplicate Session 24 and Session 25 blocks removed.

### 2. Durable consolidated result report

Write a result report to:

```
agent/reports/session-26/01-opencode-deduplicate-agent-index.md
```

The report must be written AFTER completing the task, not before. Chat
output alone is not sufficient evidence of completion. The report file
must exist on disk.

The report must include at minimum:

| Field | Description |
|---|---|
| session | session-26 |
| task | 01 |
| repository | palworld-kb |
| prompt source and task-packet path | `agent/inbox/session-26/01-opencode-deduplicate-agent-index.md` |
| completion status | `complete`, `partial`, or `blocked` |
| objective as understood | Restate the deduplication goal |
| authority documents and sources inspected | Which files you read |
| starting Git state | `git status --short --branch` and `git rev-parse HEAD` |
| files changed | `agent/INDEX.md` (or state explicitly if none changed) |
| implementation completed | What was removed and why |
| commands and inspections run | Commands executed, with exit codes |
| tests and validation results | Output of `validate_agent_outputs.py` and `validate.py` |
| verified findings | Confirmation that duplicates were removed and links are valid |
| assumptions and unverified claims | Any uncertainties |
| blockers or stop conditions encountered | If any stop condition was triggered |
| ending Git state | `git status --short --branch` and `git rev-parse HEAD` |
| scope deviations | Any changes outside the allowed scope (should be none) |
| deliverables produced | List of files created or modified |
| next handoff | What the next agent or reviewer should do |
| final disposition | Exactly one of: `COMPLETE`, `PARTIAL`, `BLOCKED`, `STOP_CONDITION_HIT` |

Use the report template at `agent/templates/REPORT.md` as a structural
reference, but ensure all fields above are present.

## Trial constraint

This packet was created by an external orchestrator (Ivy Control VPS
Session 13, Task 20). It will be handed to a Hermes agent that will
delegate it to you (OpenCode) for execution. Do not rely on this chat
for context — every execution and reporting requirement is written in
this packet. The executing agent should read this packet as a standalone
instruction and not assume any prior knowledge of the conversation.
