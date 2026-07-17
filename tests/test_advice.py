import json
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from palworld_kb.advice import load_all_advice, get_advice
from palworld_kb.retrieval import answer_flying_mount_question, check_level_eligibility, get_movement
from palworld_kb.records import load_document_record


ADVICE_FILE = os.path.join(os.path.dirname(__file__), "..", "kb", "advice", "flying-mounts.jsonl")


class TestAdviceStorage(unittest.TestCase):
    """Tests that the production advice format is valid."""

    def test_advice_jsonl_parses(self):
        with open(ADVICE_FILE) as f:
            records = [json.loads(line) for line in f if line.strip()]
        self.assertGreaterEqual(len(records), 4)

    def test_all_advice_have_required_fields(self):
        with open(ADVICE_FILE) as f:
            for line in f:
                if not line.strip():
                    continue
                r = json.loads(line)
                for field in ["advice_id", "topic_id", "source_document_id", "source_video_id",
                              "timestamp_start", "timestamp_end", "raw_excerpt", "advice_type",
                              "normalized_statement", "review_status"]:
                    self.assertIn(field, r, f"Missing field {field} in {r.get('advice_id', '?')}")

    def test_all_advice_have_reviewed_status(self):
        with open(ADVICE_FILE) as f:
            for line in f:
                if not line.strip():
                    continue
                r = json.loads(line)
                self.assertEqual(r["review_status"], "reviewed")

    def test_every_source_document_resolves(self):
        with open(ADVICE_FILE) as f:
            for line in f:
                if not line.strip():
                    continue
                r = json.loads(line)
                doc = load_document_record(r["source_document_id"])
                self.assertIsNotNone(doc, f"Source document {r['source_document_id']} not found")

    def test_every_timestamp_has_video_id(self):
        with open(ADVICE_FILE) as f:
            for line in f:
                if not line.strip():
                    continue
                r = json.loads(line)
                self.assertTrue(r["source_video_id"])
                self.assertIsInstance(r["timestamp_start"], (int, float))
                self.assertIsInstance(r["timestamp_end"], (int, float))

    def test_loaded_advice_count(self):
        all_a = load_all_advice()
        self.assertGreaterEqual(len(all_a), 4)


class TestAdviceRetrieval(unittest.TestCase):
    """Tests for the get_advice filtering system."""

    def test_reviewed_only_filter(self):
        results = get_advice(reviewed_only=True)
        for r in results:
            self.assertEqual(r["review_status"], "reviewed")

    def test_topic_filter(self):
        results = get_advice(topic_id="PW-TOP-flying-mounts", reviewed_only=True)
        self.assertGreater(len(results), 0)
        for r in results:
            self.assertEqual(r["topic_id"], "PW-TOP-flying-mounts")

    def test_entity_filter(self):
        results = get_advice(entity_id="PW-ENT-PAL-nitewing", reviewed_only=True)
        self.assertGreater(len(results), 0)
        for r in results:
            self.assertIn("PW-ENT-PAL-nitewing", r.get("resolved_entity_ids", []))

    def test_advice_type_filter(self):
        results = get_advice(advice_type="sequencing", reviewed_only=True)
        self.assertGreater(len(results), 0)
        for r in results:
            self.assertEqual(r["advice_type"], "sequencing")

    def test_generic_subjects_retrievable(self):
        """Advice with generic subjects (not entity IDs) is still retrievable."""
        results = get_advice(topic_id="PW-TOP-flying-mounts", reviewed_only=True)
        has_generic = any(not r.get("resolved_entity_ids") for r in results)
        self.assertTrue(has_generic, "No generic-subject advice found")

    def test_creator_language_preserved(self):
        results = get_advice(topic_id="PW-TOP-flying-mounts", reviewed_only=True)
        all_have_phrases = all(r.get("creator_phrases") for r in results)
        self.assertTrue(all_have_phrases)

    def test_no_unreviewed_proposals_returned(self):
        results = get_advice(reviewed_only=True)
        for r in results:
            self.assertNotEqual(r.get("review_status"), "study-only")


