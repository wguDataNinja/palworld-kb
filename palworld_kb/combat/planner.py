"""
Deterministic combat team planner, preparation, and roster-gap analysis.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from typing import Any, Optional

import yaml

from palworld_kb.combat.elements import (
    get_single_matchup, analyze_element_coverage,
    VALID_ELEMENTS,
)
from palworld_kb.combat.encounters import get_encounter, Encounter, ENCOUNTERS

PALS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
                        "kb", "entities", "pals")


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


def _all_pal_combat_profiles() -> list[dict]:
    profiles = []
    for fname in sorted(os.listdir(PALS_DIR)):
        if not fname.endswith(".md") or fname == "_index.yaml":
            continue
        slug = fname.replace(".md", "")
        fm = _load_frontmatter(os.path.join(PALS_DIR, fname))
        if not fm:
            continue
        profiles.append({
            "slug": slug,
            "title": fm.get("title", slug),
            "elements": fm.get("elements", []),
            "stats": {
                "hp": fm.get("stats", {}).get("hp"),
                "attack": fm.get("stats", {}).get("attack"),
                "defense": fm.get("stats", {}).get("defense"),
            },
            "active_skills": fm.get("active_skills", []),
            "partner_skill": fm.get("partner_skill", {}),
        })
    return profiles


_PROFILES_CACHE: Optional[list[dict]] = None


def _get_profiles() -> list[dict]:
    global _PROFILES_CACHE
    if _PROFILES_CACHE is None:
        _PROFILES_CACHE = _all_pal_combat_profiles()
    return _PROFILES_CACHE


def get_pal_combat_profile(pal_id_or_slug: str) -> Optional[dict]:
    slug = pal_id_or_slug.replace("PW-ENT-PAL-", "")
    for p in _get_profiles():
        if p["slug"] == slug:
            return p
    return None


def find_pals_by_element(element: str) -> list[dict]:
    if element not in VALID_ELEMENTS:
        raise ValueError(f"Unknown element: {element}")
    return sorted(
        [p for p in _get_profiles() if element in p["elements"]],
        key=lambda p: p["slug"],
    )


def find_pals_effective_against(target_elements: list[str]) -> list[dict]:
    results = []
    for p in _get_profiles():
        for te in p["elements"]:
            for de in target_elements:
                r = get_single_matchup(te, de)
                if r.category == "strong":
                    results.append(p)
                    break
            else:
                continue
            break
    return sorted(results, key=lambda x: x["slug"])


def compare_combat_pals(pal_ids: list[str], target_encounter: Optional[str] = None) -> list[dict]:
    target_elems = []
    if target_encounter:
        enc = get_encounter(target_encounter)
        if enc:
            target_elems = enc.elements

    results = []
    for pid in pal_ids:
        p = get_pal_combat_profile(pid)
        if not p:
            continue
        elem_adv = []
        for te in p["elements"]:
            for de in (target_elems or ["Neutral"]):
                r = get_single_matchup(te, de)
                elem_adv.append(r.to_dict())
        results.append({
            "slug": p["slug"], "title": p["title"],
            "elements": p["elements"],
            "element_matchups": elem_adv,
            "stats": p["stats"],
            "skills": len(p.get("active_skills", [])),
        })
    return sorted(results, key=lambda r: (-sum(1 for m in r["element_matchups"] if m["category"] == "strong"), r["slug"]))


@dataclass
class CombatPlan:
    target: str = ""
    encounter: Optional[Encounter] = None
    team: list[dict] = field(default_factory=list)
    elemental_advantages: int = 0
    elemental_disadvantages: int = 0
    missing_coverage: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    criterion: str = "balanced"
    current_team: Optional[list[str]] = None
    roster_changes: int = 0
    roster_changes_detail: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "target": self.target,
            "encounter_type": self.encounter.encounter_type if self.encounter else "",
            "level": self.encounter.level if self.encounter else 0,
            "elements": self.encounter.elements if self.encounter else [],
            "team": self.team,
            "elemental_advantages": self.elemental_advantages,
            "elemental_disadvantages": self.elemental_disadvantages,
            "missing_coverage": self.missing_coverage,
            "warnings": self.warnings,
            "criterion": self.criterion,
            "roster_changes": self.roster_changes,
            "roster_changes_detail": self.roster_changes_detail,
        }


def plan_team(
    encounter_id: str,
    available_pals: Optional[list[str]] = None,
    team_size: int = 5,
    optimize: str = "balanced",
    objective: str = "defeat",
    excluded_pals: Optional[list[str]] = None,
    current_team: Optional[list[str]] = None,
) -> CombatPlan:
    enc = get_encounter(encounter_id)
    if not enc:
        plan = CombatPlan(target=encounter_id)
        plan.warnings.append(f"Unknown encounter: {encounter_id}")
        return plan

    plan = CombatPlan(target=encounter_id, encounter=enc, criterion=optimize)
    target_elems = enc.elements
    excluded = {p.replace("PW-ENT-PAL-", "") for p in (excluded_pals or [])}

    target_level = enc.level
    is_tower = enc.encounter_type == "tower_boss"
    is_legendary = enc.encounter_type == "legendary"
    is_capture = objective == "capture"

    profiles = [p for p in _get_profiles() if p["slug"] not in excluded]

    if available_pals:
        avail = {p.replace("PW-ENT-PAL-", "") for p in available_pals}
        profiles = [p for p in profiles if p["slug"] in avail]

    if not profiles:
        plan.warnings.append("No available Pals match criteria")
        return plan

    scored = []
    for p in profiles:
        coverage = analyze_element_coverage([p["elements"]], target_elems)
        adv = coverage["advantages"]
        disadv = coverage["disadvantages"]
        score = 0

        if optimize == "elemental_coverage":
            score = adv - disadv
        elif optimize == "offensive":
            score = adv * 10 - disadv * 5 + (p["stats"].get("attack") or 50) * 0.5
        elif optimize == "survivability":
            score = -disadv * 10 + (p["stats"].get("defense") or 50) * 0.5 + (p["stats"].get("hp") or 50) * 0.3
        elif optimize == "minimum_roster_changes":
            score = adv * 10 - disadv * 8
        else:  # balanced
            score = adv * 8 - disadv * 6 + (p["stats"].get("attack") or 50) * 0.3 + (p["stats"].get("defense") or 50) * 0.2

        if is_tower:
            score -= disadv * 3
        if is_legendary:
            score -= disadv * 4
        if is_capture:
            score += 5  # prefer any Pal for capture

        scored.append((score, p))

    scored.sort(key=lambda x: (-x[0], x[1]["slug"]))
    selected = scored[:team_size]

    team_elems = [p["elements"] for _, p in selected]
    full_coverage = analyze_element_coverage(team_elems, target_elems)

    plan.team = [
        {
            "slug": p["slug"], "title": p["title"],
            "elements": p["elements"],
            "score": round(s, 1),
            "stats": p["stats"],
            "skills": len(p.get("active_skills", [])),
            "role": _assign_role(p, target_elems, s),
        }
        for s, p in selected
    ]
    plan.elemental_advantages = full_coverage["advantages"]
    plan.elemental_disadvantages = full_coverage["disadvantages"]

    # Missing coverage
    covered_elems = set()
    for _, p in selected:
        for te in p["elements"]:
            for de in target_elems:
                r = get_single_matchup(te, de)
                if r.category == "strong":
                    covered_elems.add(de)
    for de in target_elems:
        if de not in covered_elems:
            plan.missing_coverage.append(de)

    if objective == "capture" and not enc.capturable:
        plan.warnings.append(f"{enc.name} cannot be captured")

    if current_team:
        plan.current_team = list(current_team)
        current_slugs = {p.replace("PW-ENT-PAL-", "") for p in current_team}
        new_slugs = {m["slug"] for m in plan.team}
        removed = current_slugs - new_slugs
        added = new_slugs - current_slugs
        plan.roster_changes = len(removed) + len(added)
        if removed:
            plan.roster_changes_detail.append(f"Removed: {', '.join(sorted(removed))}")
        if added:
            plan.roster_changes_detail.append(f"Added: {', '.join(sorted(added))}")

    return plan


def _assign_role(p: dict, target_elems: list[str], score: float) -> str:
    has_advantage = any(
        get_single_matchup(te, de).category == "strong"
        for te in p["elements"] for de in target_elems
    )
    has_disadvantage = any(
        get_single_matchup(te, de).category == "weak"
        for te in p["elements"] for de in target_elems
    )
    if has_advantage and not has_disadvantage:
        return "primary_attacker"
    elif has_advantage:
        return "secondary_attacker"
    elif score > 0:
        return "balanced"
    return "defensive"


PREPARATION_ITEMS: dict[str, list[dict]] = {
    "heat_resistance": [
        {"item": "Heat-resistant Pelt Armor", "tier": 1, "category": "recommended"},
        {"item": "Heat-resistant Refined Metal Armor", "tier": 2, "category": "recommended"},
    ],
    "cold_resistance": [
        {"item": "Cold-resistant Pelt Armor", "tier": 1, "category": "recommended"},
        {"item": "Cold-resistant Refined Metal Armor", "tier": 2, "category": "recommended"},
    ],
    "weapon": [
        {"item": "Crossbow", "tier": 1, "category": "required"},
        {"item": "Musket", "tier": 2, "category": "recommended"},
        {"item": "Assault Rifle", "tier": 3, "category": "optional"},
    ],
    "healing": [
        {"item": "Berries", "tier": 1, "category": "required"},
        {"item": "Cooked Berries", "tier": 2, "category": "recommended"},
        {"item": "Medicinal Medicine", "tier": 3, "category": "recommended"},
    ],
    "spheres": [
        {"item": "Pal Sphere", "tier": 1, "category": "required"},
        {"item": "Giga Sphere", "tier": 2, "category": "recommended"},
        {"item": "Hyper Sphere", "tier": 3, "category": "recommended"},
    ],
}


def analyze_combat_roster(
    available_pal_slugs: list[str],
    encounter_id: str,
) -> dict:
    enc = get_encounter(encounter_id)
    if not enc:
        return {"error": f"Unknown encounter: {encounter_id}"}

    plan = plan_team(encounter_id, available_pals=available_pal_slugs, team_size=5)
    profiles = [p for p in _get_profiles() if p["slug"] in available_pal_slugs]

    result = {
        "encounter": enc.name,
        "level": enc.level,
        "elements": enc.elements,
        "team": plan.team,
        "elemental_advantages": plan.elemental_advantages,
        "elemental_disadvantages": plan.elemental_disadvantages,
        "missing_coverage": plan.missing_coverage,
        "warnings": plan.warnings,
        "most_valuable_missing": [],
    }

    # Find best missing Pal for each uncovered element
    for missing_elem in plan.missing_coverage:
        candidates = [
            p for p in _get_profiles()
            if p["slug"] not in available_pal_slugs
            and any(
                get_single_matchup(te, missing_elem).category == "strong"
                for te in p["elements"]
            )
        ]
        if candidates:
            candidates.sort(key=lambda p: -(p["stats"].get("attack") or 0))
            result["most_valuable_missing"].append({
                "slug": candidates[0]["slug"],
                "title": candidates[0]["title"],
                "elements": candidates[0]["elements"],
                "missing_element": missing_elem,
            })

    return result


def prepare_encounter(encounter_id: str, objective: str = "defeat") -> dict:
    enc = get_encounter(encounter_id)
    if not enc:
        return {"error": f"Unknown encounter: {encounter_id}"}

    checklist = {
        "encounter": enc.name,
        "objective": objective,
        "capturable": enc.capturable,
        "level": enc.level,
        "elements": enc.elements,
        "location": enc.location,
        "coordinates": enc.coordinates,
        "required": [],
        "recommended": [],
        "optional": [],
        "heuristic_notes": [],
    }

    # Elemental equipment
    if any(e in ("Fire", "Ground", "Dragon") for e in enc.elements):
        for item in PREPARATION_ITEMS["heat_resistance"]:
            (checklist["required"] if item["category"] == "required"
             else checklist["recommended"]).append(item["item"])
        checklist["heuristic_notes"].append("Bring heat-resistant armor based on encounter elements")

    if any(e in ("Ice", "Water") for e in enc.elements):
        for item in PREPARATION_ITEMS["cold_resistance"]:
            (checklist["required"] if item["category"] == "required"
             else checklist["recommended"]).append(item["item"])
        checklist["heuristic_notes"].append("Bring cold-resistant armor based on encounter elements")

    # Weapons and healing
    for item in PREPARATION_ITEMS["weapon"]:
        (checklist["required"] if item["category"] == "required"
         else checklist["recommended"]).append(item["item"])
    for item in PREPARATION_ITEMS["healing"]:
        (checklist["required"] if item["category"] == "required"
         else checklist["recommended"]).append(item["item"])

    # Capture
    if objective == "capture" and enc.capturable:
        if enc.level <= 15:
            checklist["recommended"].append("Giga Sphere")
        elif enc.level <= 35:
            checklist["recommended"].append("Hyper Sphere")
        else:
            checklist["recommended"].append("Ultra Sphere")
        checklist["heuristic_notes"].append("Sphere tier estimated from encounter level")
    elif objective == "capture" and not enc.capturable:
        checklist["heuristic_notes"].append(f"{enc.name} cannot be captured — capture preparation ignored")

    if not enc.repeatable:
        checklist["heuristic_notes"].append("This encounter has limited respawns")

    return checklist
