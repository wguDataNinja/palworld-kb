#!/usr/bin/env python3
"""
Deterministic technology-index generator.

Scans all canonical entity records through the index-driven resolver,
finds entities with technology.unlock_level fields, and outputs a derived
index containing only retrieval pointers.

Regenerate:
    uv run python scripts/generate_technology_index.py

Output:
    generated/indexes/technology-unlocks.yaml
"""

from __future__ import annotations

import json
import os
import sys
from typing import Any

import yaml


REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO_ROOT)

from palworld_kb.records import load_all_entity_indexes, resolve_entity_path
from palworld_kb.frontmatter import parse_frontmatter


def collect_unlocks() -> list[dict[str, Any]]:
    index = load_all_entity_indexes()
    level_map: dict[int, list[dict[str, Any]]] = {}

    for entry in index:
        eid = entry.get("id", "")
        path = entry.get("path")
        if not path:
            continue
        full_path = resolve_entity_path(eid)
        if not full_path or not os.path.isfile(full_path):
            continue
        fm, _, err = parse_frontmatter(full_path)
        if err or fm is None:
            continue
        tech = fm.get("technology")
        if not isinstance(tech, dict):
            continue
        unlock_level = tech.get("unlock_level")
        if unlock_level is None:
            continue

        pal_id = fm.get("pal_id", "")
        unlock_entry = {
            "entity_id": eid,
            "entity_title": fm.get("title", eid),
            "field_path": "technology.unlock_level",
            "type": fm.get("item_category", "unknown"),
        }
        if pal_id:
            unlock_entry["pal_id"] = pal_id

        level_map.setdefault(int(unlock_level), []).append(unlock_entry)

    result = []
    for level in sorted(level_map.keys()):
        unlocks = level_map[level]
        unlocks.sort(key=lambda u: u["entity_id"])
        result.append({"level": level, "unlocks": unlocks})
    return result


def main() -> int:
    output_dir = os.path.join(REPO_ROOT, "generated", "indexes")
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "technology-unlocks.yaml")

    unlocks = collect_unlocks()
    payload = {
        "_generated": True,
        "_generator": "scripts/generate_technology_index.py",
        "_note": "Derived index. Contains retrieval pointers only, not duplicated factual values. Regenerate by running this script.",
        "unlock_levels": unlocks,
    }

    with open(output_path, "w") as f:
        yaml.dump(payload, f, default_flow_style=False, sort_keys=True)
    print(f"Generated: {output_path}")
    print(f"  Levels: {len(unlocks)}")
    total = sum(len(u["unlocks"]) for u in unlocks)
    print(f"  Entries: {total}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
