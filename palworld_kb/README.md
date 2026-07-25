# Palworld Read-Only CLI (WP-02)

## Environment Setup

```bash
# Install dependencies
cd /path/to/palworld-kb
uv sync

# Set contract directory (required)
export STS_CONTRACT_DIR=../sts-workbench/v1/contracts

# Optional: set repository root (defaults to sibling of palworld_kb/)
export PALWORLD_KB_ROOT=$(pwd)
```

## CLI Command

```bash
# Via uv (recommended)
printf '%s\n' '<request-json>' | uv run python3 -m palworld_kb.cli

# Via scripts/query.py
printf '%s\n' '<request-json>' | uv run python3 scripts/query.py

# Via file redirect
uv run python3 scripts/query.py < request.json
```

## Exposed Entry Point

After `uv sync`, the `palworld-readonly` console script is available:

```bash
uv run palworld-readonly < request.json
```

## Stdin Request Format

Single JSON object with `contract_version: "palworld.cli.v1"`, `request_id`, and `operation`.

## Stdout Response Format

Single JSON object on stdout. Success: `status: "ok"` with `result`. Error: `status: "error"` with `error.code`, `error.message`, `error.retryable`.

## Stderr Rules

- Normal successful invocations: silent or minimal diagnostic
- Error responses: one-line diagnostic prefix `[palworld-cli] Error: ...`
- Debug tracebacks on internal errors only
- No secrets, source dumps, or absolute private paths

## Exit Codes

| Code | Meaning |
|------|---------|
| 0 | Success |
| 2 | Invalid request (malformed JSON, bad contract, forbidden input) |
| 3 | Unsupported operation |
| 4 | Not found (entity, source, transcript) |
| 5 | Repository data invalid |
| 70 | Internal error |

## Supported Operations

- `health` — CLI and repository status
- `capabilities` — Supported operations and contracts
- `resolve_entity` — Resolve text to canonical entity
- `get_entity` — Get entity record by ID
- `get_source` — Get source document metadata
- `get_transcript_segment` — Get transcript segments by time range
- `answer_flight_unlock` — Assemble Nitewing flight-unlock evidence (WP-03)

The stdin/stdout operation allowlist is the **only public integration API**.
Local development modules (for example `python -m palworld_kb.progression`) are
not callable through `scripts/query.py`, are not capability-advertised, and
have no compatibility guarantee until a separately approved contract profile is
published.

## YouTube Acquisition

The repository also owns a local YouTube acquisition subsystem for metadata lookup, transcript retrieval, timestamp preservation, provenance generation, and deterministic artifacts.

### Local setup

```bash
cp .env.example .env
# Populate YOUTUBE_API_KEY or YT_API_CONFIG_PATH in .env
uv sync
uv run palworld-kb youtube health
```

### Acquisition commands

```bash
uv run palworld-kb youtube metadata lbdRYOk37hc
uv run palworld-kb youtube transcript lbdRYOk37hc
uv run palworld-kb youtube fetch lbdRYOk37hc --output-dir data/raw/youtube/transcripts
```

### Artifact validation

```bash
uv run python scripts/sources/youtube/validate_transcript.py lbdRYOk37hc --data-dir data/raw/youtube/transcripts
```

### Notes

- Transcript dumps under `data/raw/youtube/transcripts/` are ignored by Git.
- Compact sanitized fixtures live under `tests/fixtures/youtube/transcripts/`.
- The repository does not depend on a sibling checkout at runtime.

## Contract Versions

- `palworld.cli.v1` — CLI request/response
- `palworld.evidence.v1` — Native evidence result (from `answer_flight_unlock`)
- Schema authority: `sts-workbench/v1/contracts/palworld-cli-v1.schema.json` and `palworld-evidence-v1.schema.json`
- Set `STS_CONTRACT_DIR` to point to `../sts-workbench/v1/contracts/` or another local STS checkout

## Examples

### Health
```bash
printf '%s\n' '{"contract_version":"palworld.cli.v1","request_id":"req_health","operation":"health"}' | uv run python3 scripts/query.py
```

### Capabilities
```bash
printf '%s\n' '{"contract_version":"palworld.cli.v1","request_id":"req_caps","operation":"capabilities"}' | uv run python3 scripts/query.py
```

### Resolve entity ("Nightwing" → Nitewing)
```bash
printf '%s\n' '{"contract_version":"palworld.cli.v1","request_id":"req_resolve","operation":"resolve_entity","text":"Nightwing"}' | uv run python3 scripts/query.py
```

