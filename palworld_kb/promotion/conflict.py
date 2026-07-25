from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass, field
from typing import Any, Optional

from palworld_kb.promotion.schemas import compute_hash


@dataclass
class FieldConflict:
    entity_id: str = ""
    field_path: str = ""
    field_type: str = "unknown"
    conflict_class: str = "unknown"
    sources: dict[str, Any] = field(default_factory=dict)
    normalized: dict[str, Any] = field(default_factory=dict)
    selected_value: Any = None
    selected_source: str = ""
    selection_reason: str = ""
    confidence: str = "unverified"
    review_status: str = "unreviewed"

    def to_dict(self) -> dict:
        return {
            "entity_id": self.entity_id,
            "field_path": self.field_path,
            "field_type": self.field_type,
            "conflict_class": self.conflict_class,
            "sources": deepcopy(self.sources),
            "normalized": deepcopy(self.normalized),
            "selected_value": deepcopy(self.selected_value),
            "selected_source": self.selected_source,
            "selection_reason": self.selection_reason,
            "confidence": self.confidence,
            "review_status": self.review_status,
        }

    @classmethod
    def from_dict(cls, d: dict) -> FieldConflict:
        return cls(
            entity_id=d.get("entity_id", ""),
            field_path=d.get("field_path", ""),
            field_type=d.get("field_type", "unknown"),
            conflict_class=d.get("conflict_class", "unknown"),
            sources=d.get("sources", {}),
            normalized=d.get("normalized", {}),
            selected_value=d.get("selected_value"),
            selected_source=d.get("selected_source", ""),
            selection_reason=d.get("selection_reason", ""),
            confidence=d.get("confidence", "unverified"),
            review_status=d.get("review_status", "unreviewed"),
        )


CONFLICT_CLASS_AGREEMENT = "agreement"
CONFLICT_CLASS_EQUIVALENT = "equivalent"
CONFLICT_CLASS_NUMERIC_DIFFERENCE = "numeric_difference"
CONFLICT_CLASS_CATEGORICAL_DIFFERENCE = "categorical_difference"
CONFLICT_CLASS_MISSING_IN_SOURCE = "missing_in_source"
CONFLICT_CLASS_VERSION_DRIFT = "version_drift"
CONFLICT_CLASS_AMBIGUOUS = "ambiguous"

FIELD_TYPE_NUMERIC = "numeric"
FIELD_TYPE_STRING = "string"
FIELD_TYPE_BOOLEAN = "boolean"
FIELD_TYPE_LIST_UNORDERED = "list_unordered"
FIELD_TYPE_LIST_ORDERED = "list_ordered"
FIELD_TYPE_MAPPING = "mapping"

SOURCE_PRECEDENCE: list[str] = [
    "official",
    "wiki-gg",
    "paldb",
    "game8",
    "youtube",
    "reddit",
]

SOURCE_PRECEDENCE_MAP: dict[str, int] = {
    name: i for i, name in enumerate(SOURCE_PRECEDENCE)
}


def _get_source_rank(source_id: str) -> int:
    for prefix, rank in SOURCE_PRECEDENCE_MAP.items():
        if prefix in source_id:
            return rank
    return len(SOURCE_PRECEDENCE)


def _infer_field_type(values: dict[str, Any]) -> str:
    for v in values.values():
        if isinstance(v, bool):
            return FIELD_TYPE_BOOLEAN
        if isinstance(v, int) or isinstance(v, float):
            return FIELD_TYPE_NUMERIC
        if isinstance(v, list):
            return FIELD_TYPE_LIST_UNORDERED
        if isinstance(v, dict):
            return FIELD_TYPE_MAPPING
        if isinstance(v, str):
            return FIELD_TYPE_STRING
    return FIELD_TYPE_STRING


def _normalize_value(value: Any, field_type: str) -> Any:
    if field_type == FIELD_TYPE_LIST_UNORDERED and isinstance(value, list):
        return sorted(str(v) for v in value)
    if field_type == FIELD_TYPE_NUMERIC and isinstance(value, str):
        try:
            return float(value)
        except (ValueError, TypeError):
            return value
    return value


def _classify_conflict(
    normalized: dict[str, Any],
    field_type: str,
) -> str:
    has_none = any(v is None or v == "" for v in normalized.values())
    has_value = any(v is not None and v != "" for v in normalized.values())

    if has_none and has_value:
        return CONFLICT_CLASS_MISSING_IN_SOURCE

    unique = set()
    for v in normalized.values():
        if v is None:
            unique.add("None")
        elif isinstance(v, list):
            unique.add(tuple(v))
        elif isinstance(v, dict):
            unique.add(str(sorted(v.items())))
        else:
            unique.add(str(v))

    if len(unique) <= 1:
        return CONFLICT_CLASS_AGREEMENT

    if field_type == FIELD_TYPE_NUMERIC:
        return CONFLICT_CLASS_NUMERIC_DIFFERENCE

    if field_type in (FIELD_TYPE_LIST_UNORDERED, FIELD_TYPE_STRING, FIELD_TYPE_BOOLEAN):
        return CONFLICT_CLASS_CATEGORICAL_DIFFERENCE

    return CONFLICT_CLASS_AMBIGUOUS


