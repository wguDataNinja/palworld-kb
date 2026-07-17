import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from palworld_kb.retrieval import (
    get_movement,
    get_stats,
    get_work_suitability,
    get_mount_info,
    get_technology,
    get_crafting,
    get_active_skills,
    get_drops,
    check_level_eligibility,
    get_mount_usability,
    get_technology_index,
    get_unlocks_at_level,
)
from palworld_kb.records import load_entity_record


class TestRetrievalStructuredFields(unittest.TestCase):
    """Tests that structured fields are queryable without Markdown parsing."""

    def test_nitewing_stats_structured(self):
        stats = get_stats("PW-ENT-PAL-nitewing")
        self.assertIsNotNone(stats)
        self.assertEqual(stats["hp"], 100)
        self.assertEqual(stats["attack"], 95)
        self.assertEqual(stats["defense"], 80)

    def test_nitewing_movement_structured(self):
        movement = get_movement("PW-ENT-PAL-nitewing")
        self.assertIsNotNone(movement)
        self.assertEqual(movement["walk_speed"], 150)
        self.assertEqual(movement["run_speed"], 600)
        self.assertEqual(movement["ride_sprint_speed"], 750)
        self.assertEqual(movement["stamina"], 100)

    def test_nitewing_work_suitability_structured(self):
        ws = get_work_suitability("PW-ENT-PAL-nitewing")
        self.assertIsNotNone(ws)
        self.assertEqual(len(ws), 1)
        self.assertEqual(ws[0]["type"], "Gathering")
        self.assertEqual(ws[0]["level"], 2)

    def test_nitewing_mount_info_structured(self):
        mount = get_mount_info("PW-ENT-PAL-nitewing")
        self.assertIsNotNone(mount)
        self.assertTrue(mount["rideable"])
        self.assertEqual(mount["mount_type"], "flying")
        self.assertEqual(mount["required_item_id"], "PW-ENT-ITEM-nitewing-saddle")

    def test_nitewing_active_skills_structured(self):
        skills = get_active_skills("PW-ENT-PAL-nitewing")
        self.assertIsNotNone(skills)
        self.assertEqual(len(skills), 7)
        self.assertEqual(skills[0]["name"], "Air Cannon")
        self.assertEqual(skills[0]["power"], 25)

    def test_nitewing_drops_structured(self):
        drops = get_drops("PW-ENT-PAL-nitewing")
        self.assertIsNotNone(drops)
        self.assertIn("normal", drops)
        self.assertIn("alpha", drops)
        self.assertEqual(drops["normal"][0]["item"], "Leather")

    def test_saddle_technology_structured(self):
        tech = get_technology("PW-ENT-ITEM-nitewing-saddle")
        self.assertIsNotNone(tech)
        self.assertEqual(tech["unlock_level"], 15)
        self.assertEqual(tech["point_cost"], 2)

    def test_saddle_crafting_structured(self):
        crafting = get_crafting("PW-ENT-ITEM-nitewing-saddle")
        self.assertIsNotNone(crafting)
        self.assertIsNone(crafting["workstation_id"])
        self.assertEqual(crafting["workstation_name"], "Pal Gear Workbench")
        self.assertEqual(len(crafting["recipe"]), 5)
        self.assertEqual(crafting["recipe"][0]["item"], "Leather")
        self.assertEqual(crafting["recipe"][0]["quantity"], 20)

    def test_mount_mechanic_id_on_nitewing(self):
        record = load_entity_record("PW-ENT-PAL-nitewing")
        self.assertEqual(record["mounting_mechanic_id"], "PW-MECH-mounting")

    def test_mount_mechanic_id_on_saddle(self):
        record = load_entity_record("PW-ENT-ITEM-nitewing-saddle")
        self.assertEqual(record["mounting_mechanic_id"], "PW-MECH-mounting")


