import os
import re

from palworld_kb.errors import InvalidInput, ForbiddenInput, InvalidIdentifier

KB_ROOT_ENV = "PALWORLD_KB_ROOT"
STS_CONTRACT_DIR_ENV = "STS_CONTRACT_DIR"

PATH_LIKE_RE = re.compile(r"^(/|\.\.|~/|[a-zA-Z]:[/\\]|file://)")
TRANSVERAL_RE = re.compile(r"(?:^|/)\.\.(?:/|$)")
HOME_EXPANSION_RE = re.compile(r"^~")
URL_FILE_RE = re.compile(r"^file://", re.IGNORECASE)


def find_repository_root():
    env_root = os.environ.get(KB_ROOT_ENV)
    if env_root:
        root = os.path.abspath(env_root)
        if os.path.isdir(os.path.join(root, "palworld_kb")):
            return root
    pkg_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return pkg_dir


def get_repository_root():
    root = find_repository_root()
    _validate_repository_root(root)
    return root


def _validate_repository_root(root):
    if not os.path.isdir(root):
        raise RuntimeError(f"Repository root not found: {root}")
    required = [os.path.join(root, "palworld_kb")]
    for path in required:
        if not os.path.isdir(path):
            raise RuntimeError(
                f"Invalid repository root {root}: missing {os.path.relpath(path, root)}"
            )


def get_contract_dir():
    env_dir = os.environ.get(STS_CONTRACT_DIR_ENV)
    if env_dir:
        if os.path.isdir(env_dir):
            return env_dir
        raise RuntimeError(
            f"STS_CONTRACT_DIR set to '{env_dir}' but directory not found"
        )
    sts_root = os.path.normpath(
        os.path.join(get_repository_root(), "..", "sts-workbench", "v1", "contracts")
    )
    if os.path.isdir(sts_root):
        return sts_root
    alt = os.path.normpath(
        os.path.join(
            get_repository_root(), "..", "..", "sts-workbench", "v1", "contracts"
        )
    )
    if os.path.isdir(alt):
        return alt
    raise RuntimeError(
        "Cannot locate contract schemas. Set STS_CONTRACT_DIR to point to "
        "sts-workbench/v1/contracts/ or ensure the sts-workbench repository "
        "is a sibling of palworld-kb."
    )


REJECT_PATTERNS = [
    (PATH_LIKE_RE, "starts with absolute path, relative path, or URL scheme"),
    (TRANSVERAL_RE, "contains directory traversal (..)"),
    (HOME_EXPANSION_RE, "contains home directory expansion (~)"),
]

SAFE_ID_RE = re.compile(r"^[A-Za-z0-9_.\-\u00C0-\u024F]+$")
ENTITY_PATTERN = re.compile(r"^PW-ENT-PAL-[a-z0-9-]+$")
DOC_PATTERN = re.compile(r"^doc-[a-z0-9-]+$")
VIDEO_ID_PATTERN = re.compile(r"^[A-Za-z0-9_-]{11}$")


def is_path_like(value):
    if PATH_LIKE_RE.match(value):
        return True
    if "%2F" in value.upper() or "%2E" in value.upper():
        return True
    return False


def validate_safe_id(field_name, value, pattern=None):
    if not isinstance(value, str) or not value:
        raise InvalidInput(f"{field_name} must be a non-empty string")
    if is_path_like(value):
        raise ForbiddenInput(field_name, value)
    if pattern and not pattern.match(value):
        raise InvalidIdentifier(field_name, value)


def validate_safe_text(field_name, value, min_length=1, max_length=None):
    if not isinstance(value, str) or not value:
        raise InvalidInput(f"{field_name} must be a non-empty string")
    if len(value) < min_length:
        raise InvalidInput(f"{field_name} must be at least {min_length} characters")
    if max_length and len(value) > max_length:
        raise InvalidInput(f"{field_name} must be at most {max_length} characters")
    if is_path_like(value):
        raise ForbiddenInput(field_name, value)
    return value
