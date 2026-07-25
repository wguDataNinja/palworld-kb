from __future__ import annotations

import json
import subprocess
import sys

import pytest

from palworld_kb.combat.elements import (
    get_single_matchup, get_effective_elements, analyze_element_coverage,
    VALID_ELEMENTS,
)
from palworld_kb.combat.encounters import get_encounter, find_encounters_by_level, ENCOUNTERS
from palworld_kb.combat.planner import (
    get_pal_combat_profile, find_pals_by_element, compare_combat_pals,
    plan_team, analyze_combat_roster, prepare_encounter,
)


class TestElements:
    def test_fire_strong_against_grass(self):
        r = get_single_matchup("Fire", "Grass")
        assert r.category == "strong"

    def test_water_strong_against_fire(self):
        r = get_single_matchup("Water", "Fire")
        assert r.category == "strong"

    def test_fire_weak_against_water(self):
        r = get_single_matchup("Fire", "Water")
        assert r.category == "weak"

    def test_neutral_neutral(self):
        r = get_single_matchup("Neutral", "Neutral")
        assert r.category == "strong"

    def test_dark_vs_dragon(self):
        r = get_single_matchup("Dark", "Dragon")
        assert r.category == "weak"

    def test_dragon_vs_dark(self):
        r = get_single_matchup("Dragon", "Dark")
        assert r.category == "strong"

    def test_invalid_element(self):
        with pytest.raises(ValueError):
            get_single_matchup("Invalid", "Fire")

    def test_all_elements_covered(self):
        for atk in sorted(VALID_ELEMENTS):
            for dfn in sorted(VALID_ELEMENTS):
                r = get_single_matchup(atk, dfn)
                assert r.category in ("strong", "weak", "neutral")

    def test_get_effective_elements(self):
        results = get_effective_elements(["Grass"])
        assert len(results) > 0

    def test_analyze_coverage(self):
        coverage = analyze_element_coverage([["Fire", "Water"]], ["Grass"])
        assert coverage["advantages"] > 0

    def test_deterministic_explanation(self):
        r1 = get_single_matchup("Fire", "Grass")
        r2 = get_single_matchup("Fire", "Grass")
        assert r1.to_dict() == r2.to_dict()


class TestEncounters:
    def test_get_encounter_found(self):
        enc = get_encounter("anubis-field-boss")
        assert enc is not None
        assert enc.level == 47

    def test_get_encounter_not_found(self):
        enc = get_encounter("nonexistent")
        assert enc is None

    def test_all_encounters_have_elements(self):
        for eid, enc in ENCOUNTERS.items():
            assert len(enc.elements) > 0, f"{eid} has no elements"

    def test_all_encounters_have_location(self):
        for eid, enc in ENCOUNTERS.items():
            assert enc.location, f"{eid} has no location"

    def test_encounter_count(self):
        assert len(ENCOUNTERS) >= 15

    def test_encounter_types_present(self):
        types = {e.encounter_type for e in ENCOUNTERS.values()}
        assert "field_boss" in types
        assert "legendary" in types
        assert "tower_boss" in types

    def test_non_capturable_encounters(self):
        non_cap = [e for e in ENCOUNTERS.values() if not e.capturable]
        assert len(non_cap) >= 2

    def test_find_by_level(self):
        results = find_encounters_by_level(10, 30)
        assert len(results) > 0
        assert all(10 <= e.level <= 30 for e in results)

    def test_encounter_to_dict(self):
        enc = get_encounter("anubis-field-boss")
        d = enc.to_dict()
        assert d["encounter_id"] == "enc-field-anubis"


class TestCombatProfile:
    def test_get_profile_found(self):
        p = get_pal_combat_profile("anubis")
        assert p is not None
        assert "Ground" in p["elements"]

    def test_get_profile_not_found(self):
        p = get_pal_combat_profile("nonexistent")
        assert p is None

    def test_get_profile_with_entity_id(self):
        p = get_pal_combat_profile("PW-ENT-PAL-anubis")
        assert p is not None

    def test_find_by_element(self):
        results = find_pals_by_element("Fire")
        assert len(results) > 0

    def test_find_by_invalid_element(self):
        with pytest.raises(ValueError):
            find_pals_by_element("Invalid")

    def test_compare_combat_pals(self):
        results = compare_combat_pals(["anubis", "lamball"])
        assert len(results) == 2

    def test_compare_with_target(self):
        results = compare_combat_pals(
            ["anubis", "beakon"], target_encounter="jetragon-legendary"
        )
        assert len(results) > 0

    def test_profile_has_elements(self):
        p = get_pal_combat_profile("anubis")
        assert len(p["elements"]) > 0

    def test_profile_stats_optional(self):
        p = get_pal_combat_profile("lamball")
        assert p["stats"]["hp"] is not None


