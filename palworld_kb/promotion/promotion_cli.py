from __future__ import annotations

import argparse
import json
import os
import sys

import yaml

from palworld_kb.paths import get_repository_root
from palworld_kb.promotion.schemas import (
    Proposal,
    ReviewDecision,
    PromotionManifest,
    compute_hash,
    _utcnow,
)
from palworld_kb.promotion.path_safety import resolve_safe_path
from palworld_kb.promotion.validator import (
    validate_proposal,
    validate_decision,
    validate_manifest,
    validate_audit_record,
)
from palworld_kb.promotion.snapshot import (
    load_snapshot_manifest,
    verify_snapshot_hash,
    bind_proposal_to_snapshot,
    compute_file_hash,
    check_proposal_promotable,
)
from palworld_kb.promotion.planner import PromotionPlanner
from palworld_kb.promotion.diff import generate_diff_text
from palworld_kb.promotion.apply import apply_manifest, rollback_manifest
from palworld_kb.promotion.audit import (
    load_audit_log,
    get_audit_history,
    make_audit_id,
    append_audit_record,
    AuditRecord,
)


def _get_root() -> str:
    try:
        return get_repository_root()
    except RuntimeError:
        return os.getcwd()


def cmd_proposal_validate(args):
    root = _get_root()
    errors_found = 0

    for path in args.proposal_paths:
        try:
            proposal = Proposal.from_yaml_file(path)
        except Exception as e:
            print(f"FAIL {path}: could not load ({e})")
            errors_found += 1
            continue

        errors = validate_proposal(proposal)
        if errors:
            print(f"FAIL {proposal.proposal_id} ({path}):")
            for err in errors:
                print(f"  - {err}")
            errors_found += 1
        else:
            print(f"PASS {proposal.proposal_id} ({path})")

    return 1 if errors_found else 0


def cmd_proposal_diff(args):
    root = _get_root()
    try:
        proposal = Proposal.from_yaml_file(args.proposal)
    except Exception as e:
        print(f"Error loading proposal: {e}", file=sys.stderr)
        return 1

    decision_path = args.decision or _find_decision(proposal.proposal_id, root)
    if not decision_path:
        print(f"No decision found for proposal {proposal.proposal_id}", file=sys.stderr)
        return 1

    try:
        decision = ReviewDecision.from_yaml_file(decision_path)
    except Exception as e:
        print(f"Error loading decision: {e}", file=sys.stderr)
        return 1

    current_canonical = None
    current_hash = None
    try:
        safe_path = resolve_safe_path(root, proposal.target_canonical_path)
        if os.path.isfile(safe_path):
            current_canonical = _load_frontmatter(safe_path) or {}
            if args.verify_hash:
                current_hash = _hash_file(safe_path)
    except (ValueError, FileNotFoundError):
        pass

    planner = PromotionPlanner(root)
    result = planner.plan(proposal, decision, current_canonical, current_hash)

    if not result.success:
        print("Planning failed:")
        for err in result.errors:
            print(f"  ERROR: {err}")
        for w in result.warnings:
            print(f"  WARNING: {w}")
        return 1

    print(result.diff_text)
    print(f"\nManifest ID: {result.manifest.manifest_id}")
    print(f"Operations: {len(result.manifest.exact_ordered_operations)}")
    print(f"Inverse operations: {len(result.manifest.inverse_operations)}")
    print("Dry-run only — no files changed.")

    if args.output_manifest:
        manifest_dir = os.path.dirname(args.output_manifest)
        if manifest_dir:
            os.makedirs(manifest_dir, exist_ok=True)
        result.manifest.to_yaml_file(args.output_manifest)
        print(f"\nManifest written to {args.output_manifest}")

    return 0


def cmd_promotion_plan(args):
    root = _get_root()
    try:
        proposal = Proposal.from_yaml_file(args.proposal)
    except Exception as e:
        print(f"Error loading proposal: {e}", file=sys.stderr)
        return 1

    decision_path = args.decision or _find_decision(proposal.proposal_id, root)
    if not decision_path:
        print(f"No decision found for proposal {proposal.proposal_id}", file=sys.stderr)
        return 1

    try:
        decision = ReviewDecision.from_yaml_file(decision_path)
    except Exception as e:
        print(f"Error loading decision: {e}", file=sys.stderr)
        return 1

    current_canonical = {}
    current_hash = None
    try:
        safe_path = resolve_safe_path(root, proposal.target_canonical_path)
        if os.path.isfile(safe_path):
            current_canonical = _load_frontmatter(safe_path) or {}
            current_hash = _hash_file(safe_path)
    except (ValueError, FileNotFoundError):
        pass

    planner = PromotionPlanner(root)
    result = planner.plan(proposal, decision, current_canonical, current_hash)

    if not result.success:
        print("Planning failed:")
        for err in result.errors:
            print(f"  ERROR: {err}")
        for w in result.warnings:
            print(f"  WARNING: {w}")
        return 1

    print(result.diff_text)
    print(f"\nManifest ID: {result.manifest.manifest_id}")
    print(f"Operations: {len(result.manifest.exact_ordered_operations)}")
    print(f"Inverse operations: {len(result.manifest.inverse_operations)}")

    output_dir = args.output_dir
    if output_dir:
        try:
            output_dir = resolve_safe_path(root, output_dir)
        except ValueError as e:
            print(f"Invalid output directory: {e}", file=sys.stderr)
            return 1
    else:
        try:
            output_dir = resolve_safe_path(root, "_internal/promotion/manifests/")
        except ValueError:
            output_dir = os.path.join(root, "_internal", "promotion", "manifests")
    os.makedirs(output_dir, exist_ok=True)
    manifest_path = os.path.join(output_dir, f"{result.manifest.manifest_id}.yaml")
    result.manifest.to_yaml_file(manifest_path)
    print(f"\nManifest written to {manifest_path}")

    return 0