class TestHybridAnswer(unittest.TestCase):
    """Tests for hybrid answers combining facts + computed values + advice."""

    def test_level_12_separates_facts_and_advice(self):
        answer = answer_flying_mount_question(12, "recommendation")
        self.assertIn("facts", answer)
        self.assertIn("computed", answer)
        self.assertIn("advice", answer)
        self.assertIn("unknowns", answer)

    def test_level_12_no_eligible_mounts(self):
        answer = answer_flying_mount_question(12, "recommendation")
        self.assertEqual(len(answer["computed"]["qualifying_mounts"]), 0)

    def test_level_18_nitewing_qualifies(self):
        answer = answer_flying_mount_question(18, "recommendation")
        self.assertIn("Nitewing", answer["computed"]["qualifying_mounts"])
        self.assertEqual(answer["computed"]["fastest_qualifying"], "Nitewing")

    def test_level_21_vanwyrm_fastest(self):
        answer = answer_flying_mount_question(21, "recommendation")
        self.assertIn("Vanwyrm", answer["computed"]["qualifying_mounts"])
        self.assertIn("Nitewing", answer["computed"]["qualifying_mounts"])
        self.assertEqual(answer["computed"]["fastest_qualifying"], "Vanwyrm")

    def test_level_34_uses_beakon_34_not_historical_28(self):
        answer = answer_flying_mount_question(34, "recommendation")
        self.assertIn("Beakon", answer["computed"]["qualifying_mounts"])
        beakon = [m for m in answer["eligible_mounts"] if m["pal_name"] == "Beakon"][0]
        self.assertEqual(beakon["unlock_level"], 34)

    def test_level_37_ragnahawk_fastest(self):
        answer = answer_flying_mount_question(37, "recommendation")
        eligible = answer["computed"]["qualifying_mounts"]
        self.assertEqual(len(eligible), 4)
        self.assertEqual(answer["computed"]["fastest_qualifying"], "Ragnahawk")

    def test_advice_never_changes_factual_levels(self):
        answer = answer_flying_mount_question(12, "recommendation")
        for m in answer["eligible_mounts"]:
            r = check_level_eligibility(m["pal_id"], 12)
            self.assertEqual(m["level_prerequisite_met"], r["eligible"])

    def test_unknowns_present(self):
        answer = answer_flying_mount_question(18, "recommendation")
        self.assertGreater(len(answer["unknowns"]), 0)
        for u in answer["unknowns"]:
            self.assertIsInstance(u, str)
            self.assertTrue(len(u) > 0)

    def test_metric_stated(self):
        answer = answer_flying_mount_question(21, "fastest")
        self.assertEqual(answer["computed"]["metric_used"], "base ride-sprint speed")

    def test_citations_present(self):
        answer = answer_flying_mount_question(18, "recommendation")
        self.assertGreater(len(answer["citations"]), 0)

    def test_advice_never_in_facts_block(self):
        answer = answer_flying_mount_question(18, "recommendation")
        for fact in answer["facts"]:
            self.assertNotIn("RageGamingVideos recommends", fact)


class TestAdviceDisagreement(unittest.TestCase):
    """Tests that the system supports contradictory advice."""

    def test_multiple_advice_coexists(self):
        advice = get_advice(topic_id="PW-TOP-flying-mounts", reviewed_only=True)
        # Should have both sequencing and recommendation types
        types = set(r["advice_type"] for r in advice)
        self.assertGreater(len(types), 1)

    def test_advice_provenance_includes_timestamp(self):
        advice = get_advice(topic_id="PW-TOP-flying-mounts", reviewed_only=True)
        for a in advice:
            self.assertIsNotNone(a.get("timestamp_start"))
            self.assertIsNotNone(a.get("source_document_id"))


if __name__ == "__main__":
    unittest.main()