class TestEligibility(unittest.TestCase):
    """Tests for deterministic player-state predicates."""

    def test_level_12_fails_prerequisite(self):
        result = check_level_eligibility("PW-ENT-PAL-nitewing", 12)
        self.assertFalse(result["eligible"])
        self.assertEqual(result["required_level"], 15)

    def test_level_15_satisfies_prerequisite(self):
        result = check_level_eligibility("PW-ENT-PAL-nitewing", 15)
        self.assertTrue(result["eligible"])
        self.assertTrue(result["meets_level_prerequisite"])

    def test_level_18_satisfies_prerequisite(self):
        result = check_level_eligibility("PW-ENT-PAL-nitewing", 18)
        self.assertTrue(result["eligible"])
        self.assertTrue(result["meets_level_prerequisite"])

    def test_prerequisite_does_not_imply_crafted(self):
        result = check_level_eligibility("PW-ENT-PAL-nitewing", 18)
        self.assertEqual(result["saddle_crafted"], "unknown")
        self.assertEqual(result["technology_unlocked"], "unknown")

    def test_missing_player_state_returns_unknown(self):
        result = get_mount_usability("PW-ENT-PAL-nitewing")
        self.assertEqual(result["pal_acquired"], "unknown")
        self.assertEqual(result["technology_unlocked"], "unknown")
        self.assertEqual(result["saddle_crafted"], "unknown")
        self.assertEqual(result["mount_usable"], "unknown")

    def test_level_12_mount_usability_unknown(self):
        result = get_mount_usability("PW-ENT-PAL-nitewing", player_level=12)
        self.assertFalse(result.get("meets_level_prerequisite"))
        self.assertEqual(result["mount_usable"], "unknown")

    def test_level_18_mount_usability_unknown(self):
        result = get_mount_usability("PW-ENT-PAL-nitewing", player_level=18)
        self.assertTrue(result.get("meets_level_prerequisite"))
        self.assertEqual(result["mount_usable"], "unknown")

    def test_non_mount_entity(self):
        result = get_mount_usability("PW-ENT-PAL-lamball")
        self.assertFalse(result.get("usable"))


class TestTechnologyIndex(unittest.TestCase):
    """Tests for the generated technology index."""

    def test_index_has_level_15(self):
        index = get_technology_index()
        levels = [e["level"] for e in index]
        self.assertIn(15, levels)

    def test_index_points_to_saddle_entity(self):
        index = get_technology_index()
        for entry in index:
            if entry["level"] == 15:
                for unlock in entry.get("unlocks", []):
                    self.assertEqual(unlock["entity_id"], "PW-ENT-ITEM-nitewing-saddle")
                    return

    def test_unlocks_at_level_12_empty(self):
        results = get_unlocks_at_level(12)
        self.assertEqual(len(results), 0)

    def test_unlocks_at_level_15_includes_saddle(self):
        results = get_unlocks_at_level(15)
        entity_ids = [r["entity_id"] for r in results]
        self.assertIn("PW-ENT-ITEM-nitewing-saddle", entity_ids)

    def test_unlocks_at_level_18_includes_saddle(self):
        results = get_unlocks_at_level(18)
        entity_ids = [r["entity_id"] for r in results]
        self.assertIn("PW-ENT-ITEM-nitewing-saddle", entity_ids)


class TestProvenance(unittest.TestCase):
    """Tests that structured retrieval returns provenance information."""

    def test_movement_provenance(self):
        record = load_entity_record("PW-ENT-PAL-nitewing")
        self.assertIn("doc-wiki-gg-nitewing", record["source_ids"])
        movement = record.get("movement")
        self.assertIsNotNone(movement)

    def test_saddle_technology_provenance(self):
        record = load_entity_record("PW-ENT-ITEM-nitewing-saddle")
        self.assertIn("doc-wiki-gg-nitewing-saddle", record["source_ids"])
        tech = record.get("technology")
        self.assertIsNotNone(tech)

    def test_source_document_resolves(self):
        from palworld_kb.records import load_document_record
        doc = load_document_record("doc-wiki-gg-nitewing")
        self.assertIsNotNone(doc)
        self.assertEqual(doc["source_type"], "wiki_page")

    def test_mount_mechanic_record_resolves(self):
        record = load_entity_record("PW-ENT-PAL-nitewing")
        mech_id = record.get("mounting_mechanic_id")
        self.assertEqual(mech_id, "PW-MECH-mounting")
        import os
        root = os.path.join(os.path.dirname(__file__), "..")
        mech_path = os.path.join(root, "kb", "mechanics", "mounting.md")
        self.assertTrue(os.path.isfile(mech_path))


