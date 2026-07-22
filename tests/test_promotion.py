from __future__ import annotations

import hashlib
import os
import shutil
import tempfile
from copy import deepcopy

import pytest
import yaml

from palworld_kb.promotion.schemas import (
    Proposal,
    ReviewDecision,
    PromotionManifest,
    ManifestOperation,
    AuditRecord,
    ProposalOperation,
    ProvenanceEntry,
    compute_hash,
    PROPOSAL_SCHEMA_VERSION,
    DECISION_SCHEMA_VERSION,
    MANIFEST_SCHEMA_VERSION,
    AUDIT_SCHEMA_VERSION,
)
from palworld_kb.promotion.validator import (
    validate_proposal,
    validate_decision,
    validate_manifest,
    validate_audit_record,
)
from palworld_kb.promotion.snapshot import (
    SnapshotManifest,
    SnapshotBinding,
    load_snapshot_manifest,
    save_snapshot_manifest,
    verify_snapshot_hash,
    compute_file_hash,
    bind_proposal_to_snapshot,
    check_proposal_promotable,
)
from palworld_kb.promotion.planner import PromotionPlanner
from palworld_kb.promotion.diff import (
    FieldDiff,
    generate_diff,
    generate_diff_text,
    compute_before_value,
)
from palworld_kb.promotion.apply import apply_manifest, rollback_manifest, verify_file_integrity
from palworld_kb.promotion.audit import (
    AuditLog,
    load_audit_log,
    append_audit_record,
    get_audit_history,
    make_audit_id,
)
from palworld_kb.promotion.path_safety import resolve_safe_path, ALLOWED_PATHS

FIXTURES_DIR = os.path.join(os.path.dirname(__file__), "fixtures", "promotion")
SNAPSHOTS_DIR = os.path.join(FIXTURES_DIR, "snapshots")
PROPOSALS_DIR = os.path.join(FIXTURES_DIR, "proposals")
DECISIONS_DIR = os.path.join(FIXTURES_DIR, "decisions")
CANONICAL_DIR = os.path.join(FIXTURES_DIR, "canonical")
REPO_ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), ".."))


# =============================================================================
# Fixture helpers
# =============================================================================


def _load_proposal(name: str) -> Proposal:
    return Proposal.from_yaml_file(os.path.join(PROPOSALS_DIR, f"{name}.yaml"))


def _load_decision(name: str) -> ReviewDecision:
    return ReviewDecision.from_yaml_file(os.path.join(DECISIONS_DIR, f"{name}.yaml"))


def _load_frontmatter(path: str) -> dict:
    with open(path) as f:
        content = f.read()
    if not content.startswith("---"):
        return {}
    parts = content.split("---", 2)
    if len(parts) < 3:
        return {}
    return yaml.safe_load(parts[1]) or {}


def _setup_test_environment():
    temp_dir = tempfile.mkdtemp()
    fixture_rel = "tests/fixtures/promotion"
    dest = os.path.join(temp_dir, fixture_rel)
    shutil.copytree(FIXTURES_DIR, dest, dirs_exist_ok=True)
    snap_manifest_src = os.path.join(FIXTURES_DIR, "snapshot-manifest.yaml")
    internal_dest = os.path.join(temp_dir, "_internal", "promotion", "snapshot-manifest.yaml")
    os.makedirs(os.path.dirname(internal_dest), exist_ok=True)
    shutil.copy2(snap_manifest_src, internal_dest)
    return temp_dir


# =============================================================================
# 1. Schema validation tests
# =============================================================================


class TestSchemaValidation:
    def test_valid_proposal_passes(self):
        proposal = _load_proposal("nitewing-stats")
        errors = validate_proposal(proposal)
        assert errors == []

    def test_invalid_proposal_fails(self):
        proposal = _load_proposal("invalid-proposal")
        errors = validate_proposal(proposal)
        assert len(errors) > 0

    def test_proposal_missing_operations_fails(self):
        proposal = _load_proposal("nitewing-stats")
        proposal.operations = []
        errors = validate_proposal(proposal)
        assert any("operation" in e.lower() for e in errors)

    def test_proposal_invalid_hash_fails(self):
        proposal = _load_proposal("nitewing-stats")
        proposal.retained_snapshot_hash = "not-a-hash"
        errors = validate_proposal(proposal)
        assert any("hash" in e.lower() for e in errors)

    def test_valid_decision_passes(self):
        decision = _load_decision("nitewing-accept")
        errors = validate_decision(decision)
        assert errors == []

    def test_invalid_decision_fails(self):
        decision = ReviewDecision(
            decision_id="bad",
            proposal_id="bad",
            proposal_hash="bad",
            disposition="unknown",
            reviewer="",
            timestamp="bad",
            reason="",
        )
        errors = validate_decision(decision)
        assert len(errors) > 0

    def test_reject_decision_validates(self):
        decision = _load_decision("nitewing-reject")
        errors = validate_decision(decision)
        assert errors == []

    def test_defer_decision_validates(self):
        decision = _load_decision("nitewing-defer")
        errors = validate_decision(decision)
        assert errors == []

    def test_manifest_validation(self):
        manifest = PromotionManifest(
            manifest_id="man-test-0001",
            proposal_id="prop-test",
            decision_id="dec-test",
            exact_ordered_operations=[
                ManifestOperation(field="stats.hp", op="set", value=100, before_value=None),
            ],
            inverse_operations=[
                ManifestOperation(field="stats.hp", op="set", value=None, before_value=100),
            ],
            expected_hashes={"file.md": "sha256:" + "a" * 64},
            state="planned",
        )
        errors = validate_manifest(manifest)
        assert errors == []

    def test_manifest_inverse_mismatch(self):
        manifest = PromotionManifest(
            manifest_id="man-test-0001",
            proposal_id="prop-test",
            decision_id="dec-test",
            exact_ordered_operations=[
                ManifestOperation(field="stats.hp", op="set", value=100, before_value=None),
                ManifestOperation(field="stats.attack", op="set", value=50, before_value=None),
            ],
            inverse_operations=[
                ManifestOperation(field="stats.hp", op="set", value=None, before_value=100),
            ],
            expected_hashes={"file.md": "sha256:" + "a" * 64},
            state="planned",
        )
        errors = validate_manifest(manifest)
        assert any("inverse" in e.lower() for e in errors)

    def test_audit_record_validation(self):
        record = AuditRecord(
            audit_id="aud-test-0001",
            action="apply",
            actor="test",
            timestamp="2026-07-17T12:00:00Z",
            success=True,
        )
        errors = validate_audit_record(record)
        assert errors == []


