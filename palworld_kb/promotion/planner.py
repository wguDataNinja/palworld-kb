from __future__ import annotations

import os
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Optional

import yaml

from palworld_kb.promotion.schemas import (
    Proposal,
    ReviewDecision,
    PromotionManifest,
    ManifestOperation,
    SourceLineageEntry,
    compute_hash,
    _utcnow,
)
from palworld_kb.promotion.path_safety import resolve_safe_path
from palworld_kb.promotion.diff import (
    compute_before_value,
    generate_diff_text,
    FieldDiff,
    generate_diff,
)
from palworld_kb.promotion.snapshot import (
    load_snapshot_manifest,
    verify_snapshot_hash,
    check_proposal_promotable,
)
from palworld_kb.promotion.validator import (
    validate_proposal,
    validate_decision,
)

MANIFEST_COUNTER_PATH = "_internal/promotion/manifest_counter.yaml"


def _load_counter(root_dir: str) -> int:
    try:
        path = resolve_safe_path(root_dir, MANIFEST_COUNTER_PATH)
    except ValueError:
        path = os.path.join(root_dir, MANIFEST_COUNTER_PATH)
    if os.path.isfile(path):
        with open(path) as f:
            data = yaml.safe_load(f)
        if data and "counter" in data:
            return data["counter"]
    return 0


def _increment_counter(root_dir: str) -> int:
    import shutil
    try:
        path = resolve_safe_path(root_dir, MANIFEST_COUNTER_PATH)
    except ValueError:
        path = os.path.join(root_dir, MANIFEST_COUNTER_PATH)
    counter = _load_counter(root_dir) + 1
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        yaml.dump({"counter": counter}, f, Dumper=yaml.SafeDumper)
    return counter


def _make_manifest_id(root_dir: str) -> str:
    counter = _increment_counter(root_dir)
    return f"man-{_utcnow()[:10]}-{counter:04d}"


def _load_yaml(path: str) -> Optional[dict]:
    if not os.path.isfile(path):
        return None
    with open(path) as f:
        return yaml.safe_load(f)


def _hash_file(path: str) -> str:
    import hashlib
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return "sha256:" + h.hexdigest()


@dataclass
class PlanResult:
    manifest: Optional[PromotionManifest] = None
    diff_text: str = ""
    diffs: list[FieldDiff] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    success: bool = False

    def to_dict(self) -> dict:
        return {
            "success": self.success,
            "errors": self.errors,
            "warnings": self.warnings,
            "diff_text": self.diff_text,
            "manifest_id": self.manifest.manifest_id if self.manifest else None,
            "operation_count": len(self.manifest.exact_ordered_operations) if self.manifest else 0,
        }


class PromotionPlanner:
    def __init__(self, root_dir: str):
        self.root_dir = root_dir
        self.snap_manifest = load_snapshot_manifest(root_dir)

    def plan(
        self,
        proposal: Proposal,
        decision: ReviewDecision,
        current_canonical: Optional[dict[str, Any]] = None,
        current_canonical_hash: Optional[str] = None,
    ) -> PlanResult:
        result = PlanResult()

        prop_errors = validate_proposal(proposal)
        if prop_errors:
            result.errors = prop_errors
            return result

        dec_errors = validate_decision(decision)
        if dec_errors:
            result.errors = dec_errors
            return result

        if decision.disposition != "accept":
            result.errors.append(f"Decision disposition is '{decision.disposition}', not 'accept'")
            result.warnings.append("Only accepted decisions can be planned")
            return result

        if decision.proposal_hash != proposal.compute_hash():
            result.errors.append("Decision proposal_hash does not match current proposal hash")
            return result

        promotable, snapshot_errors = check_proposal_promotable(proposal, self.root_dir, self.snap_manifest)
        if not promotable:
            result.errors.extend(snapshot_errors)
            return result

        if current_canonical is not None and current_canonical_hash is not None:
            try:
                target_full = resolve_safe_path(self.root_dir, proposal.target_canonical_path)
            except ValueError:
                target_full = os.path.join(self.root_dir, proposal.target_canonical_path)
            actual_hash = _hash_file(target_full) if os.path.isfile(target_full) else "sha256:" + "0" * 64
            if actual_hash != current_canonical_hash and proposal.expected_target_hash is not None:
                result.errors.append(
                    f"Stale target: expected {proposal.expected_target_hash}, got {actual_hash}"
                )
                return result

        operations: list[ManifestOperation] = []
        for prop_op in proposal.operations:
            if decision.selected_operations is not None and prop_op.field not in decision.selected_operations:
                continue
            if prop_op.field in decision.excluded_operations:
                continue

            before = compute_before_value(current_canonical or {}, prop_op)
            operations.append(ManifestOperation(
                field=prop_op.field,
                op=prop_op.op,
                value=prop_op.value,
                before_value=before,
            ))

        if not operations:
            result.errors.append("No operations after applying decision filters")
            return result

        inverse_operations: list[ManifestOperation] = []
        for op in reversed(operations):
            inv_op = ManifestOperation(
                field=op.field,
                op="set" if op.op == "unset" else op.op,
                value=op.before_value,
                before_value=op.value,
            )
            inverse_operations.append(inv_op)

        binding = self.snap_manifest.get_binding(proposal.proposal_id)

        source_lineage: list[SourceLineageEntry] = []
        if binding:
            source_lineage.append(SourceLineageEntry(
                source_document_id=proposal.source_document_id,
                revision=proposal.source_revision,
                snapshot_hash=binding.snapshot_hash,
            ))

        manifest = PromotionManifest(
            manifest_id=_make_manifest_id(self.root_dir),
            proposal_id=proposal.proposal_id,
            decision_id=decision.decision_id,
            exact_ordered_operations=operations,
            expected_hashes={},
            source_lineage=source_lineage,
            inverse_operations=inverse_operations,
            state="planned",
            metadata={
                "planned_at": _utcnow(),
            },
        )

        if current_canonical_hash:
            manifest.expected_hashes[proposal.target_canonical_path] = current_canonical_hash

        result.manifest = manifest
        result.diffs = generate_diff(operations)
        result.diff_text = generate_diff_text(operations)
        result.success = True
        return result
