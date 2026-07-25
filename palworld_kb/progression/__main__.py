from __future__ import annotations

import argparse
import json
import os
import sys

import yaml

from palworld_kb.progression.state import PlayerState, load_player_state, InputMode
from palworld_kb.progression.capabilities import Goal, GoalType
from palworld_kb.progression.planner import ProgressionPlanner
from palworld_kb.progression.profiles import PROFILES


def _load_state(path: str) -> PlayerState:
    with open(path) as f:
        if path.endswith(".json"):
            data = json.load(f)
        else:
            data = yaml.safe_load(f)
    if not isinstance(data, dict):
        print(f"Error: {path} does not contain a valid state object", file=sys.stderr)
        sys.exit(2)
    return load_player_state(data)


def cmd_assess(args):
    state = _load_state(args.state)
    planner = ProgressionPlanner()
    assessment = planner.assess(state)
    if args.json:
        print(json.dumps(assessment.to_dict(), indent=2))
    else:
        print(f"Assessment for Level {state.player_level} player:")
        print(f"  Capabilities ready: {sum(1 for v in assessment.current_capabilities.values() if v == 'ready')}")
        print(f"  Missing critical: {', '.join(assessment.missing_critical_capabilities) or 'none'}")
        print(f"  Incomplete chains: {', '.join(assessment.incomplete_production_chains) or 'none'}")
        print(f"  Reachable encounters: {len(assessment.reachable_encounters)}")
        print(f"  Unprepared encounters: {len(assessment.unprepared_encounters)}")
        print(f"  Breeding: {assessment.breeding_readiness}")
        print(f"  Workforce gaps: {', '.join(assessment.base_workforce_gaps) or 'none'}")


def cmd_plan(args):
    state = _load_state(args.state)

    goal = Goal(
        goal_type=GoalType(args.goal.split(":")[0]) if ":" in args.goal
               else GoalType(args.goal),
        target=args.goal.split(":", 1)[1] if ":" in args.goal else "",
        planning_depth=args.max_depth,
        max_actions=args.limit,
        optimization=args.optimize,
        required_confidence=args.min_confidence,
    )
    if args.target:
        goal.target = args.target

    planner = ProgressionPlanner()
    plan = planner.plan(state, goal=goal, max_depth=args.max_depth,
                        max_actions=args.limit)

    if args.json:
        output = {"plan": plan.to_dict()}
        print(json.dumps(output, indent=2))
    else:
        print(f"Progression Plan for Level {state.player_level} player")
        print(f"Goal: {goal.goal_type.value}{':' + goal.target if goal.target else ''}")
        print(f"Optimization: {goal.optimization}")
        print(f"Planning depth: {args.max_depth}")
        print(f"Stop reason: {plan.stop_reason}")
        print()

        if plan.immediate_actions:
            for i, action in enumerate(plan.immediate_actions):
                print(f"Action {i+1}: {action.label}")
                print(f"  Type: {action.action_type.value}")
                print(f"  Confidence: {action.confidence} ({action.confidence_category.value})")
                print(f"  Score: {action.score}")
                print(f"  Rationale: {action.ranking_rationale}")
                if action.prerequisites:
                    print(f"  Requires: {', '.join(action.prerequisites)}")
                if action.unlocks:
                    print(f"  Unlocks: {', '.join(action.unlocks)}")
                print()
        else:
            print("No supported actions found.")

        if plan.evidence_warnings:
            print("Evidence warnings:")
            for w in plan.evidence_warnings:
                print(f"  ⚠ {w}")
            print()

        if plan.unresolved_blockers:
            print("Unresolved blockers:")
            for b in plan.unresolved_blockers:
                print(f"  ✗ {b}")
            print()


def cmd_next(args):
    state = _load_state(args.state)
    planner = ProgressionPlanner()
    plan = planner.plan(state, max_depth=1, max_actions=args.limit)

    if args.json:
        print(json.dumps({
            "state_level": state.player_level,
            "actions": [a.to_dict() for a in plan.immediate_actions],
            "stop_reason": plan.stop_reason,
        }, indent=2))
    else:
        print(f"Next actions for Level {state.player_level} player:")
        for i, action in enumerate(plan.immediate_actions[:args.limit]):
            print(f"\n  {i+1}. {action.label}")
            print(f"     {action.description}")
            print(f"     Confidence: {action.confidence} — {action.ranking_rationale}")


def cmd_explain(args):
    import json
    plan_path = args.plan
    with open(plan_path) as f:
        plan_data = json.load(f)

    planner = ProgressionPlanner()
    plan = planner.plan(PlayerState(), max_depth=1, max_actions=1)

    plan_dict = plan_data if isinstance(plan_data, dict) and "immediate_actions" in plan_data else {}

    actions = plan_dict.get("immediate_actions", [])
    if args.action <= len(actions):
        action = actions[args.action - 1]
        print(json.dumps(action, indent=2))
    else:
        print(f"Action {args.action} out of range (max {len(actions)})", file=sys.stderr)
        sys.exit(2)


def main():
    parser = argparse.ArgumentParser(
        prog="python -m palworld_kb.progression",
        description="Unified Player Progression Planner"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # assess
    p = sub.add_parser("assess", help="Assess current player state")
    p.add_argument("--state", required=True, help="Path to YAML/JSON state file")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_assess)

    # plan
    p = sub.add_parser("plan", help="Generate progression plan")
    p.add_argument("--state", required=True, help="Path to YAML/JSON state file")
    p.add_argument("--goal", default="general_progression",
                   choices=[g.value for g in GoalType],
                   help="Progression goal")
    p.add_argument("--target", help="Goal target entity ID")
    p.add_argument("--max-depth", type=int, default=5)
    p.add_argument("--limit", type=int, default=10)
    p.add_argument("--optimize",
                   choices=["balanced", "fastest_progress", "highest_leverage",
                            "lowest_disruption", "evidence_first", "goal_specific"],
                   default="balanced")
    p.add_argument("--min-confidence",
                   choices=["cross_referenced", "source_confirmed", "unverified", "contested"],
                   default="unverified")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_plan)

    # next
    p = sub.add_parser("next", help="Show immediate next actions")
    p.add_argument("--state", required=True, help="Path to YAML/JSON state file")
    p.add_argument("--goal", default="general_progression",
                   choices=[g.value for g in GoalType])
    p.add_argument("--limit", type=int, default=5)
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_next)

    # explain
    p = sub.add_parser("explain", help="Explain a specific action in a plan")
    p.add_argument("--plan", required=True, help="Path to plan JSON file")
    p.add_argument("--action", type=int, required=True, help="Action number (1-based)")
    p.set_defaults(func=cmd_explain)

    args = parser.parse_args()

    try:
        sys.exit(args.func(args))
    except FileNotFoundError as e:
        print(f"Error: File not found: {e}", file=sys.stderr)
        sys.exit(2)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
