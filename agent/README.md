# Agent operational evidence

`agent/` preserves the prompt and durable outcome of each Codex or OpenCode session. It is operational evidence, not project authority. Read the architecture authority named in `AGENTS.md` before relying on any report.

Use `session-<number>` directories under `inbox/` and `reports/`. Each prompt and report uses the task number as a two-digit prefix followed by the agent type and slug. Link every report to its prompt, list both in `INDEX.md`, and run `python3 scripts/validate_agent_outputs.py`.

Do not put secrets, private reasoning, unrestricted traces, or credentials here. `_internal/` remains the location for private logs, recordings, caches, sensitive diagnostics, and temporary outputs; it must not be the only location for a durable report.

## Layout

```
agent/
├── INDEX.md               # Session index
├── README.md              # This file
├── templates/
│   ├── PROMPT.md          # Prompt template
│   └── REPORT.md          # Report template
├── inbox/
│   ├── session-19/        # Current session prompts
│   │   └── <NN>-<type>-<slug>.md
│   └── ...                # Historical flat layout (pre-Session-19)
└── reports/
    ├── session-19/        # Current session reports
    │   └── <NN>-<type>-<slug>.md
    └── ...                # Historical flat layout (pre-Session-19)
```