### Get entity (Nitewing)
```bash
printf '%s\n' '{"contract_version":"palworld.cli.v1","request_id":"req_entity","operation":"get_entity","entity_id":"PW-ENT-PAL-nitewing"}' | uv run python3 scripts/query.py
```

### Get source document
```bash
printf '%s\n' '{"contract_version":"palworld.cli.v1","request_id":"req_source","operation":"get_source","source_id":"doc-wiki-gg-nitewing-saddle"}' | uv run python3 scripts/query.py
```

### Get transcript segment
```bash
printf '%s\n' '{"contract_version":"palworld.cli.v1","request_id":"req_transcript","operation":"get_transcript_segment","video_id":"lbdRYOk37hc","start_seconds":349,"end_seconds":355}' | uv run python3 scripts/query.py
```

### Answer flight unlock (Nitewing evidence)
```bash
printf '%s\n' '{"contract_version":"palworld.cli.v1","request_id":"req_evidence","operation":"answer_flight_unlock","entity_id":"PW-ENT-PAL-nitewing"}' | uv run python3 scripts/query.py
```

## Validation Commands

```bash
# Palworld CLI tests
cd "$(git rev-parse --show-toplevel)"
uv run python3 -m pytest tests/ -v

# Existing Palworld validator
uv run python3 scripts/validate.py

# Cross-repository contract validation (from sts-workbench)
cd ../sts-workbench
uv run --directory v1 validate-contracts
uv run --directory v1 validate-contracts --repo palworld-kb
```

## Read-Only Guarantees

- No write operations in the dispatch allowlist
- No field is interpreted as an output path
- No cache writes inside canonical directories
- No temp output under `kb/`, `sources/`, or `data/`
- Read-only enforcement verified by hash comparison tests

## Security Constraints

- Path-like input patterns (absolute paths, `..`, `~`, `file://`) are rejected
- URL-encoded traversal (`%2F`, `%2E`) is detected and rejected
- Unknown operations are rejected before any processing
- Non-allowlisted operations cannot be invoked
- Schema validation catches malformed identifiers
- Contract version validation rejects unknown profiles

## WP-03 Evidence Assembly

`answer_flight_unlock` implements the Nitewing flight-unlock evidence result (`palworld.evidence.v1`).

### Evidence operation behavior

- Accepts `entity_id` (`PW-ENT-PAL-nitewing` only) and optional `context.game_version`
- Returns a validated evidence result with findings, citations, artifacts, uncertainties
- Entity resolution uses the existing WP-02 alias/entity resolver
- No LLM, network, or model invocation
- Deterministic across identical runs

### Findings (5)

| ID | Kind | Required | Statement |
|----|------|----------|-----------|
| `flight.saddle_gate` | fact | yes | Flight requires Nitewing Saddle, Level 15, 2 Technology Points, Pal Gear Workbench |
| `flight.technology_points` | fact | no | Costs 2 Technology Points |
| `flight.workbench` | fact | no | Crafted at Pal Gear Workbench |
| `flight.materials` | fact | no | Leather 20, Cloth 10, Ingot 15, Fiber 20, Paldium Fragment 20 |
| `flight.earliest_flyer` | recommendation | no | Earliest accessible flying mount at Level 15 |

### Citations (4)

| ID | Source | Locator |
|----|--------|---------|
| `cite.wiki.saddle` | wiki.gg Nitewing Saddle | heading: Technology Information |
| `cite.wiki.rideable` | wiki.gg Rideable Pals | heading: Nitewing |
| `cite.youtube.day1-349` | RageGamingVideos day-1 guide | timestamp: 349-355s |
| `cite.game8.catch-first` | Game8 Nitewing Saddle | heading: Unlock Information |

### Artifacts (6)

- `artifact.wiki.saddle` — Primary (opens automatically)
- `artifact.wiki.rideable` — Secondary wiki page
- `artifact.youtube.day1-349` — YouTube transcript (349-355s)
- `artifact.game8.catch-first` — Catch-first source
- `artifact.structured.nitewing-saddle` — Structured data card
- `artifact.record.nitewing` — Local record projection

### Uncertainty

- `unc.catch_first` — Game8 reports catch-first condition; not independently confirmed

### Answerability

- Status: `supported_with_caveat`
- Native state: `needs-verification`, `unverified`, `1.0`

## WP-02/WP-03 Non-Goals

- No network access (local only)
- No model/LLM invocation
- No generic file read or grep operations
- No write/update/delete operations
- No interactive prompts
- No ANSI decoration
- No Markdown output
