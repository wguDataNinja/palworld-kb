"""
Reviewed advice retrieval for the Palworld KB.

Advice is canonically reviewed knowledge distinct from canonical facts.
It includes recommendations, sequencing, comparisons, and heuristics
that cannot be derived from entity records alone.
"""

from __future__ import annotations

import json
import os
from typing import Any

from palworld_kb.paths import get_repository_root


ADVICE_DIR = os.path.join("kb", "advice")


def _load_advice_index() -> dict[str, Any]:
    root = get_repository_root()
    path = os.path.join(root, ADVICE_DIR, "_index.yaml")
    if not os.path.isfile(path):
        return {"advice_files": []}
    import yaml
    with open(path) as f:
        data = yaml.safe_load(f)
    return data if isinstance(data, dict) else {"advice_files": []}


def load_all_advice() -> list[dict[str, Any]]:
    index = _load_advice_index()
    all_records: list[dict[str, Any]] = []
    for entry in index.get("advice_files", []):
        topic_id = entry.get("topic_id", "")
        rel_path = entry.get("path", "")
        if not rel_path:
            continue
        root = get_repository_root()
        full_path = os.path.join(root, ADVICE_DIR, rel_path)
        if not os.path.isfile(full_path):
            continue
        with open(full_path) as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    record = json.loads(line)
                    record["_topic_id"] = topic_id
                    all_records.append(record)
                except json.JSONDecodeError:
                    continue
    return all_records


def get_advice(
    topic_id: str | None = None,
    entity_id: str | None = None,
    advice_type: str | None = None,
    goal: str | None = None,
    game_version: str | None = None,
    reviewed_only: bool = True,
) -> list[dict[str, Any]]:
    all_records = load_all_advice()
    results: list[dict[str, Any]] = []

    for record in all_records:
        if reviewed_only and record.get("review_status") != "reviewed":
            continue
        if topic_id and record.get("topic_id") != topic_id:
            continue
        if advice_type and record.get("advice_type") != advice_type:
            continue
        if goal and goal.lower() not in (record.get("goal") or "").lower():
            continue
        if game_version and record.get("game_version") != game_version:
            continue
        if entity_id:
            resolved = record.get("resolved_entity_ids", []) or []
            if entity_id not in resolved:
                continue
        results.append(record)

    return results