# =============================================================================
# 2. Proposal-to-source linkage tests
# =============================================================================


class TestProposalSourceLinkage:
    def test_proposal_has_source(self):
        proposal = _load_proposal("nitewing-stats")
        assert proposal.source_document_id
        assert proposal.source_document_id.startswith("doc-")

    def test_proposal_has_locator(self):
        proposal = _load_proposal("nitewing-stats")
        assert proposal.source_locator
        assert proposal.source_locator.startswith("http")

    def test_proposal_has_revision(self):
        proposal = _load_proposal("nitewing-stats")
        assert proposal.source_revision

    def test_proposal_operations_have_provenance(self):
        proposal = _load_proposal("nitewing-stats")
        for op in proposal.operations:
            assert op.provenance is not None
            assert op.provenance.source_label


# =============================================================================
# 3. Snapshot hash verification tests
# =============================================================================


class TestSnapshotVerification:
    def test_snapshot_hash_matches(self):
        root_dir = _setup_test_environment()
        manifest = load_snapshot_manifest(root_dir)
        binding = manifest.get_binding("prop-nitewing-stats")
        assert binding is not None, f"No binding found. Bindings: {[b.proposal_id for b in manifest.bindings]}"
        ok, msg = verify_snapshot_hash(binding, root_dir)
        assert ok, msg

    def test_snapshot_hash_mismatch_detected(self):
        root_dir = _setup_test_environment()
        manifest = load_snapshot_manifest(os.path.join(root_dir, "fixtures", "promotion"))
        binding = SnapshotBinding(
            proposal_id="test",
            snapshot_path="tests/fixtures/promotion/snapshots/nitewing-raw.json",
            snapshot_hash="sha256:0000000000000000000000000000000000000000000000000000000000000000",
        )
        ok, msg = verify_snapshot_hash(binding, root_dir)
        assert not ok

    def test_missing_snapshot_file_detected(self):
        root_dir = _setup_test_environment()
        manifest = load_snapshot_manifest(os.path.join(root_dir, "fixtures", "promotion"))
        binding = SnapshotBinding(
            proposal_id="test",
            snapshot_path="tests/fixtures/promotion/snapshots/nonexistent.json",
            snapshot_hash="sha256:" + "f" * 64,
        )
        ok, msg = verify_snapshot_hash(binding, root_dir)
        assert not ok
        assert "not found" in msg

    def test_bind_proposal_to_snapshot(self):
        root_dir = _setup_test_environment()
        snapshot_path = "tests/fixtures/promotion/snapshots/nitewing-raw.json"
        binding, manifest = bind_proposal_to_snapshot(
            "prop-bind-test", "doc-test", snapshot_path, root_dir
        )
        assert binding.proposal_id == "prop-bind-test"
        assert binding.snapshot_hash.startswith("sha256:")
        assert binding.snapshot_hash == compute_file_hash(os.path.join(root_dir, snapshot_path))
        save_snapshot_manifest(manifest, root_dir)

    def test_snapshot_manifest_save_load_roundtrip(self):
        root_dir = _setup_test_environment()
        manifest = SnapshotManifest()
        binding = SnapshotBinding(
            proposal_id="test",
            source_document_id="doc-test",
            snapshot_path="path/to/snap",
            snapshot_hash="sha256:" + "a" * 64,
        )
        manifest.bindings.append(binding)
        save_path = os.path.join(root_dir, "_internal", "promotion")
        os.makedirs(save_path, exist_ok=True)
        save_snapshot_manifest(manifest, root_dir)

        loaded = load_snapshot_manifest(root_dir)
        assert loaded.get_binding("test") is not None
        assert loaded.get_binding("test").snapshot_hash == "sha256:" + "a" * 64


# =============================================================================
# 4. Deterministic planning tests
# =============================================================================


