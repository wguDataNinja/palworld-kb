from __future__ import annotations

import hashlib
import os
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Optional

import yaml

from palworld_kb.promotion.path_safety import resolve_safe_path


@dataclass
class SnapshotBinding:
    proposal_id: str = ""
    source_document_id: str = ""
    snapshot_path: str = ""
    snapshot_hash: str = ""
    snapshot_policy: str = "tracked"
    verified_at: Optional[str] = None

    def to_dict(self) -> dict:
        return {
            "proposal_id": self.proposal_id,
            "source_document_id": self.source_document_id,
            "snapshot_path": self.snapshot_path,
            "snapshot_hash": self.snapshot_hash,
            "snapshot_policy": self.snapshot_policy,
            "verified_at": self.verified_at,
        }

    @classmethod
    def from_dict(cls, d: dict) -> SnapshotBinding:
        return cls(
            proposal_id=d.get("proposal_id", ""),
            source_document_id=d.get("source_document_id", ""),
            snapshot_path=d.get("snapshot_path", ""),
            snapshot_hash=d.get("snapshot_hash", ""),
            snapshot_policy=d.get("snapshot_policy", "tracked"),
            verified_at=d.get("verified_at"),
        )


@dataclass
class SnapshotManifest:
    schema_version: str = "snapshot-manifest.v1"
    updated_at: str = ""
    bindings: list[SnapshotBinding] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "schema_version": self.schema_version,
            "updated_at": self.updated_at,
            "bindings": [b.to_dict() for b in self.bindings],
        }

    @classmethod
    def from_dict(cls, d: dict) -> SnapshotManifest:
        return cls(
            schema_version=d.get("schema_version", "snapshot-manifest.v1"),
            updated_at=d.get("updated_at", ""),
            bindings=[SnapshotBinding.from_dict(b) for b in d.get("bindings", [])],
        )

    def get_binding(self, proposal_id: str) -> Optional[SnapshotBinding]:
        for b in self.bindings:
            if b.proposal_id == proposal_id:
                return b
        return None


def load_snapshot_manifest(root_dir: str) -> SnapshotManifest:
    paths_to_try = [
        "_internal/promotion/snapshot-manifest.yaml",
        "fixtures/promotion/snapshot-manifest.yaml",
        "tests/fixtures/promotion/snapshot-manifest.yaml",
    ]
    for rel_path in paths_to_try:
        try:
            path = resolve_safe_path(root_dir, rel_path)
        except ValueError:
            path = os.path.join(root_dir, rel_path)
        if os.path.isfile(path):
            with open(path) as f:
                data = yaml.safe_load(f)
            if data:
                return SnapshotManifest.from_dict(data)
    return SnapshotManifest()


def save_snapshot_manifest(manifest: SnapshotManifest, root_dir: str) -> None:
    try:
        dir_path = resolve_safe_path(root_dir, "_internal/promotion/")
    except ValueError:
        dir_path = os.path.join(root_dir, "_internal", "promotion")
    os.makedirs(dir_path, exist_ok=True)
    path = os.path.join(dir_path, "snapshot-manifest.yaml")
    with open(path, "w") as f:
        yaml.dump(manifest.to_dict(), f, sort_keys=False, Dumper=yaml.SafeDumper, default_flow_style=False)


def compute_file_hash(file_path: str) -> str:
    h = hashlib.sha256()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return "sha256:" + h.hexdigest()


def verify_snapshot_hash(binding: SnapshotBinding, root_dir: str) -> tuple[bool, str]:
    try:
        full_path = resolve_safe_path(root_dir, binding.snapshot_path)
    except ValueError as e:
        return False, str(e)
    if not os.path.isfile(full_path):
        return False, f"Snapshot file not found: {full_path}"
    actual_hash = compute_file_hash(full_path)
    if actual_hash != binding.snapshot_hash:
        return False, f"Hash mismatch: expected {binding.snapshot_hash}, got {actual_hash}"
    return True, ""


def bind_proposal_to_snapshot(
    proposal_id: str,
    source_document_id: str,
    snapshot_path: str,
    root_dir: str,
    manifest: Optional[SnapshotManifest] = None,
) -> tuple[SnapshotBinding, SnapshotManifest]:
    if manifest is None:
        manifest = load_snapshot_manifest(root_dir)

    try:
        full_path = resolve_safe_path(root_dir, snapshot_path)
    except ValueError as e:
        raise FileNotFoundError(f"Snapshot path rejected: {e}") from e
    if not os.path.isfile(full_path):
        raise FileNotFoundError(f"Snapshot not found: {full_path}")

    snapshot_hash = compute_file_hash(full_path)
    binding = SnapshotBinding(
        proposal_id=proposal_id,
        source_document_id=source_document_id,
        snapshot_path=snapshot_path,
        snapshot_hash=snapshot_hash,
        snapshot_policy="tracked",
        verified_at=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    )

    existing = manifest.get_binding(proposal_id)
    if existing:
        manifest.bindings.remove(existing)
    manifest.bindings.append(binding)
    manifest.updated_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    return binding, manifest


def check_proposal_promotable(proposal, root_dir: str, snap_manifest: Optional[SnapshotManifest] = None) -> tuple[bool, list[str]]:
    errors: list[str] = []

    if snap_manifest is None:
        snap_manifest = load_snapshot_manifest(root_dir)

    binding = snap_manifest.get_binding(proposal.proposal_id)
    if binding is None:
        errors.append(f"No snapshot binding for proposal {proposal.proposal_id}")
        return False, errors

    ok, msg = verify_snapshot_hash(binding, root_dir)
    if not ok:
        errors.append(msg)

    return len(errors) == 0, errors
