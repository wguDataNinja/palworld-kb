from __future__ import annotations

import json
import subprocess
import sys

import pytest

from palworld_kb.base.work_data import (
    get_pal_suitabilities, find_pals_for_work, find_pals_matching_all,
    find_pals_matching_any, compare_workers, VALID_WORK_TYPES,
)
from palworld_kb.base.planner import (
    plan_workforce, plan_workforce_for_chain, plan_workforce_for_chains,
    analyze_roster, PRODUCTION_CHAINS, compute_conflict,
)
from palworld_kb.base.planner import WorkerAssignment


class TestWorkData:
    def test_get_pal_suitabilities_found(self):
        p = get_pal_suitabilities("anubis")
        assert p is not None
        assert p.get_level("Handiwork") >= 1

    def test_get_pal_suitabilities_not_found(self):
        p = get_pal_suitabilities("nonexistent")
        assert p is None

    def test_get_pal_suitabilities_with_entity_id(self):
        p = get_pal_suitabilities("PW-ENT-PAL-lamball")
        assert p is not None
        assert p.slug == "lamball"

    def test_find_pals_for_work_kindling(self):
        results = find_pals_for_work("Kindling", 1)
        assert len(results) > 0

    def test_find_pals_for_work_high_level(self):
        results = find_pals_for_work("Kindling", 5)
        assert len(results) > 0

    def test_find_pals_for_work_impossible_level(self):
        results = find_pals_for_work("Kindling", 99)
        assert len(results) == 0

    def test_find_pals_for_work_unknown_type(self):
        with pytest.raises(ValueError):
            find_pals_for_work("UnknownType", 1)

    def test_find_pals_matching_all(self):
        results = find_pals_matching_all([("Handiwork", 3), ("Mining", 3)])
        assert len(results) >= 0

    def test_find_pals_matching_any(self):
        results = find_pals_matching_any([("Kindling", 3), ("Watering", 3)])
        assert len(results) > 0

    def test_compare_workers(self):
        results = compare_workers(["anubis", "lamball"], ["Handiwork", "Mining"])
        assert len(results) == 2
        assert results[0]["slug"] == "anubis"

    def test_compare_workers_invalid_id(self):
        results = compare_workers(["nonexistent"], ["Handiwork"])
        assert len(results) == 0

    def test_valid_work_types_all_expected(self):
        expected = {"Kindling", "Watering", "Planting", "Generating Electricity",
                    "Handiwork", "Gathering", "Lumbering", "Mining",
                    "Medicine Production", "Cooling", "Transporting", "Farming"}
        assert VALID_WORK_TYPES == expected

    def test_primary_work(self):
        p = get_pal_suitabilities("anubis")
        assert p is not None
        assert p.primary_work is not None

    def test_deterministic_ordering(self):
        r1 = find_pals_for_work("Kindling", 1)
        r2 = find_pals_for_work("Kindling", 1)
        assert [p.slug for p in r1] == [p.slug for p in r2]


class TestPlanner:
    def test_one_job_one_worker(self):
        plan = plan_workforce([("Kindling", 1, 1)])
        assert len(plan.selected_workers) >= 1
        assert plan.coverage_score == 100.0

    def test_multiple_jobs(self):
        plan = plan_workforce([("Mining", 2, 1), ("Kindling", 2, 1)])
        assert plan.coverage_score > 0

    def test_insufficient_worker_limit(self):
        plan = plan_workforce([("Mining", 2, 3), ("Kindling", 2, 3)], max_workers=2)
        assert len(plan.selected_workers) <= 2

    def test_uncovered_requirements(self):
        plan = plan_workforce([("Kindling", 99, 1)])
        assert len(plan.uncovered_jobs) > 0

    def test_available_pals_filter(self):
        plan = plan_workforce([("Handiwork", 1, 1)], available_pals=["anubis"])
        assert len(plan.selected_workers) > 0
        assert plan.selected_workers[0].pal_slug == "anubis"

    def test_available_pals_empty(self):
        plan = plan_workforce([("Kindling", 1, 1)], available_pals=["nonexistent"])
        assert len(plan.selected_workers) == 0

    def test_excluded_pals(self):
        plan = plan_workforce([("Kindling", 3, 1)], excluded_pals=["jormuntide-ignis"])
        assert all(w.pal_slug != "jormuntide-ignis" for w in plan.selected_workers)

    def test_deterministic(self):
        plan1 = plan_workforce([("Mining", 2, 1), ("Kindling", 2, 1)])
        plan2 = plan_workforce([("Mining", 2, 1), ("Kindling", 2, 1)])
        assert [w.pal_slug for w in plan1.selected_workers] == [w.pal_slug for w in plan2.selected_workers]

    def test_minimum_workers_optimization(self):
        plan = plan_workforce([("Mining", 2, 1), ("Kindling", 2, 1)], optimize="minimum-workers")
        assert plan.criterion == "minimum-workers"

    def test_focused_optimization(self):
        plan = plan_workforce([("Kindling", 1, 1)], optimize="focused")
        assert plan.criterion == "focused"

    def test_plan_to_dict(self):
        plan = plan_workforce([("Kindling", 1, 1)])
        d = plan.to_dict()
        assert "workers" in d
        assert "coverage_score" in d


