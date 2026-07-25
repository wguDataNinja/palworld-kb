from __future__ import annotations

import os


ALLOWED_PATHS: set[str] = {
    "kb/",                           # Canonical knowledge records
    "_internal/promotion/",          # Private promotion state
    "tests/fixtures/promotion/",     # Test fixtures
}


def resolve_safe_path(
    root_dir: str,
    user_path: str,
    allowed_prefixes: set[str] = ALLOWED_PATHS,
) -> str:
    """
    Resolve a user-supplied path relative to root_dir, then verify it's within
    an allowed prefix. Raises ValueError if path escapes or is outside allowed zones.

    Checks performed:
    1. Reject absolute paths (raise ValueError if user_path is absolute)
    2. Normalize the joined path via os.path.realpath
    3. Check for '..' traversal (raise ValueError)
    4. Check symlink escape (follow symlinks; if realpath is outside root_dir, reject)
    5. Verify the resolved path starts with one of the allowed prefixes relative to root_dir
    """
    # 1. Reject absolute paths
    if os.path.isabs(user_path):
        raise ValueError(f"Absolute paths not allowed: {user_path}")

    # 2 & 3. Check for '..' traversal in raw path before normalization
    if ".." in user_path.split("/"):
        raise ValueError(f"Path traversal detected: {user_path}")

    # 4. Join with root_dir and resolve symlinks
    normalized = os.path.normpath(user_path)
    joined = os.path.join(root_dir, normalized)
    real = os.path.realpath(joined)
    root_real = os.path.realpath(root_dir)

    # Check symlink escape — resolved path must be under root_dir
    if not real.startswith(root_real + os.sep) and real != root_real:
        raise ValueError(
            f"Symlink escape detected: '{user_path}' resolves outside root directory"
        )

    # 5. Verify against allowed prefixes
    rel = os.path.relpath(real, root_real)
    rel_normalized = rel.replace(os.sep, "/")

    allowed = False
    for prefix in allowed_prefixes:
        normalized_prefix = prefix.replace(os.sep, "/")
        if rel_normalized == normalized_prefix.rstrip("/"):
            allowed = True
            break
        if rel_normalized.startswith(normalized_prefix):
            allowed = True
            break

    if not allowed:
        raise ValueError(
            f"Path '{user_path}' resolves to '{rel_normalized}' "
            f"which is not in allowed prefixes: {sorted(allowed_prefixes)}"
        )

    return real