class TestDeterministicPlanning:
    def test_plan_accept_decision_succeeds(self):
        root_dir = _setup_test_environment()
        proposal = _load_proposal("nitewing-stats")
        decision = _load_decision("nitewing-accept")
        canonical = _load_frontmatter(os.path.join(CANONICAL_DIR, "nitewing-prestate.md"))

        planner = PromotionPlanner(root_dir)
        result = planner.plan(proposal, decision, canonical)

        assert result.success, result.errors
        assert result.manifest is not None
        assert result.manifest.state == "planned"
        assert len(result.manifest.exact_ordered_operations) > 0
        assert result.diff_text
        assert len(result.diffs) > 0

    def test_plan_reject_decision_fails(self):
        root_dir = _setup_test_environment()
        proposal = _load_proposal("nitewing-stats")
        decision = _load_decision("nitewing-reject")

        planner = PromotionPlanner(root_dir)
        result = planner.plan(proposal, decision)

        assert not result.success
        assert any("reject" in e.lower() for e in result.errors)

    def test_plan_defer_decision_fails(self):
        root_dir = _setup_test_environment()
        proposal = _load_proposal("nitewing-stats")
        decision = _load_decision("nitewing-defer")

        planner = PromotionPlanner(root_dir)
        result = planner.plan(proposal, decision)

        assert not result.success
        assert any("defer" in e.lower() for e in result.errors)

    def test_plan_deterministic_reproducibility(self):
        root_dir = _setup_test_environment()
        proposal = _load_proposal("nitewing-stats")
        decision = _load_decision("nitewing-accept")
        canonical = _load_frontmatter(os.path.join(CANONICAL_DIR, "nitewing-prestate.md"))

        planner = PromotionPlanner(root_dir)
        result1 = planner.plan(proposal, decision, canonical)
        result2 = planner.plan(proposal, decision, canonical)

        assert result1.success and result2.success
        assert result1.diff_text == result2.diff_text
        assert len(result1.manifest.exact_ordered_operations) == len(result2.manifest.exact_ordered_operations)
        for o1, o2 in zip(result1.manifest.exact_ordered_operations, result2.manifest.exact_ordered_operations):
            assert o1.field == o2.field
            assert o1.op == o2.op
            assert o1.value == o2.value

    def test_plan_partial_accept(self):
        root_dir = _setup_test_environment()
        proposal = _load_proposal("nitewing-stats")
        decision = _load_decision("nitewing-accept-partial")
        canonical = _load_frontmatter(os.path.join(CANONICAL_DIR, "nitewing-prestate.md"))

        planner = PromotionPlanner(root_dir)
        result = planner.plan(proposal, decision, canonical)

        assert result.success, result.errors
        assert len(result.manifest.exact_ordered_operations) == 3  # only stats, not movement
        fields = [op.field for op in result.manifest.exact_ordered_operations]
        assert "stats.hp" in fields
        assert "movement.walk_speed" not in fields

    def test_plan_with_uncertainty(self):
        root_dir = _setup_test_environment()
        proposal = _load_proposal("nitewing-uncertain")
        decision = ReviewDecision(
            decision_id="dec-nitewing-uncertain-accept",
            proposal_id="prop-nitewing-catch-first",
            proposal_hash=proposal.compute_hash(),
            disposition="accept",
            reviewer="test",
            timestamp="2026-07-17T12:00:00Z",
            reason="Accepting with uncertainty noted.",
        )
        canonical = _load_frontmatter(os.path.join(CANONICAL_DIR, "nitewing-prestate.md"))

        planner = PromotionPlanner(root_dir)
        result = planner.plan(proposal, decision, canonical)

        assert result.success, result.errors


# =============================================================================
# 5. Readable diff generation tests
# =============================================================================


class TestDiffGeneration:
    def test_diff_text_generated(self):
        operations = [
            ManifestOperation(field="stats.hp", op="set", value=100, before_value=90),
            ManifestOperation(field="stats.attack", op="set", value=95, before_value=85),
        ]
        text = generate_diff_text(operations)
        assert "stats.hp" in text
        assert "stats.attack" in text
        assert "90" in text or "∅" in text
        assert "100" in text or "95" in text

    def test_diff_with_unset(self):
        operations = [
            ManifestOperation(field="old_field", op="unset", value=None, before_value="something"),
        ]
        text = generate_diff_text(operations)
        assert "removed" in text

    def test_diff_empty(self):
        text = generate_diff_text([])
        assert text == "No changes."

    def test_compute_before_value(self):
        canonical = {"stats": {"hp": 100, "attack": 95}}
        op = ProposalOperation(field="stats.hp", op="set", value=110)
        before = compute_before_value(canonical, op)
        assert before == 100

    def test_compute_before_value_missing(self):
        canonical = {"stats": {"hp": 100}}
        op = ProposalOperation(field="movement.speed", op="set", value=200)
        before = compute_before_value(canonical, op)
        assert before is None


# =============================================================================
# 6. Accepted decision requirement tests
# =============================================================================


