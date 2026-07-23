# Task 01 — Pal Coverage Gap Inventory

## Objective

Reconcile the 159 Pal index entries (`kb/entities/pals/_index.yaml`) against the 115 acquired wiki.gg proposals (`_internal/proposals/factual/wiki-gg-pal-all/`) and the 4 canonical Pal records (`kb/entities/pals/*.md`). Produce a definitive status inventory for every Pal.

## Context

The ROADMAP.md calls out a critical clarity gap: the repository has 159 Pal index entries but only 115 wiki.gg acquisition proposals and 4 canonical records. The roadmap currently cannot distinguish "reviewed and promoted" from "acquired but unreviewed" from "no acquisition exists." This task fixes that.

**Current state:**
- 159 entries in `kb/entities/pals/_index.yaml` (all `record_depth: 1`, all `path: null`)
- 115 proposal YAML files in `_internal/proposals/factual/wiki-gg-pal-all/`
- 4 canonical Markdown records in `kb/entities/pals/` (beakon, nitewing, ragnahawk, vanwyrm)
- `palworld_kb/promotion/` directory exists but is empty (no promotion manifests found)
- No review decisions exist yet
- Proposal files are named by Pal slug (e.g., `anubis.yaml`, `lamball.yaml`)

**Relevant previous decisions:**
- ROADMAP Chunk 2 is the execution authority for this work
- The agent assignment model assigns this to OpenCode
- This is read-only inventory — no promotion, no file mutation

## Scope

**Allowed:**
- Read and parse `kb/entities/pals/_index.yaml`
- Read and parse all proposal files in `_internal/proposals/factual/wiki-gg-pal-all/`
- Read canonical Pal records in `kb/entities/pals/*.md`
- Read `_internal/proposals/` study/simulation files (for completeness only)
- Read promotion-related files under `palworld_kb/promotion/`, `schemas/`, `tests/fixtures/promotion/`
- Create ONE output file: `agent/reports/session-20/01-pal-coverage-inventory.md`

## Do Not

- Modify any YAML, Markdown, schema, test, or configuration files
- Create or modify `_index.yaml` or any Pal record
- Run promotions, apply decisions, or mutate proposal state
- Touch `_internal/` output paths (use `agent/reports/`)
- Create files outside `agent/reports/session-20/`

## Validation

After creating the inventory, run:
```bash
cd /Users/buddy/projects/palworld-kb
python3 -c "import yaml; data = yaml.safe_load(open('agent/reports/session-20/01-pal-coverage-inventory.md')); print('REPORT_PARSE_OK')" 2>&1 || echo "PARSE_FAILED"
```

The inventory must contain every Pal from the index, no omissions.

## Result Report

Write one consolidated report to `agent/reports/session-20/01-pal-coverage-inventory.md`.

The report must contain:

### Section 1: Summary Table

| Category | Count |
|---|---|
| Total Pal index entries | 159 |
| Canonical records (kb/*.md) | ? |
| Acquired proposals (wiki.gg) | 115 |
| Index entries WITH proposal | ? |
| Index entries WITHOUT proposal (gap) | ? |
| Proposals that DON'T match any index entry | ? |
| Canonical records WITH matching proposal | ? |
| Canonical records WITHOUT matching proposal | ? |

### Section 2: Gap List — Index entries with NO proposal

For each Pal missing a proposal file:
- id
- title
- paldeck_number
- elements
- Why it might be missing (e.g., added in a later game update, not on wiki.gg, etc.) — note this is speculative, label as such

### Section 3: Orphan List — Proposals with NO index entry

For each proposal file not found in the index:
- filename
- Pal title from proposal
- Investigate and report: is it a duplicate, a variant (Libero, etc.), a typo, or truly unknown?

### Section 4: Canonical Record Status

For each of the 4 canonical Markdown records:
- Pal title
- Does a matching proposal exist in `_internal/proposals/`?
- Was it promoted via the promotion pipeline? Check `palworld_kb/promotion/` for manifests/audit logs.
- What `record_depth` is it? (read from frontmatter)

### Section 5: Discrepancy Notes

Any weirdness found:
- Duplicate entries
- Naming mismatches (index slug vs proposal filename)
- Pals that appear to be variants or forms (e.g., Bellanoir vs Bellanoir Libero)
- Any file that looks like it should exist but doesn't

### Section 6: Methods

How the reconciliation was performed. Commands run, files inspected, matching logic.

### Section 7: Recommendations

Based solely on the inventory findings, what should the next step be?