class TestCombatPlanner:
    def test_plan_known_encounter(self):
        plan = plan_team("anubis-field-boss")
        assert len(plan.team) > 0

    def test_plan_unknown_encounter(self):
        plan = plan_team("nonexistent")
        assert len(plan.warnings) > 0

    def test_plan_with_available_pals(self):
        plan = plan_team("anubis-field-boss", available_pals=["penking", "bushi", "azurobe"])
        assert len(plan.team) > 0

    def test_plan_team_size_limit(self):
        plan = plan_team("anubis-field-boss", team_size=3)
        assert len(plan.team) <= 3

    def test_plan_different_optimizations(self):
        plan1 = plan_team("jetragon-legendary", optimize="elemental_coverage")
        plan2 = plan_team("jetragon-legendary", optimize="offensive")
        assert plan1.criterion != plan2.criterion

    def test_plan_capture_objective(self):
        plan = plan_team("anubis-field-boss", objective="capture")
        assert plan is not None

    def test_plan_non_capturable_warning(self):
        plan = plan_team("zoe-grizzbolt-tower", objective="capture")
        assert any("cannot be captured" in w for w in plan.warnings)

    def test_plan_deterministic(self):
        plan1 = plan_team("anubis-field-boss", available_pals=["penking", "bushi"])
        plan2 = plan_team("anubis-field-boss", available_pals=["penking", "bushi"])
        assert [m["slug"] for m in plan1.team] == [m["slug"] for m in plan2.team]

    def test_missing_coverage_reported(self):
        plan = plan_team("frostallion-legendary", available_pals=["lamball"])
        assert len(plan.missing_coverage) > 0 or len(plan.warnings) > 0

    def test_excluded_pals(self):
        plan = plan_team("anubis-field-boss", excluded_pals=["penking"])
        assert all(m["slug"] != "penking" for m in plan.team)


class TestRosterAnalysis:
    def test_analyze_roster_known(self):
        result = analyze_combat_roster(["anubis", "beakon"], "anubis-field-boss")
        assert "team" in result

    def test_analyze_roster_unknown_encounter(self):
        result = analyze_combat_roster(["anubis"], "nonexistent")
        assert "error" in result

    def test_most_valuable_missing(self):
        result = analyze_combat_roster(["lamball"], "jetragon-legendary")
        assert "most_valuable_missing" in result

    def test_roster_deterministic(self):
        r1 = analyze_combat_roster(["anubis", "beakon"], "anubis-field-boss")
        r2 = analyze_combat_roster(["anubis", "beakon"], "anubis-field-boss")
        assert [m["slug"] for m in r1["team"]] == [m["slug"] for m in r2["team"]]


class TestPreparation:
    def test_prepare_known_encounter(self):
        checklist = prepare_encounter("anubis-field-boss")
        assert "required" in checklist

    def test_prepare_unknown_encounter(self):
        checklist = prepare_encounter("nonexistent")
        assert "error" in checklist

    def test_prepare_capture_goal(self):
        checklist = prepare_encounter("anubis-field-boss", objective="capture")
        assert checklist["objective"] == "capture"

    def test_prepare_non_capturable(self):
        checklist = prepare_encounter("zoe-grizzbolt-tower", objective="capture")
        assert any("cannot be captured" in note for note in checklist.get("heuristic_notes", []))

    def test_prepare_legendary_has_notes(self):
        checklist = prepare_encounter("frostallion-legendary")
        assert len(checklist["heuristic_notes"]) > 0

    def test_prepare_deterministic(self):
        c1 = prepare_encounter("anubis-field-boss")
        c2 = prepare_encounter("anubis-field-boss")
        assert c1["required"] == c2["required"]


class TestCombatCLI:
    def _run(self, *args):
        result = subprocess.run(
            [sys.executable, "-m", "palworld_kb.combat"] + list(args),
            capture_output=True, text=True, timeout=15,
        )
        return result

    def test_elements_text(self):
        r = self._run("elements", "--attacker", "fire", "--defender", "grass", "--verbose")
        assert r.returncode == 0
        assert "strong" in r.stdout

    def test_encounter_text(self):
        r = self._run("encounter", "--id", "jetragon-legendary")
        assert r.returncode == 0
        assert "Jetragon" in r.stdout

    def test_plan_text(self):
        r = self._run("plan", "--encounter", "anubis-field-boss")
        assert r.returncode == 0
        assert "Combat Plan" in r.stdout

    def test_plan_json(self):
        r = self._run("plan", "--encounter", "anubis-field-boss", "--json")
        assert r.returncode == 0
        data = json.loads(r.stdout)
        assert "target" in data

    def test_roster_text(self):
        r = self._run("roster", "--encounter", "anubis-field-boss",
                       "--available-pals", "penking,bushi")
        assert r.returncode == 0

    def test_prepare_text(self):
        r = self._run("prepare", "--encounter", "anubis-field-boss")
        assert r.returncode == 0
        assert "Preparation" in r.stdout

    def test_prepare_capture_json(self):
        r = self._run("prepare", "--encounter", "anubis-field-boss",
                       "--objective", "capture", "--json")
        assert r.returncode == 0
        data = json.loads(r.stdout)
        assert data["objective"] == "capture"

    def test_unknown_encounter_exit_code(self):
        r = self._run("encounter", "--id", "nonexistent")
        assert r.returncode != 0

    def test_deterministic_json(self):
        r1 = self._run("plan", "--encounter", "anubis-field-boss", "--json")
        r2 = self._run("plan", "--encounter", "anubis-field-boss", "--json")
        assert r1.stdout == r2.stdout
