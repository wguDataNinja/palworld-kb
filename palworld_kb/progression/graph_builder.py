from __future__ import annotations

import os
from typing import Optional

import yaml

from palworld_kb.progression.graph import DependencyGraph, NodeType, EdgeType
from palworld_kb.progression.capabilities import CAPABILITY_REGISTRY
from palworld_kb.breeding.engine import get_child, get_parent_pairs
from palworld_kb.breeding.data import BREEDING_POWERS
from palworld_kb.combat.encounters import ENCOUNTERS

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PALS_DIR = os.path.join(REPO_ROOT, "kb", "entities", "pals")
ITEMS_DIR = os.path.join(REPO_ROOT, "kb", "entities", "items")
TECH_INDEX = os.path.join(REPO_ROOT, "generated", "indexes", "technology-unlocks.yaml")


def _load_frontmatter(path: str) -> Optional[dict]:
    with open(path) as f:
        content = f.read()
    if not content.startswith("---"):
        return None
    parts = content.split("---", 2)
    if len(parts) < 3:
        return None
    fm = yaml.safe_load(parts[1])
    return fm if isinstance(fm, dict) else None


def _canonical_slug(pal_id: str) -> str:
    return pal_id.replace("PW-ENT-PAL-", "")


def build_dependency_graph() -> DependencyGraph:
    g = DependencyGraph()

    # Capabilities
    for cid, cap in CAPABILITY_REGISTRY.items():
        g.add_node(cid, NodeType.capability, cap.name)

    # Pals
    pal_elements: dict[str, list[str]] = {}
    pal_work: dict[str, list[dict]] = {}
    pal_mount: dict[str, dict] = {}
    if os.path.isdir(PALS_DIR):
        for fname in sorted(os.listdir(PALS_DIR)):
            if not fname.endswith(".md") or fname == "_index.yaml":
                continue
            slug = fname.replace(".md", "")
            g.add_node(slug, NodeType.pal, slug)
            fm = _load_frontmatter(os.path.join(PALS_DIR, fname))
            if fm:
                elems = fm.get("elements", [])
                pal_elements[slug] = elems
                ws = fm.get("work_suitability", [])
                if ws:
                    pal_work[slug] = ws
                mount = fm.get("mount", {})
                if mount and mount.get("rideable"):
                    pal_mount[slug] = mount
                    g.add_edge(slug, "flying_traversal", EdgeType.enables,
                               derived=True, confidence="source_confirmed",
                               provenance=f"kb:pal:{slug}:rideable")

    # Breeding edges
    for slug in BREEDING_POWERS:
        g.add_node(slug, NodeType.pal, slug)
    for parent_a_slug, parent_b_slug, child_slug in _all_breeding_pairs():
        g.add_node(child_slug, NodeType.pal, child_slug)
        g.add_edge(child_slug, parent_a_slug, EdgeType.bred_from,
                   derived=True, confidence="source_confirmed")
        g.add_edge(child_slug, parent_b_slug, EdgeType.bred_from,
                   derived=True, confidence="source_confirmed")

    # Encounters
    for eid, enc in ENCOUNTERS.items():
        g.add_node(eid, NodeType.encounter, enc.name)
        if enc.target_pal_slug:
            g.add_edge(eid, enc.target_pal_slug, EdgeType.obtained_by,
                       derived=True, confidence="unverified",
                       provenance=f"kb:encounter:{eid}")

    # Items
    if os.path.isdir(ITEMS_DIR):
        for fname in sorted(os.listdir(ITEMS_DIR)):
            if not fname.endswith(".md") or fname == "_index.yaml":
                continue
            slug = fname.replace(".md", "")
            g.add_node(slug, NodeType.item, slug)
            fm = _load_frontmatter(os.path.join(ITEMS_DIR, fname))
            if fm:
                tech = fm.get("technology", {}) or {}
                if tech.get("unlock_level"):
                    tech_id = f"tech:{slug}"
                    g.add_node(tech_id, NodeType.technology,
                               f"{slug} (Lv{tech['unlock_level']})")
                    g.add_edge(tech_id, slug, EdgeType.unlocks,
                               confidence=tech.get("confidence", "source_confirmed"))
                recipe = fm.get("crafting", {}).get("recipe", [])
                if recipe:
                    for ingredient in recipe:
                        if isinstance(ingredient, dict):
                            mat = ingredient.get("item", "")
                            if mat:
                                mat_slug = mat.lower().replace(" ", "-")
                                g.add_node(mat_slug, NodeType.material, mat)
                                g.add_edge(slug, mat_slug, EdgeType.requires,
                                           derived=True, confidence="source_confirmed")

    return g


def _all_breeding_pairs() -> list[tuple[str, str, str]]:
    pairs = []
    slugs = list(BREEDING_POWERS.keys())
    for i, a in enumerate(slugs):
        for b in slugs[i:]:
            result = get_child(a, b)
            if result and result.get("child"):
                pairs.append((a, b, result["child"]))
    return pairs
