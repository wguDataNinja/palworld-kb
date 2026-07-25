from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from palworld_kb.progression.state import PlayerState, TriState, InputMode
from palworld_kb.progression.capabilities import CAPABILITY_REGISTRY
from palworld_kb.base.planner import analyze_roster, PRODUCTION_CHAINS
from palworld_kb.combat.encounters import ENCOUNTERS
from palworld_kb.combat.planner import plan_team
from palworld_kb.breeding.engine import find_paths
from palworld_kb.breeding.data import BREEDING_POWERS


@dataclass
class AssessmentResult:
    current_capabilities: dict[str, str] = field(default_factory=dict)
    missing_critical_capabilities: list[str] = field(default_factory=list)
    incomplete_production_chains: list[str] = field(default_factory=list)
    reachable_encounters: list[str] = field(default_factory=list)
    unprepared_encounters: list[str] = field(default_factory=list)
    breeding_readiness: str = "unknown"
    breeding_paths_available: int = 0
    mount_progression: list[dict] = field(default_factory=list)
    base_workforce_gaps: list[str] = field(default_factory=list)
    data_confidence_gaps: list[str] = field(default_factory=list)
    contradictory_input_warnings: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "current_capabilities": self.current_capabilities,
            "missing_critical_capabilities": self.missing_critical_capabilities,
            "incomplete_production_chains": self.incomplete_production_chains,
            "reachable_encounters": self.reachable_encounters,
            "unprepared_encounters": self.unprepared_encounters,
            "breeding_readiness": self.breeding_readiness,
            "breeding_paths_available": self.breeding_paths_available,
            "mount_progression": self.mount_progression,
            "base_workforce_gaps": self.base_workforce_gaps,
            "data_confidence_gaps": self.data_confidence_gaps,
            "contradictory_input_warnings": self.contradictory_input_warnings,
        }


def _check_capability(state: PlayerState, capability_id: str) -> str:
    if capability_id == "flying_traversal":
        if state.current_mounts or state.available_pals:
            return "ready"
        return "blocked" if state.player_level >= 15 else "unknown"
    if capability_id == "ground_traversal":
        return "ready" if state.player_level >= 5 else "unknown"
    if capability_id == "breeding_enabled":
        if state.breeding_available == TriState.present:
            return "ready"
        if state.breeding_available == TriState.absent:
            return "blocked"
        return "unknown"
    if capability_id == "cake_production":
        return "ready" if state.player_level >= 19 else "blocked"
    if capability_id == "ingot_production":
        return "ready" if state.player_level >= 10 else "blocked"
    if capability_id == "electricity_generation":
        return "ready" if state.player_level >= 26 else "blocked"
    if capability_id.startswith("technology_tier_"):
        tier = int(capability_id.split("_")[-1])
        level_needed = (tier - 1) * 15 + 1
        return "ready" if state.player_level >= level_needed else "blocked"
    return "unknown"


def assess_state(state: PlayerState) -> AssessmentResult:
    result = AssessmentResult()

    # Current capabilities
    for cid in CAPABILITY_REGISTRY:
        status = _check_capability(state, cid)
        result.current_capabilities[cid] = status
        if status == "blocked":
            result.missing_critical_capabilities.append(cid)

    # Production chains
    for cn, chain in PRODUCTION_CHAINS.items():
        if chain.technology_level > 0 and state.player_level < chain.technology_level:
            result.incomplete_production_chains.append(
                f"{cn}: needs Lv{chain.technology_level} (at Lv{state.player_level})"
            )

    # Encounters (only assess reachable, limit combat plan calls)
    encounter_ids = list(ENCOUNTERS.keys())
    for eid in encounter_ids:
        enc = ENCOUNTERS[eid]
        if state.has_encounter(eid) == TriState.present:
            continue
        if state.player_level >= enc.level - 5:
            result.reachable_encounters.append(eid)
            if state.available_pals and len(state.available_pals) >= state.team_size:
                try:
                    plan = plan_team(eid, available_pals=state.available_pals,
                                     team_size=min(state.team_size, 3))
                    if plan.elemental_disadvantages > plan.elemental_advantages:
                        result.unprepared_encounters.append(eid)
                except Exception:
                    result.unprepared_encounters.append(eid)
            else:
                result.unprepared_encounters.append(eid)

    # Breeding readiness
    if state.breeding_available == TriState.present:
        result.breeding_readiness = "ready"
    elif state.player_level >= 19:
        result.breeding_readiness = "blocked: need Breeding Farm"
    else:
        result.breeding_readiness = f"blocked: need Lv19 (at Lv{state.player_level})"

    if state.available_pals and state.breeding_available == TriState.present:
        owned_slugs = {p.replace("PW-ENT-PAL-", "") for p in state.available_pals}
        high_value_targets = ["anubis", "jormuntide-ignis", "beakon", "shadowbeak"]
        for slug in high_value_targets:
            if slug not in owned_slugs and slug in BREEDING_POWERS:
                try:
                    paths = find_paths(slug, available_pals=state.available_pals,
                                       max_generations=3)
                    if paths:
                        result.breeding_paths_available += 1
                except Exception:
                    pass

    # Mount progression
    if state.current_mounts:
        for m in state.current_mounts:
            result.mount_progression.append({
                "mount": m, "status": "owned",
            })

    # Workforce gaps
    if state.available_pals:
        try:
            roster = analyze_roster(state.available_pals, "general")
            for j in roster.uncovered_jobs:
                result.base_workforce_gaps.append(
                    f"{j.work_type} Lv{j.minimum_level} x{j.workers}"
                )
        except Exception:
            result.base_workforce_gaps.append("roster analysis unavailable")

    # Data confidence
    if state.state_confidence.value in ("unknown", "assumed"):
        result.data_confidence_gaps.append(
            f"State confidence is {state.state_confidence.value}"
        )

    # Contradictions
    if state.input_mode == InputMode.complete_snapshot:
        for slug in state.preferred_team:
            if slug not in state.available_pals:
                result.contradictory_input_warnings.append(
                    f"preferred_team has {slug} but not in available_pals"
                )

    return result
