"""
Normalizes wiki.gg source-shaped fields into canonical Pal entity proposals.

Maps source labels to canonical field names, applies type coercion,
and preserves evidence provenance per field.
"""

from __future__ import annotations

from typing import Any


PAL_MOVEMENT_FIELDS = {"walk_speed", "run_speed", "ride_sprint_speed", "stamina"}
PAL_STAT_FIELDS = {"hp", "attack", "defense"}
ALLOWED_ELEMENTS = {"Neutral", "Fire", "Water", "Electric", "Grass", "Ice", "Ground", "Dark", "Dragon"}


def normalize_pal_source(
    source_fields: dict[str, Any],
    source_metadata: dict[str, Any],
) -> dict[str, Any]:
    evidence: dict[str, dict[str, Any]] = {}
    parse_warnings: list[str] = []
    unmapped: list[str] = []

    fields: dict[str, Any] = {}

    for src_key, value in source_fields.items():
        evidence_entry = {
            "source_page": source_metadata.get("page_title", ""),
            "revision_id": source_metadata.get("revision_id", 0),
            "source_label": src_key,
            "raw_value": value,
        }

        if src_key in ("paldeck_number",):
            if isinstance(value, str) and value.isdigit():
                fields["paldeck_number"] = value
            else:
                parse_warnings.append(f"paldeck_number non-numeric: {value}")
            evidence[src_key] = evidence_entry
            continue

        if src_key in PAL_STAT_FIELDS:
            if isinstance(value, int) and value >= 0:
                fields.setdefault("stats", {})[src_key] = value
            else:
                parse_warnings.append(f"Invalid stat {src_key}: {value}")
            evidence[src_key] = evidence_entry
            continue

        if src_key in PAL_MOVEMENT_FIELDS:
            if isinstance(value, int) and value >= 0:
                fields.setdefault("movement", {})[src_key] = value
            else:
                parse_warnings.append(f"Invalid movement {src_key}: {value}")
            evidence[src_key] = evidence_entry
            continue

        if src_key == "elements":
            valid = [e for e in value if e in ALLOWED_ELEMENTS]
            if valid:
                fields["elements"] = valid
            if len(valid) != len(value):
                parse_warnings.append(f"Unknown elements filtered: {set(value) - set(valid)}")
            evidence[src_key] = evidence_entry
            continue

        if src_key == "work_suitability":
            if isinstance(value, list):
                cleaned = [ws for ws in value if isinstance(ws, dict) and "type" in ws and "level" in ws]
                if cleaned:
                    fields["work_suitability"] = cleaned
                if len(cleaned) != len(value):
                    parse_warnings.append(f"Some work suitability entries malformed")
            evidence[src_key] = evidence_entry
            continue

        if src_key in ("partner_skill_name", "partner_skill_description"):
            evidence[src_key] = evidence_entry
            continue

        if src_key in ("hunger", "nocturnal", "size", "sell_price", "required_gear"):
            evidence[src_key] = evidence_entry
            continue

        unmapped.append(src_key)

    ps_name = source_fields.get("partner_skill_name")
    ps_desc = source_fields.get("partner_skill_description")
    req_gear = source_fields.get("required_gear")
    if ps_name or ps_desc or req_gear:
        ps = {}
        if ps_name:
            ps["name"] = ps_name
        if ps_desc:
            ps["description"] = ps_desc
        if req_gear:
            ps["required_gear"] = req_gear
        fields["partner_skill"] = ps
    if req_gear:
        fields["required_gear"] = req_gear

    return {
        "normalized_fields": fields,
        "evidence": evidence,
        "parse_warnings": parse_warnings,
        "unmapped_source_fields": unmapped,
    }


def build_proposal(
    entity_id: str,
    canonical_name: str,
    normalized_fields: dict[str, Any],
    source_metadata: dict[str, Any],
    evidence: dict[str, Any],
    parse_warnings: list[str],
    unmapped_source_fields: list[str],
) -> dict[str, Any]:
    return {
        "entity_id": entity_id,
        "canonical_name": canonical_name,
        "paldeck_number": normalized_fields.get("paldeck_number"),
        "elements": normalized_fields.get("elements", []),
        "stats": normalized_fields.get("stats"),
        "movement": normalized_fields.get("movement"),
        "work_suitability": normalized_fields.get("work_suitability"),
        "source_document": {
            "page_title": source_metadata.get("page_title", ""),
            "page_id": source_metadata.get("page_id", 0),
            "revision_id": source_metadata.get("revision_id", 0),
            "url": source_metadata.get("url", ""),
            "retrieved_at": source_metadata.get("retrieved_at", ""),
        },
        "evidence": evidence,
        "field_status": _build_field_status(normalized_fields),
        "parse_warnings": parse_warnings,
        "unmapped_source_fields": unmapped_source_fields,
    }


def _build_field_status(normalized_fields: dict[str, Any]) -> dict[str, str]:
    status: dict[str, str] = {}
    for fname in ("paldeck_number", "elements"):
        if fname in normalized_fields:
            status[fname] = "populated"
        else:
            status[fname] = "absent"
    for fname in ("stats", "movement", "work_suitability"):
        if fname in normalized_fields:
            sub = normalized_fields[fname]
            if isinstance(sub, dict):
                for k in sub:
                    status[f"stats.{k}"] = "populated" if sub[k] is not None else "absent"
            elif isinstance(sub, list):
                status[fname] = "populated" if sub else "absent"
    return status
