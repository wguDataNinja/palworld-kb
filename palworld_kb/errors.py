import json
import sys


EXIT_SUCCESS = 0
EXIT_INVALID_REQUEST = 2
EXIT_UNSUPPORTED_OPERATION = 3
EXIT_NOT_FOUND = 4
EXIT_REPOSITORY_ERROR = 5
EXIT_INTERNAL_ERROR = 70


CLI_ERROR_CODES = {
    "malformed_json": {"code": "malformed_json", "http": 400, "exit": EXIT_INVALID_REQUEST},
    "request_too_large": {"code": "request_too_large", "http": 413, "exit": EXIT_INVALID_REQUEST},
    "unsupported_contract_version": {"code": "unsupported_contract_version", "http": 400, "exit": EXIT_INVALID_REQUEST},
    "unsupported_operation": {"code": "unsupported_operation", "http": 400, "exit": EXIT_UNSUPPORTED_OPERATION},
    "invalid_input": {"code": "invalid_input", "http": 400, "exit": EXIT_INVALID_REQUEST},
    "invalid_identifier": {"code": "invalid_identifier", "http": 400, "exit": EXIT_INVALID_REQUEST},
    "invalid_alias_query": {"code": "invalid_alias_query", "http": 400, "exit": EXIT_INVALID_REQUEST},
    "entity_not_found": {"code": "entity_not_found", "http": 404, "exit": EXIT_NOT_FOUND},
    "source_not_found": {"code": "source_not_found", "http": 404, "exit": EXIT_NOT_FOUND},
    "transcript_not_found": {"code": "transcript_not_found", "http": 404, "exit": EXIT_NOT_FOUND},
    "locator_not_found": {"code": "locator_not_found", "http": 404, "exit": EXIT_NOT_FOUND},
    "ambiguous_entity": {"code": "ambiguous_entity", "http": 409, "exit": EXIT_NOT_FOUND},
    "forbidden_input": {"code": "forbidden_input", "http": 400, "exit": EXIT_INVALID_REQUEST},
    "repository_data_invalid": {"code": "repository_data_invalid", "http": 500, "exit": EXIT_REPOSITORY_ERROR},
    "internal_error": {"code": "internal_error", "http": 500, "exit": EXIT_INTERNAL_ERROR},
    "schema_not_found": {"code": "schema_not_found", "http": 500, "exit": EXIT_INTERNAL_ERROR},
}


class CLIError(Exception):
    def __init__(self, error_key, message, retryable=False):
        self.error_key = error_key
        self.message = message
        self.retryable = retryable
        meta = CLI_ERROR_CODES.get(error_key, CLI_ERROR_CODES["internal_error"])
        self.exit_code = meta["exit"]
        super().__init__(message)

    def to_dict(self):
        return {
            "code": self.error_key,
            "message": self.message,
            "retryable": self.retryable,
        }


class MalformedJSON(CLIError):
    def __init__(self, detail=""):
        super().__init__("malformed_json", f"Malformed JSON: {detail}" if detail else "Request is not valid JSON")


class RequestTooLarge(CLIError):
    def __init__(self, size, limit):
        super().__init__("request_too_large", f"Request size {size} exceeds limit of {limit} bytes", retryable=False)


class UnsupportedContractVersion(CLIError):
    def __init__(self, version):
        super().__init__("unsupported_contract_version", f"Unsupported contract version: {version}")


class UnsupportedOperation(CLIError):
    def __init__(self, operation):
        super().__init__("unsupported_operation", f"Unsupported operation: {operation}")


class InvalidInput(CLIError):
    def __init__(self, message):
        super().__init__("invalid_input", message)


class InvalidIdentifier(CLIError):
    def __init__(self, field, value):
        super().__init__("invalid_identifier", f"Invalid {field}: {value}")


class ForbiddenInput(CLIError):
    def __init__(self, field, value):
        super().__init__("forbidden_input", f"'{field}' contains forbidden path-like input: {value}")


class EntityNotFound(CLIError):
    def __init__(self, entity_id):
        super().__init__("entity_not_found", f"Entity not found: {entity_id}")


class SourceNotFound(CLIError):
    def __init__(self, source_id):
        super().__init__("source_not_found", f"Source not found: {source_id}")


class TranscriptNotFound(CLIError):
    def __init__(self, video_id):
        super().__init__("transcript_not_found", f"Transcript not found for video: {video_id}")


class AmbiguousEntity(CLIError):
    def __init__(self, text, candidates):
        ids = ", ".join(f"{c['canonical_title']} ({c['entity_id']})" for c in candidates)
        super().__init__("ambiguous_entity", f"Ambiguous entity '{text}': {ids}")


class RepositoryDataInvalid(CLIError):
    def __init__(self, detail):
        super().__init__("repository_data_invalid", f"Repository data invalid: {detail}")


class InternalError(CLIError):
    def __init__(self, detail="Unexpected internal error"):
        super().__init__("internal_error", detail, retryable=False)


def write_error_response(error, request_id=None, operation=None):
    response = {
        "contract_version": "palworld.cli.v1",
        "status": "error",
        "error": error.to_dict(),
    }
    if request_id:
        response["request_id"] = request_id
    if operation:
        response["operation"] = operation
    json.dump(response, sys.stdout, ensure_ascii=False)
    sys.stdout.write("\n")
    sys.stdout.flush()