def cmd_promotion_apply(args):
    root = _get_root()

    manifest_path = args.manifest
    try:
        manifest = PromotionManifest.from_yaml_file(manifest_path)
    except Exception as e:
        print(f"Error loading manifest: {e}", file=sys.stderr)
        return 1

    result = apply_manifest(manifest, root, actor=args.actor)

    if result.success:
        print(f"Applied manifest {result.manifest_id}")
        print(f"Before hash: {result.before_hash}")
        print(f"After hash: {result.after_hash}")
        print(f"Audit ID: {result.audit_id}")

        manifest.to_yaml_file(manifest_path)
    else:
        print("Apply failed:")
        for err in result.errors:
            print(f"  ERROR: {err}")
        return 1

    return 0


def cmd_promotion_rollback(args):
    root = _get_root()

    manifest_path = args.manifest
    try:
        manifest = PromotionManifest.from_yaml_file(manifest_path)
    except Exception as e:
        print(f"Error loading manifest: {e}", file=sys.stderr)
        return 1

    result = rollback_manifest(manifest, root, actor=args.actor)

    if result.success:
        print(f"Rolled back manifest {result.manifest_id}")
        print(f"Before hash: {result.before_hash}")
        print(f"After hash: {result.after_hash}")
        print(f"Audit ID: {result.audit_id}")

        manifest.to_yaml_file(manifest_path)
    else:
        print("Rollback failed:")
        for err in result.errors:
            print(f"  ERROR: {err}")
        return 1

    return 0


def cmd_promotion_history(args):
    root = _get_root()
    records = get_audit_history(root, max_records=args.limit)

    if not records:
        print("No audit records found.")
        return 0

    print(f"{'AUDIT ID':<24} {'ACTION':<10} {'ACTOR':<12} {'TIMESTAMP':<22} {'SUCCESS':<8} {'MANIFEST':<24}")
    print("-" * 100)
    for r in records:
        success_str = "OK" if r.success else "FAIL"
        print(f"{r.audit_id:<24} {r.action:<10} {r.actor:<12} {r.timestamp:<22} {success_str:<8} {r.manifest_id or '':<24}")
        if args.verbose and r.error_details:
            print(f"  Error: {r.error_details}")

    return 0


def cmd_snapshot_verify(args):
    root = _get_root()
    snap_manifest = load_snapshot_manifest(root)

    target_proposals = args.proposal_ids
    if not target_proposals:
        target_proposals = [b.proposal_id for b in snap_manifest.bindings]

    if not target_proposals:
        print("No snapshot bindings found.")
        return 0

    errors_found = 0
    for pid in target_proposals:
        binding = snap_manifest.get_binding(pid)
        if binding is None:
            print(f"MISSING BINDING {pid}: no snapshot binding in manifest")
            errors_found += 1
            continue

        ok, msg = verify_snapshot_hash(binding, root)
        if ok:
            print(f"PASS {pid}: hash matches ({binding.snapshot_hash})")
        else:
            print(f"FAIL {pid}: {msg}")
            errors_found += 1

    return 1 if errors_found else 0


def cmd_snapshot_bind(args):
    root = _get_root()
    try:
        binding, manifest = bind_proposal_to_snapshot(
            args.proposal_id,
            args.source_document_id,
            args.snapshot_path,
            root,
        )
    except FileNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1

    from palworld_kb.promotion.snapshot import save_snapshot_manifest
    save_snapshot_manifest(manifest, root)

    print(f"Bound {args.proposal_id} → {args.snapshot_path}")
    print(f"Hash: {binding.snapshot_hash}")
    print(f"Policy: {binding.snapshot_policy}")
    return 0


