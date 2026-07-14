import json
import os

import jsonschema

from palworld_kb.paths import get_contract_dir
from palworld_kb.errors import InternalError, InvalidInput


SCHEMA_FILE = "palworld-cli-v1.schema.json"


def load_cli_schema():
    contract_dir = get_contract_dir()
    path = os.path.join(contract_dir, SCHEMA_FILE)
    if not os.path.isfile(path):
        raise InternalError(f"CLI schema not found: {path}")
    with open(path) as f:
        return json.load(f)


def validate_request_schema(request, schema):
    errors = _validate_with_schema(request, schema)
    if errors:
        raise InvalidInput(f"Request validation failed: {'; '.join(errors)}")


def validate_response_schema(response, schema):
    errors = _validate_with_schema(response, schema)
    if errors:
        raise InvalidInput(f"Response validation failed: {'; '.join(errors)}")


def _validate_with_schema(instance, schema):
    try:
        jsonschema.validate(instance=instance, schema=schema)
        return []
    except jsonschema.ValidationError as e:
        return [e.message]
