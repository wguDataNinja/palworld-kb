from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Optional

from palworld_kb.progression.state import PlayerState, TriState, InputMode, StateConfidence
from palworld_kb.progression.capabilities import Goal, GoalType, CAPABILITY_REGISTRY
from palworld_kb.progression.actions import Action, ActionType, AcquisitionMethod, ConfidenceCategory
from palworld_kb.progression.assessor import assess_state, AssessmentResult
from palworld_kb.progression.graph import DependencyGraph
from palworld_kb.progression.graph_builder import build_dependency_graph
from palworld_kb.base.planner import PRODUCTION_CHAINS
from palworld_kb.combat.encounters import ENCOUNTERS
from palworld_kb.combat.planner import plan_team
from palworld_kb.breeding.engine import find_paths
from palworld_kb.breeding.data import BREEDING_POWERS


@dataclass
class PlanNode:
    action: Action = field(default_factory=Action)
    children: list[PlanNode] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "action": self.action.to_dict(),
            "children": [c.to_dict() for c in self.children],
        }


@dataclass
class ProgressionPlan:
    state: PlayerState = field(default_factory=PlayerState)
    goal: Goal = field(default_factory=Goal)
    assessment: AssessmentResult = field(default_factory=AssessmentResult)
    immediate_actions: list[Action] = field(default_factory=list)
    multi_step_plan: list[PlanNode] = field(default_factory=list)
    alternative_branches: list[list[Action]] = field(default_factory=list)
    unresolved_blockers: list[str] = field(default_factory=list)
    evidence_warnings: list[str] = field(default_factory=list)
    planning_depth: int = 0
    stop_reason: str = ""

    def to_dict(self) -> dict:
        return {
            "state_level": self.state.player_level,
            "goal": self.goal.to_dict(),
            "assessment": self.assessment.to_dict(),
            "immediate_actions": [a.to_dict() for a in self.immediate_actions],
            "multi_step_plan": [n.to_dict() for n in self.multi_step_plan],
            "alternative_branches": [
                [a.to_dict() for a in branch] for branch in self.alternative_branches
            ],
            "unresolved_blockers": self.unresolved_blockers,
            "evidence_warnings": self.evidence_warnings,
            "planning_depth": self.planning_depth,
            "stop_reason": self.stop_reason,
        }


