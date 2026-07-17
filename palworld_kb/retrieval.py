"""
Deterministic retrieval and eligibility layer for the Palworld KB.

Returns structured canonical values and player-state predicates without
parsing Markdown prose. Player-dependent predicates return true, false,
or unknown.
"""

from __future__ import annotations

import os
from typing import Any

from palworld_kb.paths import get_repository_root
from palworld_kb.records import load_entity_index, load_entity_record, load_document_record
from palworld_kb.errors import InvalidInput


def get_movement(entity_id: str) -> dict[str, int] | None:
    record = load_entity_record(entity_id)
    if record is None:
        return None
    return record.get("movement")


def get_stats(entity_id: str) -> dict[str, int] | None:
    record = load_entity_record(entity_id)
    if record is None:
        return None
    return record.get("stats")


def get_work_suitability(entity_id: str) -> list[dict[str, Any]] | None:
    record = load_entity_record(entity_id)
    if record is None:
        return None
    return record.get("work_suitability")


def get_mount_info(entity_id: str) -> dict[str, Any] | None:
    record = load_entity_record(entity_id)
    if record is None:
        return None
    return record.get("mount")


def get_technology(entity_id: str) -> dict[str, Any] | None:
    record = load_entity_record(entity_id)
    if record is None:
        return None
    return record.get("technology")


def get_crafting(entity_id: str) -> dict[str, Any] | None:
    record = load_entity_record(entity_id)
    if record is None:
        return None
    return record.get("crafting")


def get_active_skills(entity_id: str) -> list[dict[str, Any]] | None:
    record = load_entity_record(entity_id)
    if record is None:
        return None
    return record.get("active_skills")


def get_drops(entity_id: str) -> dict[str, list[dict[str, Any]]] | None:
    record = load_entity_record(entity_id)
    if record is None:
        return None
    return record.get("drops")


def check_level_eligibility(entity_id: str, player_level: int) -> dict[str, Any]:
    mount = get_mount_info(entity_id)
    if not mount:
        return {"eligible": False, "reason": "Entity is not a rideable mount"}

    saddle_id = mount.get("required_item_id")
    if not saddle_id:
        return {"eligible": False, "reason": "No required saddle or gear specified"}

    saddle_record = load_entity_record(saddle_id)
    if not saddle_record:
        return {"eligible": False, "reason": f"Saddle entity not found: {saddle_id}"}

    tech = saddle_record.get("technology", {})
    required_level = tech.get("unlock_level")
    if required_level is None:
        return {"eligible": False, "reason": "Saddle unlock level is not set"}

    meets_level = player_level >= required_level
    return {
        "eligible": meets_level,
        "player_level": player_level,
        "required_level": required_level,
        "saddle_id": saddle_id,
        "meets_level_prerequisite": meets_level,
        "technology_unlocked": "unknown",
        "saddle_crafted": "unknown",
        "pal_acquired": "unknown",
        "mount_usable": "unknown",
    }


def get_mount_usability(entity_id: str, player_level: int | None = None) -> dict[str, Any]:
    mount = get_mount_info(entity_id)
    if not mount:
        return {"usable": False, "reason": "Entity is not a rideable mount"}

    saddle_id = mount.get("required_item_id")
    if not saddle_id:
        return {"usable": False, "reason": "No required saddle or gear specified"}

    if not mount.get("rideable"):
        return {"usable": False, "reason": "Pal is marked as not rideable"}

    predicates = {
        "pal_is_rideable": True,
        "pal_acquired": "unknown",
    }

    saddle_record = load_entity_record(saddle_id)
    if not saddle_record:
        predicates["saddle_entity_found"] = False
        predicates["mount_usable"] = False
        return predicates

    predicates["saddle_entity_found"] = True

    tech = saddle_record.get("technology", {})
    required_level = tech.get("unlock_level")
    predicates["required_level"] = required_level

    if player_level is not None and required_level is not None:
        predicates["meets_level_prerequisite"] = player_level >= required_level
    elif player_level is None or required_level is None:
        predicates["meets_level_prerequisite"] = "unknown"

    predicates["technology_unlocked"] = "unknown"
    predicates["saddle_crafted"] = "unknown"
    predicates["mount_usable"] = "unknown"

    return predicates


def get_technology_index() -> list[dict[str, Any]]:
    root = get_repository_root()
    path = os.path.join(root, "generated", "indexes", "technology-unlocks.yaml")
    if not os.path.isfile(path):
        return []
    import yaml
    with open(path) as f:
        data = yaml.safe_load(f)
    levels = data.get("unlock_levels", []) if isinstance(data, dict) else []
    return levels


