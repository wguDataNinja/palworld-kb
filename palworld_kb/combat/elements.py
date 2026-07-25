"""
Canonical elemental strength/weakness system.

Relationships sourced from wiki.gg and official Palworld game data.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

VALID_ELEMENTS: set[str] = {
    "Neutral", "Fire", "Water", "Electric", "Grass",
    "Ice", "Ground", "Dark", "Dragon",
}

# Strong against → Weak against (both directions)
# Sourced from wiki.gg Palworld elemental chart
ELEMENT_MATCHUPS: dict[str, list[tuple[str, str]]] = {
    "strong_against": [
        ("Fire", "Grass"), ("Fire", "Ice"),
        ("Water", "Fire"), ("Water", "Ground"),
        ("Electric", "Water"), ("Electric", "Dragon"),
        ("Grass", "Electric"), ("Grass", "Ground"),
        ("Ice", "Dragon"), ("Ice", "Ground"),
        ("Ground", "Fire"), ("Ground", "Electric"),
        ("Dark", "Neutral"), ("Dark", "Dark"),
        ("Dragon", "Dark"),
        ("Neutral", "Neutral"),
    ],
    "weak_against": [
        ("Fire", "Water"), ("Fire", "Ground"),
        ("Water", "Electric"), ("Water", "Grass"),
        ("Electric", "Ground"), ("Electric", "Grass"),
        ("Grass", "Fire"), ("Grass", "Water"),
        ("Ice", "Fire"), ("Ice", "Water"),
        ("Ground", "Water"), ("Ground", "Grass"),
        ("Dark", "Dragon"),
        ("Dragon", "Ice"), ("Dragon", "Dragon"),
    ],
}

STRONG_SET = set(ELEMENT_MATCHUPS["strong_against"])
WEAK_SET = set(ELEMENT_MATCHUPS["weak_against"])


@dataclass
class MatchupResult:
    attacker: str = ""
    defender: str = ""
    category: str = "neutral"
    explanation: str = ""

    def to_dict(self) -> dict:
        return {
            "attacker": self.attacker,
            "defender": self.defender,
            "category": self.category,
            "explanation": self.explanation,
        }


def _validate_element(e: str) -> None:
    if e not in VALID_ELEMENTS:
        raise ValueError(f"Unknown element: '{e}'. Valid: {sorted(VALID_ELEMENTS)}")


def get_single_matchup(attacker_element: str, defender_element: str) -> MatchupResult:
    _validate_element(attacker_element)
    _validate_element(defender_element)

    key = (attacker_element, defender_element)

    if key in STRONG_SET:
        return MatchupResult(
            attacker=attacker_element, defender=defender_element,
            category="strong", explanation=f"{attacker_element} is strong against {defender_element}",
        )
    if key in WEAK_SET:
        return MatchupResult(
            attacker=attacker_element, defender=defender_element,
            category="weak", explanation=f"{attacker_element} is weak against {defender_element}",
        )
    return MatchupResult(
        attacker=attacker_element, defender=defender_element,
        category="neutral", explanation=f"{attacker_element} vs {defender_element}: neutral",
    )


def get_effective_elements(target_elements: list[str]) -> list[dict]:
    results = []
    for target in target_elements:
        strong_attackers = []
        for elem in sorted(VALID_ELEMENTS):
            r = get_single_matchup(elem, target)
            if r.category == "strong":
                strong_attackers.append(elem)
        results.append({
            "target_element": target,
            "strong_attackers": strong_attackers,
        })
    return results


def get_vulnerable_elements(pal_elements: list[str]) -> list[dict]:
    results = []
    for pal_elem in pal_elements:
        weak_to = []
        for elem in sorted(VALID_ELEMENTS):
            r = get_single_matchup(elem, pal_elem)
            if r.category == "weak":
                weak_to.append(elem)
            elif r.category == "strong":
                pass
        results.append({
            "pal_element": pal_elem,
            "vulnerable_to": weak_to,
        })
    return results


def analyze_element_coverage(
    team_elements: list[list[str]],
    target_elements: list[str],
) -> dict:
    advantages = 0
    disadvantages = 0
    neutral = 0
    details = []

    for team_elems in team_elements:
        for te in team_elems:
            for de in target_elements:
                r = get_single_matchup(te, de)
                if r.category == "strong":
                    advantages += 1
                elif r.category == "weak":
                    disadvantages += 1
                else:
                    neutral += 1
                details.append(r.to_dict())

    score = advantages - disadvantages
    return {
        "advantages": advantages,
        "disadvantages": disadvantages,
        "neutral": neutral,
        "score": score,
        "details": details,
    }
