from __future__ import annotations

import copy
import os
import shutil
from dataclasses import dataclass, field
from typing import Any, Optional

import yaml

from palworld_kb.promotion.schemas import (
    PromotionManifest,
    ManifestOperation,
    AuditRecord,
    compute_hash,
    _utcnow,
)
from palworld_kb.promotion.snapshot import (
    load_snapshot_manifest,
    verify_snapshot_hash,
)
from palworld_kb.promotion.path_safety import resolve_safe_path
from palworld_kb.promotion.validator import validate_manifest
from palworld_kb.promotion.diff import compute_after_value
from palworld_kb.promotion.audit import (
    load_audit_log,
    append_audit_record,
    make_audit_id,
)


def _file_hash(path: str) -> str:
    import hashlib
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return "sha256:" + h.hexdigest()


def _load_canonical_file(path: str) -> Optional[dict[str, Any]]:
    if not os.path.isfile(path):
        return None
    with open(path) as f:
        content = f.read()
    if not content.startswith("---"):
        return yaml.safe_load(content) or {}
    parts = content.split("---", 2)
    if len(parts) < 3:
        return yaml.safe_load(content) or {}
    fm = yaml.safe_load(parts[1])
    if not isinstance(fm, dict):
        return {}
    return fm


def _update_canonical_frontmatter(
    path: str,
    operations: list[ManifestOperation],
    backup_path: Optional[str] = None,
) -> tuple[str, str]:
    with open(path) as f:
        content = f.read()

    if not content.startswith("---"):
        raise ValueError(f"File does not have frontmatter: {path}")

    parts = content.split("---", 2)
    if len(parts) < 3:
        raise ValueError(f"Incomplete frontmatter in: {path}")

    fm = yaml.safe_load(parts[1])
    if not isinstance(fm, dict):
        raise ValueError(f"Frontmatter is not a dict: {path}")

    for op in operations:
        try:
            if op.op == "set":
                _set_nested(fm, op.field.split("."), copy.deepcopy(op.value))
            elif op.op == "unset":
                _unset_nested(fm, op.field.split("."))
            elif op.op == "append":
                _append_nested(fm, op.field.split("."), copy.deepcopy(op.value))
            elif op.op == "remove":
                _remove_nested(fm, op.field.split("."), op.value)
            elif op.op == "replace":
                _set_nested(fm, op.field.split("."), copy.deepcopy(op.value))
            else:
                raise ValueError(f"Unsupported operation type: {op.op}")
        except Exception as e:
            if backup_path and os.path.isfile(backup_path):
                shutil.copy2(backup_path, path)
            raise ValueError(
                f"Operation failed at field '{op.field}' ({op.op}): {e}"
            ) from e

    new_fm_yaml = yaml.dump(fm, sort_keys=False, Dumper=yaml.SafeDumper, default_flow_style=False).strip()
    before_hash = _file_hash(path)

    new_content = f"---\n{new_fm_yaml}\n---\n"
    if parts[2].strip():
        new_content += parts[2]

    with open(path, "w") as f:
        f.write(new_content)

    after_hash = _file_hash(path)
    return before_hash, after_hash


def verify_file_integrity(path: str) -> tuple[bool, str]:
    """
    Verify that a canonical file has valid YAML frontmatter.
    Returns (ok, error_message).
    """
    try:
        if not os.path.isfile(path):
            return False, "File does not exist"
        with open(path) as f:
            content = f.read()
        if not content.startswith("---"):
            return False, "File does not start with '---'"
        parts = content.split("---", 2)
        if len(parts) < 3:
            return False, "Incomplete YAML frontmatter (missing closing '---')"
        fm = yaml.safe_load(parts[1])
        if not isinstance(fm, dict):
            return False, "Frontmatter is not a valid YAML mapping"
        return True, ""
    except Exception as e:
        return False, f"Integrity check failed: {e}"


def _set_nested(d: dict, keys: list[str], value: Any) -> None:
    current = d
    for key in keys[:-1]:
        if key not in current or not isinstance(current[key], dict):
            current[key] = {}
        current = current[key]
    if value is None:
        current.pop(keys[-1], None)
    else:
        current[keys[-1]] = value


def _unset_nested(d: dict, keys: list[str]) -> None:
    _set_nested(d, keys, None)


def _append_nested(d: dict, keys: list[str], value: Any) -> None:
    current = d
    for key in keys[:-1]:
        if key not in current or not isinstance(current[key], dict):
            current[key] = {}
        current = current[key]
    if keys[-1] not in current:
        current[keys[-1]] = []
    if isinstance(current[keys[-1]], list):
        current[keys[-1]].append(value)


