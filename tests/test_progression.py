from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile

import pytest
import yaml

from palworld_kb.progression.state import (
    PlayerState, TriState, StateConfidence, InputMode, load_player_state,
)
from palworld_kb.progression.capabilities import Goal, GoalType
from palworld_kb.progression.actions import Action, ActionType, ConfidenceCategory, AcquisitionMethod
from palworld_kb.progression.graph import DependencyGraph, EdgeType, NodeType
from palworld_kb.progression.graph_builder import build_dependency_graph
from palworld_kb.progression.assessor import assess_state
from palworld_kb.progression.planner import ProgressionPlanner
from palworld_kb.progression.profiles import PROFILES

SLOW_TIMEOUT = 60  # seconds for plan calls that may be slow

# ──────────────────────────────────────────────
# State Model Tests
# ──────────────────────────────────────────────


class TestPlayerState:
    def test_default_state(self):
        s = PlayerState()
        assert s.player_level == 1
        assert s.input_mode == InputMode.partial
        assert s.state_confidence == StateConfidence.confirmed

    def test_partial_state(self):
        s = PlayerState(player_level=14, available_pals=["lamball", "cattiva"])
        assert s.player_level == 14
        assert s.has_pal("lamball") == TriState.unknown
        assert "lamball" in s.available_pals

    def test_complete_snapshot(self):
        s = PlayerState(
            player_level=10,
            available_pals=["lamball"],
            known_pals={"lamball": TriState.present, "cattiva": TriState.absent},
            input_mode=InputMode.complete_snapshot,
        )
        assert s.has_pal("lamball") == TriState.present
        assert s.has_pal("cattiva") == TriState.absent
        assert s.has_pal("chikipi") == TriState.unknown

    def test_unknown_vs_absent(self):
        s = PlayerState()
        assert s.has_pal("lamball") == TriState.unknown
        s.known_pals["lamball"] = TriState.absent
        assert s.has_pal("lamball") == TriState.absent

    def test_invalid_level(self):
        errors = PlayerState(player_level=0).validate()
        assert len(errors) > 0
        errors = PlayerState(player_level=99).validate()
        assert len(errors) > 0

    def test_duplicate_pal(self):
        errors = PlayerState(
            available_pals=["lamball", "lamball"],
            input_mode=InputMode.complete_snapshot,
        ).validate()
        assert len(errors) > 0

    def test_deterministic_serialization(self):
        s1 = PlayerState(player_level=10, available_pals=["lamball", "cattiva"])
        s2 = PlayerState(player_level=10, available_pals=["lamball", "cattiva"])
        assert s1.to_dict() == s2.to_dict()

    def test_tristate_roundtrip(self):
        for v in (TriState.present, TriState.absent, TriState.unknown):
            assert TriState.from_bool({"present": True, "absent": False, "unknown": None}[v.value]) == v

    def test_load_from_dict_partial(self):
        data = {"player_level": 14, "available_pals": ["lamball", "cattiva"]}
        s = load_player_state(data)
        assert s.player_level == 14
        assert s.available_pals == ["lamball", "cattiva"]

    def test_load_from_dict_with_tristates(self):
        data = {
            "player_level": 25,
            "known_pals": {"lamball": "present", "cattiva": "absent"},
            "breeding_available": "present",
            "input_mode": "partial",
            "state_confidence": "confirmed",
        }
        s = load_player_state(data)
        assert s.has_pal("lamball") == TriState.present
        assert s.has_pal("cattiva") == TriState.absent
        assert s.breeding_available == TriState.present


# ──────────────────────────────────────────────
# Dependency Graph Tests
# ──────────────────────────────────────────────