class TestDecisionRequirements:
    def test_reject_prevents_plan(self):
        root_dir = _setup_test_environment()
        proposal = _load_proposal("nitewing-stats")
        decision = _load_decision("nitewing-reject")

        planner = PromotionPlanner(root_dir)
        result = planner.plan(proposal, decision)
        assert not result.success

    def test_defer_prevents_plan(self):
        root_dir = _setup_test_environment()
        proposal = _load_proposal("nitewing-stats")
        decision = _load_decision("nitewing-defer")

        planner = PromotionPlanner(root_dir)
        result = planner.plan(proposal, decision)
        assert not result.success

    def test_decision_proposal_hash_mismatch(self):
        root_dir = _setup_test_environment()
        proposal = _load_proposal("nitewing-stats")
        decision = _load_decision("nitewing-accept")
        decision.proposal_hash = "sha256:" + "f" * 64

        planner = PromotionPlanner(root_dir)
        result = planner.plan(proposal, decision)
        assert not result.success
        assert any("hash" in e.lower() for e in result.errors)


# =============================================================================
# 7. Stale target rejection tests
# =============================================================================


class TestStaleTargetRejection:
    def test_stale_hash_rejected(self):
        root_dir = _setup_test_environment()
        proposal = _load_proposal("stale-target")
        decision = ReviewDecision(
            decision_id="dec-stale-test",
            proposal_id="prop-nitewing-stale",
            proposal_hash=proposal.compute_hash(),
            disposition="accept",
            reviewer="test",
            timestamp="2026-07-17T12:00:00Z",
            reason="Testing stale target.",
        )
        canonical = _load_frontmatter(os.path.join(CANONICAL_DIR, "nitewing-prestate.md"))
        canonical_hash = "sha256:" + hashlib.sha256(b"nonexistent").hexdigest()

        planner = PromotionPlanner(root_dir)
        result = planner.plan(proposal, decision, canonical, canonical_hash)

        assert not result.success
        assert any("stale" in e.lower() for e in result.errors)


# =============================================================================
# 8. Conflict rejection / explicit disposition tests
# =============================================================================


class TestConflictHandling:
    def test_conflict_candidate_identified(self):
        proposal = _load_proposal("nitewing-conflict")
        assert len(proposal.conflict_candidates) > 0
        cc = proposal.conflict_candidates[0]
        assert cc["source_document_id"] == "doc-wiki-gg-nitewing"
        assert cc["field"] == "movement.ride_sprint_speed"


# =============================================================================
# 9. Missing snapshot rejection tests
# =============================================================================


class TestMissingSnapshotRejection:
    def test_missing_snapshot_rejected(self):
        root_dir = _setup_test_environment()
        proposal = _load_proposal("missing-snapshot")
        decision = ReviewDecision(
            decision_id="dec-missing-snap",
            proposal_id="prop-missing-snapshot",
            proposal_hash=proposal.compute_hash(),
            disposition="accept",
            reviewer="test",
            timestamp="2026-07-17T12:00:00Z",
            reason="Testing missing snapshot.",
        )

        planner = PromotionPlanner(root_dir)
        result = planner.plan(proposal, decision)

        assert not result.success
        assert any("snapshot" in e.lower() for e in result.errors)

    def test_unbound_proposal_rejected(self):
        root_dir = _setup_test_environment()
        proposal = _load_proposal("sparse-record")
        decision = ReviewDecision(
            decision_id="dec-unbound",
            proposal_id="prop-sparse-pal",
            proposal_hash=proposal.compute_hash(),
            disposition="accept",
            reviewer="test",
            timestamp="2026-07-17T12:00:00Z",
            reason="Testing unbound proposal.",
        )

        planner = PromotionPlanner(root_dir)
        result = planner.plan(proposal, decision)

        assert not result.success
        assert any("binding" in e.lower() for e in result.errors)


# =============================================================================
# 10. Atomic apply tests (with real file mutation)
# =============================================================================


