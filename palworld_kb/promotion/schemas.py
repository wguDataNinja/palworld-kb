from __future__ import annotations

import copy
import hashlib
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Optional


PROPOSAL_SCHEMA_VERSION = "proposal.v1"
DECISION_SCHEMA_VERSION = "decision.v1"
MANIFEST_SCHEMA_VERSION = "manifest.v1"
AUDIT_SCHEMA_VERSION = "audit.v1"

ALLOWED_OPERATIONS = {"set", "unset", "append", "remove", "replace"}
ALLOWED_DISPOSITIONS = {"accept", "reject", "defer"}
ALLOWED_MANIFEST_STATES = {"planned", "applied", "rolled_back", "failed"}
ALLOWED_AUDIT_ACTIONS = {"plan", "apply", "rollback", "validate", "reject"}
ALLOWED_VALIDATION_STATES = {"valid", "invalid", "unvalidated"}


def _utcnow() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _ensure_str(value: Any) -> str:
    if isinstance(value, datetime):
        return value.strftime("%Y-%m-%dT%H:%M:%SZ")
    if isinstance(value, str):
        return value
    return str(value)


def _sha256(data: str) -> str:
    return "sha256:" + hashlib.sha256(data.encode("utf-8")).hexdigest()


def compute_hash(obj: Any) -> str:
    serialized = _canonical_yaml_repr(obj)
    return _sha256(serialized)


def _canonical_yaml_repr(obj: Any) -> str:
    import yaml
    return yaml.dump(obj, sort_keys=True, default_flow_style=False, Dumper=yaml.SafeDumper)


@dataclass
class ProvenanceEntry:
    source_label: str = ""
    revision_id: str = ""
    source_page: str = ""

    def to_dict(self) -> dict:
        return {
            "source_label": self.source_label,
            "revision_id": self.revision_id,
            "source_page": self.source_page,
        }

    @classmethod
    def from_dict(cls, d: dict) -> ProvenanceEntry:
        return cls(
            source_label=d.get("source_label", ""),
            revision_id=d.get("revision_id", ""),
            source_page=d.get("source_page", ""),
        )


@dataclass
class ProposalOperation:
    field: str
    op: str
    value: Any = None
    provenance: Optional[ProvenanceEntry] = None

    def to_dict(self) -> dict:
        result: dict = {"field": self.field, "op": self.op, "value": copy.deepcopy(self.value)}
        if self.provenance:
            result["provenance"] = self.provenance.to_dict()
        return result

    @classmethod
    def from_dict(cls, d: dict) -> ProposalOperation:
        prov = None
        if "provenance" in d and d["provenance"]:
            prov = ProvenanceEntry.from_dict(d["provenance"])
        return cls(
            field=d["field"],
            op=d["op"],
            value=copy.deepcopy(d.get("value")),
            provenance=prov,
        )


@dataclass
class Proposal:
    schema_version: str = PROPOSAL_SCHEMA_VERSION
    proposal_id: str = ""
    target_entity_id: str = ""
    target_canonical_path: str = ""
    source_document_id: str = ""
    source_locator: str = ""
    source_revision: str = ""
    retained_snapshot_path: str = ""
    retained_snapshot_hash: str = ""
    generator_name: str = ""
    generator_version: str = ""
    generated_timestamp: str = ""
    input_hash: str = ""
    game_version: str = ""
    operations: list[ProposalOperation] = field(default_factory=list)
    expected_target_hash: Optional[str] = None
    uncertainty: list[dict] = field(default_factory=list)
    conflict_candidates: list[dict] = field(default_factory=list)
    validation_state: str = "unvalidated"

    def compute_hash(self) -> str:
        return compute_hash(self.to_dict())

    def to_dict(self) -> dict:
        return {
            "schema_version": self.schema_version,
            "proposal_id": self.proposal_id,
            "target_entity_id": self.target_entity_id,
            "target_canonical_path": self.target_canonical_path,
            "source_document_id": self.source_document_id,
            "source_locator": self.source_locator,
            "source_revision": self.source_revision,
            "retained_snapshot_path": self.retained_snapshot_path,
            "retained_snapshot_hash": self.retained_snapshot_hash,
            "generator_name": self.generator_name,
            "generator_version": self.generator_version,
            "generated_timestamp": self.generated_timestamp,
            "input_hash": self.input_hash,
            "game_version": self.game_version,
            "operations": [op.to_dict() for op in self.operations],
            "expected_target_hash": self.expected_target_hash,
            "uncertainty": self.uncertainty,
            "conflict_candidates": self.conflict_candidates,
            "validation_state": self.validation_state,
        }

    @classmethod
    def from_dict(cls, d: dict) -> Proposal:
        return cls(
            schema_version=d.get("schema_version", PROPOSAL_SCHEMA_VERSION),
            proposal_id=d.get("proposal_id", ""),
            target_entity_id=d.get("target_entity_id", ""),
            target_canonical_path=d.get("target_canonical_path", ""),
            source_document_id=d.get("source_document_id", ""),
            source_locator=d.get("source_locator", ""),
            source_revision=str(d.get("source_revision", "")),
            retained_snapshot_path=d.get("retained_snapshot_path", ""),
            retained_snapshot_hash=d.get("retained_snapshot_hash", ""),
            generator_name=d.get("generator_name", ""),
            generator_version=d.get("generator_version", ""),
            generated_timestamp=_ensure_str(d.get("generated_timestamp", "")),
            input_hash=d.get("input_hash", ""),
            game_version=d.get("game_version", ""),
            operations=[ProposalOperation.from_dict(op) for op in d.get("operations", [])],
            expected_target_hash=d.get("expected_target_hash"),
            uncertainty=d.get("uncertainty", []),
            conflict_candidates=d.get("conflict_candidates", []),
            validation_state=d.get("validation_state", "unvalidated"),
        )

    @classmethod
    def from_yaml_file(cls, path: str) -> Proposal:
        import yaml
        with open(path) as f:
            data = yaml.safe_load(f)
        return cls.from_dict(data)

    def to_yaml_file(self, path: str) -> None:
        import yaml
        with open(path, "w") as f:
            yaml.dump(self.to_dict(), f, sort_keys=False, Dumper=yaml.SafeDumper, default_flow_style=False)


