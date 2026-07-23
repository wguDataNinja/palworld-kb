"""
Deterministic base workforce planner, production-chain planner, and gap
analysis. Each Pal gets one primary assignment; secondary suitabilities
are treated as coverage and conflict factors.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Optional

from palworld_kb.base.work_data import (
    _get_profiles, get_pal_suitabilities, find_pals_for_work,
    PalWorkProfile, VALID_WORK_TYPES,
)


@dataclass
class JobRequirement:
    work_type: str = ""
    minimum_level: int = 1
    workers: int = 1
    required: bool = True
    priority: int = 50
    facility_id: str = ""
    production_chain: str = ""


@dataclass
class WorkerAssignment:
    pal_slug: str = ""
    title: str = ""
    primary_role: str = ""
    primary_level: int = 0
    secondary_roles: list[tuple[str, int]] = field(default_factory=list)
    conflict_score: float = 0.0
    conflict_explanation: str = ""
    nocturnal: bool = False


@dataclass
class WorkforcePlan:
    selected_workers: list[WorkerAssignment] = field(default_factory=list)
    covered_jobs: dict[str, int] = field(default_factory=dict)
    uncovered_jobs: list[JobRequirement] = field(default_factory=list)
    coverage_score: float = 0.0
    conflict_risk_score: float = 0.0
    warnings: list[str] = field(default_factory=list)
    criterion: str = "balanced"

    def to_dict(self) -> dict:
        return {
            "workers": [
                {"slug": w.pal_slug, "title": w.title, "primary_role": w.primary_role,
                 "primary_level": w.primary_level,
                 "secondary_roles": [{"type": r[0], "level": r[1]} for r in w.secondary_roles],
                 "conflict_score": w.conflict_score, "conflict_explanation": w.conflict_explanation}
                for w in self.selected_workers
            ],
            "covered_jobs": self.covered_jobs,
            "uncovered_jobs": [{"work_type": j.work_type, "level": j.minimum_level,
                                "workers_needed": j.workers} for j in self.uncovered_jobs],
            "coverage_score": self.coverage_score,
            "conflict_risk_score": self.conflict_risk_score,
            "warnings": self.warnings,
            "criterion": self.criterion,
        }


def compute_conflict(profile: PalWorkProfile, primary_role: str) -> tuple[float, str]:
    if not profile.suitabilities:
        return 0.0, ""
    unrelated = [ws for ws in profile.suitabilities if ws.work_type != primary_role]
    if not unrelated:
        return 0.0, "focused worker"

    level_sum = sum(ws.level for ws in unrelated)
    avg_level = level_sum / len(unrelated) if unrelated else 0
    primary_level = profile.get_level(primary_role)
    strongest_other = max((ws.level for ws in unrelated), default=0)

    score = len(unrelated) * 0.2 + avg_level * 0.15
    if strongest_other > primary_level:
        score += 0.5
        explanation = f"risk: {primary_role}(Lv{primary_level}) < {max(unrelated, key=lambda ws: ws.level).work_type}(Lv{strongest_other})"
    elif len(unrelated) >= 3:
        explanation = f"unfocused: {len(unrelated)} other roles"
    else:
        explanation = f"{len(unrelated)} secondary roles"

    return round(score, 2), explanation


def plan_workforce(
    requirements: list[tuple[str, int, int]],
    available_pals: Optional[list[str]] = None,
    max_workers: int = 10,
    optimize: str = "balanced",
    excluded_pals: Optional[list[str]] = None,
    allow_duplicates: bool = False,
) -> WorkforcePlan:
    """
    Plan a workforce to meet job requirements.

    Args:
        requirements: List of (work_type, minimum_level, workers_needed)
        available_pals: List of Pal slugs to choose from (None = all Pals)
        max_workers: Maximum workers to select
        optimize: balanced, minimum-workers, maximum-coverage, maximum-skill, focused
        excluded_pals: List of Pal slugs to exclude
        allow_duplicates: Allow same Pal to fill multiple roles
    """
    plan = WorkforcePlan(criterion=optimize)
    excluded = {p.replace("PW-ENT-PAL-", "") for p in (excluded_pals or [])}

    jobs = []
    for wt, lv, cnt in requirements:
        if wt not in VALID_WORK_TYPES:
            plan.warnings.append(f"Unknown work type: {wt}")
            continue
        jobs.append(JobRequirement(work_type=wt, minimum_level=lv, workers=cnt))

    all_profiles = _get_profiles()
    if available_pals:
        available_set = {p.replace("PW-ENT-PAL-", "") for p in available_pals}
        candidates = [p for p in all_profiles if p.slug in available_set]
    else:
        candidates = list(all_profiles)

    candidates = [p for p in candidates if p.slug not in excluded]

    assigned_pals: list[WorkerAssignment] = []
    uncovered = list(jobs)

    def _score_candidate(profile: PalWorkProfile, job: JobRequirement) -> float:
        level = profile.get_level(job.work_type)
        if level < job.minimum_level:
            return -1
        score = level * 10
        if optimize == "maximum-skill":
            score += level * 20
        if optimize == "focused":
            unrelated = [ws for ws in profile.suitabilities if ws.work_type != job.work_type]
            score -= len(unrelated) * 2
        if optimize == "minimum-workers":
            score += profile.work_count  # prefer versatile
        return score

    for job in sorted(jobs, key=lambda j: (-j.priority, -j.workers)):
        for _ in range(job.workers):
            best = None
            best_score = -1
            for p in candidates:
                if not allow_duplicates and p.slug in {a.pal_slug for a in assigned_pals}:
                    continue
                sc = _score_candidate(p, job)
                if sc > best_score:
                    best_score = sc
                    best = p
            if best:
                conflict, expl = compute_conflict(best, job.work_type)
                secondary = [(ws.work_type, ws.level) for ws in best.suitabilities
                             if ws.work_type != job.work_type]
                assigned_pals.append(WorkerAssignment(
                    pal_slug=best.slug, title=best.title,
                    primary_role=job.work_type, primary_level=best.get_level(job.work_type),
                    secondary_roles=secondary, conflict_score=conflict,
                    conflict_explanation=expl, nocturnal=best.nocturnal,
                ))
                if job in uncovered:
                    uncovered.remove(job)
            else:
                plan.warnings.append(f"No candidate for {job.work_type} Lv{job.minimum_level}")

    # Cut to max_workers
    if len(assigned_pals) > max_workers:
        assigned_pals = assigned_pals[:max_workers]
        plan.warnings.append(f"Limited to {max_workers} workers")

    plan.selected_workers = assigned_pals

    # Coverage
    for a in assigned_pals:
        key = a.primary_role
        plan.covered_jobs[key] = plan.covered_jobs.get(key, 0) + 1

    covered_count = sum(plan.covered_jobs.values())
    needed_count = sum(j.workers for j in jobs)
    plan.coverage_score = round(covered_count / max(needed_count, 1) * 100, 1)

    # Uncovered
    for j in jobs:
        assigned_cnt = plan.covered_jobs.get(j.work_type, 0)
        if assigned_cnt < j.workers:
            remaining = JobRequirement(
                work_type=j.work_type, minimum_level=j.minimum_level,
                workers=j.workers - assigned_cnt, required=j.required,
            )
            plan.uncovered_jobs.append(remaining)

    # Conflict
    if assigned_pals:
        plan.conflict_risk_score = round(
            sum(a.conflict_score for a in assigned_pals) / len(assigned_pals), 2
        )

    return plan


# ── Production chains ────────────────────────────────────────────────────────

@dataclass
class ProductionChain:
    name: str = ""
    output: str = ""
    facilities: list[str] = field(default_factory=list)
    work_requirements: list[tuple[str, int, int]] = field(default_factory=list)
    inputs: list[str] = field(default_factory=list)
    dependencies: list[str] = field(default_factory=list)
    technology_level: int = 0

PRODUCTION_CHAINS: dict[str, ProductionChain] = {
    "cake": ProductionChain(
        name="Cake Production",
        output="Cake",
        facilities=["Cooking Pot", "Electric Kitchen", "Mill",
                     "Ranch (Mozzarina)", "Ranch (Chikipi)", "Ranch (Beegarde)"],
        work_requirements=[("Kindling", 2, 1), ("Planting", 1, 1),
                           ("Farming", 1, 1), ("Transporting", 1, 1)],
        inputs=["Flour", "Red Berries", "Milk", "Egg", "Honey"],
        technology_level=19,
    ),
    "ingots": ProductionChain(
        name="Ingot Production",
        output="Ingot",
        facilities=["Furnace", "Improved Furnace"],
        work_requirements=[("Kindling", 2, 1), ("Mining", 2, 2),
                           ("Transporting", 1, 1)],
        inputs=["Ore", "Coal", "Wood"],
        technology_level=10,
    ),
    "food": ProductionChain(
        name="Basic Food Production",
        output="Cooked Food",
        facilities=["Cooking Pot", "Campfire", "Plantation"],
        work_requirements=[("Kindling", 1, 1), ("Planting", 1, 1),
                           ("Watering", 1, 1), ("Transporting", 1, 1)],
        inputs=["Berries", "Wheat", "Milk"],
        technology_level=1,
    ),
    "wood": ProductionChain(
        name="Wood Production",
        output="Wood", facilities=["Logging Site"],
        work_requirements=[("Lumbering", 1, 1), ("Transporting", 1, 1)],
        technology_level=1,
    ),
    "stone": ProductionChain(
        name="Stone Production",
        output="Stone", facilities=["Stone Pit"],
        work_requirements=[("Mining", 1, 1), ("Transporting", 1, 1)],
        technology_level=1,
    ),
    "electricity": ProductionChain(
        name="Electricity Generation",
        output="Electricity", facilities=["Power Generator"],
        work_requirements=[("Generating Electricity", 2, 1)],
        technology_level=26,
    ),
    "cooling": ProductionChain(
        name="Cooling / Refrigeration",
        output="Cooling", facilities=["Cooler", "Refrigerated Crusher"],
        work_requirements=[("Cooling", 1, 1)],
        technology_level=15,
    ),
    "medicine": ProductionChain(
        name="Medicine Production",
        output="Medicine", facilities=["Medicine Workbench", "Electric Medicine Workbench"],
        work_requirements=[("Medicine Production", 2, 1), ("Transporting", 1, 1)],
        technology_level=12,
    ),
}


def plan_workforce_for_chain(chain_name: str, **kwargs) -> WorkforcePlan:
    chain = PRODUCTION_CHAINS.get(chain_name)
    if not chain:
        plan = WorkforcePlan()
        plan.warnings.append(f"Unknown chain: {chain_name}")
        return plan
    reqs = [(wt, lv, cnt) for wt, lv, cnt in chain.work_requirements]
    return plan_workforce(reqs, **kwargs)


def plan_workforce_for_chains(chain_names: list[str], **kwargs) -> WorkforcePlan:
    all_reqs: list[tuple[str, int, int]] = []
    seen: set[str] = set()
    for cn in chain_names:
        chain = PRODUCTION_CHAINS.get(cn)
        if not chain:
            continue
        for wt, lv, cnt in chain.work_requirements:
            key = f"{wt}:{lv}"
            if key in seen:
                continue
            seen.add(key)
            all_reqs.append((wt, lv, cnt))
    return plan_workforce(all_reqs, **kwargs)


# ── Roster gap analysis ──────────────────────────────────────────────────────

@dataclass
class RosterGapResult:
    available_pals: list[str] = field(default_factory=list)
    covered_jobs: dict[str, int] = field(default_factory=dict)
    weak_jobs: list[JobRequirement] = field(default_factory=list)
    uncovered_jobs: list[JobRequirement] = field(default_factory=list)
    unused_pals: list[str] = field(default_factory=list)
    most_valuable_missing: list[dict] = field(default_factory=list)
    current_plan: Optional[WorkforcePlan] = None

    def to_dict(self) -> dict:
        return {
            "available_pals": self.available_pals,
            "covered_jobs": self.covered_jobs,
            "weak_jobs": [{"work_type": j.work_type, "level": j.minimum_level} for j in self.weak_jobs],
            "uncovered_jobs": [{"work_type": j.work_type} for j in self.uncovered_jobs],
            "unused_pals": self.unused_pals,
            "most_valuable_missing": self.most_valuable_missing,
        }


def analyze_roster(
    available_pal_slugs: list[str],
    target_profile: str = "general",
) -> RosterGapResult:
    if target_profile == "general":
        reqs = [
            ("Kindling", 1, 1), ("Planting", 1, 1), ("Watering", 1, 1),
            ("Handiwork", 1, 1), ("Transporting", 1, 1), ("Mining", 1, 1),
            ("Lumbering", 1, 1), ("Gathering", 1, 1),
        ]
    elif target_profile == "mining":
        reqs = [("Mining", 2, 2), ("Transporting", 1, 1), ("Kindling", 2, 1)]
    elif target_profile == "cake":
        reqs = [("Kindling", 2, 1), ("Planting", 1, 1), ("Farming", 1, 1),
                ("Transporting", 1, 1)]
    elif target_profile == "food":
        reqs = [("Kindling", 1, 1), ("Planting", 1, 1), ("Watering", 1, 1),
                ("Transporting", 1, 1)]
    else:
        reqs = []

    result = RosterGapResult(available_pals=available_pal_slugs)
    plan = plan_workforce(reqs, available_pals=available_pal_slugs, max_workers=10)
    result.current_plan = plan
    result.covered_jobs = plan.covered_jobs
    result.uncovered_jobs = plan.uncovered_jobs

    # Weak jobs (covered but below desired level)
    for j in reqs:
        assigned_cnt = plan.covered_jobs.get(j[0], 0)
        if assigned_cnt > 0 and assigned_cnt < j[2]:
            result.weak_jobs.append(JobRequirement(work_type=j[0], minimum_level=j[1]))

    # Unused roster
    assigned_slugs = {w.pal_slug for w in plan.selected_workers}
    result.unused_pals = [s for s in available_pal_slugs if s not in assigned_slugs]

    # Most valuable missing capability
    all_profiles = _get_profiles()
    for job in result.uncovered_jobs:
        candidates = find_pals_for_work(job.work_type, job.minimum_level)
        for c in candidates:
            if c.slug not in available_pal_slugs:
                result.most_valuable_missing.append({
                    "slug": c.slug, "title": c.title,
                    "work_type": job.work_type, "level": c.get_level(job.work_type),
                    "work_count": c.work_count,
                })
                break  # one per uncovered job

    return result
