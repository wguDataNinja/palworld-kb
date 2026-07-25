from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from enum import Enum
from typing import Any, Optional


class StateConfidence(Enum):
    confirmed = "confirmed"
    assumed = "assumed"
    unknown = "unknown"


class InputMode(Enum):
    partial = "partial"
    complete_snapshot = "complete_snapshot"
    goal_specific = "goal_specific"


class TriState(Enum):
    present = "present"
    absent = "absent"
    unknown = "unknown"

    @staticmethod
    def from_bool(v: Optional[bool]) -> TriState:
        if v is True:
            return TriState.present
        if v is False:
            return TriState.absent
        return TriState.unknown


@dataclass
class PlayerState:
    player_level: int = 1
    known_pals: dict[str, TriState] = field(default_factory=dict)
    available_pals: list[str] = field(default_factory=list)
    preferred_team: list[str] = field(default_factory=list)
    base_workers: list[str] = field(default_factory=list)
    unlocked_technologies: dict[str, TriState] = field(default_factory=dict)
    built_facilities: dict[str, TriState] = field(default_factory=dict)
    known_recipes: dict[str, TriState] = field(default_factory=dict)
    owned_items: dict[str, int] = field(default_factory=dict)
    available_materials: dict[str, int] = field(default_factory=dict)
    completed_encounters: dict[str, TriState] = field(default_factory=dict)
    available_fast_travel: list[str] = field(default_factory=list)
    current_mounts: list[str] = field(default_factory=list)
    breeding_available: TriState = TriState.unknown
    worker_limit: int = 10
    team_size: int = 5
    difficulty_context: str = "normal"
    state_confidence: StateConfidence = StateConfidence.confirmed
    input_mode: InputMode = InputMode.partial

    def has_pal(self, slug: str) -> TriState:
        return self.known_pals.get(slug, TriState.unknown)

    def has_technology(self, tech_id: str) -> TriState:
        return self.unlocked_technologies.get(tech_id, TriState.unknown)

    def has_facility(self, facility_id: str) -> TriState:
        return self.built_facilities.get(facility_id, TriState.unknown)

    def has_encounter(self, encounter_id: str) -> TriState:
        return self.completed_encounters.get(encounter_id, TriState.unknown)

    def owned_item_count(self, item_id: str) -> int:
        return self.owned_items.get(item_id, 0)

    def to_dict(self) -> dict:
        d = asdict(self)
        d["state_confidence"] = self.state_confidence.value
        d["input_mode"] = self.input_mode.value
        tristate_map = {}
        for k, v in d.items():
            if isinstance(v, TriState):
                tristate_map[k] = v.value
        for key in ("known_pals", "unlocked_technologies", "built_facilities",
                      "known_recipes", "completed_encounters"):
            if key in d:
                d[key] = {k: v.value if isinstance(v, TriState) else v
                          for k, v in d[key].items()}
        if "breeding_available" in d and isinstance(d["breeding_available"], TriState):
            d["breeding_available"] = d["breeding_available"].value
        return d

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), indent=2, default=str)

    def validate(self) -> list[str]:
        errors = []
        if self.player_level < 1 or self.player_level > 60:
            errors.append(f"Invalid player_level: {self.player_level}")
        if self.worker_limit < 1:
            errors.append(f"Invalid worker_limit: {self.worker_limit}")
        if self.team_size < 1:
            errors.append(f"Invalid team_size: {self.team_size}")
        seen = set()
        for slug in self.available_pals:
            if slug in seen:
                errors.append(f"Duplicate available_pal: {slug}")
            seen.add(slug)
        for slug in self.preferred_team:
            if slug not in self.available_pals and self.input_mode == InputMode.complete_snapshot:
                errors.append(f"preferred_team member {slug} not in available_pals")
        return errors


def load_player_state(data: dict) -> PlayerState:
    if "input_mode" in data and isinstance(data["input_mode"], str):
        data["input_mode"] = InputMode(data["input_mode"])
    if "state_confidence" in data and isinstance(data["state_confidence"], str):
        data["state_confidence"] = StateConfidence(data["state_confidence"])
    for key in ("known_pals", "unlocked_technologies", "built_facilities",
                 "known_recipes", "completed_encounters"):
        if key in data and isinstance(data[key], dict):
            data[key] = {k: TriState(v) if isinstance(v, str) else v
                         for k, v in data[key].items()}
    if "breeding_available" in data and isinstance(data["breeding_available"], str):
        data["breeding_available"] = TriState(data["breeding_available"])
    return PlayerState(**data)