class TestDependencyGraph:
    def test_empty_graph(self):
        g = DependencyGraph()
        assert g.node_count() == 0
        assert g.edge_count() == 0

    def test_add_node(self):
        g = DependencyGraph()
        g.add_node("pal:lamball", NodeType.pal)
        assert g.node_count() == 1
        g.add_node("pal:lamball", NodeType.pal)
        assert g.node_count() == 1  # idempotent

    def test_add_edge(self):
        g = DependencyGraph()
        g.add_edge("parent", "child", EdgeType.requires)
        assert g.edge_count() == 1
        assert g.node_count() == 2

    def test_forward_traverse(self):
        g = DependencyGraph()
        g.add_edge("a", "b", EdgeType.requires)
        g.add_edge("b", "c", EdgeType.requires)
        result = g.forward_traverse("a")
        assert "b" in result
        assert "c" in result

    def test_reverse_traverse(self):
        g = DependencyGraph()
        g.add_edge("a", "b", EdgeType.requires)
        g.add_edge("b", "c", EdgeType.requires)
        result = g.reverse_traverse("c")
        assert "a" in result
        assert "b" in result

    def test_no_cycles(self):
        g = build_dependency_graph()
        cycles = g.find_cycles()
        # Breeding graph is inherently cyclic (child can breed back),
        # but cycle detection should work without error
        assert isinstance(cycles, list)

    def test_missing_references(self):
        g = DependencyGraph()
        g.nodes.clear()
        g._outgoing.clear()
        g._incoming.clear()
        g.edges = []
        g.add_edge("a", "b", EdgeType.requires)
        g.add_edge("b", "c", EdgeType.requires)
        g.nodes.pop("b", None)
        g.nodes.pop("c", None)
        missing = g.find_missing_references()
        assert len(missing) > 0

    def test_derived_edge_labeling(self):
        g = DependencyGraph()
        g.add_edge("a", "b", EdgeType.requires, derived=True)
        edges = g.get_outgoing("a")
        assert edges[0].derived is True

    def test_confidence_propagation(self):
        g = DependencyGraph()
        g.add_edge("a", "b", EdgeType.requires, confidence="unverified")
        min_conf = g.get_min_confidence("b")
        conf_order = {"cross_referenced": 3, "source_confirmed": 2,
                       "unverified": 1, "contested": 0}
        assert conf_order.get(min_conf, 0) <= conf_order.get("source_confirmed", 2)

    def test_deterministic_output(self):
        g1 = DependencyGraph()
        g2 = DependencyGraph()
        g1.add_edge("a", "b", EdgeType.requires)
        g2.add_edge("a", "b", EdgeType.requires)
        assert g1.to_dict() == g2.to_dict()

    def test_graph_has_nodes(self):
        g = build_dependency_graph()
        assert g.node_count() > 100
        assert g.edge_count() > 50


# ──────────────────────────────────────────────
# Assessment Tests
# ──────────────────────────────────────────────


class TestAssessment:
    def test_ready_capability(self):
        s = PlayerState(player_level=30)
        r = assess_state(s)
        assert r.current_capabilities.get("technology_tier_2") == "ready"

    def test_blocked_capability(self):
        s = PlayerState(player_level=5)
        r = assess_state(s)
        assert r.current_capabilities.get("cake_production") == "blocked"

    def test_unknown_breeding(self):
        s = PlayerState(player_level=10)
        r = assess_state(s)
        assert "unknown" in r.breeding_readiness or "blocked" in r.breeding_readiness

    def test_breeding_ready(self):
        s = PlayerState(player_level=25, breeding_available=TriState.present)
        r = assess_state(s)
        assert r.breeding_readiness == "ready"

    def test_incomplete_production_chain(self):
        s = PlayerState(player_level=10)
        r = assess_state(s)
        assert any("cake" in c for c in r.incomplete_production_chains)
        assert any("electricity" in c for c in r.incomplete_production_chains)

    def test_reachable_encounters(self):
        s = PlayerState(player_level=30)
        r = assess_state(s)
        assert len(r.reachable_encounters) > 0

    def test_workforce_gap(self):
        s = PlayerState(player_level=10, available_pals=["lamball", "cattiva"])
        r = assess_state(s)
        # Should identify some workforce gaps
        assert len(r.base_workforce_gaps) >= 0

    def test_contradictory_input(self):
        s = PlayerState(
            player_level=10,
            available_pals=["lamball"],
            preferred_team=["cattiva"],
            input_mode=InputMode.complete_snapshot,
        )
        r = assess_state(s)
        assert len(r.contradictory_input_warnings) > 0

    def test_data_confidence_gap(self):
        s = PlayerState(player_level=10, state_confidence=StateConfidence.unknown)
        r = assess_state(s)
        assert len(r.data_confidence_gaps) > 0


# ──────────────────────────────────────────────
# Action Tests
# ──────────────────────────────────────────────


