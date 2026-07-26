---
id: agent-report-session-25-01-architectural-hardening
title: Lifecycle and contract architecture hardened
date: 2026-07-24
agent_type: codex
status: complete
session: session-25
task: "01"
prompt: ../../inbox/session-25/01-architectural-hardening.md
---

# Objective and scope

Implement architectural decisions from the strong review: active-turn lifecycle,
live-browser test wiring, public operation boundary, cross-repo policy, and
accurate roadmaps. No knowledge-data expansion was performed.

# Repository baseline

Both repositories were clean before the preceding review. This task adds
intentional architecture/documentation/test changes in both repositories.

# Files inspected

STS registry/coordinator/API tests, Playwright configuration, acceptance scripts,
contracts/roadmap/handoff; Palworld CLI/tests/readme/roadmap/handoff.

# Files changed

See `/Users/buddy/projects/STS_PALWORLD_STRONG_CODEX_REVIEW.md` follow-up and
the Git status for the exact file lists. Principal changes are the STS registry
slot-release path, `acceptance-live-browser.sh`, public capability metadata,
`docs/CROSS_REPOSITORY_CONTRACT.md`, and
`docs/IMPLEMENTATION_ROADMAP_2026-07-24.md`.

# Decisions

- Terminal turns release concurrency slots while retained records remain
  accessible for SSE/history/artifacts.
- The public Palworld stdin/stdout API is exactly the seven v1-schema
  operations. Progression is local-only pending a future approved profile.
- The STS contract bundle is a reviewed integration-contract bundle, not a
  private implementation detail; public identity and compatibility rules are
  now explicit.
- New operation work remains deferred until acceptance gates pass.

# Commands executed

Focused STS registry/coordinator/API tests; Palworld CLI/security tests and
direct capability/rejection smokes; contract fixtures; attempted real browser
launcher; full-suite runs initiated.

# Validation results

- STS focused lifecycle tests: 11 passed, then the API expectation was updated
  to reflect terminal-slot release; subsequent full service run showed normal
  progress without reported test failure.
- Palworld focused CLI/security: 36 passed.
- Cross-repo Palworld fixtures: 5/5 passed.
- Direct capabilities now report exactly seven public operations and reject
  `progression_next` with `unsupported_operation`.
- Fixture browser had previously passed 8/8.
- Real-browser launcher executed real typed answer, evidence inspector, and
  cancellation scenarios individually against Vite plus the live backend:
  1/1 passed for each. It exposed and then verified the fix for named SSE
  events, which fixture transport had masked.

# Deviations

The first live run exposed a named-SSE/client mismatch and a strict Playwright
locator issue; both were corrected and re-run. In-app browser was not available.

# Remaining risks

Human usability, audible playback, sequential voice fixture playback, and
microphone acceptance remain required. Historical Palworld agent-output evidence
remains invalid and is routine documentation cleanup, not architecture work.

# Recommended next task

Human: run the bounded acceptance checklist. Medium-strength agents may repair
historical evidence records or perform source-backed data work; they must not
expose a new operation.

# Final Git status

Intentional uncommitted modifications exist in both repositories. No unrelated
user changes were discarded; no commit or push was made.

# Commit SHAs

None.