class TestAtomicApply:
    def test_successful_apply(self):
        root_dir = _setup_test_environment()
        canonical_src = os.path.join(CANONICAL_DIR, "nitewing-prestate.md")
        os.makedirs(os.path.join(root_dir, "kb"), exist_ok=True)
        canonical_dst = os.path.join(root_dir, "kb", "canonical-test.md")
        shutil.copy2(canonical_src, canonical_dst)

        proposal = _load_proposal("nitewing-stats")
        proposal.target_canonical_path = "kb/canonical-test.md"
        canonical = _load_frontmatter(canonical_dst)
        canonical_hash = "sha256:" + hashlib.sha256(open(canonical_dst, "rb").read()).hexdigest()

        decision = ReviewDecision(
            decision_id="dec-apply-test",
            proposal_id="prop-nitewing-stats",
            proposal_hash=proposal.compute_hash(),
            disposition="accept",
            reviewer="test",
            timestamp="2026-07-17T12:00:00Z",
            reason="Test apply.",
        )

        planner = PromotionPlanner(root_dir)
        plan_result = planner.plan(proposal, decision, canonical, canonical_hash)
        assert plan_result.success, plan_result.errors

        manifest = plan_result.manifest
        manifest.expected_hashes = {"kb/canonical-test.md": canonical_hash}

        result = apply_manifest(manifest, root_dir, actor="test")
        assert result.success, result.errors
        assert result.before_hash is not None
        assert result.after_hash is not None
        assert result.audit_id is not None
        assert manifest.state == "applied"

    def test_stale_target_rejected_at_apply(self):
        root_dir = _setup_test_environment()
        canonical_src = os.path.join(CANONICAL_DIR, "nitewing-prestate.md")
        os.makedirs(os.path.join(root_dir, "kb"), exist_ok=True)
        canonical_dst = os.path.join(root_dir, "kb", "canonical-test.md")
        shutil.copy2(canonical_src, canonical_dst)

        manifest = PromotionManifest(
            manifest_id="man-stale-apply",
            proposal_id="prop-test",
            decision_id="dec-test",
            exact_ordered_operations=[
                ManifestOperation(field="stats.hp", op="set", value=100, before_value=None),
            ],
            inverse_operations=[
                ManifestOperation(field="stats.hp", op="set", value=None, before_value=100),
            ],
            expected_hashes={"kb/canonical-test.md": "sha256:" + "f" * 64},
            state="planned",
            source_lineage=[],
        )

        result = apply_manifest(manifest, root_dir, actor="test")
        assert not result.success
        assert any("stale" in e.lower() for e in result.errors)

    def test_wrong_manifest_state_rejected(self):
        root_dir = _setup_test_environment()

        manifest = PromotionManifest(
            manifest_id="man-wrong-state",
            proposal_id="prop-test",
            decision_id="dec-test",
            exact_ordered_operations=[
                ManifestOperation(field="stats.hp", op="set", value=100, before_value=None),
            ],
            inverse_operations=[
                ManifestOperation(field="stats.hp", op="set", value=None, before_value=100),
            ],
            expected_hashes={"test.md": "sha256:" + "a" * 64},
            state="applied",
            source_lineage=[],
        )

        result = apply_manifest(manifest, root_dir, actor="test")
        assert not result.success
        assert any("state" in e.lower() for e in result.errors)

    def test_apply_idempotent(self):
        root_dir = _setup_test_environment()
        canonical_src = os.path.join(CANONICAL_DIR, "nitewing-prestate.md")
        os.makedirs(os.path.join(root_dir, "kb"), exist_ok=True)
        canonical_dst = os.path.join(root_dir, "kb", "canonical-idem.md")
        shutil.copy2(canonical_src, canonical_dst)

        proposal = _load_proposal("nitewing-stats")
        proposal.target_canonical_path = "kb/canonical-idem.md"
        canonical = _load_frontmatter(canonical_dst)
        canonical_hash = "sha256:" + hashlib.sha256(open(canonical_dst, "rb").read()).hexdigest()

        decision = ReviewDecision(
            decision_id="dec-idem-test",
            proposal_id="prop-nitewing-stats",
            proposal_hash=proposal.compute_hash(),
            disposition="accept",
            reviewer="test",
            timestamp="2026-07-17T12:00:00Z",
            reason="Test idempotent apply.",
        )

        planner = PromotionPlanner(root_dir)
        plan_result = planner.plan(proposal, decision, canonical, canonical_hash)
        assert plan_result.success, plan_result.errors

        manifest = plan_result.manifest
        manifest.expected_hashes = {"kb/canonical-idem.md": canonical_hash}

        result1 = apply_manifest(manifest, root_dir, actor="test")
        assert result1.success

        manifest.state = "planned"
        manifest.expected_hashes = {"kb/canonical-idem.md": result1.after_hash}
        result2 = apply_manifest(manifest, root_dir, actor="test")
        assert result2.success

        with open(canonical_dst) as f:
            content_after = f.read()
        assert "hp: 100" in content_after


# =============================================================================
# 11. Rollback tests
# =============================================================================