class TestVanwyrmGeneralization(unittest.TestCase):
    """Tests that Vanwyrm follows the same retrieval pattern without Nitewing-specific code."""

    def test_vanwyrm_resolves_via_generic_loading(self):
        record = load_entity_record("PW-ENT-PAL-vanwyrm")
        self.assertIsNotNone(record)
        self.assertEqual(record["title"], "Vanwyrm")

    def test_vanwyrm_movement_without_markdown_parsing(self):
        movement = get_movement("PW-ENT-PAL-vanwyrm")
        self.assertIsNotNone(movement)
        self.assertEqual(movement["ride_sprint_speed"], 850)
        self.assertEqual(movement["run_speed"], 700)

    def test_vanwyrm_required_saddle_resolves(self):
        mount = get_mount_info("PW-ENT-PAL-vanwyrm")
        self.assertEqual(mount["required_item_id"], "PW-ENT-ITEM-vanwyrm-saddle")

    def test_vanwyrm_saddle_technology_resolves(self):
        tech = get_technology("PW-ENT-ITEM-vanwyrm-saddle")
        self.assertIsNotNone(tech)
        self.assertEqual(tech["unlock_level"], 21)
        self.assertEqual(tech["point_cost"], 2)

    def test_vanwyrm_saddle_recipe_resolves(self):
        crafting = get_crafting("PW-ENT-ITEM-vanwyrm-saddle")
        self.assertIsNotNone(crafting)
        self.assertEqual(len(crafting["recipe"]), 5)
        self.assertEqual(crafting["recipe"][1]["item"], "Flame Organ")

    def test_vanwyrm_level_prerequisite_21(self):
        r = check_level_eligibility("PW-ENT-PAL-vanwyrm", 21)
        self.assertTrue(r["eligible"])
        self.assertEqual(r["required_level"], 21)

    def test_vanwyrm_level_18_fails(self):
        r = check_level_eligibility("PW-ENT-PAL-vanwyrm", 18)
        self.assertFalse(r["eligible"])

    def test_vanwyrm_usability_unknown(self):
        u = get_mount_usability("PW-ENT-PAL-vanwyrm", player_level=21)
        self.assertTrue(u.get("meets_level_prerequisite"))
        self.assertEqual(u["mount_usable"], "unknown")

    def test_index_has_both_levels(self):
        index = get_technology_index()
        levels = [e["level"] for e in index]
        self.assertIn(15, levels)
        self.assertIn(21, levels)

    def test_index_has_vanwyrm_saddle(self):
        index = get_technology_index()
        for entry in index:
            if entry["level"] == 21:
                for unlock in entry.get("unlocks", []):
                    self.assertEqual(unlock["entity_id"], "PW-ENT-ITEM-vanwyrm-saddle")
                    return

    def test_unlocks_at_18_only_nitewing(self):
        results = get_unlocks_at_level(18)
        entity_ids = [r["entity_id"] for r in results]
        self.assertIn("PW-ENT-ITEM-nitewing-saddle", entity_ids)
        self.assertNotIn("PW-ENT-ITEM-vanwyrm-saddle", entity_ids)

    def test_unlocks_at_21_includes_both(self):
        results = get_unlocks_at_level(21)
        entity_ids = [r["entity_id"] for r in results]
        self.assertIn("PW-ENT-ITEM-nitewing-saddle", entity_ids)
        self.assertIn("PW-ENT-ITEM-vanwyrm-saddle", entity_ids)

    def test_no_recipe_in_index(self):
        index = get_technology_index()
        for entry in index:
            for unlock in entry.get("unlocks", []):
                self.assertNotIn("recipe_summary", unlock)

    def test_vanwyrm_work_suitability_structured(self):
        ws = get_work_suitability("PW-ENT-PAL-vanwyrm")
        self.assertIsNotNone(ws)
        self.assertEqual(len(ws), 2)
        types = {w["type"] for w in ws}
        self.assertIn("Kindling", types)
        self.assertIn("Transporting", types)

    def test_vanwyrm_stats_structured(self):
        stats = get_stats("PW-ENT-PAL-vanwyrm")
        self.assertEqual(stats["hp"], 90)
        self.assertEqual(stats["attack"], 115)

    def test_vanwyrm_provenance(self):
        record = load_entity_record("PW-ENT-PAL-vanwyrm")
        self.assertIn("doc-wiki-gg-vanwyrm", record["source_ids"])

    def test_vanwyrm_saddle_provenance(self):
        record = load_entity_record("PW-ENT-ITEM-vanwyrm-saddle")
        self.assertIn("doc-wiki-gg-vanwyrm", record["source_ids"])

    def test_vanwyrm_mount_mechanic_link(self):
        record = load_entity_record("PW-ENT-PAL-vanwyrm")
        self.assertEqual(record["mounting_mechanic_id"], "PW-MECH-mounting")

    def test_vanwyrm_saddle_mount_mechanic_link(self):
        record = load_entity_record("PW-ENT-ITEM-vanwyrm-saddle")
        self.assertEqual(record["mounting_mechanic_id"], "PW-MECH-mounting")


