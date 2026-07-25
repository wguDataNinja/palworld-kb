#!/usr/bin/env python3
"""
Promotion pipeline pilot: exercise the full promotion workflow on real
canonical Pal records.

Creates proposals, decisions, snapshot bindings, runs planner and
applier for a representative set of committed Pal records.

Usage:
    python3 scripts/run_promotion_pilot.py
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import sys
import tempfile
from copy import deepcopy
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import yaml

from palworld_kb.promotion.schemas import (
    Proposal,
    ProposalOperation,
    ProvenanceEntry,
    ReviewDecision,
    PromotionManifest,
    ManifestOperation,
    compute_hash,
)
from palworld_kb.promotion.validator import validate_proposal, validate_decision
from palworld_kb.promotion.snapshot import (
    SnapshotManifest,
    SnapshotBinding,
    save_snapshot_manifest,
    load_snapshot_manifest,
    bind_proposal_to_snapshot,
    compute_file_hash,
)
from palworld_kb.promotion.planner import PromotionPlanner
from palworld_kb.promotion.apply import apply_manifest, rollback_manifest
from palworld_kb.promotion.audit import load_audit_log

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _load_frontmatter(path: str) -> dict | None:
    with open(path) as f:
        content = f.read()
    if not content.startswith("---"):
        return None
    parts = content.split("---", 2)
    if len(parts) < 3:
        return None
    fm = yaml.safe_load(parts[1])
    return fm if isinstance(fm, dict) else None


def _hash_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return "sha256:" + h.hexdigest()


def _make_snapshot(pal_record_path: str, output_path: str) -> str:
    """Create a minimal snapshot from the Pal record's frontmatter."""
    fm = _load_frontmatter(pal_record_path)
    if not fm:
        raise ValueError(f"Cannot load frontmatter from {pal_record_path}")
    slug = os.path.basename(pal_record_path).replace(".md", "")
    snapshot = {
        "slug": slug,
        "canonical_name": fm.get("title", slug),
        "elements": fm.get("elements", []),
        "stats": fm.get("stats", {}),
        "movement": fm.get("movement", {}),
        "work_suitability": fm.get("work_suitability", []),
        "paldeck_number": fm.get("paldeck_number", ""),
        "nocturnal": fm.get("nocturnal", None),
        "source_document": {
            "page_title": slug.replace("-", " ").title(),
            "page_id": 0,
            "revision_id": "0",
            "url": f"https://palworld.wiki.gg/wiki/{slug.replace('-', ' ').title().replace(' ', '_')}",
            "retrieved_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ"),
        },
    }
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w") as f:
        json.dump(snapshot, f, indent=2)
    return compute_file_hash(output_path)