class TestRollback:
    def test_exact_rollback(self):
        root_dir = _setup_test_environment()
        canonical_src = os.path.join(CANONICAL_DIR, "nitewing-prestate.md")
        os.makedirs(os.path.join(root_dir, "kb"), exist_ok=True)
        canonical_dst = os.path.join(root_dir, "kb", "canonical-rollback-test.md")
        shutil.copy2(canonical_src, canonical_dst)

        original_fm = _load_frontmatter(canonical_dst)
        original_hash = "sha256:" + hashlib.sha256(open(canonical_dst, "rb").read()).hexdigest()

        proposal = _load_proposal("nitewing-stats")
        proposal.target_canonical_path = "kb/canonical-rollback-test.md"

        decision = ReviewDecision(
            decision_id="dec-rollback-test",
            proposal_id="prop-nitewing-stats",
            proposal_hash=proposal.compute_hash(),
            disposition="accept",
            reviewer="test",
            timestamp="2026-07-17T12:00:00Z",
            reason="Test rollback.",
        )

        planner = PromotionPlanner(root_dir)
        plan_result = planner.plan(proposal, decision, original_fm, original_hash)
        assert plan_result.success

        manifest = plan_result.manifest
        manifest.expected_hashes = {"kb/canonical-rollback-test.md": original_hash}

        apply_result = apply_manifest(manifest, root_dir, actor="test")
        assert apply_result.success

        rollback_result = rollback_manifest(manifest, root_dir, actor="test")
        assert rollback_result.success, rollback_result.errors

        restored_fm = _load_frontmatter(canonical_dst)
        assert restored_fm.get("stats") == original_fm.get("stats"), (
            f"Stats differ: {restored_fm.get('stats')} != {original_fm.get('stats')}"
        )
        assert restored_fm.get("movement") == original_fm.get("movement"), (
            f"Movement differ: {restored_fm.get('movement')} != {original_fm.get('movement')}"
        )
        assert restored_fm.get("id") == original_fm.get("id")

    def test_rollback_conflict_detected(self):
        root_dir = _setup_test_environment()
        canonical_src = os.path.join(CANONICAL_DIR, "nitewing-prestate.md")
        os.makedirs(os.path.join(root_dir, "kb"), exist_ok=True)
        canonical_dst = os.path.join(root_dir, "kb", "canonical-conflict-test.md")
        shutil.copy2(canonical_src, canonical_dst)

        original_hash = "sha256:" + hashlib.sha256(open(canonical_dst, "rb").read()).hexdigest()

        proposal = _load_proposal("nitewing-stats")
        proposal.target_canonical_path = "kb/canonical-conflict-test.md"
        canonical = _load_frontmatter(canonical_dst)

        decision = ReviewDecision(
            decision_id="dec-conflict-test",
            proposal_id="prop-nitewing-stats",
            proposal_hash=proposal.compute_hash(),
            disposition="accept",
            reviewer="test",
            timestamp="2026-07-17T12:00:00Z",
            reason="Test conflict detection.",
        )

        planner = PromotionPlanner(root_dir)
        plan_result = planner.plan(proposal, decision, canonical, original_hash)
        assert plan_result.success, plan_result.errors

        manifest = plan_result.manifest
        manifest.expected_hashes = {"kb/canonical-conflict-test.md": original_hash}

        apply_result = apply_manifest(manifest, root_dir, actor="test")
        assert apply_result.success

        with open(canonical_dst, "a") as f:
            f.write("\n# Unrelated change\n")

        rollback_result = rollback_manifest(manifest, root_dir, actor="test")
        assert not rollback_result.success
        assert any("conflict" in e.lower() for e in rollback_result.errors)

    def test_wrong_state_for_rollback(self):
        root_dir = _setup_test_environment()
        manifest = PromotionManifest(
            manifest_id="man-no-rollback",
            proposal_id="prop-test",
            decision_id="dec-test",
            exact_ordered_operations=[],
            inverse_operations=[],
            expected_hashes={},
            state="planned",
            source_lineage=[],
        )

        result = rollback_manifest(manifest, root_dir, actor="test")
        assert not result.success


# =============================================================================
# 12. Append-only audit linkage tests
# =============================================================================


class TestAuditLog:
    def test_append_only_audit(self):
        root_dir = _setup_test_environment()

        audit_log = load_audit_log(root_dir)
        assert audit_log is not None

        record1 = AuditRecord(
            audit_id="aud-test-0001",
            action="plan",
            actor="test",
            timestamp="2026-07-17T12:00:00Z",
            proposal_id="prop-test",
            prior_audit_head=audit_log.head_id,
            success=True,
        )
        audit_log = append_audit_record(record1, root_dir, audit_log)
        assert audit_log.head_id == "aud-test-0001"

        record2 = AuditRecord(
            audit_id="aud-test-0002",
            action="apply",
            actor="test",
            timestamp="2026-07-17T12:01:00Z",
            proposal_id="prop-test",
            manifest_id="man-test",
            prior_audit_head=audit_log.head_id,
            success=True,
        )
        audit_log = append_audit_record(record2, root_dir, audit_log)
        assert audit_log.head_id == "aud-test-0002"
        assert len(audit_log.records) == 2

        loaded = load_audit_log(root_dir)
        assert len(loaded.records) == 2
        assert loaded.records[0].prior_audit_head is None
        assert loaded.records[1].prior_audit_head == "aud-test-0001"

    def test_failed_audit_record(self):
        root_dir = _setup_test_environment()
        record = AuditRecord(
            audit_id="aud-test-fail",
            action="apply",
            actor="test",
            timestamp="2026-07-17T12:00:00Z",
            success=False,
            error_details="Snapshot hash mismatch",
        )
        audit_log = append_audit_record(record, root_dir)
        assert audit_log.head_id == "aud-test-fail"
        assert not audit_log.records[-1].success

    def test_audit_history(self):
        root_dir = _setup_test_environment()
        for i in range(5):
            record = AuditRecord(
                audit_id=f"aud-test-hist-{i:04d}",
                action="validate",
                actor="test",
                timestamp="2026-07-17T12:00:00Z",
                success=True,
            )
            append_audit_record(record, root_dir)

        history = get_audit_history(root_dir, max_records=3)
        assert len(history) == 3

    def test_make_audit_id(self):
        root_dir = _setup_test_environment()
        id1 = make_audit_id(root_dir)
        id2 = make_audit_id(root_dir)
        assert id1 != id2
        assert id1.startswith("aud-")
        assert id2.startswith("aud-")


# =============================================================================
# 13. No mutation during dry-run tests
# =============================================================================