def _resolve_automatic(
    field_type: str,
    conflict_class: str,
    raw_values: dict[str, Any],
    normalized: dict[str, Any],
) -> tuple[Any, str, str]:
    if conflict_class == CONFLICT_CLASS_AGREEMENT:
        vals = list(normalized.values())
        return vals[0], list(normalized.keys())[0], "all sources agree"

    if conflict_class == CONFLICT_CLASS_EQUIVALENT:
        vals = list(normalized.values())
        return vals[0], list(normalized.keys())[0], "normalized values are equivalent"

    if conflict_class == CONFLICT_CLASS_NUMERIC_DIFFERENCE and field_type == FIELD_TYPE_NUMERIC:
        ranked = sorted(
            raw_values.items(),
            key=lambda x: _get_source_rank(x[0]),
        )
        if ranked:
            return ranked[0][1], ranked[0][0], "selected by source precedence (numerical)"

    if conflict_class == CONFLICT_CLASS_MISSING_IN_SOURCE:
        ranked = sorted(
            raw_values.items(),
            key=lambda x: (0 if x[1] is not None and x[1] != "" else 1, _get_source_rank(x[0])),
        )
        if ranked:
            return ranked[0][1], ranked[0][0], "selected from source with value present"

    return None, "", "unresolved — requires human review"


def compare_fields(
    entity_id: str,
    field_path: str,
    source_values: dict[str, Any],
) -> FieldConflict:
    raw = {k: deepcopy(v) for k, v in source_values.items() if k}
    field_type = _infer_field_type(raw)

    normalized: dict[str, Any] = {}
    for src, val in raw.items():
        normalized[src] = _normalize_value(val, field_type)

    conflict_class = _classify_conflict(normalized, field_type)

    selected_value, selected_source, reason = _resolve_automatic(
        field_type, conflict_class, raw, normalized,
    )

    confidence = "cross_referenced" if conflict_class == CONFLICT_CLASS_AGREEMENT else (
        "source_confirmed" if selected_source else "unverified"
    )

    return FieldConflict(
        entity_id=entity_id,
        field_path=field_path,
        field_type=field_type,
        conflict_class=conflict_class,
        sources=raw,
        normalized=normalized,
        selected_value=selected_value,
        selected_source=selected_source,
        selection_reason=reason,
        confidence=confidence,
    )


def compare_mount_speeds(
    pal_slugs: list[str],
    root_dir: str = ".",
) -> list[FieldConflict]:
    import os
    import yaml

    results: list[FieldConflict] = []
    fields = ["movement.walk_speed", "movement.run_speed",
              "movement.ride_sprint_speed", "movement.stamina"]

    source_docs_dir = os.path.join(root_dir, "sources", "documents")

    for slug in pal_slugs:
        pal_path = os.path.join(root_dir, "kb", "entities", "pals", f"{slug}.md")
        if not os.path.isfile(pal_path):
            continue
        with open(pal_path) as f:
            content = f.read()
        if not content.startswith("---"):
            continue
        parts = content.split("---", 2)
        if len(parts) < 3:
            continue
        fm = yaml.safe_load(parts[1])
        if not isinstance(fm, dict):
            continue

        pal_id = fm.get("id", f"PW-ENT-PAL-{slug}")
        movement = fm.get("movement", {}) or {}

        for fld in fields:
            _, subfield = fld.split(".")
            val = movement.get(subfield)
            if val is None:
                continue

            source_values: dict[str, Any] = {
                f"kb:{slug}": val,
            }

            conflict = compare_fields(pal_id, fld, source_values)
            if conflict.conflict_class != CONFLICT_CLASS_AGREEMENT:
                results.append(conflict)

    return results


def generate_conflict_report(
    conflicts: list[FieldConflict],
) -> str:
    lines = ["# Cross-Source Conflict Report", ""]
    if not conflicts:
        lines.append("**No conflicts found.**")
        return "\n".join(lines)

    for c in conflicts:
        icon = "✅" if c.conflict_class in (
            CONFLICT_CLASS_AGREEMENT, CONFLICT_CLASS_EQUIVALENT) else "⚠️"
        lines.append(f"## {icon} {c.entity_id}: `{c.field_path}`")
        lines.append(f"")
        lines.append(f"- **Classification:** {c.conflict_class}")
        lines.append(f"- **Field type:** {c.field_type}")
        lines.append(f"- **Confidence:** {c.confidence}")
        lines.append(f"- **Selected value:** {c.selected_value} (from {c.selected_source})")
        lines.append(f"- **Reason:** {c.selection_reason}")
        lines.append("")
        lines.append("### Source values")
        for src, val in c.sources.items():
            norm = c.normalized.get(src, val)
            eq = "✓" if str(norm) == str(c.selected_value) else "✗"
            lines.append(f"- `{src}`: raw={val}, normalized={norm} {eq}")
        lines.append("")

    return "\n".join(lines)