class ProgressionPlanner:
    def __init__(self):
        self.graph: DependencyGraph = build_dependency_graph()
        self._cycles = self.graph.find_cycles()

    def assess(self, state: PlayerState) -> AssessmentResult:
        return assess_state(state)

    def plan(
        self,
        state: PlayerState,
        goal: Optional[Goal] = None,
        max_depth: int = 5,
        max_actions: int = 10,
    ) -> ProgressionPlan:
        if goal is None:
            goal = Goal(goal_type=GoalType.general_progression)

        assessment = self.assess(state)
        plan = ProgressionPlan(
            state=state, goal=goal, assessment=assessment,
            planning_depth=max_depth,
        )

        candidates = self._generate_candidates(state, goal, assessment)

        candidates = self._filter_candidates(state, candidates, goal)

        ranked = self._rank_candidates(candidates, state, goal)

        plan.immediate_actions = ranked[:max_actions]
        plan.evidence_warnings = self._get_evidence_warnings(ranked)

        if not ranked:
            plan.stop_reason = "no_supported_path"
            plan.unresolved_blockers = assessment.missing_critical_capabilities
        elif len(ranked) <= max_actions:
            plan.stop_reason = "goal_attainable"
        else:
            plan.stop_reason = "action_limit_reached"

        if max_depth > 1 and ranked:
            plan.multi_step_plan = self._build_multi_step(
                ranked[:max_actions], state, goal, max_depth - 1
            )

        plan.alternative_branches = self._generate_alternatives(
            ranked, state, goal
        )

        return plan

    def _generate_candidates(
        self, state: PlayerState, goal: Goal, assessment: AssessmentResult
    ) -> list[Action]:
        candidates: list[Action] = []

        # Acquire Pals - check breeding paths (limited to high-value targets)
        if state.available_pals and state.breeding_available == TriState.present:
            owned_slugs = {p.replace("PW-ENT-PAL-", "") for p in state.available_pals}
            high_value_targets = [
                "anubis", "jormuntide-ignis", "beakon", "ragnahawk", "faleris",
                "shadowbeak", "frostallion-noct", "blazamut", "knocklem",
            ]
            targets_to_check = []
            if goal.goal_type == GoalType.obtain_pal and goal.target:
                targets_to_check = [goal.target]
            else:
                targets_to_check = [t for t in high_value_targets if t not in owned_slugs]

            for slug in targets_to_check:
                slug_clean = slug.replace("PW-ENT-PAL-", "")
                if slug_clean in owned_slugs:
                    continue
                if slug_clean not in BREEDING_POWERS:
                    continue
                try:
                    paths = find_paths(slug_clean, available_pals=state.available_pals,
                                       max_generations=3)
                except Exception:
                    continue
                if paths:
                    candidates.append(Action(
                        action_type=ActionType.acquire_pal,
                        target=slug_clean,
                        label=f"Breed {slug_clean}",
                        description=f"Breed {slug_clean} in {paths[0].generations} generations",
                        prerequisites=[f"breeding_enabled"],
                        unlocks=[f"pal:{slug_clean}"],
                        goal_advanced=f"obtain_pal:{slug_clean}",
                        confidence="source_confirmed",
                        confidence_category=ConfidenceCategory.derived,
                        evidence_basis="breeding-power-formula",
                        acquisition_methods=[AcquisitionMethod.breeding],
                        state_changes={"available_pals": [slug_clean]},
                    ))

        # Unlock technologies
        for tech_level in [15, 21, 34, 37, 39, 43]:
            if state.player_level < tech_level:
                candidates.append(Action(
                    action_type=ActionType.unlock_technology,
                    target=f"tech_tier_lv{tech_level}",
                    label=f"Reach Level {tech_level}",
                    description=f"Progress to Level {tech_level} to unlock new technologies",
                    prerequisites=[f"player_level:{tech_level}"],
                    unlocks=[f"technology_tier"],
                    goal_advanced="general_progression",
                    confidence="cross_referenced",
                    confidence_category=ConfidenceCategory.factual,
                    evidence_basis="canonical_tech_index",
                    state_changes={"player_level": tech_level},
                ))
                break

        # Build facilities - Breeding Farm
        if state.player_level >= 19 and state.breeding_available != TriState.present:
            candidates.append(Action(
                action_type=ActionType.enable_breeding,
                target="breeding_farm",
                label="Build Breeding Farm",
                description="Build a Breeding Farm to enable Pal breeding",
                prerequisites=[f"player_level:19"],
                unlocks=["breeding_enabled", "cake_production"],
                goal_advanced="enable_breeding",
                confidence="cross_referenced",
                confidence_category=ConfidenceCategory.factual,
                evidence_basis="canonical_tech_index",
                state_changes={"breeding_available": "present"},
            ))

        # Production chains
        for cn, chain in PRODUCTION_CHAINS.items():
            if state.player_level >= chain.technology_level and cn not in assessment.incomplete_production_chains:
                candidates.append(Action(
                    action_type=ActionType.improve_workforce,
                    target=f"chain:{cn}",
                    label=f"Set up {chain.name}",
                    description=chain.output,
                    prerequisites=[f"player_level:{chain.technology_level}"],
                    unlocks=[cn],
                    goal_advanced="improve_base",
                    confidence="source_confirmed",
                    confidence_category=ConfidenceCategory.factual,
                    evidence_basis="base_planner_production_chain",
                    state_changes={"production_chain": cn},
                ))

        # Encounters
        for eid in assessment.reachable_encounters:
            enc = ENCOUNTERS.get(eid)
            if not enc:
                continue
            candidates.append(Action(
                action_type=ActionType.complete_encounter,
                target=eid,
                label=f"Defeat {enc.name}",
                description=f"Level {enc.level} {enc.encounter_type}",
                prerequisites=[f"player_level:{enc.level}"],
                unlocks=[f"encounter:{eid}", f"pal:{enc.target_pal_slug}"],
                goal_advanced=f"defeat_encounter:{eid}",
                confidence="unverified",
                confidence_category=ConfidenceCategory.heuristic,
                evidence_basis="encounter_record",
                acquisition_methods=[AcquisitionMethod.capture] if enc.capturable else [],
                state_changes={f"encounter:{eid}": "present",
                             f"pal:{enc.target_pal_slug}": "present" if enc.capturable else "absent"},
            ))

        # Verification actions for unknown state
        if state.state_confidence == StateConfidence.unknown:
            candidates.append(Action(
                action_type=ActionType.verify_state,
                target="player_state",
                label="Verify player state",
                description="Supply known Pals, level, and unlocks for accurate planning",
                prerequisites=[],
                unlocks=[],
                goal_advanced="general_progression",
                confidence="cross_referenced",
                confidence_category=ConfidenceCategory.factual,
                evidence_basis="planning_requirement",
                state_changes={},
            ))

        return candidates

    def _filter_candidates(
        self, state: PlayerState, candidates: list[Action], goal: Goal
    ) -> list[Action]:
        filtered = []
        for action in candidates:
            # Already completed
            if action.action_type == ActionType.acquire_pal:
                slug_clean = action.target.replace("PW-ENT-PAL-", "")
                if slug_clean in {p.replace("PW-ENT-PAL-", "") for p in state.available_pals}:
                    continue
            if action.action_type == ActionType.complete_encounter:
                if state.has_encounter(action.target) == TriState.present:
                    continue
            if action.action_type == ActionType.enable_breeding:
                if state.breeding_available == TriState.present:
                    continue

            # Impossible constraints
            for prereq in action.prerequisites:
                if prereq.startswith("player_level:"):
                    try:
                        needed = int(prereq.split(":")[1])
                        if state.player_level >= needed:
                            continue
                    except (ValueError, IndexError):
                        pass

            # Goal relevance
            if goal.goal_type == GoalType.obtain_pal and goal.target:
                if action.action_type not in (ActionType.acquire_pal, ActionType.complete_encounter):
                    filtered.append(action)
                    continue
            elif goal.goal_type == GoalType.prepare_encounter and goal.target:
                target = goal.target.replace("PW-ENT-PAL-", "")
                if action.target != target and action.action_type not in (
                    ActionType.prepare_encounter, ActionType.complete_encounter
                ):
                    continue

            # Confidence threshold
            conf_order = {"cross_referenced": 0, "source_confirmed": 1,
                          "unverified": 2, "contested": 3}
            req_conf = {"cross_referenced": 0, "source_confirmed": 1,
                        "unverified": 2, "contested": 3}.get(goal.required_confidence, 0)
            if conf_order.get(action.confidence, 99) > req_conf:
                continue

            filtered.append(action)

        return filtered

    def _rank_candidates(
        self, candidates: list[Action], state: PlayerState, goal: Goal
    ) -> list[Action]:
        optimize = goal.optimization if hasattr(goal, "optimization") else "balanced"

        for action in candidates:
            components = {}

            # Goal relevance
            if goal.goal_type == GoalType.obtain_pal and goal.target:
                relevance = 20 if goal.target in action.target else 5
            elif goal.goal_type == GoalType.general_progression:
                relevance = 10
            else:
                relevance = 10 if goal.target in action.target else 2
            components["goal_relevance"] = relevance

            # Depth score (shorter = better)
            depth = len(action.prerequisites)
            depth_score = max(0, 20 - depth * 2)
            components["depth"] = depth_score

            # Capabilities unlocked
            unlock_count = len(action.unlocks)
            components["unlock_value"] = unlock_count * 5

            # Confidence
            conf_values = {"cross_referenced": 15, "source_confirmed": 10,
                           "unverified": 5, "contested": 0}
            components["confidence"] = conf_values.get(action.confidence, 5)

            # State compatibility
            compat = 5
            if action.action_type == ActionType.acquire_pal:
                compat = 3  # acquiring always requires some effort
            elif action.action_type == ActionType.complete_encounter:
                slug_clean = action.target.replace("PW-ENT-PAL-", "")
                # Prefer encounters doable at or near player level
                enc = ENCOUNTERS.get(action.target)
                if enc:
                    if state.player_level >= enc.level:
                        compat = 8
                    elif state.player_level >= enc.level - 10:
                        compat = 5
                    else:
                        compat = 1
            components["state_compatibility"] = compat

            # Optimization-specific scoring
            if optimize == "fastest_progress":
                components["optimization_bonus"] = depth_score * 2
            elif optimize == "highest_leverage":
                components["optimization_bonus"] = unlock_count * 5
            elif optimize == "lowest_disruption":
                components["optimization_bonus"] = compat * 2
            elif optimize == "evidence_first":
                components["optimization_bonus"] = conf_values.get(action.confidence, 0)
            elif optimize == "goal_specific":
                components["optimization_bonus"] = relevance * 2

            total = sum(components.values())
            action.score = total
            action.score_components = components

            # Rationale
            rationale_parts = []
            if components["goal_relevance"] > 10:
                rationale_parts.append("high goal relevance")
            if components["depth"] > 15:
                rationale_parts.append("few prerequisites")
            if components["unlock_value"] > 10:
                rationale_parts.append("unlocks multiple capabilities")
            if components["confidence"] > 10:
                rationale_parts.append("high evidence confidence")
            if components["state_compatibility"] > 5:
                rationale_parts.append("compatible with current state")
            action.ranking_rationale = ", ".join(rationale_parts) if rationale_parts else "balanced scoring"

        # Sort by score descending, then target for determinism
        candidates.sort(key=lambda a: (-round(a.score, 2), a.target))
        return candidates

    def _build_multi_step(
        self, immediate: list[Action], state: PlayerState, goal: Goal, remaining_depth: int
    ) -> list[PlanNode]:
        result = []
        for action in immediate:
            node = PlanNode(action=action)
            if remaining_depth > 0 and action.state_changes:
                next_state = self._apply_transition(state, action)
                next_candidates = self._generate_candidates(next_state, goal,
                                                             self.assess(next_state))
                next_filtered = self._filter_candidates(next_state, next_candidates, goal)
                next_ranked = self._rank_candidates(next_filtered, next_state, goal)
                if next_ranked:
                    node.children = self._build_multi_step(
                        next_ranked[:2], next_state, goal, remaining_depth - 1
                    )
            result.append(node)
        return result

    def _apply_transition(self, state: PlayerState, action: Action) -> PlayerState:
        import copy
        new_state = copy.deepcopy(state)
        for key, value in action.state_changes.items():
            if key == "available_pals" and isinstance(value, list):
                for slug in value:
                    if slug not in new_state.available_pals:
                        new_state.available_pals.append(slug)
                        new_state.known_pals[slug] = TriState.present
            elif key.startswith("pal:") and value == "present":
                slug = key.split(":", 1)[1]
                if slug not in new_state.available_pals:
                    new_state.available_pals.append(slug)
                    new_state.known_pals[slug] = TriState.present
            elif key.startswith("encounter:") and value == "present":
                eid = key.split(":", 1)[1]
                new_state.completed_encounters[eid] = TriState.present
            elif key == "breeding_available" and value == "present":
                new_state.breeding_available = TriState.present
            elif key == "player_level" and isinstance(value, int):
                new_state.player_level = value
        return new_state

    def _get_evidence_warnings(self, ranked: list[Action]) -> list[str]:
        warnings = []
        for action in ranked:
            if action.confidence == "unverified":
                warnings.append(f"{action.label}: evidence is unverified")
            elif action.confidence == "contested":
                warnings.append(f"{action.label}: evidence is contested")
        return warnings

    def _generate_alternatives(self, ranked: list[Action], state: PlayerState,
                               goal: Goal) -> list[list[Action]]:
        alternatives = []
        if len(ranked) > 2:
            alt = [ranked[1], ranked[2]] if len(ranked) > 2 else [ranked[1]]
            for a in alt:
                a.rejected_alternatives = [f"Not selected: {r.label}" for r in ranked
                                           if r.target != a.target][:2]
                a.ranking_rationale += " (alternative path)"
            alternatives.append(alt)
        return alternatives

    def explain(self, plan: ProgressionPlan, action_index: int) -> dict:
        if action_index < len(plan.immediate_actions):
            action = plan.immediate_actions[action_index]
            return {
                "action": action.to_dict(),
                "dependency_chain": action.prerequisites,
                "selection_rationale": action.ranking_rationale,
                "rejected_alternatives": action.rejected_alternatives,
                "confidence": action.confidence,
                "heuristic_boundaries": (
                    "Heuristic recommendation - verify in-game"
                    if action.confidence_category == ConfidenceCategory.heuristic else
                    "Based on canonical data"
                ),
            }
        return {"error": f"Action index {action_index} out of range"}