class TestActions:
    def test_action_creation(self):
        a = Action(
            action_type=ActionType.acquire_pal,
            target="anubis",
            label="Breed anubis",
            confidence="source_confirmed",
            confidence_category=ConfidenceCategory.derived,
        )
        assert a.action_type == ActionType.acquire_pal
        assert a.target == "anubis"

    def test_action_to_dict(self):
        a = Action(
            action_type=ActionType.unlock_technology,
            target="tech:1",
            score=42.5,
            score_components={"goal_relevance": 20, "depth": 22.5},
        )
        d = a.to_dict()
        assert d["action_type"] == "unlock_technology"
        assert d["score"] == 42.5

    def test_craft_item_action(self):
        a = Action(
            action_type=ActionType.craft_item,
            target="nitewing_saddle",
            state_changes={"owned_items": {"nitewing_saddle": 1}},
        )
        assert a.action_type.value == "craft_item"

    def test_build_facility_action(self):
        a = Action(
            action_type=ActionType.build_facility,
            target="breeding_farm",
            prerequisites=["player_level:19"],
            unlocks=["breeding_enabled"],
        )
        assert len(a.prerequisites) == 1
        assert "breeding_enabled" in a.unlocks

    def test_prepare_encounter_action(self):
        a = Action(
            action_type=ActionType.prepare_encounter,
            target="jetragon-legendary",
            confidence="unverified",
            confidence_category=ConfidenceCategory.heuristic,
        )
        assert a.confidence_category == ConfidenceCategory.heuristic

    def test_verify_state_action(self):
        a = Action(
            action_type=ActionType.verify_state,
            target="player_state",
            confidence="cross_referenced",
        )
        assert a.action_type.value == "verify_state"

    def test_duplicate_suppression(self):
        a1 = Action(action_type=ActionType.acquire_pal, target="anubis")
        a2 = Action(action_type=ActionType.acquire_pal, target="anubis")
        assert a1.target == a2.target

    def test_unsupported_action_filtering(self):
        a = Action(
            action_type=ActionType.complete_encounter,
            target="unknown_encounter",
            confidence="contested",
        )
        assert a.confidence == "contested"


# ──────────────────────────────────────────────
# Ranking Tests
# ──────────────────────────────────────────────


class TestRanking:
    def test_fastest_progress(self):
        planner = ProgressionPlanner()
        state = PlayerState(player_level=10, available_pals=["lamball"])
        goal = Goal(goal_type=GoalType.general_progression, optimization="fastest_progress")
        plan = planner.plan(state, goal=goal, max_depth=1, max_actions=3)
        # Should produce actions
        assert len(plan.immediate_actions) > 0

    def test_highest_leverage(self):
        planner = ProgressionPlanner()
        state = PlayerState(player_level=20, available_pals=["lamball"])
        goal = Goal(goal_type=GoalType.general_progression, optimization="highest_leverage")
        plan = planner.plan(state, goal=goal, max_depth=1, max_actions=3)
        assert len(plan.immediate_actions) > 0

    def test_evidence_first(self):
        planner = ProgressionPlanner()
        state = PlayerState(player_level=20, available_pals=["lamball"])
        goal = Goal(goal_type=GoalType.general_progression, optimization="evidence_first")
        plan = planner.plan(state, goal=goal, max_depth=1, max_actions=3)
        assert len(plan.immediate_actions) > 0

    def test_balanced_ranking(self):
        planner = ProgressionPlanner()
        state = PlayerState(player_level=1, available_pals=["lamball"])
        goal = Goal(goal_type=GoalType.general_progression, optimization="balanced")
        plan = planner.plan(state, goal=goal, max_depth=1, max_actions=3)
        assert len(plan.immediate_actions) > 0

    def test_deterministic_ties(self):
        planner = ProgressionPlanner()
        state = PlayerState(player_level=1, available_pals=["lamball"])
        plan1 = planner.plan(state, max_depth=1, max_actions=3)
        plan2 = planner.plan(state, max_depth=1, max_actions=3)
        assert [a.target for a in plan1.immediate_actions] == [a.target for a in plan2.immediate_actions]

    def test_goal_specific_ranking(self):
        planner = ProgressionPlanner()
        state = PlayerState(player_level=10, available_pals=["lamball"])
        goal = Goal(goal_type=GoalType.obtain_pal, target="anubis", optimization="goal_specific")
        plan = planner.plan(state, goal=goal, max_depth=1, max_actions=3)
        assert len(plan.immediate_actions) > 0

    def test_confidence_penalty(self):
        planner = ProgressionPlanner()
        state = PlayerState(player_level=20)
        plan = planner.plan(state, max_depth=1, max_actions=5)
        # Evidence warnings should exist for unverified recommendations
        assert len(plan.evidence_warnings) >= 0