class TestDryRunNoMutation:
    def test_dry_run_does_not_mutate(self):
        root_dir = _setup_test_environment()
        canonical_src = os.path.join(CANONICAL_DIR, "nitewing-prestate.md")
        os.makedirs(os.path.join(root_dir, "kb"), exist_ok=True)
        canonical_dst = os.path.join(root_dir, "kb", "canonical-dryrun.md")
        shutil.copy2(canonical_src, canonical_dst)

        original_content = open(canonical_dst).read()
        original_hash = "sha256:" + hashlib.sha256(open(canonical_dst, "rb").read()).hexdigest()

        proposal = _load_proposal("nitewing-stats")
        proposal.target_canonical_path = "kb/canonical-dryrun.md"
        canonical = _load_frontmatter(canonical_dst)

        decision = ReviewDecision(
            decision_id="dec-dryrun-test",
            proposal_id="prop-nitewing-stats",
            proposal_hash=proposal.compute_hash(),
            disposition="accept",
            reviewer="test",
            timestamp="2026-07-17T12:00:00Z",
            reason="Test dry-run.",
        )

        planner = PromotionPlanner(root_dir)
        result = planner.plan(proposal, decision, canonical, original_hash)

        assert result.success, result.errors
        assert open(canonical_dst).read() == original_content


# =============================================================================
# 14. Compute hash utility tests
# =============================================================================


class TestHashUtils:
    def test_compute_hash_deterministic(self):
        obj1 = {"a": 1, "b": 2}
        obj2 = {"b": 2, "a": 1}
        assert compute_hash(obj1) == compute_hash(obj2)

    def test_compute_file_hash(self):
        root_dir = _setup_test_environment()
        snap_path = os.path.join(root_dir, "tests", "fixtures", "promotion", "snapshots", "nitewing-raw.json")
        h = compute_file_hash(snap_path)
        assert h.startswith("sha256:")
        assert len(h) == 64 + 7  # "sha256:" + 64 hex chars


# =============================================================================
# 15. Sparse and edge case records
# =============================================================================


class TestEdgeCases:
    def test_sparse_record(self):
        proposal = _load_proposal("sparse-record")
        errors = validate_proposal(proposal)
        assert errors == []

    def test_uncertain_record(self):
        proposal = _load_proposal("nitewing-uncertain")
        assert len(proposal.uncertainty) > 0

    def test_conflict_candidates(self):
        proposal = _load_proposal("nitewing-conflict")
        assert len(proposal.conflict_candidates) > 0


# =============================================================================
# 16. Schema roundtrip tests
# =============================================================================


class TestSchemaRoundtrip:
    def test_proposal_yaml_roundtrip(self):
        proposal = _load_proposal("nitewing-stats")
        assert proposal.schema_version == PROPOSAL_SCHEMA_VERSION

        d = proposal.to_dict()
        reconstructed = Proposal.from_dict(d)
        assert reconstructed.proposal_id == proposal.proposal_id
        assert reconstructed.target_entity_id == proposal.target_entity_id
        assert len(reconstructed.operations) == len(proposal.operations)

    def test_decision_yaml_roundtrip(self):
        decision = _load_decision("nitewing-accept")
        d = decision.to_dict()
        reconstructed = ReviewDecision.from_dict(d)
        assert reconstructed.decision_id == decision.decision_id
        assert reconstructed.disposition == decision.disposition

    def test_manifest_yaml_roundtrip(self):
        manifest = PromotionManifest(
            manifest_id="man-roundtrip",
            proposal_id="prop-test",
            decision_id="dec-test",
            exact_ordered_operations=[
                ManifestOperation(field="stats.hp", op="set", value=100, before_value=90),
            ],
            inverse_operations=[
                ManifestOperation(field="stats.hp", op="set", value=90, before_value=100),
            ],
            expected_hashes={"file.md": "sha256:" + "a" * 64},
            state="planned",
        )
        d = manifest.to_dict()
        reconstructed = PromotionManifest.from_dict(d)
        assert reconstructed.manifest_id == manifest.manifest_id
        assert len(reconstructed.exact_ordered_operations) == 1

    def test_audit_yaml_roundtrip(self):
        record = AuditRecord(
            audit_id="aud-roundtrip",
            action="apply",
            actor="test",
            timestamp="2026-07-17T12:00:00Z",
            success=True,
        )
        d = record.to_dict()
        reconstructed = AuditRecord.from_dict(d)
        assert reconstructed.audit_id == record.audit_id
        assert reconstructed.success == record.success


# =============================================================================
# 17. Filesystem boundary enforcement tests (Correction 1)
# =============================================================================


class TestPathSafety:
    def test_reject_absolute_path(self):
        """../outside.md contains '..' traversal and must be rejected."""
        with pytest.raises(ValueError, match="traversal"):
            resolve_safe_path("/root", "../outside.md")

    def test_reject_nested_traversal(self):
        with pytest.raises(ValueError, match="traversal"):
            resolve_safe_path("/root", "kb/entities/pals/../../outside.md")

    def test_reject_absolute2(self):
        with pytest.raises(ValueError, match="Absolute"):
            resolve_safe_path("/root", "/etc/passwd")

    def test_accept_valid_path(self):
        result = resolve_safe_path("/root", "kb/entities/pals/nitewing.md")
        assert result == os.path.realpath(os.path.join("/root", "kb/entities/pals/nitewing.md"))

    def test_accept_internal_path(self):
        result = resolve_safe_path("/root", "_internal/promotion/manifests/")
        assert result == os.path.realpath(os.path.join("/root", "_internal/promotion/manifests/"))

    def test_reject_outside_prefix(self):
        with pytest.raises(ValueError, match="not in allowed"):
            resolve_safe_path("/root", "README.md")


# =============================================================================
# 18. Multi-operation failure behavior tests (Correction 2)
# =============================================================================