def get_unlocks_at_level(player_level: int) -> list[dict[str, Any]]:
    index = get_technology_index()
    results = []
    for entry in index:
        level = entry.get("level")
        if level is not None and player_level >= level:
            for unlock in entry.get("unlocks", []):
                results.append({
                    "level": level,
                    "entity_id": unlock.get("entity_id"),
                    "entity_title": unlock.get("entity_title"),
                    "type": unlock.get("type"),
                })
    return results


_FLYING_MOUNTS = [
    ("PW-ENT-PAL-nitewing", "Nitewing", "PW-ENT-ITEM-nitewing-saddle"),
    ("PW-ENT-PAL-vanwyrm", "Vanwyrm", "PW-ENT-ITEM-vanwyrm-saddle"),
    ("PW-ENT-PAL-beakon", "Beakon", "PW-ENT-ITEM-beakon-saddle"),
    ("PW-ENT-PAL-ragnahawk", "Ragnahawk", "PW-ENT-ITEM-ragnahawk-saddle"),
]


def _get_mount_summary(pal_id: str, name: str, saddle_id: str, player_level: int) -> dict[str, Any]:
    mount = get_mount_info(pal_id)
    movement = get_movement(pal_id)
    saddle_record = load_entity_record(saddle_id)
    tech = saddle_record.get("technology", {}) if saddle_record else {}
    unlock_level = tech.get("unlock_level")
    meets = False
    if player_level is not None and unlock_level is not None:
        meets = player_level >= unlock_level
    return {
        "pal_id": pal_id,
        "pal_name": name,
        "required_saddle_id": saddle_id,
        "unlock_level": unlock_level,
        "ride_sprint_speed": movement.get("ride_sprint_speed") if movement else None,
        "level_prerequisite_met": meets,
        "mount_usable": "unknown",
        "provenance": {
            "unlock_level_source": "doc-wiki-gg-" + name.lower().replace(" ", "-") + "-saddle",
            "movement_source": "doc-wiki-gg-" + name.lower(),
        },
    }


def answer_flying_mount_question(player_level: int, question_mode: str = "available") -> dict[str, Any]:
    mode = question_mode
    summaries = [_get_mount_summary(pid, nm, sid, player_level) for pid, nm, sid in _FLYING_MOUNTS]

    eligible = [s for s in summaries if s["level_prerequisite_met"]]
    not_yet = [s for s in summaries if not s["level_prerequisite_met"]]

    facts = []
    facts.append(f"At Level {player_level}, {len(eligible)} of {len(summaries)} normalized flying mounts meet the saddle-level prerequisite.")

    if eligible:
        fastest = max(eligible, key=lambda s: s["ride_sprint_speed"] or 0)
        facts.append(f"Fastest qualifying mount by base ride-sprint speed: {fastest['pal_name']} ({fastest['ride_sprint_speed']}).")

    if not_yet:
        next_unlock = min(not_yet, key=lambda s: s["unlock_level"] or 999)
        facts.append(f"Next unlock at current level: {next_unlock['pal_name']} at Level {next_unlock['unlock_level']}.")

    from palworld_kb.advice import get_advice
    advice_records = get_advice(topic_id="PW-TOP-flying-mounts", reviewed_only=True)

    result = {
        "facts": facts,
        "computed": {
            "qualifying_mounts": [s["pal_name"] for s in eligible],
            "fastest_qualifying": max(eligible, key=lambda s: s["ride_sprint_speed"] or 0)["pal_name"] if eligible else None,
            "fastest_speed": max(s["ride_sprint_speed"] for s in eligible) if eligible else None,
            "metric_used": "base ride-sprint speed",
            "metric_note": "This metric ignores stamina-adjusted travel time, passives, condensation, combat utility, and acquisition difficulty.",
        },
        "eligible_mounts": eligible,
        "next_unlock": min(not_yet, key=lambda s: s["unlock_level"] or 999) if not_yet else None,
        "advice": advice_records,
        "unknowns": ["whether the Pal is acquired", "whether the saddle technology is unlocked", "whether the saddle is crafted"],
        "citations": [{"source_document_id": s["provenance"]["unlock_level_source"], "field": "unlock_level"} for s in summaries if s["unlock_level"]],
    }

    return result
    index = get_technology_index()
    results = []
    for entry in index:
        level = entry.get("level")
        if level is not None and player_level >= level:
            for unlock in entry.get("unlocks", []):
                results.append({
                    "level": level,
                    "entity_id": unlock.get("entity_id"),
                    "entity_title": unlock.get("entity_title"),
                    "type": unlock.get("type"),
                })
    return results
