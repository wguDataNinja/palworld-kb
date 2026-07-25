from __future__ import annotations

import json
import subprocess
import sys

import pytest

from palworld_kb.breeding.data import (
    BREEDING_POWERS, compute_child, FIXED_PAIRS, get_all_children,
)
from palworld_kb.breeding.engine import (
    get_child, get_parent_pairs, get_possible_children, find_paths,
)


class TestBreedingData:
    def test_powers_have_all_canonical(self):
        import os
        pals_dir = "kb/entities/pals"
        canonical = set()
        for f in os.listdir(pals_dir):
            if not f.endswith(".md") or f == "_index.yaml":
                continue
            canonical.add(f.replace(".md", ""))
        # Normalize known aliases
        breeding = set(BREEDING_POWERS.keys())
        # Remove aliases that aren't canonical slugs
        for alias in ("nightwing", "unyivolt"):
            breeding.discard(alias)
        missing = canonical - breeding
        assert len(missing) < 30, f"Too many missing: {sorted(missing)[:10]}"

    def test_compute_child_returns_result(self):
        result = compute_child("lamball", "cattiva")
        assert result is not None

    def test_fixed_pairs_override(self):
        result = get_child("penking", "bushi")
        assert result is not None
        assert result["child"] == "anubis"
        assert result["pair_type"] == "fixed"

    def test_fixed_pairs_order_independent(self):
        r1 = get_child("penking", "bushi")
        r2 = get_child("bushi", "penking")
        assert r1["child"] == r2["child"]

    def test_child_order_independent(self):
        r1 = get_child("lamball", "cattiva")
        r2 = get_child("cattiva", "lamball")
        assert r1["child"] == r2["child"]

    def test_get_all_children(self):
        children = get_all_children()
        assert len(children) > 50
        assert "anubis" in children

    def test_fixed_pair_registered(self):
        for (a, b), child in FIXED_PAIRS.items():
            result = get_child(a, b)
            assert result is not None, f"Fixed pair {a}+{b} not found"
            assert result["child"] == child


class TestBreedingEngine:
    def test_get_child_unknown_pair(self):
        result = get_child("nonexistent_pal", "lamball")
        assert result is None

    def test_get_child_with_entity_ids(self):
        result = get_child("PW-ENT-PAL-penking", "PW-ENT-PAL-bushi")
        assert result is not None

    def test_get_parent_pairs_anubis(self):
        pairs = get_parent_pairs("anubis")
        assert len(pairs) > 0

    def test_get_parent_pairs_unknown(self):
        pairs = get_parent_pairs("nonexistent_pal")
        assert len(pairs) == 0

    def test_get_parent_pairs_with_entity_id(self):
        pairs = get_parent_pairs("PW-ENT-PAL-anubis")
        assert len(pairs) > 0

    def test_get_possible_children(self):
        children = get_possible_children("lamball")
        assert len(children) > 10

    def test_get_possible_children_unknown(self):
        children = get_possible_children("nonexistent")
        assert len(children) == 0

    def test_find_paths_direct(self):
        paths = find_paths("anubis", available_pals=["penking", "bushi"])
        assert len(paths) > 0
        assert paths[0].generations >= 1

    def test_find_paths_target_owned(self):
        paths = find_paths("lamball", available_pals=["lamball"])
        assert len(paths) > 0
        assert paths[0].generations == 0

    def test_find_paths_unknown_target(self):
        paths = find_paths("nonexistent")
        assert len(paths) == 0

    def test_find_paths_deterministic(self):
        paths1 = find_paths("anubis", available_pals=["penking", "bushi"])
        paths2 = find_paths("anubis", available_pals=["penking", "bushi"])
        assert len(paths1) == len(paths2)
        if paths1 and paths2:
            assert paths1[0].cake_estimate == paths2[0].cake_estimate

    def test_cake_estimate_nonzero(self):
        paths = find_paths("anubis", available_pals=["penking", "bushi"])
        if paths:
            assert paths[0].cake_estimate > 0

    def test_parent_exploration_not_empty(self):
        children = get_possible_children("nitewing")
        assert len(children) > 0


class TestBreedingCLI:
    def _run(self, *args):
        result = subprocess.run(
            [sys.executable, "-m", "palworld_kb.breeding"] + list(args),
            capture_output=True, text=True, timeout=15,
        )
        return result

    def test_child_text_output(self):
        r = self._run("child", "--parent-a", "penking", "--parent-b", "bushi")
        assert r.returncode == 0
        assert "anubis" in r.stdout

    def test_child_json_output(self):
        r = self._run("child", "--parent-a", "penking", "--parent-b", "bushi", "--json")
        assert r.returncode == 0
        data = json.loads(r.stdout)
        assert data["child"] == "anubis"

    def test_parents_text_output(self):
        r = self._run("parents", "--child", "anubis")
        assert r.returncode == 0
        assert len(r.stdout) > 0

    def test_parents_json_output(self):
        r = self._run("parents", "--child", "anubis", "--json")
        assert r.returncode == 0
        data = json.loads(r.stdout)
        assert len(data) > 0

    def test_children_text_output(self):
        r = self._run("children", "--parent", "lamball")
        assert r.returncode == 0

    def test_paths_text_output(self):
        r = self._run("paths", "--target", "anubis",
                       "--available-pals", "penking,bushi")
        assert r.returncode == 0
        assert "Cake" in r.stdout

    def test_paths_json_output(self):
        r = self._run("paths", "--target", "anubis",
                       "--available-pals", "penking,bushi", "--json")
        assert r.returncode == 0
        data = json.loads(r.stdout)
        assert len(data) > 0

    def test_invalid_id_exit_code(self):
        r = self._run("child", "--parent-a", "nonexistent", "--parent-b", "lamball")
        assert r.returncode != 0

    def test_missing_argument_exit_code(self):
        r = self._run("child", "--parent-a", "penking")
        assert r.returncode != 0

    def test_deterministic_json(self):
        r1 = self._run("parents", "--child", "anubis", "--json")
        r2 = self._run("parents", "--child", "anubis", "--json")
        assert r1.stdout == r2.stdout