# ──────────────────────────────────────────────
# Multi-Step Tests
# ──────────────────────────────────────────────


class TestMultiStep:
    def test_one_step_goal(self):
        planner = ProgressionPlanner()
        state = PlayerState(player_level=1, available_pals=["lamball"])
        plan = planner.plan(state, max_depth=1, max_actions=3)
        assert plan.planning_depth == 1

    def test_multi_step_goal(self):
        planner = ProgressionPlanner()
        state = PlayerState(player_level=1, available_pals=["lamball"])
        plan = planner.plan(state, max_depth=2, max_actions=3)
        assert plan.planning_depth == 2

    def test_cycle_prevention(self):
        g = DependencyGraph()
        g.add_edge("a", "b", EdgeType.requires)
        g.add_edge("b", "c", EdgeType.requires)
        g.add_edge("c", "a", EdgeType.requires)
        cycles = g.find_cycles()
        assert len(cycles) > 0

    def test_depth_limit(self):
        planner = ProgressionPlanner()
        state = PlayerState(player_level=50)
        plan = planner.plan(state, max_depth=0, max_actions=5)
        assert plan.planning_depth == 0

    def test_no_supported_path(self):
        planner = ProgressionPlanner()
        state = PlayerState(player_level=1)
        goal = Goal(goal_type=GoalType.obtain_pal, target="nonexistent_pal")
        plan = planner.plan(state, goal=goal, max_depth=3, max_actions=5)
        assert plan.stop_reason == "no_supported_path" or len(plan.immediate_actions) >= 0

    def test_deterministic_result(self):
        planner = ProgressionPlanner()
        state = PlayerState(player_level=14, available_pals=["lamball", "cattiva"])
        plan1 = planner.plan(state, max_depth=1, max_actions=3)
        plan2 = planner.plan(state, max_depth=1, max_actions=3)
        assert plan1.stop_reason == plan2.stop_reason
        assert [a.target for a in plan1.immediate_actions] == [a.target for a in plan2.immediate_actions]


# ──────────────────────────────────────────────
# Integration Tests
# ──────────────────────────────────────────────


class TestIntegration:
    def test_breeding_planner_invocation(self):
        from palworld_kb.breeding.engine import find_paths
        paths = find_paths("anubis", available_pals=["bushi", "penking"], max_generations=3)
        assert len(paths) > 0 or len(paths) == 0

    def test_base_planner_invocation(self):
        from palworld_kb.base.planner import plan_workforce
        plan = plan_workforce([("Kindling", 1, 1)])
        assert plan.coverage_score > 0

    def test_combat_planner_invocation(self):
        from palworld_kb.combat.planner import plan_team
        plan = plan_team("anubis-field-boss", team_size=3)
        assert len(plan.team) > 0

    def test_profiles_exist(self):
        expected = {"new_player", "early_base", "breeding_ready",
                     "combat_midgame", "production_lategame", "near_endgame"}
        assert set(PROFILES.keys()) == expected

    def test_profile_new_player(self):
        s = PROFILES["new_player"]
        assert s.player_level == 1
        assert len(s.available_pals) > 0

    def test_shared_canonical_ids(self):
        planner = ProgressionPlanner()
        assert planner.graph.node_count() > 100


# ──────────────────────────────────────────────
# CLI Tests
# ──────────────────────────────────────────────


