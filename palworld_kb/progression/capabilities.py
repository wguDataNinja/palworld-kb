from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Optional


class GoalType(Enum):
    general_progression = "general_progression"
    obtain_pal = "obtain_pal"
    prepare_encounter = "prepare_encounter"
    defeat_encounter = "defeat_encounter"
    capture_encounter = "capture_encounter"
    unlock_technology = "unlock_technology"
    build_facility = "build_facility"
    craft_item = "craft_item"
    enable_breeding = "enable_breeding"
    improve_base = "improve_base"
    improve_traversal = "improve_traversal"
    improve_combat_team = "improve_combat_team"
    complete_production_chain = "complete_production_chain"


@dataclass
class Goal:
    goal_type: GoalType = GoalType.general_progression
    target: str = ""
    priority: int = 50
    planning_depth: int = 5
    max_actions: int = 10
    optimization: str = "balanced"
    required_confidence: str = "unverified"
    constraints: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "goal_type": self.goal_type.value,
            "target": self.target,
            "priority": self.priority,
            "planning_depth": self.planning_depth,
            "max_actions": self.max_actions,
            "optimization": self.optimization,
            "required_confidence": self.required_confidence,
            "constraints": self.constraints,
        }


@dataclass
class Capability:
    capability_id: str = ""
    name: str = ""
    description: str = ""
    derived: bool = False
    confidence: str = "source_confirmed"
    source: str = ""

    def to_dict(self) -> dict:
        return {
            "capability_id": self.capability_id,
            "name": self.name,
            "derived": self.derived,
            "confidence": self.confidence,
        }


CAPABILITY_REGISTRY: dict[str, Capability] = {
    "flying_traversal": Capability(
        "flying_traversal", "Flying Traversal",
        "Ability to fly on a mount", derived=True,
        confidence="source_confirmed",
    ),
    "ground_traversal": Capability(
        "ground_traversal", "Ground Traversal",
        "Ability to ride a ground mount", derived=True,
        confidence="source_confirmed",
    ),
    "breeding_enabled": Capability(
        "breeding_enabled", "Breeding Enabled",
        "Breeding Farm built and Cake production available", derived=True,
        confidence="source_confirmed",
    ),
    "cake_production": Capability(
        "cake_production", "Cake Production",
        "Ability to produce Cake", derived=True,
        confidence="source_confirmed",
    ),
    "ore_production": Capability(
        "ore_production", "Ore Production",
        "Stone Pit or mining operation", derived=True,
        confidence="source_confirmed",
    ),
    "ingot_production": Capability(
        "ingot_production", "Ingot Production",
        "Furnace and ore supply", derived=True,
        confidence="source_confirmed",
    ),
    "electricity_generation": Capability(
        "electricity_generation", "Electricity Generation",
        "Power Generator with Generating Electricity worker", derived=True,
        confidence="source_confirmed",
    ),
    "cooling": Capability(
        "cooling", "Cooling",
        "Cooler or Refrigerated Crusher with Cooling worker", derived=True,
        confidence="source_confirmed",
    ),
    "combat_ready": Capability(
        "combat_ready", "Combat Readiness",
        "Sufficient combat team for an encounter", derived=True,
        confidence="source_confirmed",
    ),
    "technology_tier_1": Capability(
        "technology_tier_1", "Technology Tier 1 Access",
        "Basic technology unlocks (Level 1+)", derived=True,
        confidence="source_confirmed",
    ),
    "technology_tier_2": Capability(
        "technology_tier_2", "Technology Tier 2 Access",
        "Mid technology unlocks (Level 15+)", derived=True,
        confidence="source_confirmed",
    ),
    "technology_tier_3": Capability(
        "technology_tier_3", "Technology Tier 3 Access",
        "Advanced technology unlocks (Level 30+)", derived=True,
        confidence="source_confirmed",
    ),
    "technology_tier_4": Capability(
        "technology_tier_4", "Technology Tier 4 Access",
        "Endgame technology unlocks (Level 45+)", derived=True,
        confidence="source_confirmed",
    ),
}
