"""
CLI for base operations planning.

Usage:
    python -m palworld_kb.base workers --work mining --minimum-level 3
    python -m palworld_kb.base compare --pals anubis,digtoise --work mining,handiwork
    python -m palworld_kb.base plan --requirements mining:2:2,kindling:1:1
    python -m palworld_kb.base chain --name cake
    python -m palworld_kb.base roster --available-pals lamball,cattiva --profile general
"""
from __future__ import annotations

import argparse
import json
import sys

from palworld_kb.base.work_data import (
    find_pals_for_work, find_pals_matching_all, find_pals_matching_any,
    compare_workers, VALID_WORK_TYPES,
)
from palworld_kb.base.planner import (
    plan_workforce, plan_workforce_for_chain, plan_workforce_for_chains,
    analyze_roster, PRODUCTION_CHAINS,
)


def cmd_workers(args):
    try:
        results = find_pals_for_work(args.work, args.minimum_level)
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(2)
    if args.json:
        print(json.dumps([{"slug": p.slug, "title": p.title,
                           "level": p.get_level(args.work),
                           "work_count": p.work_count} for p in results], indent=2))
    else:
        print(f"Pals with {args.work} Lv{args.minimum_level}+:")
        for p in results:
            print(f"  {p.slug:20} Lv{p.get_level(args.work)}  ({p.work_count} roles)")


def cmd_compare(args):
    pals = [p.strip() for p in args.pals.split(",") if p.strip()]
    works = [w.strip() for w in args.work.split(",") if w.strip()]
    for w in works:
        if w not in VALID_WORK_TYPES:
            print(f"Error: Unknown work type '{w}'", file=sys.stderr)
            sys.exit(2)
    results = compare_workers(pals, works)
    if args.json:
        print(json.dumps(results, indent=2))
    else:
        print(f"{'Pal':<20} {' | '.join(f'{w:<20}' for w in works)} Roles")
        print("-" * (20 + 22 * len(works)))
        for r in results:
            lvs = " | ".join(f"{r['levels'].get(w, 0):<20}" for w in works)
            print(f"{r['slug']:<20} {lvs} {r['work_count']}")


def parse_req(req_str: str) -> tuple[str, int, int]:
    parts = req_str.split(":")
    wt = parts[0]
    lv = int(parts[1]) if len(parts) > 1 else 1
    cnt = int(parts[2]) if len(parts) > 2 else 1
    return wt, lv, cnt


def cmd_plan(args):
    reqs = [parse_req(r) for r in args.requirements.split(",")]
    available = [p.strip() for p in args.available_pals.split(",")] if args.available_pals else None
    plan = plan_workforce(reqs, available_pals=available, max_workers=args.max_workers,
                           optimize=args.optimize)
    if args.json:
        print(json.dumps(plan.to_dict(), indent=2))
    else:
        print(f"Workforce Plan (criterion: {plan.criterion})")
        print(f"Coverage: {plan.coverage_score}%  Conflict risk: {plan.conflict_risk_score}")
        print()
        if plan.selected_workers:
            print("Selected workers:")
            for w in plan.selected_workers:
                sec = ", ".join(f"{r[0]} Lv{r[1]}" for r in w.secondary_roles[:3])
                print(f"  {w.title:20} → {w.primary_role} Lv{w.primary_level}  [{w.conflict_explanation}]")
                if sec:
                    print(f"  {'':20}   also: {sec}")
        if plan.uncovered_jobs:
            print("\nUncovered jobs:")
            for j in plan.uncovered_jobs:
                print(f"  {j.work_type} Lv{j.minimum_level} x{j.workers}")
        for w in plan.warnings:
            print(f"\nWarning: {w}")


def cmd_chain(args):
    if args.name:
        chains = [args.name]
    else:
        chains = sorted(PRODUCTION_CHAINS.keys())
    results = {}
    for cn in chains:
        plan = plan_workforce_for_chain(cn, max_workers=args.max_workers)
        results[cn] = plan.to_dict()
        if not args.json:
            chain = PRODUCTION_CHAINS.get(cn)
            print(f"=== {chain.name if chain else cn} ===")
            print(f"Output: {chain.output if chain else '?'}")
            print(f"Facilities: {', '.join(chain.facilities if chain else [])}")
            print(f"Workforce: {len(plan.selected_workers)} Pals, Coverage: {plan.coverage_score}%")
            if plan.warnings:
                for w in plan.warnings:
                    print(f"  Warning: {w}")
            print()
    if args.json:
        print(json.dumps(results, indent=2))


def cmd_roster(args):
    available = [p.strip() for p in args.available_pals.split(",") if p.strip()]
    result = analyze_roster(available, target_profile=args.profile)
    if args.json:
        print(json.dumps(result.to_dict(), indent=2))
    else:
        print(f"Roster Analysis (profile: {args.profile})")
        print(f"Available: {len(result.available_pals)} Pals")
        print(f"Covered jobs: {result.covered_jobs}")
        if result.weak_jobs:
            print(f"Weak jobs: {[(j.work_type, j.minimum_level) for j in result.weak_jobs]}")
        if result.uncovered_jobs:
            print(f"Uncovered jobs: {[(j.work_type, j.minimum_level) for j in result.uncovered_jobs]}")
        if result.unused_pals:
            print(f"Unused Pals: {', '.join(result.unused_pals[:5])}")
            if len(result.unused_pals) > 5:
                print(f"  ... and {len(result.unused_pals) - 5} more")
        if result.most_valuable_missing:
            print("\nMost valuable missing Pals:")
            for m in result.most_valuable_missing[:3]:
                print(f"  {m['title']:20} → {m['work_type']} Lv{m['level']}")


def main():
    parser = argparse.ArgumentParser(prog="palworld-kb base",
                                     description="Base operations planning tool")
    sub = parser.add_subparsers(dest="command", required=True)

    # workers
    p = sub.add_parser("workers", help="Find Pals for a work type")
    p.add_argument("--work", required=True)
    p.add_argument("--minimum-level", type=int, default=1)
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_workers)

    # compare
    p = sub.add_parser("compare", help="Compare workers across work types")
    p.add_argument("--pals", required=True)
    p.add_argument("--work", required=True)
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_compare)

    # plan
    p = sub.add_parser("plan", help="Plan workforce for requirements")
    p.add_argument("--requirements", required=True)
    p.add_argument("--available-pals", help="Comma-separated owned Pals")
    p.add_argument("--max-workers", type=int, default=10)
    p.add_argument("--optimize", choices=["balanced", "minimum-workers",
                   "maximum-coverage", "maximum-skill", "focused"], default="balanced")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_plan)

    # chain
    p = sub.add_parser("chain", help="Plan workforce for a production chain")
    p.add_argument("--name", help="Chain name (omit for all)")
    p.add_argument("--max-workers", type=int, default=10)
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_chain)

    # roster
    p = sub.add_parser("roster", help="Analyze roster gaps")
    p.add_argument("--available-pals", required=True)
    p.add_argument("--profile", choices=["general", "mining", "cake", "food"], default="general")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_roster)

    args = parser.parse_args()
    try:
        sys.exit(args.func(args))
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
