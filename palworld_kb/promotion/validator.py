from __future__ import annotations

import re
from typing import Any

from palworld_kb.promotion.schemas import (
    Proposal,
    ReviewDecision,
    PromotionManifest,
    AuditRecord,
    PROPOSAL_SCHEMA_VERSION,
    DECISION_SCHEMA_VERSION,
    MANIFEST_SCHEMA_VERSION,
    AUDIT_SCHEMA_VERSION,
    ALLOWED_OPERATIONS,
    ALLOWED_DISPOSITIONS,
    ALLOWED_MANIFEST_STATES,
    ALLOWED_AUDIT_ACTIONS,
    ALLOWED_VALIDATION_STATES,
)

SHA256_RE = re.compile(r"^sha256:[a-f0-9]{64}$")
ISO_TIMESTAMP_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")
ENTITY_ID_RE = re.compile(r"^PW-(TOP|MECH|PROC|ENT-PAL|ENT-ITEM|ENT-LOC|TROUBLE|VER)-[a-z0-9-]+$")
DOC_ID_RE = re.compile(r"^doc-[a-z0-9-]+$")
PROPOSAL_ID_RE = re.compile(r"^prop-[a-z0-9-]+$")
DECISION_ID_RE = re.compile(r"^dec-[a-z0-9-]+$")
MANIFEST_ID_RE = re.compile(r"^man-[a-z0-9-]+$")
AUDIT_ID_RE = re.compile(r"^aud-[a-z0-9-]+$")


def validate_proposal(proposal: Proposal) -> list[str]:
    errors: list[str] = []

    if proposal.schema_version != PROPOSAL_SCHEMA_VERSION:
        errors.append(f"Unsupported schema_version: {proposal.schema_version}")

    if not PROPOSAL_ID_RE.match(proposal.proposal_id):
        errors.append(f"Invalid proposal_id: {proposal.proposal_id}")

    if not ENTITY_ID_RE.match(proposal.target_entity_id):
        errors.append(f"Invalid target_entity_id: {proposal.target_entity_id}")

    if not proposal.target_canonical_path:
        errors.append("target_canonical_path is required")

    if not DOC_ID_RE.match(proposal.source_document_id):
        errors.append(f"Invalid source_document_id: {proposal.source_document_id}")

    if not proposal.source_locator:
        errors.append("source_locator is required")

    if not proposal.source_revision:
        errors.append("source_revision is required")

    if not proposal.retained_snapshot_path:
        errors.append("retained_snapshot_path is required")

    if not SHA256_RE.match(proposal.retained_snapshot_hash):
        errors.append(f"Invalid retained_snapshot_hash: {proposal.retained_snapshot_hash}")

    if not proposal.generator_name:
        errors.append("generator_name is required")

    if not proposal.generator_version:
        errors.append("generator_version is required")

    if not ISO_TIMESTAMP_RE.match(proposal.generated_timestamp):
        errors.append(f"Invalid generated_timestamp: {proposal.generated_timestamp}")

    if not SHA256_RE.match(proposal.input_hash):
        errors.append(f"Invalid input_hash: {proposal.input_hash}")

    if not proposal.game_version:
        errors.append("game_version is required")

    if not proposal.operations:
        errors.append("At least one operation is required")

    for i, op in enumerate(proposal.operations):
        if not op.field:
            errors.append(f"operations[{i}].field is required")
        if op.op not in ALLOWED_OPERATIONS:
            errors.append(f"operations[{i}].op '{op.op}' not in {ALLOWED_OPERATIONS}")

    if proposal.expected_target_hash is not None:
        if not SHA256_RE.match(proposal.expected_target_hash):
            errors.append(f"Invalid expected_target_hash: {proposal.expected_target_hash}")

    if proposal.validation_state not in ALLOWED_VALIDATION_STATES:
        errors.append(f"Invalid validation_state: {proposal.validation_state}")

    return errors