def _remove_nested(d: dict, keys: list[str], value: Any) -> None:
    current = d
    for key in keys[:-1]:
        if key not in current or not isinstance(current[key], dict):
            return
        current = current[key]
    if keys[-1] in current and isinstance(current[keys[-1]], list):
        current[keys[-1]] = [x for x in current[keys[-1]] if x != value]


@dataclass
class ApplicationResult:
    success: bool = False
    manifest_id: str = ""
    before_hash: Optional[str] = None
    after_hash: Optional[str] = None
    audit_id: Optional[str] = None
    errors: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "success": self.success,
            "manifest_id": self.manifest_id,
            "before_hash": self.before_hash,
            "after_hash": self.after_hash,
            "audit_id": self.audit_id,
            "errors": self.errors,
        }


BACKUP_DIR = "_internal/promotion/backups"


def apply_manifest(
    manifest: PromotionManifest,
    root_dir: str,
    actor: str = "operator",
) -> ApplicationResult:
    result = ApplicationResult()

    man_errors = validate_manifest(manifest)
    if man_errors:
        result.errors = man_errors
        return result

    if manifest.state != "planned":
        result.errors.append(f"Manifest state is '{manifest.state}', expected 'planned'")
        return result

    # Correction 2: enforce exactly ONE target file
    target_paths = list(manifest.expected_hashes.keys())
    if not target_paths:
        result.errors.append("No target files in manifest expected_hashes")
        return result
    if len(target_paths) != 1:
        result.errors.append(
            f"Expected exactly one target file, got {len(target_paths)}: {target_paths}"
        )
        return result

    snap_manifest = load_snapshot_manifest(root_dir)

    for lineage_entry in manifest.source_lineage:
        binding = snap_manifest.get_binding(manifest.proposal_id)
        if binding:
            ok, msg = verify_snapshot_hash(binding, root_dir)
            if not ok:
                result.errors.append(f"Snapshot verification failed: {msg}")
                return result

    # Use path safety for target path
    try:
        target_path = resolve_safe_path(root_dir, target_paths[0])
    except ValueError as e:
        result.errors.append(str(e))
        return result

    if not os.path.isfile(target_path):
        result.errors.append(f"Target file does not exist: {target_path}")
        return result

    actual_before = _file_hash(target_path)
    expected_hash = manifest.expected_hashes.get(target_paths[0])
    if expected_hash and actual_before != expected_hash:
        result.errors.append(
            f"Stale target: expected {expected_hash}, got {actual_before}"
        )
        return result

    audit_log = load_audit_log(root_dir)
    audit_id = make_audit_id(root_dir)

    # Use path safety for backup directory
    try:
        backup_dir = resolve_safe_path(root_dir, BACKUP_DIR)
    except ValueError as e:
        result.errors.append(str(e))
        return result
    os.makedirs(backup_dir, exist_ok=True)
    backup_path = os.path.join(backup_dir, f"{manifest.manifest_id}.bak")
    shutil.copy2(target_path, backup_path)

    try:
        before_hash, after_hash = _update_canonical_frontmatter(
            target_path, manifest.exact_ordered_operations, backup_path=backup_path,
        )
    except Exception as e:
        shutil.copy2(backup_path, target_path)
        os.remove(backup_path)

        record = AuditRecord(
            audit_id=audit_id,
            action="apply",
            actor=actor,
            timestamp=_utcnow(),
            proposal_id=manifest.proposal_id,
            decision_id=manifest.decision_id,
            manifest_id=manifest.manifest_id,
            prior_audit_head=audit_log.head_id if audit_log else None,
            resulting_audit_head=None,
            success=False,
            error_details=str(e),
        )
        append_audit_record(record, root_dir, audit_log)
        result.errors.append(str(e))
        return result

    # Verify file integrity after write
    ok, integrity_msg = verify_file_integrity(target_path)
    if not ok:
        # Restore from backup on integrity failure
        shutil.copy2(backup_path, target_path)
        os.remove(backup_path)
        record = AuditRecord(
            audit_id=audit_id,
            action="apply",
            actor=actor,
            timestamp=_utcnow(),
            proposal_id=manifest.proposal_id,
            decision_id=manifest.decision_id,
            manifest_id=manifest.manifest_id,
            prior_audit_head=audit_log.head_id if audit_log else None,
            resulting_audit_head=None,
            success=False,
            error_details=f"Integrity check failed after write: {integrity_msg}",
        )
        append_audit_record(record, root_dir, audit_log)
        result.errors.append(f"Integrity check failed after write: {integrity_msg}")
        return result

    manifest.state = "applied"
    manifest.before_images[target_paths[0]] = before_hash
    manifest.after_images[target_paths[0]] = after_hash
    manifest.resulting_hashes[target_paths[0]] = after_hash

    record = AuditRecord(
        audit_id=audit_id,
        action="apply",
        actor=actor,
        timestamp=_utcnow(),
        proposal_id=manifest.proposal_id,
        decision_id=manifest.decision_id,
        manifest_id=manifest.manifest_id,
        repository_commit=_try_get_git_head(root_dir),
        prior_audit_head=audit_log.head_id if audit_log else None,
        resulting_audit_head=audit_id,
        success=True,
    )
    append_audit_record(record, root_dir, audit_log)

    # Use path safety for manifests directory
    try:
        manifest_dir = resolve_safe_path(root_dir, "_internal/promotion/manifests/")
    except ValueError as e:
        result.errors.append(str(e))
        return result
    os.makedirs(manifest_dir, exist_ok=True)
    manifest.to_yaml_file(os.path.join(manifest_dir, f"{manifest.manifest_id}.yaml"))

    result.success = True
    result.manifest_id = manifest.manifest_id
    result.before_hash = before_hash
    result.after_hash = after_hash
    result.audit_id = audit_id
    return result


