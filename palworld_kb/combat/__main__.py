"""
CLI for combat preparation planning.

Usage:
    python -m palworld_kb.combat elements --attacker fire --defender grass
    python -m palworld_kb.combat encounter --id jetragon-legendary
    python -m palworld_kb.combat plan --encounter jetragon-legendary --available-pals anubis,beakon
    python -m palworld_kb.combat roster --encounter anubis-field-boss --available-pals lamball,cattiva
    python -m palworld_kb.combat prepare --encounter frostallion-legendary --objective capture
"""
from __future__ import annotations

import argparse
import json
import sys

from palworld_kb.combat.elements import (
    get_single_matchup, get_effective_elements, analyze_element_coverage,
    VALID_ELEMENTS,
)
from palworld_kb.combat.encounters import (
    get_encounter, find_encounters_by_level, find_encounters_by_type,
    ENCOUNTERS,
)
from palworld_kb.combat.planner import (
    get_pal_combat_profile, find_pals_by_element, find_pals_effective_against,
    compare_combat_pals, plan_team, analyze_combat_roster, prepare_encounter,
)


def _normalize_element(e: str) -> str:
    return e.strip().title()


def cmd_elements(args):
    if args.attacker and args.defender:
        r = get_single_matchup(_normalize_element(args.attacker),
                               _normalize_element(args.defender))
        if args.json:
            print(json.dumps(r.to_dict(), indent=2))
        else:
            print(r.explanation if args.verbose else r.category)
    elif args.target:
        results = get_effective_elements(args.target)
        if args.json:
            print(json.dumps(results, indent=2))
        else:
            for r in results:
                print(f"{r['target_element']}: strong vs {', '.join(r['strong_attackers'])}")


def cmd_encounter(args):
    enc = get_encounter(args.id)
    if not enc:
        print(f"Unknown encounter: {args.id}", file=sys.stderr)
        sys.exit(2)
    if args.json:
        print(json.dumps(enc.to_dict(), indent=2))
    else:
        print(f"{enc.name} (Lv{enc.level})")
        print(f"  Type: {enc.encounter_type}, Elements: {', '.join(enc.elements)}")
        print(f"  Location: {enc.location}")
        print(f"  Coordinates: {enc.coordinates} ({enc.coordinate_precision})")
        print(f"  Capturable: {enc.capturable}, Repeatable: {enc.repeatable}")
        if enc.prerequisites:
            print(f"  Prerequisites: {enc.prerequisites}")


def cmd_plan(args):
    available = [p.strip() for p in args.available_pals.split(",")] if args.available_pals else None
    current_team = [p.strip() for p in args.current_team.split(",")] if args.current_team else None
    plan = plan_team(args.encounter, available_pals=available,
                     team_size=args.team_size, optimize=args.optimize,
                     objective=args.objective, current_team=current_team)
    if args.json:
        print(json.dumps(plan.to_dict(), indent=2))
    else:
        print(f"Combat Plan: {plan.target}")
        print(f"Elements: {plan.encounter.elements if plan.encounter else '?'}")
        print(f"Objective: {args.objective}, Criterion: {plan.criterion}")
        print(f"Elemental advantages: {plan.elemental_advantages}, disadvantages: {plan.elemental_disadvantages}")
        if plan.roster_changes > 0:
            print(f"Roster changes: {plan.roster_changes}")
            for d in plan.roster_changes_detail:
                print(f"  {d}")
        print()
        if plan.team:
            print("Team:")
            for m in plan.team:
                role = m["role"]
                print(f"  {m['title']:20} → {role:20}  score={m['score']}")
                print(f"  {'':20}  elems={','.join(m['elements']):15} skills={m['skills']}")
        if plan.missing_coverage:
            print(f"\nUncovered elements: {', '.join(plan.missing_coverage)}")
        for w in plan.warnings:
            print(f"\nWarning: {w}")


def cmd_roster(args):
    available = [p.strip() for p in args.available_pals.split(",") if p.strip()]
    result = analyze_combat_roster(available, args.encounter)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"Roster vs {result.get('encounter', args.encounter)}")
        print(f"Advantages: {result.get('elemental_advantages', 0)}, Disadvantages: {result.get('elemental_disadvantages', 0)}")
        if result.get("missing_coverage"):
            print(f"Missing coverage: {', '.join(result['missing_coverage'])}")
        if result.get("most_valuable_missing"):
            print("\nMost valuable missing Pals:")
            for m in result["most_valuable_missing"]:
                print(f"  {m['title']:20} → counters {m['missing_element']}")


def cmd_prepare(args):
    checklist = prepare_encounter(args.encounter, objective=args.objective)
    if args.json:
        print(json.dumps(checklist, indent=2))
    else:
        print(f"Preparation Checklist: {checklist['encounter']}")
        print(f"Objective: {checklist['objective']}")
        if checklist.get("required"):
            print("\nRequired:")
            for item in checklist["required"]:
                print(f"  {item}")
        if checklist.get("recommended"):
            print("\nRecommended:")
            for item in checklist["recommended"]:
                print(f"  {item}")
        if checklist.get("heuristic_notes"):
            print("\nNotes:")
            for note in checklist["heuristic_notes"]:
                print(f"  {note}")


def main():
    parser = argparse.ArgumentParser(prog="palworld-kb combat",
                                     description="Combat preparation planning tool")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("elements", help="Elemental matchup lookup")
    p.add_argument("--attacker")
    p.add_argument("--defender")
    p.add_argument("--target", nargs="*")
    p.add_argument("--verbose", action="store_true")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_elements)

    p = sub.add_parser("encounter", help="Look up encounter details")
    p.add_argument("--id", required=True)
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_encounter)

    p = sub.add_parser("plan", help="Plan combat team")
    p.add_argument("--encounter", required=True)
    p.add_argument("--available-pals")
    p.add_argument("--team-size", type=int, default=5)
    p.add_argument("--optimize", choices=["balanced", "elemental_coverage",
                   "offensive", "survivability", "minimum_roster_changes"],
                   default="balanced")
    p.add_argument("--objective", choices=["defeat", "capture"], default="defeat")
    p.add_argument("--current-team", help="Current team slugs (comma-separated)")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_plan)

    p = sub.add_parser("roster", help="Analyze roster vs encounter")
    p.add_argument("--encounter", required=True)
    p.add_argument("--available-pals", required=True)
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_roster)

    p = sub.add_parser("prepare", help="Preparation checklist")
    p.add_argument("--encounter", required=True)
    p.add_argument("--objective", choices=["defeat", "capture"], default="defeat")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_prepare)

    args = parser.parse_args()
    try:
        sys.exit(args.func(args))
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