def validate_decision(decision: ReviewDecision) -> list[str]:
    errors: list[str] = []

    if decision.schema_version != DECISION_SCHEMA_VERSION:
        errors.append(f"Unsupported schema_version: {decision.schema_version}")

    if not DECISION_ID_RE.match(decision.decision_id):
        errors.append(f"Invalid decision_id: {decision.decision_id}")

    if not PROPOSAL_ID_RE.match(decision.proposal_id):
        errors.append(f"Invalid proposal_id: {decision.proposal_id}")

    if not SHA256_RE.match(decision.proposal_hash):
        errors.append(f"Invalid proposal_hash: {decision.proposal_hash}")

    if decision.disposition not in ALLOWED_DISPOSITIONS:
        errors.append(f"Invalid disposition '{decision.disposition}'; must be one of {ALLOWED_DISPOSITIONS}")

    if not decision.reviewer:
        errors.append("reviewer is required")

    if not ISO_TIMESTAMP_RE.match(decision.timestamp):
        errors.append(f"Invalid timestamp: {decision.timestamp}")

    if not decision.reason:
        errors.append("reason is required")

    return errors


def validate_manifest(manifest: PromotionManifest) -> list[str]:
    errors: list[str] = []

    if manifest.schema_version != MANIFEST_SCHEMA_VERSION:
        errors.append(f"Unsupported schema_version: {manifest.schema_version}")

    if not MANIFEST_ID_RE.match(manifest.manifest_id):
        errors.append(f"Invalid manifest_id: {manifest.manifest_id}")

    if not PROPOSAL_ID_RE.match(manifest.proposal_id):
        errors.append(f"Invalid proposal_id: {manifest.proposal_id}")

    if not DECISION_ID_RE.match(manifest.decision_id):
        errors.append(f"Invalid decision_id: {manifest.decision_id}")

    if not manifest.exact_ordered_operations:
        errors.append("exact_ordered_operations is required")

    for i, op in enumerate(manifest.exact_ordered_operations):
        if not op.field:
            errors.append(f"exact_ordered_operations[{i}].field is required")
        if op.op not in ALLOWED_OPERATIONS:
            errors.append(f"exact_ordered_operations[{i}].op '{op.op}' not in {ALLOWED_OPERATIONS}")

    for path, h in manifest.expected_hashes.items():
        if not SHA256_RE.match(h):
            errors.append(f"Invalid expected_hash for '{path}': {h}")

    if manifest.state not in ALLOWED_MANIFEST_STATES:
        errors.append(f"Invalid state '{manifest.state}'; must be one of {ALLOWED_MANIFEST_STATES}")

    if len(manifest.inverse_operations) != len(manifest.exact_ordered_operations):
        errors.append("inverse_operations must have the same length as exact_ordered_operations")

    return errors


def validate_audit_record(record: AuditRecord) -> list[str]:
    errors: list[str] = []

    if record.schema_version != AUDIT_SCHEMA_VERSION:
        errors.append(f"Unsupported schema_version: {record.schema_version}")

    if not AUDIT_ID_RE.match(record.audit_id):
        errors.append(f"Invalid audit_id: {record.audit_id}")

    if record.action not in ALLOWED_AUDIT_ACTIONS:
        errors.append(f"Invalid action '{record.action}'; must be one of {ALLOWED_AUDIT_ACTIONS}")

    if not record.actor:
        errors.append("actor is required")

    if not ISO_TIMESTAMP_RE.match(record.timestamp):
        errors.append(f"Invalid timestamp: {record.timestamp}")

    if record.prior_audit_head is not None and not AUDIT_ID_RE.match(record.prior_audit_head):
        errors.append(f"Invalid prior_audit_head: {record.prior_audit_head}")

    if record.resulting_audit_head is not None and not AUDIT_ID_RE.match(record.resulting_audit_head):
        errors.append(f"Invalid resulting_audit_head: {record.resulting_audit_head}")

    return errors
