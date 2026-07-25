"""
Deterministic breeding query and path-planning engine.

Supports:
- direct pair lookup (parent_a + parent_b => child)
- reverse lookup (child => all parent pairs)
- parent exploration (parent => possible children)
- multi-generation path search
- route ranking by generations, prerequisites, or Cake cost
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from typing import Optional

from palworld_kb.breeding.data import (
    BREEDING_POWERS,
    compute_child,
    get_all_children,
    FIXED_PAIRS,
)


@dataclass
class BreedingOperation:
    generation: int = 0
    parent_a: str = ""
    parent_b: str = ""
    child: str = ""
    pair_type: str = "computed"
    existing: bool = False
    required: bool = True


@dataclass
class BreedingPath:
    target: str = ""
    criterion: str = "generations"
    generations: int = 0
    operations: list[BreedingOperation] = field(default_factory=list)
    starting_pals: set[str] = field(default_factory=set)
    intermediate_pals: set[str] = field(default_factory=set)
    cake_estimate: int = 0
    warnings: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "target": self.target,
            "criterion": self.criterion,
            "generations": self.generations,
            "operations": [
                {
                    "generation": o.generation,
                    "parent_a": o.parent_a,
                    "parent_b": o.parent_b,
                    "child": o.child,
                    "pair_type": o.pair_type,
                    "existing": o.existing,
                }
                for o in self.operations
            ],
            "starting_pals": sorted(self.starting_pals),
            "intermediate_pals": sorted(self.intermediate_pals),
            "cake_estimate": self.cake_estimate,
            "warnings": self.warnings,
        }


def _children_map() -> dict[str, list[tuple[str, str]]]:
    return get_all_children()


def _parent_map() -> dict[tuple[str, str], str]:
    """Build parent_pair -> child map from BREEDING_POWERS."""
    pairs: dict[tuple[str, str], str] = {}
    slugs = list(BREEDING_POWERS.keys())
    for i, a in enumerate(slugs):
        for b in slugs[i:]:
            key = (a, b)
            if key in FIXED_PAIRS:
                pairs[key] = FIXED_PAIRS[key]
            else:
                child = compute_child(a, b)
                if child:
                    pairs[key] = child
    return pairs


def _find_parents(child: str) -> list[tuple[str, str]]:
    """Find all parent pairs for a given child."""
    child_slug = child.replace("PW-ENT-PAL-", "")
    children = _children_map()
    return children.get(child_slug, [])


def get_child(parent_a: str, parent_b: str) -> Optional[dict]:
    """Look up the child for a given parent pair."""
    a = parent_a.replace("PW-ENT-PAL-", "")
    b = parent_b.replace("PW-ENT-PAL-", "")
    if a > b:
        a, b = b, a

    key = (a, b)
    if key in FIXED_PAIRS:
        child = FIXED_PAIRS[key]
        return {
            "parent_a": a, "parent_b": b, "child": child,
            "pair_type": "fixed", "provenance": "community-verified",
            "confidence": "cross_referenced",
        }

    child = compute_child(a, b)
    if child:
        return {
            "parent_a": a, "parent_b": b, "child": child,
            "pair_type": "computed", "provenance": "breeding-power-formula",
            "confidence": "source_confirmed",
        }
    return None


def get_parent_pairs(
    child: str,
    min_confidence: str = "unverified",
) -> list[dict]:
    """Reverse lookup: find all parent pairs for a child."""
    child_slug = child.replace("PW-ENT-PAL-", "")
    pairs = _find_parents(child_slug)
    results = []
    for a, b in sorted(pairs):
        entry = get_child(a, b)
        if entry:
            results.append(entry)
    return results


def get_possible_children(parent: str) -> list[dict]:
    """Find all possible children for a given parent."""
    parent_slug = parent.replace("PW-ENT-PAL-", "")
    slugs = list(BREEDING_POWERS.keys())
    results = []
    for other in slugs:
        if other == parent_slug:
            continue
        entry = get_child(parent_slug, other)
        if entry:
            results.append(entry)
    return results


def _estimate_cake(path: BreedingPath) -> int:
    return len([o for o in path.operations if o.required and not o.existing])


def _build_breeding_graph() -> dict[str, list[tuple[str, str]]]:
    """Build a graph of {child: [(parent_a, parent_b), ...]} for all pairs."""
    children_map: dict[str, list[tuple[str, str]]] = {}
    slugs = list(BREEDING_POWERS.keys())
    for i, a in enumerate(slugs):
        for j in range(i, len(slugs)):
            b = slugs[j]
            key = (a, b)
            if key in FIXED_PAIRS:
                child = FIXED_PAIRS[key]
            else:
                child = compute_child(a, b)
            if child:
                if child not in children_map:
                    children_map[child] = []
                children_map[child].append((a, b))
    return children_map


def _compute_chain(
    goal: str,
    owned: set[str],
    children_map: dict[str, list[tuple[str, str]]],
    max_depth: int,
    depth: int = 0,
    bred: Optional[set[str]] = None,
) -> Optional[list[tuple[str, str, str, str]]]:
    if bred is None:
        bred = set()
    if depth > max_depth:
        return None
    if goal in owned or goal in bred:
        return []
    if goal in bred:
        return None
    bred = bred | {goal}

    pairs = children_map.get(goal, [])
    if not pairs:
        return None

    for a, b in pairs:
        # Self-breeding (a==b==goal) requires already owning one
        if a == b == goal and goal not in owned:
            continue
        pair_type = "fixed" if (min(a, b), max(a, b)) in FIXED_PAIRS else "computed"

        have_a = a in owned or a in bred
        have_b = b in owned or b in bred

        if have_a and have_b:
            return [(a, b, goal, pair_type)]

        chain_a = _compute_chain(a, owned, children_map, max_depth, depth + 1, bred) if not have_a else []
        if chain_a is None:
            continue
        bred_a = bred | {a} if not have_a else bred

        chain_b = _compute_chain(b, owned, children_map, max_depth, depth + 1, bred_a) if not have_b else []
        if chain_b is None:
            continue

        result = (chain_a or []) + (chain_b or []) + [(a, b, goal, pair_type)]
        return result

    return None


def find_paths(
    target: str,
    available_pals: Optional[list[str]] = None,
    max_generations: int = 5,
    optimize: str = "generations",
) -> list[BreedingPath]:
    target_slug = target.replace("PW-ENT-PAL-", "")
    if target_slug not in BREEDING_POWERS:
        return []

    owned = {p.replace("PW-ENT-PAL-", "") for p in (available_pals or [])}
    children_map = _build_breeding_graph()

    if target_slug in owned:
        return [BreedingPath(target=target_slug, generations=0, cake_estimate=0)]

    chain = _compute_chain(target_slug, owned, children_map, max_generations)
    if not chain:
        return []

    ops = []
    seen = set()
    gen = 0
    for a, b, child, pair_type in chain:
        if a not in owned and a not in seen:
            gen += 1
            seen.add(a)
        if b not in owned and b not in seen:
            gen += 1
            seen.add(b)
        ops.append(BreedingOperation(
            generation=gen,
            parent_a=a, parent_b=b, child=child,
            pair_type=pair_type,
            existing=child in owned,
        ))

    path = BreedingPath(
        target=target_slug,
        criterion=optimize,
        generations=max(o.generation for o in ops),
        operations=ops,
        starting_pals={o.parent_a for o in ops} | {o.parent_b for o in ops} - {target_slug},
        intermediate_pals={o.child for o in ops[:-1]},
        cake_estimate=len([o for o in ops if not o.existing]),
    )
    return [path]