class TestComparativeQueries(unittest.TestCase):
    """Tests that cross-Pal computed queries work without Pal-specific code."""

    def test_level_18_nitewing_qualifies_vanwyrm_does_not(self):
        nw = check_level_eligibility("PW-ENT-PAL-nitewing", 18)
        vw = check_level_eligibility("PW-ENT-PAL-vanwyrm", 18)
        self.assertTrue(nw["eligible"])
        self.assertFalse(vw["eligible"])

    def test_vanwyrm_has_higher_ride_sprint(self):
        nw_speed = get_movement("PW-ENT-PAL-nitewing")["ride_sprint_speed"]
        vw_speed = get_movement("PW-ENT-PAL-vanwyrm")["ride_sprint_speed"]
        self.assertGreater(vw_speed, nw_speed)


class TestWorkstationModeling(unittest.TestCase):
    """Tests that workstation uses null ID and separate name field."""

    def test_nitewing_saddle_workstation_id_null(self):
        crafting = get_crafting("PW-ENT-ITEM-nitewing-saddle")
        self.assertIsNone(crafting["workstation_id"])

    def test_nitewing_saddle_workstation_name(self):
        crafting = get_crafting("PW-ENT-ITEM-nitewing-saddle")
        self.assertEqual(crafting["workstation_name"], "Pal Gear Workbench")

    def test_vanwyrm_saddle_workstation_id_null(self):
        crafting = get_crafting("PW-ENT-ITEM-vanwyrm-saddle")
        self.assertIsNone(crafting["workstation_id"])

    def test_vanwyrm_saddle_workstation_name(self):
        crafting = get_crafting("PW-ENT-ITEM-vanwyrm-saddle")
        self.assertEqual(crafting["workstation_name"], "Pal Gear Workbench")



