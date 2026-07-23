"""
Canonical work suitability access layer.

Loads suitability data from canonical Pal records, normalizes work type
names, validates levels, and provides deterministic query functions.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from typing import Any, Optional

import yaml

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PALS_DIR = os.path.join(REPO_ROOT, "kb", "entities", "pals")

VALID_WORK_TYPES: set[str] = {
    "Kindling", "Watering", "Planting", "Generating Electricity",
    "Handiwork", "Gathering", "Lumbering", "Mining",
    "Medicine Production", "Cooling", "Transporting", "Farming",
}

MAX_WORK_LEVEL = 5  # Maximum work suitability level in game


@dataclass
class WorkSuitability:
    work_type: str = ""
    level: int = 0
    provenance: str = ""
    confidence: str = "source_confirmed"


@dataclass
class PalWorkProfile:
    pal_id: str = ""
    slug: str = ""
    title: str = ""
    suitabilities: list[WorkSuitability] = field(default_factory=list)
    nocturnal: bool = False

    def get_level(self, work_type: str) -> int:
        for ws in self.suitabilities:
            if ws.work_type == work_type:
                return ws.level
        return 0

    def has_work(self, work_type: str, minimum_level: int = 1) -> bool:
        return self.get_level(work_type) >= minimum_level

    @property
    def work_count(self) -> int:
        return len(self.suitabilities)

    @property
    def primary_work(self) -> Optional[str]:
        if not self.suitabilities:
            return None
        return max(self.suitabilities, key=lambda ws: (ws.level, ws.work_type)).work_type


def _load_frontmatter(path: str) -> Optional[dict]:
    with open(path) as f:
        content = f.read()
    if not content.startswith("---"):
        return None
    parts = content.split("---", 2)
    if len(parts) < 3:
        return None
    fm = yaml.safe_load(parts[1])
    return fm if isinstance(fm, dict) else None


def _load_all_pal_profiles() -> list[PalWorkProfile]:
    profiles: list[PalWorkProfile] = []
    for fname in sorted(os.listdir(PALS_DIR)):
        if not fname.endswith(".md") or fname == "_index.yaml":
            continue
        slug = fname.replace(".md", "")
        path = os.path.join(PALS_DIR, fname)
        fm = _load_frontmatter(path)
        if not fm:
            continue

        pal_id = fm.get("id", f"PW-ENT-PAL-{slug}")
        title = fm.get("title", slug)
        nocturnal = fm.get("nocturnal", False) or False
        raw_ws = fm.get("work_suitability", []) or []

        suitabilities: list[WorkSuitability] = []
        for ws in raw_ws:
            if isinstance(ws, dict):
                wt = ws.get("type", "")
                lv = ws.get("level", 0)
                if wt and isinstance(lv, (int, float)):
                    suitabilities.append(WorkSuitability(
                        work_type=wt, level=int(lv),
                        provenance=f"kb:{slug}", confidence="source_confirmed",
                    ))

        profiles.append(PalWorkProfile(
            pal_id=pal_id, slug=slug, title=title,
            suitabilities=suitabilities, nocturnal=nocturnal,
        ))
    return profiles


# Cache
_PROFILES: Optional[list[PalWorkProfile]] = None


def _get_profiles() -> list[PalWorkProfile]:
    global _PROFILES
    if _PROFILES is None:
        _PROFILES = _load_all_pal_profiles()
    return _PROFILES


def get_pal_suitabilities(pal_id_or_slug: str) -> Optional[PalWorkProfile]:
    slug = pal_id_or_slug.replace("PW-ENT-PAL-", "").lower()
    for p in _get_profiles():
        if p.slug == slug or p.pal_id == pal_id_or_slug:
            return p
    return None


def find_pals_for_work(work_type: str, minimum_level: int = 1) -> list[PalWorkProfile]:
    if work_type not in VALID_WORK_TYPES:
        raise ValueError(f"Unknown work type: {work_type}")
    return sorted(
        [p for p in _get_profiles() if p.has_work(work_type, minimum_level)],
        key=lambda p: (-p.get_level(work_type), p.slug),
    )


def find_pals_matching_all(requirements: list[tuple[str, int]]) -> list[PalWorkProfile]:
    results = []
    for p in _get_profiles():
        if all(p.has_work(wt, lv) for wt, lv in requirements):
            results.append(p)
    return sorted(results, key=lambda p: p.slug)


def find_pals_matching_any(requirements: list[tuple[str, int]]) -> list[PalWorkProfile]:
    seen: set[str] = set()
    results: list[PalWorkProfile] = []
    for wt, lv in requirements:
        for p in find_pals_for_work(wt, lv):
            if p.slug not in seen:
                seen.add(p.slug)
                results.append(p)
    return results


def compare_workers(pal_ids: list[str], work_types: list[str]) -> list[dict]:
    results: list[dict] = []
    for pid in pal_ids:
        profile = get_pal_suitabilities(pid)
        if not profile:
            continue
        levels = {}
        for wt in work_types:
            levels[wt] = profile.get_level(wt)
        results.append({
            "slug": profile.slug, "title": profile.title,
            "levels": levels, "work_count": profile.work_count,
            "primary": profile.primary_work,
        })
    return sorted(results, key=lambda r: (-sum(r["levels"].values()), r["slug"]))