def rollback_manifest(
    manifest: PromotionManifest,
    root_dir: str,
    actor: str = "operator",
) -> ApplicationResult:
    result = ApplicationResult()

    if manifest.state != "applied":
        result.errors.append(f"Manifest state is '{manifest.state}', expected 'applied'")
        return result

    target_paths = list(manifest.before_images.keys()) if manifest.before_images else list(manifest.expected_hashes.keys())
    if not target_paths:
        result.errors.append("No target files in manifest")
        return result

    try:
        target_path = resolve_safe_path(root_dir, target_paths[0])
    except ValueError as e:
        result.errors.append(str(e))
        return result

    if not os.path.isfile(target_path):
        result.errors.append(f"Target file does not exist: {target_path}")
        return result

    current_hash = _file_hash(target_path)
    expected_after = manifest.after_images.get(target_paths[0]) or manifest.resulting_hashes.get(target_paths[0])
    if expected_after and current_hash != expected_after:
        result.errors.append(
            f"Rollback conflict: current hash {current_hash} does not match "
            f"expected after-hash {expected_after}. The target has been modified "
            f"since this manifest was applied."
        )
        return result

    audit_log = load_audit_log(root_dir)
    audit_id = make_audit_id(root_dir)

    try:
        backup_dir = resolve_safe_path(root_dir, BACKUP_DIR)
    except ValueError as e:
        result.errors.append(str(e))
        return result
    os.makedirs(backup_dir, exist_ok=True)
    backup_path = os.path.join(backup_dir, f"rollback-{manifest.manifest_id}.bak")
    shutil.copy2(target_path, backup_path)

    try:
        before_hash, after_hash = _update_canonical_frontmatter(
            target_path, manifest.inverse_operations, backup_path=backup_path,
        )
    except Exception as e:
        shutil.copy2(backup_path, target_path)
        os.remove(backup_path)

        record = AuditRecord(
            audit_id=audit_id,
            action="rollback",
            actor=actor,
            timestamp=_utcnow(),
            proposal_id=manifest.proposal_id,
            decision_id=manifest.decision_id,
            manifest_id=manifest.manifest_id,
            prior_audit_head=audit_log.head_id if audit_log else None,
            resulting_audit_head=None,
            success=False,
            error_details=str(e),
        )
        append_audit_record(record, root_dir, audit_log)
        result.errors.append(str(e))
        return result

    manifest.state = "rolled_back"

    record = AuditRecord(
        audit_id=audit_id,
        action="rollback",
        actor=actor,
        timestamp=_utcnow(),
        proposal_id=manifest.proposal_id,
        decision_id=manifest.decision_id,
        manifest_id=manifest.manifest_id,
        repository_commit=_try_get_git_head(root_dir),
        prior_audit_head=audit_log.head_id if audit_log else None,
        resulting_audit_head=audit_id,
        success=True,
    )
    append_audit_record(record, root_dir, audit_log)

    try:
        manifest_dir = resolve_safe_path(root_dir, "_internal/promotion/manifests/")
    except ValueError as e:
        result.errors.append(str(e))
        return result
    os.makedirs(manifest_dir, exist_ok=True)
    manifest.to_yaml_file(os.path.join(manifest_dir, f"{manifest.manifest_id}.yaml"))

    os.remove(backup_path)

    result.success = True
    result.manifest_id = manifest.manifest_id
    result.before_hash = before_hash
    result.after_hash = after_hash
    result.audit_id = audit_id
    return result


def _try_get_git_head(root_dir: str) -> Optional[str]:
    try:
        import subprocess
        result = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            capture_output=True, text=True, cwd=root_dir, timeout=5,
        )
        if result.returncode == 0:
            return result.stdout.strip()
    except Exception:
        pass
    return None