@dataclass
class ReviewDecision:
    schema_version: str = DECISION_SCHEMA_VERSION
    decision_id: str = ""
    proposal_id: str = ""
    proposal_hash: str = ""
    disposition: str = ""
    reviewer: str = ""
    timestamp: str = ""
    reason: str = ""
    selected_operations: Optional[list[str]] = None
    excluded_operations: list[str] = field(default_factory=list)
    conflict_dispositions: dict[str, str] = field(default_factory=dict)

    def compute_hash(self) -> str:
        return compute_hash(self.to_dict())

    def to_dict(self) -> dict:
        return {
            "schema_version": self.schema_version,
            "decision_id": self.decision_id,
            "proposal_id": self.proposal_id,
            "proposal_hash": self.proposal_hash,
            "disposition": self.disposition,
            "reviewer": self.reviewer,
            "timestamp": self.timestamp,
            "reason": self.reason,
            "selected_operations": self.selected_operations,
            "excluded_operations": self.excluded_operations,
            "conflict_dispositions": self.conflict_dispositions,
        }

    @classmethod
    def from_dict(cls, d: dict) -> ReviewDecision:
        return cls(
            schema_version=d.get("schema_version", DECISION_SCHEMA_VERSION),
            decision_id=d.get("decision_id", ""),
            proposal_id=d.get("proposal_id", ""),
            proposal_hash=d.get("proposal_hash", ""),
            disposition=d.get("disposition", ""),
            reviewer=d.get("reviewer", ""),
            timestamp=_ensure_str(d.get("timestamp", "")),
            reason=d.get("reason", ""),
            selected_operations=d.get("selected_operations"),
            excluded_operations=d.get("excluded_operations", []),
            conflict_dispositions=d.get("conflict_dispositions", {}),
        )

    @classmethod
    def from_yaml_file(cls, path: str) -> ReviewDecision:
        import yaml
        with open(path) as f:
            data = yaml.safe_load(f)
        return cls.from_dict(data)


@dataclass
class ManifestOperation:
    field: str
    op: str
    value: Any = None
    before_value: Any = None

    def to_dict(self) -> dict:
        return {
            "field": self.field,
            "op": self.op,
            "value": copy.deepcopy(self.value),
            "before_value": copy.deepcopy(self.before_value),
        }

    @classmethod
    def from_dict(cls, d: dict) -> ManifestOperation:
        return cls(
            field=d["field"],
            op=d["op"],
            value=copy.deepcopy(d.get("value")),
            before_value=copy.deepcopy(d.get("before_value")),
        )


@dataclass
class SourceLineageEntry:
    source_document_id: str = ""
    revision: str = ""
    snapshot_hash: str = ""

    def to_dict(self) -> dict:
        return {
            "source_document_id": self.source_document_id,
            "revision": self.revision,
            "snapshot_hash": self.snapshot_hash,
        }

    @classmethod
    def from_dict(cls, d: dict) -> SourceLineageEntry:
        return cls(
            source_document_id=d.get("source_document_id", ""),
            revision=d.get("revision", ""),
            snapshot_hash=d.get("snapshot_hash", ""),
        )