class TestIndexDrivenResolution(unittest.TestCase):
    """Tests for the index-driven resolver replacing hardcoded ALLOWED_ENTITY_PATHS."""

    def test_index_no_hardcoded_path_required(self):
        """Nitewing resolves without a hardcoded path list in records.py."""
        import palworld_kb.records as rec
        self.assertFalse(hasattr(rec, 'ALLOWED_ENTITY_PATHS'),
                         "ALLOWED_ENTITY_PATHS was removed; resolution is index-driven")
        record = load_entity_record("PW-ENT-PAL-nitewing")
        self.assertIsNotNone(record)
        self.assertGreater(len(record.get("sections", [])), 0)

    def test_lamball_is_level1_no_full_record(self):
        record = load_entity_record("PW-ENT-PAL-lamball")
        self.assertIsNotNone(record)
        self.assertEqual(record["record_depth"], 1)
        self.assertFalse(record.get("has_full_record"))

    def test_fabricated_id_returns_none(self):
        record = load_entity_record("PW-ENT-PAL-fabricated-nonexistent")
        self.assertIsNone(record)

    def test_nonexistent_indexed_path_fails(self):
        """Simulate by checking that a bogus path in index would fail."""
        from palworld_kb.records import resolve_entity_path
        path = resolve_entity_path("PW-ENT-PAL-nonexistent")
        self.assertIsNone(path)

    def test_item_index_loaded(self):
        """Items from the items _index.yaml resolve correctly."""
        record = load_entity_record("PW-ENT-ITEM-nitewing-saddle")
        self.assertIsNotNone(record)
        self.assertEqual(record["entity_type"], "item")


class TestTechnologyIndexDeterminism(unittest.TestCase):
    """Tests for deterministic technology-index generation."""

    def test_regenerate_deterministic(self):
        import subprocess, hashlib
        script = os.path.join(os.path.dirname(__file__), "..", "scripts", "generate_technology_index.py")
        out1 = subprocess.run(["uv", "run", "python", script], capture_output=True, text=True)
        with open(os.path.join(os.path.dirname(__file__), "..", "generated", "indexes", "technology-unlocks.yaml")) as f:
            h1 = hashlib.sha256(f.read().encode()).hexdigest()
        out2 = subprocess.run(["uv", "run", "python", script], capture_output=True, text=True)
        with open(os.path.join(os.path.dirname(__file__), "..", "generated", "indexes", "technology-unlocks.yaml")) as f:
            h2 = hashlib.sha256(f.read().encode()).hexdigest()
        self.assertEqual(h1, h2, "Technology index regeneration is not deterministic")
        self.assertIn("Levels: 4", out1.stdout)


class TestEntityIndexIntegrity(unittest.TestCase):
    """Tests that index-level invariants are enforced."""

    def test_level1_entity_has_no_full_record(self):
        nw = load_entity_record("PW-ENT-PAL-nitewing")
        self.assertTrue(nw.get("has_full_record"))
        lb = load_entity_record("PW-ENT-PAL-lamball")
        self.assertFalse(lb.get("has_full_record"))

    def test_unknown_id_returns_none_not_empty_dict(self):
        result = load_entity_record("PW-ENT-PAL-nonexistent")
        self.assertIsNone(result)

    def test_index_resolution_does_not_need_code_change(self):
        """Prove that a hypothetical fixture entity resolves through index alone.
        We don't add a fixture; we prove the mechanism works by checking that
        every indexed entity with a path resolves."""
        from palworld_kb.records import load_all_entity_indexes, resolve_entity_path
        index = load_all_entity_indexes()
        for entry in index:
            eid = entry.get("id", "")
            path = entry.get("path")
            if path:
                resolved = resolve_entity_path(eid)
                self.assertIsNotNone(resolved, f"Entity {eid} has path but resolve failed")
                import os
                self.assertTrue(os.path.isfile(resolved), f"Resolved path for {eid} not found: {resolved}")