def create_proposal_from_record(
    slug: str,
    root_dir: str,
    snapshot_path: str,
) -> Proposal | None:
    """Create a proposal from a real Pal record's frontmatter."""
    pal_path = os.path.join(root_dir, "kb", "entities", "pals", f"{slug}.md")
    if not os.path.isfile(pal_path):
        print(f"  SKIP {slug}: record not found at {pal_path}")
        return None

    fm = _load_frontmatter(pal_path)
    if not fm:
        print(f"  SKIP {slug}: cannot load frontmatter")
        return None

    source_doc_id = f"doc-wiki-gg-{slug}"
    entity_id = fm.get("id", f"PW-ENT-PAL-{slug}")
    title = fm.get("title", slug.replace("-", " ").title())

    # Build operations from frontmatter fields
    operations = []

    # Stats
    stats = fm.get("stats", {}) or {}
    for stat_key in ["hp", "attack", "defense"]:
        val = stats.get(stat_key)
        if val is not None:
            operations.append(ProposalOperation(
                field=f"stats.{stat_key}",
                op="set",
                value=val,
                provenance=ProvenanceEntry(
                    source_label=stat_key,
                    revision_id="0",
                    source_page=title,
                ),
            ))

    # Movement
    movement = fm.get("movement", {}) or {}
    for move_key in ["walk_speed", "run_speed", "ride_sprint_speed", "stamina"]:
        val = movement.get(move_key)
        if val is not None:
            operations.append(ProposalOperation(
                field=f"movement.{move_key}",
                op="set",
                value=val,
                provenance=ProvenanceEntry(
                    source_label=move_key,
                    revision_id="0",
                    source_page=title,
                ),
            ))

    # Elements
    elements = fm.get("elements", [])
    if elements:
        operations.append(ProposalOperation(
            field="elements",
            op="set",
            value=elements,
            provenance=ProvenanceEntry(
                source_label="elements",
                revision_id="0",
                source_page=title,
            ),
        ))

    # Work suitability
    ws = fm.get("work_suitability", [])
    if ws:
        operations.append(ProposalOperation(
            field="work_suitability",
            op="set",
            value=ws,
            provenance=ProvenanceEntry(
                source_label="work_suitability",
                revision_id="0",
                source_page=title,
            ),
        ))

    # Nocturnal
    nocturnal = fm.get("nocturnal")
    if nocturnal is not None:
        operations.append(ProposalOperation(
            field="nocturnal",
            op="set",
            value=nocturnal,
            provenance=ProvenanceEntry(
                source_label="nocturnal",
                revision_id="0",
                source_page=title,
            ),
        ))

    proposal = Proposal(
        proposal_id=f"prop-pilot-{slug}",
        target_entity_id=entity_id,
        target_canonical_path=f"kb/entities/pals/{slug}.md",
        source_document_id=source_doc_id,
        source_locator=f"https://palworld.wiki.gg/wiki/{title.replace(' ', '_')}",
        source_revision="0",
        retained_snapshot_path=snapshot_path,
        retained_snapshot_hash=compute_file_hash(
            os.path.join(root_dir, snapshot_path)
        ) if os.path.isfile(os.path.join(root_dir, snapshot_path)) else "sha256:" + "0" * 64,
        generator_name="pilot_script",
        generator_version="1.0.0",
        generated_timestamp=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        input_hash=compute_hash({"slug": slug, "source": source_doc_id}),
        game_version=fm.get("game_version", "unknown"),
        operations=operations,
        expected_target_hash=_hash_file(pal_path),
    )

    return proposal


# ── Pilot selection ──────────────────────────────────────────────────────────

PILOT_SLUGS = [
    # Base Pals — simple, first in index, 1 element
    "lamball",
    # Base Pal — dual-element, has gear
    "foxparks",
    # Base Pal — complex work suitability, multiple WS
    "anubis",
    # Legendary — 4 elements, high stats, edge case for WS
    "jetragon",
    # Base Pal — healing, multi-element
    "lyleen",
    # Variant — dual element variant
    "azurobe-cryst",
    # Variant — fire/dragon variant
    "chillet-ignis",
    # Variant — electric variant
    "mossanda-lux",
    # Committed flying mount — already had structured data before bulk
    "nitewing",
    # Committed flying mount — dual-element
    "vanwyrm",
]