@dataclass
class PromotionManifest:
    schema_version: str = MANIFEST_SCHEMA_VERSION
    manifest_id: str = ""
    proposal_id: str = ""
    decision_id: str = ""
    exact_ordered_operations: list[ManifestOperation] = field(default_factory=list)
    before_images: dict[str, str] = field(default_factory=dict)
    after_images: dict[str, str] = field(default_factory=dict)
    expected_hashes: dict[str, str] = field(default_factory=dict)
    resulting_hashes: dict[str, str] = field(default_factory=dict)
    source_lineage: list[SourceLineageEntry] = field(default_factory=list)
    inverse_operations: list[ManifestOperation] = field(default_factory=list)
    state: str = "planned"
    metadata: dict[str, Any] = field(default_factory=dict)

    def compute_hash(self) -> str:
        d = self.to_dict()
        d.pop("metadata", None)
        return compute_hash(d)

    def to_dict(self) -> dict:
        return {
            "schema_version": self.schema_version,
            "manifest_id": self.manifest_id,
            "proposal_id": self.proposal_id,
            "decision_id": self.decision_id,
            "exact_ordered_operations": [op.to_dict() for op in self.exact_ordered_operations],
            "before_images": self.before_images,
            "after_images": self.after_images,
            "expected_hashes": self.expected_hashes,
            "resulting_hashes": self.resulting_hashes,
            "source_lineage": [e.to_dict() for e in self.source_lineage],
            "inverse_operations": [op.to_dict() for op in self.inverse_operations],
            "state": self.state,
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, d: dict) -> PromotionManifest:
        return cls(
            schema_version=d.get("schema_version", MANIFEST_SCHEMA_VERSION),
            manifest_id=d.get("manifest_id", ""),
            proposal_id=d.get("proposal_id", ""),
            decision_id=d.get("decision_id", ""),
            exact_ordered_operations=[ManifestOperation.from_dict(op) for op in d.get("exact_ordered_operations", [])],
            before_images=d.get("before_images", {}),
            after_images=d.get("after_images", {}),
            expected_hashes=d.get("expected_hashes", {}),
            resulting_hashes=d.get("resulting_hashes", {}),
            source_lineage=[SourceLineageEntry.from_dict(e) for e in d.get("source_lineage", [])],
            inverse_operations=[ManifestOperation.from_dict(op) for op in d.get("inverse_operations", [])],
            state=d.get("state", "planned"),
            metadata=d.get("metadata", {}),
        )

    @classmethod
    def from_yaml_file(cls, path: str) -> PromotionManifest:
        import yaml
        with open(path) as f:
            data = yaml.safe_load(f)
        return cls.from_dict(data)

    def to_yaml_file(self, path: str) -> None:
        import yaml
        with open(path, "w") as f:
            yaml.dump(self.to_dict(), f, sort_keys=False, Dumper=yaml.SafeDumper, default_flow_style=False)


@dataclass
class AuditRecord:
    schema_version: str = AUDIT_SCHEMA_VERSION
    audit_id: str = ""
    action: str = ""
    actor: str = ""
    timestamp: str = ""
    proposal_id: Optional[str] = None
    decision_id: Optional[str] = None
    manifest_id: Optional[str] = None
    repository_commit: Optional[str] = None
    prior_audit_head: Optional[str] = None
    resulting_audit_head: Optional[str] = None
    success: bool = True
    error_details: Optional[str] = None

    def to_dict(self) -> dict:
        return {
            "schema_version": self.schema_version,
            "audit_id": self.audit_id,
            "action": self.action,
            "actor": self.actor,
            "timestamp": self.timestamp,
            "proposal_id": self.proposal_id,
            "decision_id": self.decision_id,
            "manifest_id": self.manifest_id,
            "repository_commit": self.repository_commit,
            "prior_audit_head": self.prior_audit_head,
            "resulting_audit_head": self.resulting_audit_head,
            "success": self.success,
            "error_details": self.error_details,
        }

    @classmethod
    def from_dict(cls, d: dict) -> AuditRecord:
        return cls(
            schema_version=d.get("schema_version", AUDIT_SCHEMA_VERSION),
            audit_id=d.get("audit_id", ""),
            action=d.get("action", ""),
            actor=d.get("actor", ""),
            timestamp=d.get("timestamp", ""),
            proposal_id=d.get("proposal_id"),
            decision_id=d.get("decision_id"),
            manifest_id=d.get("manifest_id"),
            repository_commit=d.get("repository_commit"),
            prior_audit_head=d.get("prior_audit_head"),
            resulting_audit_head=d.get("resulting_audit_head"),
            success=d.get("success", True),
            error_details=d.get("error_details"),
        )

    @classmethod
    def from_yaml_file(cls, path: str) -> AuditRecord:
        import yaml
        with open(path) as f:
            data = yaml.safe_load(f)
        return cls.from_dict(data)