class TestProductionChains:
    def test_cake_chain(self):
        plan = plan_workforce_for_chain("cake")
        assert plan.coverage_score > 0

    def test_ingot_chain(self):
        plan = plan_workforce_for_chain("ingots")
        assert plan.coverage_score > 0

    def test_unknown_chain(self):
        plan = plan_workforce_for_chain("nonexistent")
        assert len(plan.warnings) > 0

    def test_multi_chain(self):
        plan = plan_workforce_for_chains(["cake", "ingots"])
        assert plan.coverage_score > 0

    def test_all_chains_have_workers(self):
        for cn in PRODUCTION_CHAINS:
            plan = plan_workforce_for_chain(cn)
            assert plan.coverage_score > 0, f"Chain {cn} has no coverage"

    def test_production_chains_defined(self):
        expected = {"cake", "ingots", "food", "wood", "stone", "electricity", "cooling", "medicine"}
        assert set(PRODUCTION_CHAINS.keys()) == expected


class TestRosterAnalysis:
    def test_roster_general(self):
        result = analyze_roster(["lamball", "cattiva", "anubis"], "general")
        assert len(result.available_pals) == 3

    def test_roster_mining(self):
        result = analyze_roster(["anubis", "astulon"], "mining")
        assert result.current_plan is not None

    def test_roster_cake(self):
        result = analyze_roster(["chikipi", "mozzarina", "beegarde"], "cake")
        assert result.current_plan is not None

    def test_most_valuable_missing(self):
        result = analyze_roster(["lamball"], "general")
        assert len(result.most_valuable_missing) > 0

    def test_roster_to_dict(self):
        result = analyze_roster(["lamball", "anubis"], "general")
        d = result.to_dict()
        assert "available_pals" in d


class TestConflictAnalysis:
    def test_compute_conflict_focused(self):
        from palworld_kb.base.work_data import PalWorkProfile, WorkSuitability
        profile = PalWorkProfile(
            slug="test", title="Test",
            suitabilities=[WorkSuitability(work_type="Kindling", level=3)],
        )
        score, expl = compute_conflict(profile, "Kindling")
        assert score == 0.0
        assert "focused" in expl

    def test_compute_conflict_unfocused(self):
        from palworld_kb.base.work_data import PalWorkProfile, WorkSuitability
        profile = PalWorkProfile(
            slug="test", title="Test",
            suitabilities=[
                WorkSuitability(work_type="Kindling", level=2),
                WorkSuitability(work_type="Mining", level=3),
                WorkSuitability(work_type="Transporting", level=2),
            ],
        )
        score, expl = compute_conflict(profile, "Kindling")
        assert score > 0

    def test_compute_conflict_stronger_other(self):
        from palworld_kb.base.work_data import PalWorkProfile, WorkSuitability
        profile = PalWorkProfile(
            slug="test", title="Test",
            suitabilities=[
                WorkSuitability(work_type="Kindling", level=1),
                WorkSuitability(work_type="Mining", level=4),
            ],
        )
        score, expl = compute_conflict(profile, "Kindling")
        assert "risk" in expl


class TestBaseCLI:
    def _run(self, *args):
        result = subprocess.run(
            [sys.executable, "-m", "palworld_kb.base"] + list(args),
            capture_output=True, text=True, timeout=15,
        )
        return result

    def test_workers_text(self):
        r = self._run("workers", "--work", "Kindling", "--minimum-level", "1")
        assert r.returncode == 0
        assert "Pals" in r.stdout

    def test_workers_json(self):
        r = self._run("workers", "--work", "Kindling", "--json")
        assert r.returncode == 0
        data = json.loads(r.stdout)
        assert len(data) > 0

    def test_plan_text(self):
        r = self._run("plan", "--requirements", "Mining:2:1,Kindling:1:1")
        assert r.returncode == 0
        assert "Workforce" in r.stdout

    def test_plan_json(self):
        r = self._run("plan", "--requirements", "Mining:2:1", "--json")
        assert r.returncode == 0
        data = json.loads(r.stdout)
        assert "workers" in data

    def test_chain_text(self):
        r = self._run("chain", "--name", "cake")
        assert r.returncode == 0
        assert "Cake" in r.stdout

    def test_roster_text(self):
        r = self._run("roster", "--available-pals", "lamball,anubis")
        assert r.returncode == 0
        assert "Roster" in r.stdout

    def test_roster_json(self):
        r = self._run("roster", "--available-pals", "lamball", "--json")
        assert r.returncode == 0
        data = json.loads(r.stdout)
        assert "available_pals" in data

    def test_unknown_work_type(self):
        r = self._run("workers", "--work", "UnknownType")
        assert r.returncode != 0

    def test_deterministic_json(self):
        r1 = self._run("plan", "--requirements", "Mining:2:1", "--json")
        r2 = self._run("plan", "--requirements", "Mining:2:1", "--json")
        assert r1.stdout == r2.stdout
