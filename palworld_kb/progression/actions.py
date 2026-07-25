from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Optional


class ActionType(Enum):
    acquire_pal = "acquire_pal"
    unlock_technology = "unlock_technology"
    build_facility = "build_facility"
    craft_item = "craft_item"
    improve_workforce = "improve_workforce"
    prepare_encounter = "prepare_encounter"
    complete_encounter = "complete_encounter"
    enable_breeding = "enable_breeding"
    improve_traversal = "improve_traversal"
    verify_state = "verify_state"
    gather_materials = "gather_materials"


class AcquisitionMethod(Enum):
    capture = "capture"
    breeding = "breeding"
    encounter = "encounter"
    unknown = "unknown"


class ConfidenceCategory(Enum):
    factual = "factual"
    derived = "derived"
    heuristic = "heuristic"


@dataclass
class Action:
    action_type: ActionType = ActionType.acquire_pal
    target: str = ""
    label: str = ""
    description: str = ""
    prerequisites: list[str] = field(default_factory=list)
    unlocks: list[str] = field(default_factory=list)
    goal_advanced: str = ""
    confidence: str = "source_confirmed"
    confidence_category: ConfidenceCategory = ConfidenceCategory.factual
    evidence_basis: str = ""
    acquisition_methods: list[AcquisitionMethod] = field(default_factory=list)
    score: float = 0.0
    score_components: dict[str, float] = field(default_factory=dict)
    ranking_rationale: str = ""
    rejected_alternatives: list[str] = field(default_factory=list)
    state_changes: dict[str, Any] = field(default_factory=dict)
    plan_depth: int = 0

    def to_dict(self) -> dict:
        return {
            "action_type": self.action_type.value,
            "target": self.target,
            "label": self.label or self.target,
            "description": self.description,
            "prerequisites": self.prerequisites,
            "unlocks": self.unlocks,
            "goal_advanced": self.goal_advanced,
            "confidence": self.confidence,
            "confidence_category": self.confidence_category.value,
            "evidence_basis": self.evidence_basis,
            "acquisition_methods": [m.value for m in self.acquisition_methods],
            "score": round(self.score, 2),
            "score_components": {k: round(v, 2) for k, v in self.score_components.items()},
            "ranking_rationale": self.ranking_rationale,
            "rejected_alternatives": self.rejected_alternatives,
            "state_changes": self.state_changes,
            "plan_depth": self.plan_depth,
        }
