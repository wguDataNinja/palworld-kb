from __future__ import annotations

import os
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Optional

import yaml

from palworld_kb.promotion.schemas import AuditRecord, _utcnow


AUDIT_LOG_PATH = "_internal/promotion/audit_log.yaml"


@dataclass
class AuditLog:
    schema_version: str = "audit-log.v1"
    records: list[AuditRecord] = field(default_factory=list)

    @property
    def head_id(self) -> Optional[str]:
        if self.records:
            return self.records[-1].audit_id
        return None

    def to_dict(self) -> dict:
        return {
            "schema_version": self.schema_version,
            "records": [r.to_dict() for r in self.records],
        }

    @classmethod
    def from_dict(cls, d: dict) -> AuditLog:
        return cls(
            schema_version=d.get("schema_version", "audit-log.v1"),
            records=[AuditRecord.from_dict(r) for r in d.get("records", [])],
        )


class AuditCounter:
    _path: str

    def __init__(self, root_dir: str):
        self._path = os.path.join(root_dir, "_internal", "promotion", "audit_counter.yaml")

    def next_id(self) -> str:
        counter = 0
        if os.path.isfile(self._path):
            with open(self._path) as f:
                data = yaml.safe_load(f)
            if data and "counter" in data:
                counter = data["counter"]
        counter += 1
        os.makedirs(os.path.dirname(self._path), exist_ok=True)
        with open(self._path, "w") as f:
            yaml.dump({"counter": counter}, f, Dumper=yaml.SafeDumper)
        return f"aud-{_utcnow()[:10]}-{counter:04d}"


_counter_instances: dict[str, AuditCounter] = {}


def make_audit_id(root_dir: str) -> str:
    if root_dir not in _counter_instances:
        _counter_instances[root_dir] = AuditCounter(root_dir)
    return _counter_instances[root_dir].next_id()


def load_audit_log(root_dir: str) -> AuditLog:
    path = os.path.join(root_dir, AUDIT_LOG_PATH)
    if not os.path.isfile(path):
        return AuditLog()
    with open(path) as f:
        data = yaml.safe_load(f)
    if not data:
        return AuditLog()
    return AuditLog.from_dict(data)


def append_audit_record(
    record: AuditRecord,
    root_dir: str,
    audit_log: Optional[AuditLog] = None,
) -> AuditLog:
    if audit_log is None:
        audit_log = load_audit_log(root_dir)

    if audit_log.records:
        record.prior_audit_head = audit_log.head_id

    audit_log.records.append(record)

    path = os.path.join(root_dir, AUDIT_LOG_PATH)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        yaml.dump(audit_log.to_dict(), f, sort_keys=False, Dumper=yaml.SafeDumper, default_flow_style=False)

    return audit_log


def get_audit_history(root_dir: str, max_records: int = 50) -> list[AuditRecord]:
    audit_log = load_audit_log(root_dir)
    return audit_log.records[-max_records:]