def run_pilot():
    root_dir = REPO_ROOT
    temp_dir = tempfile.mkdtemp(prefix="pilot-promotion-")

    results = []

    for slug in PILOT_SLUGS:
        src_path = os.path.join(root_dir, "kb", "entities", "pals", f"{slug}.md")
        if not os.path.isfile(src_path):
            results.append({"slug": slug, "status": "NOT_FOUND", "detail": "record missing"})
            continue

        pal_path = os.path.join(temp_dir, "kb", "entities", "pals", f"{slug}.md")
        os.makedirs(os.path.dirname(pal_path), exist_ok=True)
        shutil.copy2(src_path, pal_path)

        snap_dir = os.path.join(temp_dir, "_internal", "promotion", "snapshots")
        os.makedirs(snap_dir, exist_ok=True)
        snap_path = os.path.join("_internal", "promotion", "snapshots", f"{slug}.json")
        snap_full = os.path.join(temp_dir, snap_path)

        # Create snapshot
        _make_snapshot(pal_path, snap_full)

        # Create proposal
        proposal = create_proposal_from_record(slug, temp_dir, snap_path)
        if proposal is None:
            results.append({"slug": slug, "status": "PROPOSAL_FAILED", "detail": "could not create"})
            continue

        prop_errors = validate_proposal(proposal)
        if prop_errors:
            results.append({
                "slug": slug, "status": "INVALID_PROPOSAL", "detail": "; ".join(prop_errors)
            })
            continue

        # Save proposal
        prop_dir = os.path.join(temp_dir, "_internal", "promotion", "proposals")
        os.makedirs(prop_dir, exist_ok=True)
        prop_path = os.path.join(prop_dir, f"{proposal.proposal_id}.yaml")
        proposal.to_yaml_file(prop_path)

        # Create decision
        decision = ReviewDecision(
            decision_id=f"dec-pilot-{slug}",
            proposal_id=proposal.proposal_id,
            proposal_hash=proposal.compute_hash(),
            disposition="accept",
            reviewer="pilot-script",
            timestamp=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            reason=f"Pilot promotion for {slug}: verifying pipeline on real record data.",
        )

        dec_errors = validate_decision(decision)
        if dec_errors:
            results.append({
                "slug": slug, "status": "INVALID_DECISION", "detail": "; ".join(dec_errors)
            })
            continue

        # Bind proposal to snapshot
        try:
            binding, snap_manifest = bind_proposal_to_snapshot(
                proposal.proposal_id,
                proposal.source_document_id,
                snap_path,
                temp_dir,
            )
            save_snapshot_manifest(snap_manifest, temp_dir)
        except (FileNotFoundError, ValueError) as e:
            results.append({"slug": slug, "status": "BIND_FAILED", "detail": str(e)})
            continue

        # Plan
        canonical_fm = _load_frontmatter(pal_path)
        canonical_hash = _hash_file(pal_path)
        planner = PromotionPlanner(temp_dir)
        plan_result = planner.plan(proposal, decision, canonical_fm, canonical_hash)

        if not plan_result.success:
            results.append({
                "slug": slug, "status": "PLAN_FAILED",
                "detail": "; ".join(plan_result.errors + plan_result.warnings),
            })
            continue

        manifest = plan_result.manifest
        manifest.expected_hashes[proposal.target_canonical_path] = canonical_hash

        # Apply
        apply_result = apply_manifest(manifest, temp_dir, actor="pilot-script")

        if not apply_result.success:
            results.append({
                "slug": slug, "status": "APPLY_FAILED",
                "detail": "; ".join(apply_result.errors),
            })
            continue

        # Verify file integrity after apply
        current_hash = _hash_file(pal_path)
        if current_hash != apply_result.after_hash:
            results.append({
                "slug": slug, "status": "INTEGRITY_FAILURE",
                "detail": f"hash mismatch: expected {apply_result.after_hash}, got {current_hash}",
            })
            continue

        # Rollback
        rollback_result = rollback_manifest(manifest, temp_dir, actor="pilot-script")

        if not rollback_result.success:
            results.append({
                "slug": slug, "status": "ROLLBACK_FAILED",
                "detail": "; ".join(rollback_result.errors),
            })
            continue

        # Verify rollback restored original
        restored_fm = _load_frontmatter(pal_path)
        if restored_fm != canonical_fm:
            results.append({
                "slug": slug, "status": "ROLLBACK_INTEGRITY_FAILURE",
                "detail": "frontmatter content differs after rollback",
            })
            continue

        results.append({
            "slug": slug,
            "status": "SUCCESS",
            "detail": (
                f"ops={len(manifest.exact_ordered_operations)}, "
                f"plan={plan_result.success}, "
                f"apply={apply_result.success}, "
                f"rollback={rollback_result.success}"
            ),
        })

    # Print results table
    print(f"\n{'PROMOTION PILOT RESULTS':^72}")
    print("=" * 72)
    print(f"{'Slug':<22} {'Status':<25} {'Detail':<30}")
    print("-" * 72)
    successes = 0
    for r in results:
        status_sym = "✅" if r["status"] == "SUCCESS" else "❌"
        print(f"{r['slug']:<22} {status_sym} {r['status']:<22} {r['detail'][:30]}")
        if r["status"] == "SUCCESS":
            successes += 1
    print("=" * 72)
    print(f"Results: {successes}/{len(results)} successful")
    print(f"Temp dir: {temp_dir}")

    # Cleanup
    shutil.rmtree(temp_dir, ignore_errors=True)

    return 0 if successes == len(results) else 1


if __name__ == "__main__":
    sys.exit(run_pilot())