def _find_decision(proposal_id: str, root: str) -> Optional[str]:
    decisions_dir = os.path.join(root, "_internal", "promotion", "decisions")
    if not os.path.isdir(decisions_dir):
        return None
    for fname in os.listdir(decisions_dir):
        if fname.endswith(".yaml"):
            try:
                with open(os.path.join(decisions_dir, fname)) as f:
                    data = yaml.safe_load(f)
                if data and data.get("proposal_id") == proposal_id:
                    return os.path.join(decisions_dir, fname)
            except Exception:
                continue
    return None


def _load_frontmatter(path: str) -> Optional[dict]:
    if not os.path.isfile(path):
        return None
    with open(path) as f:
        content = f.read()
    if not content.startswith("---"):
        return None
    parts = content.split("---", 2)
    if len(parts) < 3:
        return None
    return yaml.safe_load(parts[1])


def _hash_file(path: str) -> str:
    import hashlib
    if not os.path.isfile(path):
        return None
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return "sha256:" + h.hexdigest()


def main():
    parser = argparse.ArgumentParser(prog="palworld-kb promotion", description="Promotion workflow commands")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # proposal validate
    pv = subparsers.add_parser("proposal-validate", help="Validate proposal files")
    pv.add_argument("proposal_paths", nargs="+", help="Paths to proposal YAML files")
    pv.set_defaults(func=cmd_proposal_validate)

    # proposal diff (dry-run plan)
    pd = subparsers.add_parser("proposal-diff", help="Show field-level diff for a proposal + decision")
    pd.add_argument("proposal", help="Path to proposal YAML file")
    pd.add_argument("--decision", "-d", help="Path to decision YAML file (auto-discovered if omitted)")
    pd.add_argument("--verify-hash", action="store_true", help="Verify canonical target hash")
    pd.add_argument("--output-manifest", "-o", help="Write manifest to this path")
    pd.set_defaults(func=cmd_proposal_diff)

    # promotion plan
    pp = subparsers.add_parser("plan", help="Plan a promotion (validate + produce manifest)")
    pp.add_argument("proposal", help="Path to proposal YAML file")
    pp.add_argument("--decision", "-d", help="Path to decision YAML file (auto-discovered if omitted)")
    pp.add_argument("--output-dir", help="Directory for manifest output")
    pp.set_defaults(func=cmd_promotion_plan)

    # promotion apply
    pa = subparsers.add_parser("apply", help="Apply a planned promotion manifest")
    pa.add_argument("manifest", help="Path to manifest YAML file")
    pa.add_argument("--actor", default="operator", help="Actor identifier")
    pa.set_defaults(func=cmd_promotion_apply)

    # promotion rollback
    pr = subparsers.add_parser("rollback", help="Roll back an applied promotion manifest")
    pr.add_argument("manifest", help="Path to manifest YAML file")
    pr.add_argument("--actor", default="operator", help="Actor identifier")
    pr.set_defaults(func=cmd_promotion_rollback)

    # promotion history
    ph = subparsers.add_parser("history", help="Show promotion audit history")
    ph.add_argument("--limit", type=int, default=50, help="Max records to show")
    ph.add_argument("--verbose", "-v", action="store_true", help="Show error details")
    ph.set_defaults(func=cmd_promotion_history)

    # snapshot verify
    sv = subparsers.add_parser("snapshot-verify", help="Verify snapshot hashes in retention manifest")
    sv.add_argument("proposal_ids", nargs="*", help="Proposal IDs to check (all if omitted)")
    sv.set_defaults(func=cmd_snapshot_verify)

    # snapshot bind
    sb = subparsers.add_parser("snapshot-bind", help="Bind a proposal to a retained snapshot")
    sb.add_argument("proposal_id", help="Proposal ID")
    sb.add_argument("source_document_id", help="Source document ID")
    sb.add_argument("snapshot_path", help="Relative path to snapshot file")
    sb.set_defaults(func=cmd_snapshot_bind)

    # validate decision
    vd = subparsers.add_parser("validate-decision", help="Validate a review decision file")
    vd.add_argument("decision_paths", nargs="+", help="Paths to decision YAML files")
    vd.set_defaults(func=_cmd_validate_decision)

    args = parser.parse_args()
    try:
        sys.exit(args.func(args))
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)


def _cmd_validate_decision(args):
    errors_found = 0
    for path in args.decision_paths:
        try:
            decision = ReviewDecision.from_yaml_file(path)
        except Exception as e:
            print(f"FAIL {path}: could not load ({e})")
            errors_found += 1
            continue

        errors = validate_decision(decision)
        if errors:
            print(f"FAIL {decision.decision_id} ({path}):")
            for err in errors:
                print(f"  - {err}")
            errors_found += 1
        else:
            print(f"PASS {decision.decision_id} ({path})")

    return 1 if errors_found else 0


if __name__ == "__main__":
    main()
