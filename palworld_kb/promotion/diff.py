from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Optional

from palworld_kb.promotion.schemas import ManifestOperation, ProposalOperation


@dataclass
class FieldDiff:
    field: str
    op: str
    before: Any = None
    after: Any = None
    changed: bool = True

    def to_text(self, indent: str = "  ") -> str:
        if self.op == "set":
            return f"{indent}{self.field}: {self._repr(self.before)} → {self._repr(self.after)}"
        elif self.op == "unset":
            return f"{indent}{self.field}: {self._repr(self.before)} → (removed)"
        elif self.op == "append":
            return f"{indent}{self.field}: (appended) {self._repr(self.after)}"
        elif self.op == "remove":
            return f"{indent}{self.field}: (removed) {self._repr(self.before)}"
        elif self.op == "replace":
            return f"{indent}{self.field}: {self._repr(self.before)} → {self._repr(self.after)}"
        return f"{indent}{self.field}: {self.op} {self._repr(self.after)}"

    @staticmethod
    def _repr(value: Any) -> str:
        if value is None:
            return "∅"
        if isinstance(value, str):
            return f'"{value}"'
        if isinstance(value, list):
            if len(value) > 3:
                return f"[{', '.join(str(v) for v in value[:3])}, …] ({len(value)} items)"
            return f"[{', '.join(str(v) for v in value)}]"
        if isinstance(value, dict):
            return f"{{{', '.join(f'{k}: {v}' for k, v in list(value.items())[:5])}}}"
        return str(value)


def generate_diff(
    operations: list[ManifestOperation],
) -> list[FieldDiff]:
    return [FieldDiff(field=op.field, op=op.op, before=op.before_value, after=op.value) for op in operations]


def generate_diff_text(
    operations: list[ManifestOperation],
    header: str = "Planned changes:",
) -> str:
    diffs = generate_diff(operations)
    if not diffs:
        return "No changes."
    lines = [header]
    for d in diffs:
        lines.append(d.to_text())
    return "\n".join(lines)


def compute_before_value(
    current_canonical: dict[str, Any],
    operation: ProposalOperation | ManifestOperation,
) -> Any:
    field_path = operation.field.split(".")
    value = current_canonical
    try:
        for key in field_path:
            if isinstance(value, dict):
                value = value.get(key)
            elif isinstance(value, list) and key.isdigit():
                value = value[int(key)]
            else:
                return None
        return value
    except (IndexError, KeyError, TypeError, ValueError):
        return None


def set_nested_value(target: dict[str, Any], field_path: str, value: Any) -> dict[str, Any]:
    import copy
    result = copy.deepcopy(target)
    parts = field_path.split(".")
    current = result
    for part in parts[:-1]:
        if part not in current:
            current[part] = {}
        current = current[part]
    if value is None:
        current.pop(parts[-1], None)
    else:
        current[parts[-1]] = copy.deepcopy(value)
    return result


def compute_after_value(
    current_canonical: dict[str, Any],
    operation: ManifestOperation,
) -> dict[str, Any]:
    field_path = operation.field
    if operation.op == "set":
        return set_nested_value(current_canonical, field_path, operation.value)
    elif operation.op == "unset":
        return set_nested_value(current_canonical, field_path, None)
    elif operation.op == "append":
        parts = field_path.split(".")
        current = current_canonical
        for part in parts:
            if isinstance(current, dict):
                current = current.get(part, [])
            else:
                current = []
        if not isinstance(current, list):
            current = []
        new_list = list(current) + [operation.value]
        return set_nested_value(current_canonical, field_path, new_list)
    elif operation.op == "remove":
        parts = field_path.split(".")
        current = current_canonical
        for part in parts:
            if isinstance(current, dict):
                current = current.get(part, [])
            else:
                current = []
        if not isinstance(current, list):
            current = [current]
        new_list = [x for x in current if x != operation.value]
        return set_nested_value(current_canonical, field_path, new_list)
    elif operation.op == "replace":
        return set_nested_value(current_canonical, field_path, operation.value)
    return current_canonical
