# Palworld KB Contract Fixtures

Native contract fixtures for the Palworld CLI and evidence result.

## Schema authority

The authoritative schemas are owned by `sts-workbench` at:

```
v1/contracts/sts-v1.schema.json
v1/contracts/palworld-evidence-v1.schema.json
v1/contracts/palworld-cli-v1.schema.json
v1/contracts/compatibility.json
```

Do not duplicate schema definitions here. Reference the STS authority.

## Fixture inventory

| File | Profile | Purpose |
|------|---------|---------|
| `resolve-nitewing-request.json` | palworld.cli.v1 | Golden resolve_entity input: Nightwing |
| `resolve-nitewing-result.json` | palworld.cli.v1 | Golden resolve_entity output |
| `nitewing-flight-unlock-request.json` | palworld.cli.v1 | Golden answer_flight_unlock input |
| `nitewing-flight-unlock-result.json` | palworld.evidence.v1 | Golden evidence result |
| `cli-envelope-valid.json` | palworld.cli.v1 | Reference CLI success/error envelope shapes |

## Validation

Run from palworld-kb root:

```bash
python3 ../sts-workbench/v1/scripts/validate-contracts.py --repo palworld-kb
```

Or from sts-workbench root:

```bash
python3 v1/scripts/validate-contracts.py
```