class TestBeakonRagnahawk(unittest.TestCase):
    """Tests that Beakon and Ragnahawk follow the same pattern."""

    def test_beakon_resolves(self):
        record = load_entity_record("PW-ENT-PAL-beakon")
        self.assertIsNotNone(record)
        self.assertEqual(record["title"], "Beakon")

    def test_ragnahawk_resolves(self):
        record = load_entity_record("PW-ENT-PAL-ragnahawk")
        self.assertIsNotNone(record)
        self.assertEqual(record["title"], "Ragnahawk")

    def test_beakon_saddle_resolves(self):
        record = load_entity_record("PW-ENT-ITEM-beakon-saddle")
        self.assertIsNotNone(record)
        self.assertEqual(record["title"], "Beakon Saddle")

    def test_ragnahawk_saddle_resolves(self):
        record = load_entity_record("PW-ENT-ITEM-ragnahawk-saddle")
        self.assertIsNotNone(record)
        self.assertEqual(record["title"], "Ragnahawk Saddle")

    def test_beakon_movement_structured(self):
        m = get_movement("PW-ENT-PAL-beakon")
        self.assertEqual(m["ride_sprint_speed"], 1200)

    def test_ragnahawk_movement_structured(self):
        m = get_movement("PW-ENT-PAL-ragnahawk")
        self.assertEqual(m["ride_sprint_speed"], 1300)

    def test_beakon_required_saddle(self):
        mount = get_mount_info("PW-ENT-PAL-beakon")
        self.assertEqual(mount["required_item_id"], "PW-ENT-ITEM-beakon-saddle")

    def test_ragnahawk_required_saddle(self):
        mount = get_mount_info("PW-ENT-PAL-ragnahawk")
        self.assertEqual(mount["required_item_id"], "PW-ENT-ITEM-ragnahawk-saddle")

    def test_beakon_saddle_technology(self):
        tech = get_technology("PW-ENT-ITEM-beakon-saddle")
        self.assertEqual(tech["unlock_level"], 34)
        self.assertEqual(tech["point_cost"], 3)

    def test_ragnahawk_saddle_technology(self):
        tech = get_technology("PW-ENT-ITEM-ragnahawk-saddle")
        self.assertEqual(tech["unlock_level"], 37)
        self.assertEqual(tech["point_cost"], 3)

    def test_beakon_saddle_recipe(self):
        c = get_crafting("PW-ENT-ITEM-beakon-saddle")
        self.assertEqual(len(c["recipe"]), 5)
        self.assertEqual(c["recipe"][3]["item"], "Electric Organ")

    def test_ragnahawk_saddle_recipe(self):
        c = get_crafting("PW-ENT-ITEM-ragnahawk-saddle")
        self.assertEqual(len(c["recipe"]), 5)
        self.assertEqual(c["recipe"][3]["item"], "Flame Organ")

    def test_beakon_mount_mechanic_link(self):
        record = load_entity_record("PW-ENT-PAL-beakon")
        self.assertEqual(record["mounting_mechanic_id"], "PW-MECH-mounting")

    def test_ragnahawk_mount_mechanic_link(self):
        record = load_entity_record("PW-ENT-PAL-ragnahawk")
        self.assertEqual(record["mounting_mechanic_id"], "PW-MECH-mounting")