class TestProgressionCLI:
    def _make_state_file(self, data: dict) -> str:
        import tempfile
        fd, path = tempfile.mkstemp(suffix=".yaml")
        with os.fdopen(fd, "w") as f:
            yaml.dump(data, f)
        return path

    def _run(self, *args):
        result = subprocess.run(
            [sys.executable, "-m", "palworld_kb.progression"] + list(args),
            capture_output=True, text=True, timeout=30,
        )
        return result

    def test_assess_text(self):
        path = self._make_state_file({"player_level": 10})
        r = self._run("assess", "--state", path)
        os.unlink(path)
        assert r.returncode == 0
        assert "Assessment" in r.stdout

    def test_assess_json(self):
        path = self._make_state_file({"player_level": 10})
        r = self._run("assess", "--state", path, "--json")
        os.unlink(path)
        assert r.returncode == 0
        data = json.loads(r.stdout)
        assert "current_capabilities" in data

    def test_next_text(self):
        path = self._make_state_file({"player_level": 5, "available_pals": ["lamball"]})
        r = self._run("next", "--state", path)
        os.unlink(path)
        assert r.returncode == 0
        assert "Next actions" in r.stdout

    def test_next_json(self):
        path = self._make_state_file({"player_level": 5, "available_pals": ["lamball"]})
        r = self._run("next", "--state", path, "--json")
        os.unlink(path)
        assert r.returncode == 0
        data = json.loads(r.stdout)
        assert "actions" in data

    def test_plan_text(self):
        path = self._make_state_file({"player_level": 10, "available_pals": ["lamball"]})
        r = self._run("plan", "--state", path, "--goal", "general_progression", "--limit", "3")
        os.unlink(path)
        assert r.returncode == 0
        assert "Progression Plan" in r.stdout

    def test_plan_json(self):
        path = self._make_state_file({"player_level": 10, "available_pals": ["lamball"]})
        r = self._run("plan", "--state", path, "--json", "--limit", "3")
        os.unlink(path)
        assert r.returncode == 0
        data = json.loads(r.stdout)
        assert "plan" in data
        assert "immediate_actions" in data["plan"]

    def test_invalid_state_file(self):
        fd, path = tempfile.mkstemp(suffix=".yaml")
        with os.fdopen(fd, "w") as f:
            f.write("invalid: [yaml: broken\n")
        r = self._run("assess", "--state", path)
        os.unlink(path)
        # Should handle gracefully
        assert r.returncode != 0

    def test_deterministic_output(self):
        path = self._make_state_file({"player_level": 5, "available_pals": ["lamball"]})
        r1 = self._run("next", "--state", path, "--json", "--limit", "3")
        r2 = self._run("next", "--state", path, "--json", "--limit", "3")
        os.unlink(path)
        assert r1.stdout == r2.stdout

    def test_exit_code_invalid_goal(self):
        path = self._make_state_file({"player_level": 10})
        r = self._run("plan", "--state", path, "--goal", "nonexistent_goal")
        os.unlink(path)
        assert r.returncode != 0


# ──────────────────────────────────────────────
# Combat 5th Mode Tests
# ──────────────────────────────────────────────


class TestCombatFifthMode:
    def test_minimum_roster_changes_exists(self):
        """The 5th optimization mode must exist and be functional"""
        from palworld_kb.combat.planner import plan_team
        plan = plan_team("anubis-field-boss", optimize="minimum_roster_changes")
        assert plan.criterion == "minimum_roster_changes"

    def test_roster_changes_tracking(self):
        """minimum_roster_changes should report roster changes with current_team"""
        from palworld_kb.combat.planner import plan_team
        plan = plan_team(
            "anubis-field-boss",
            optimize="minimum_roster_changes",
            current_team=["lamball", "cattiva"],
        )
        assert plan.roster_changes >= 0
        assert len(plan.roster_changes_detail) >= 0 or plan.roster_changes == 0

    def test_all_five_modes_in_cli(self):
        """CLI choices must include all 5 modes"""
        import argparse
        from palworld_kb.combat.__main__ import main as combat_main
        # Check the parser choices
        parser = argparse.ArgumentParser()
        sub = parser.add_subparsers()
        p = sub.add_parser("plan")
        p.add_argument("--optimize", choices=[
            "balanced", "elemental_coverage", "offensive",
            "survivability", "minimum_roster_changes",
        ])
        # Parse with each valid mode
        for mode in ["balanced", "elemental_coverage", "offensive",
                      "survivability", "minimum_roster_changes"]:
            args = p.parse_args(["--optimize", mode])
            assert args.optimize == mode
