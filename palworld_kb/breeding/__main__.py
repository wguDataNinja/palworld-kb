"""
CLI for breeding queries and planning.

Usage:
    python -m palworld_kb.breeding child --parent-a penking --parent-b bushi
    python -m palworld_kb.breeding parents --child anubis
    python -m palworld_kb.breeding paths --target anubis --available-pals penking,bushi
    python -m palworld_kb.breeding paths --target anubis --available-pals penking,bushi --optimize cake --json
"""
from __future__ import annotations

import argparse
import json
import sys

from palworld_kb.breeding.engine import (
    get_child,
    get_parent_pairs,
    get_possible_children,
    find_paths,
)


def _format_path(path) -> str:
    lines = [f"Target: {path.target}", f"Generations: {path.generations}",
             f"Criterion: {path.criterion}", f"Cake estimate: {path.cake_estimate}", ""]
    lines.append("Breeding plan:")
    for op in path.operations:
        prefix = "✅" if op.existing else "🔨"
        lines.append(f"  Gen {op.generation}: {prefix} {op.parent_a} + {op.parent_b} = {op.child}")
    if path.starting_pals:
        lines.append(f"\nStarting Pals: {', '.join(sorted(path.starting_pals))}")
    if path.intermediate_pals:
        lines.append(f"Intermediate Pals: {', '.join(sorted(path.intermediate_pals))}")
    if path.warnings:
        lines.append(f"\nWarnings: {', '.join(path.warnings)}")
    return "\n".join(lines)


def cmd_child(args):
    result = get_child(args.parent_a, args.parent_b)
    if not result:
        print(f"No known child for {args.parent_a} + {args.parent_b}", file=sys.stderr)
        sys.exit(2)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"{result['parent_a']} + {result['parent_b']} = {result['child']}")
        print(f"  Type: {result['pair_type']}, Confidence: {result['confidence']}")


def cmd_parents(args):
    results = get_parent_pairs(args.child)
    if not results:
        print(f"No parent pairs found for {args.child}", file=sys.stderr)
        sys.exit(2)
    if args.json:
        print(json.dumps(results, indent=2))
    else:
        print(f"Parent pairs for {args.child}:")
        for r in sorted(results, key=lambda x: (x["parent_a"], x["parent_b"])):
            print(f"  {r['parent_a']} + {r['parent_b']}")


def cmd_children(args):
    results = get_possible_children(args.parent)
    if not results:
        print(f"No children found for {args.parent}", file=sys.stderr)
        sys.exit(2)
    if args.json:
        print(json.dumps(results, indent=2))
    else:
        print(f"Possible children for {args.parent}:")
        for r in sorted(results, key=lambda x: x["child"]):
            print(f"  {r['child']}")


def cmd_paths(args):
    available = [p.strip() for p in args.available_pals.split(",") if p.strip()] if args.available_pals else []
    paths = find_paths(args.target, available_pals=available,
                       max_generations=args.max_generations, optimize=args.optimize)
    if not paths:
        print(f"No path found to {args.target}", file=sys.stderr)
        sys.exit(2)
    if args.json:
        print(json.dumps([p.to_dict() for p in paths], indent=2))
    else:
        for i, path in enumerate(paths):
            if i > 0:
                print()
            print(f"=== Path {i + 1} ===")
            print(_format_path(path))


def main():
    parser = argparse.ArgumentParser(prog="palworld-kb breeding",
                                     description="Breeding query and planning tool")
    sub = parser.add_subparsers(dest="command", required=True)

    # child
    p = sub.add_parser("child", help="Look up child for a parent pair")
    p.add_argument("--parent-a", required=True)
    p.add_argument("--parent-b", required=True)
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_child)

    # parents
    p = sub.add_parser("parents", help="Find all parent pairs for a child")
    p.add_argument("--child", required=True)
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_parents)

    # children
    p = sub.add_parser("children", help="Find possible children for a parent")
    p.add_argument("--parent", required=True)
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_children)

    # paths
    p = sub.add_parser("paths", help="Find breeding paths to a target")
    p.add_argument("--target", required=True)
    p.add_argument("--available-pals", help="Comma-separated list of owned Pals")
    p.add_argument("--max-generations", type=int, default=5)
    p.add_argument("--optimize", choices=["generations", "prerequisites", "cake"], default="generations")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_paths)

    args = parser.parse_args()
    try:
        sys.exit(args.func(args))
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