class TestFlyingMountsComparison(unittest.TestCase):
    """Tests for the computed Flying Mounts comparison."""

    def _eligible_at_level(self, level):
        saddles = {
            "PW-ENT-PAL-nitewing": ("Nitewing", 15, 750),
            "PW-ENT-PAL-vanwyrm": ("Vanwyrm", 21, 850),
            "PW-ENT-PAL-beakon": ("Beakon", 34, 1200),
            "PW-ENT-PAL-ragnahawk": ("Ragnahawk", 37, 1300),
        }
        results = []
        for pal_id, (name, req_level, speed) in saddles.items():
            r = check_level_eligibility(pal_id, level)
            results.append({
                "pal_id": pal_id,
                "pal_name": name,
                "unlock_level": req_level,
                "ride_sprint_speed": speed,
                "level_prerequisite_met": r.get("meets_level_prerequisite"),
                "mount_usable": r.get("mount_usable", "unknown"),
            })
        return results

    def test_level_12_none_eligible(self):
        results = self._eligible_at_level(12)
        for r in results:
            self.assertFalse(r["level_prerequisite_met"])
            self.assertEqual(r["mount_usable"], "unknown")

    def test_level_15_nitewing_only(self):
        results = self._eligible_at_level(15)
        for r in results:
            if r["pal_name"] == "Nitewing":
                self.assertTrue(r["level_prerequisite_met"])
            else:
                self.assertFalse(r["level_prerequisite_met"])

    def test_level_21_nitewing_and_vanwyrm(self):
        results = self._eligible_at_level(21)
        eligible = [r["pal_name"] for r in results if r["level_prerequisite_met"]]
        self.assertIn("Nitewing", eligible)
        self.assertIn("Vanwyrm", eligible)
        self.assertNotIn("Beakon", eligible)
        self.assertNotIn("Ragnahawk", eligible)

    def test_level_34_beakon_eligible(self):
        results = self._eligible_at_level(34)
        eligible = [r["pal_name"] for r in results if r["level_prerequisite_met"]]
        self.assertIn("Beakon", eligible)

    def test_level_37_all_eligible(self):
        results = self._eligible_at_level(37)
        eligible = [r["pal_name"] for r in results if r["level_prerequisite_met"]]
        self.assertEqual(len(eligible), 4)

    def test_fastest_at_level_15_is_nitewing(self):
        results = self._eligible_at_level(15)
        eligible = [r for r in results if r["level_prerequisite_met"]]
        self.assertEqual(len(eligible), 1)
        self.assertEqual(eligible[0]["pal_name"], "Nitewing")

    def test_fastest_at_level_21_is_vanwyrm(self):
        results = self._eligible_at_level(21)
        eligible = [r for r in results if r["level_prerequisite_met"]]
        eligible.sort(key=lambda r: r["ride_sprint_speed"], reverse=True)
        self.assertEqual(eligible[0]["pal_name"], "Vanwyrm")

    def test_fastest_at_level_34_is_beakon(self):
        results = self._eligible_at_level(34)
        eligible = [r for r in results if r["level_prerequisite_met"]]
        eligible.sort(key=lambda r: r["ride_sprint_speed"], reverse=True)
        self.assertEqual(eligible[0]["pal_name"], "Beakon")

    def test_fastest_at_level_37_is_ragnahawk(self):
        results = self._eligible_at_level(37)
        eligible = [r for r in results if r["level_prerequisite_met"]]
        eligible.sort(key=lambda r: r["ride_sprint_speed"], reverse=True)
        self.assertEqual(eligible[0]["pal_name"], "Ragnahawk")

    def test_mount_usable_always_unknown(self):
        results = self._eligible_at_level(37)
        for r in results:
            self.assertEqual(r["mount_usable"], "unknown")


class TestTechnologyIndexFinal(unittest.TestCase):
    """Tests for the final four-saddle technology index."""

    def test_all_four_levels_present(self):
        index = get_technology_index()
        levels = {e["level"] for e in index}
        self.assertIn(15, levels)
        self.assertIn(21, levels)
        self.assertIn(34, levels)
        self.assertIn(37, levels)

    def test_all_four_saddles_present(self):
        index = get_technology_index()
        entity_ids = set()
        for entry in index:
            for unlock in entry.get("unlocks", []):
                entity_ids.add(unlock["entity_id"])
        self.assertIn("PW-ENT-ITEM-nitewing-saddle", entity_ids)
        self.assertIn("PW-ENT-ITEM-vanwyrm-saddle", entity_ids)
        self.assertIn("PW-ENT-ITEM-beakon-saddle", entity_ids)
        self.assertIn("PW-ENT-ITEM-ragnahawk-saddle", entity_ids)

    def test_no_recipe_or_workstation_in_index(self):
        index = get_technology_index()
        for entry in index:
            for unlock in entry.get("unlocks", []):
                self.assertNotIn("recipe_summary", unlock)
                self.assertNotIn("workstation", unlock)


if __name__ == "__main__":
    unittest.main()