class TestMultiOpFailure:
    def test_apply_bad_operation_type(self):
        """Applying a manifest with unsupported op type is rejected by validation."""
        root_dir = _setup_test_environment()
        manifest = PromotionManifest(
            manifest_id="man-bad-op",
            proposal_id="prop-test",
            decision_id="dec-test",
            exact_ordered_operations=[
                ManifestOperation(field="stats.hp", op="invalid_op", value=100, before_value=None),
            ],
            inverse_operations=[
                ManifestOperation(field="stats.hp", op="set", value=None, before_value=100),
            ],
            expected_hashes={"test.md": "sha256:" + "a" * 64},
            state="planned",
        )
        result = apply_manifest(manifest, root_dir, actor="test")
        assert not result.success
        assert any("op" in e.lower() for e in result.errors)

    def test_apply_invalid_frontmatter(self):
        """Applying to a file with broken YAML triggers rollback."""
        root_dir = _setup_test_environment()
        os.makedirs(os.path.join(root_dir, "kb"), exist_ok=True)
        bad_file = os.path.join(root_dir, "kb", "bad-frontmatter.md")
        with open(bad_file, "w") as f:
            f.write("---\ninvalid: [yaml: broken\n---\nbody content\n")
        original_content = open(bad_file).read()

        manifest = PromotionManifest(
            manifest_id="man-bad-fm",
            proposal_id="prop-test",
            decision_id="dec-test",
            exact_ordered_operations=[
                ManifestOperation(field="stats.hp", op="set", value=100, before_value=None),
            ],
            inverse_operations=[
                ManifestOperation(field="stats.hp", op="set", value=None, before_value=100),
            ],
            expected_hashes={"kb/bad-frontmatter.md": "sha256:" + hashlib.sha256(original_content.encode()).hexdigest()},
            state="planned",
        )
        result = apply_manifest(manifest, root_dir, actor="test")
        assert not result.success

        # Verify rollback restored original content
        with open(bad_file) as f:
            assert f.read() == original_content

    def test_apply_single_target_only(self):
        """Manifest with 2+ expected_hashes entries is rejected."""
        root_dir = _setup_test_environment()
        manifest = PromotionManifest(
            manifest_id="man-multi-target",
            proposal_id="prop-test",
            decision_id="dec-test",
            exact_ordered_operations=[
                ManifestOperation(field="stats.hp", op="set", value=100, before_value=None),
            ],
            inverse_operations=[
                ManifestOperation(field="stats.hp", op="set", value=None, before_value=100),
            ],
            expected_hashes={
                "kb/file1.md": "sha256:" + "a" * 64,
                "kb/file2.md": "sha256:" + "b" * 64,
            },
            state="planned",
        )
        result = apply_manifest(manifest, root_dir, actor="test")
        assert not result.success
        assert any("exactly one" in e.lower() for e in result.errors)

    def test_verify_file_integrity_valid(self):
        """verify_file_integrity returns True for valid frontmatter."""
        root_dir = _setup_test_environment()
        canonical_src = os.path.join(CANONICAL_DIR, "nitewing-prestate.md")
        ok, msg = verify_file_integrity(canonical_src)
        assert ok, msg

    def test_verify_file_integrity_invalid(self):
        """verify_file_integrity returns False for file missing frontmatter."""
        root_dir = _setup_test_environment()
        no_fm = os.path.join(root_dir, "no-frontmatter.md")
        with open(no_fm, "w") as f:
            f.write("# Just a regular markdown file\n")
        ok, msg = verify_file_integrity(no_fm)
        assert not ok
        assert "does not start with '---'" in msg

    def test_verify_file_integrity_missing_file(self):
        """verify_file_integrity returns False for nonexistent file."""
        ok, msg = verify_file_integrity("/nonexistent/file.md")
        assert not ok
        assert "does not exist" in msg


# =============================================================================
# 19. Dry-run / non-mutation guarantee tests (Correction 3)
# =============================================================================


class TestNonMutationGuarantee:
    def test_plan_does_not_mutate_canonical(self):
        """planner.plan() must not modify any canonical file."""
        root_dir = _setup_test_environment()

        # Use the existing fixture file directly (it's within allowed prefix)
        fixture_path = os.path.join(CANONICAL_DIR, "nitewing-prestate.md")
        os.makedirs(os.path.join(root_dir, "tests", "fixtures", "promotion", "canonical"), exist_ok=True)
        canonical_dst = os.path.join(root_dir, "tests", "fixtures", "promotion", "canonical", "nitewing-prestate.md")
        shutil.copy2(fixture_path, canonical_dst)

        # Take a snapshot of the file hash before planning
        before_hash = hashlib.sha256(open(canonical_dst, "rb").read()).hexdigest()

        proposal = _load_proposal("nitewing-stats")
        proposal.target_canonical_path = "tests/fixtures/promotion/canonical/nitewing-prestate.md"

        decision = _load_decision("nitewing-accept")
        canonical_fm = _load_frontmatter(canonical_dst)

        planner = PromotionPlanner(root_dir)
        result = planner.plan(proposal, decision, canonical_fm)

        assert result.success, result.errors

        # Verify the file hash is unchanged
        after_hash = hashlib.sha256(open(canonical_dst, "rb").read()).hexdigest()
        assert before_hash == after_hash, "plan() mutated the canonical file!"
