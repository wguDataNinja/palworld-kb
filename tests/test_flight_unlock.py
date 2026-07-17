import json
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from palworld_kb.evidence import (
    answer_flight_unlock,
    FINDING_SADDLE_GATE,
    FINDING_TECH_POINTS,
    FINDING_WORKBENCH,
    FINDING_MATERIALS,
    FINDING_EARLIEST_FLYER,
    CITE_WIKI_SADDLE,
    CITE_WIKI_RIDEABLE,
    CITE_YOUTUBE_DAY1,
    CITE_GAME8_CATCH_FIRST,
    ARTIFACT_WIKI_SADDLE,
    ARTIFACT_WIKI_RIDEABLE,
    ARTIFACT_YOUTUBE_DAY1,
    ARTIFACT_GAME8_CATCH_FIRST,
    ARTIFACT_STRUCTURED,
    ARTIFACT_RECORD,
    UNC_CATCH_FIRST,
    PALDB_NITEWING_SADDLE_SOURCE,
)
from palworld_kb.records import load_entity_index
from palworld_kb.errors import InvalidInput, InvalidIdentifier, ForbiddenInput, RepositoryDataInvalid


class TestFlightUnlock(unittest.TestCase):
    def _load_evidence(self):
        return answer_flight_unlock("PW-ENT-PAL-nitewing")

    def test_entity_resolution_nitewing(self):
        result = self._load_evidence()
        self.assertEqual(result["entity"]["entity_id"], "PW-ENT-PAL-nitewing")
        self.assertEqual(result["entity"]["title"], "Nitewing")

    def test_query_family(self):
        result = self._load_evidence()
        self.assertEqual(result["query_family"], "flight_unlock")

    def test_interpreted_question(self):
        result = self._load_evidence()
        self.assertIn("fly", result["interpreted_question"].lower())

    def test_contract_version(self):
        result = self._load_evidence()
        self.assertEqual(result["contract_version"], "palworld.evidence.v1")

    def test_required_findings_present(self):
        result = self._load_evidence()
        finding_ids = {f["finding_id"] for f in result["findings"]}
        self.assertIn(FINDING_SADDLE_GATE, finding_ids)
        self.assertIn(FINDING_TECH_POINTS, finding_ids)
        self.assertIn(FINDING_WORKBENCH, finding_ids)
        self.assertIn(FINDING_MATERIALS, finding_ids)
        self.assertIn(FINDING_EARLIEST_FLYER, finding_ids)

    def test_saddle_gate_required(self):
        result = self._load_evidence()
        for f in result["findings"]:
            if f["finding_id"] == FINDING_SADDLE_GATE:
                self.assertTrue(f["required_in_response"])
                self.assertEqual(f["kind"], "fact")
                self.assertIn("Level 15", f["statement"])
                self.assertIn("Technology Points", f["statement"])
                self.assertIn("Pal Gear Workbench", f["statement"])
                return
        self.fail("saddle_gate finding not found")

    def test_tech_points_finding(self):
        result = self._load_evidence()
        for f in result["findings"]:
            if f["finding_id"] == FINDING_TECH_POINTS:
                self.assertEqual(f["kind"], "fact")
                self.assertIn("2 Technology Points", f["statement"])
                return
        self.fail("technology_points finding not found")

    def test_workbench_finding(self):
        result = self._load_evidence()
        for f in result["findings"]:
            if f["finding_id"] == FINDING_WORKBENCH:
                self.assertEqual(f["kind"], "fact")
                self.assertIn("Pal Gear Workbench", f["statement"])
                return
        self.fail("workbench finding not found")

    def test_materials_finding(self):
        result = self._load_evidence()
        for f in result["findings"]:
            if f["finding_id"] == FINDING_MATERIALS:
                self.assertEqual(f["kind"], "fact")
                self.assertIn("Leather 20", f["statement"])
                self.assertIn("Cloth 10", f["statement"])
                self.assertIn("Ingot 15", f["statement"])
                self.assertIn("Fiber 20", f["statement"])
                self.assertIn("Paldium Fragment 20", f["statement"])
                return
        self.fail("materials finding not found")

    def test_earliest_flyer_kind(self):
        result = self._load_evidence()
        for f in result["findings"]:
            if f["finding_id"] == FINDING_EARLIEST_FLYER:
                self.assertEqual(f["kind"], "recommendation")
                return
        self.fail("earliest_flyer finding not found")

    def test_required_citations_present(self):
        result = self._load_evidence()
        citation_ids = {c["citation_id"] for c in result["citations"]}
        self.assertIn(CITE_WIKI_SADDLE, citation_ids)
        self.assertIn(CITE_WIKI_RIDEABLE, citation_ids)
        self.assertIn(CITE_YOUTUBE_DAY1, citation_ids)
        self.assertIn(CITE_GAME8_CATCH_FIRST, citation_ids)

    def test_required_artifacts_present(self):
        result = self._load_evidence()
        artifact_ids = {a["artifact_id"] for a in result["artifacts"]}
        self.assertIn(ARTIFACT_WIKI_SADDLE, artifact_ids)
        self.assertIn(ARTIFACT_WIKI_RIDEABLE, artifact_ids)
        self.assertIn(ARTIFACT_YOUTUBE_DAY1, artifact_ids)
        self.assertIn(ARTIFACT_GAME8_CATCH_FIRST, artifact_ids)
        self.assertIn(ARTIFACT_STRUCTURED, artifact_ids)
        self.assertIn(ARTIFACT_RECORD, artifact_ids)

    def test_primary_artifact_deterministic(self):
        result = self._load_evidence()
        wiki_artifact = None
        for a in result["artifacts"]:
            if a["artifact_id"] == ARTIFACT_WIKI_SADDLE:
                wiki_artifact = a
                break
        self.assertIsNotNone(wiki_artifact)
        self.assertTrue(wiki_artifact["presentation"]["open_automatically"])

    def test_youtube_timestamp_locator(self):
        result = self._load_evidence()
        for c in result["citations"]:
            if c["citation_id"] == CITE_YOUTUBE_DAY1:
                loc = c["locator"]
                self.assertEqual(loc["kind"], "timestamp")
                self.assertEqual(loc["video_id"], "lbdRYOk37hc")
                self.assertEqual(loc["start_seconds"], 349)
                self.assertEqual(loc["end_seconds"], 355)
                self.assertIn("t=349s", c["external_url"])
                return
        self.fail("YouTube citation not found")

    def test_catch_first_uncertainty(self):
        result = self._load_evidence()
        uncertainty_ids = {u["uncertainty_id"] for u in result["uncertainties"]}
        self.assertIn(UNC_CATCH_FIRST, uncertainty_ids)
        for u in result["uncertainties"]:
            if u["uncertainty_id"] == UNC_CATCH_FIRST:
                self.assertTrue(u["required_in_response"])
                self.assertIn("Game8", u["message"])
                self.assertIn("not been independently confirmed", u["message"])
                self.assertNotIn("verified fact", u["message"].lower())
                return

    def test_native_state_preserved(self):
        result = self._load_evidence()
        na = result["native_assessment"]
        self.assertIn("record_status", na)
        self.assertIn("record_confidence", na)
        self.assertIn("game_version", na)
        self.assertEqual(na["game_version"], "1.0")

    def test_saddle_gate_native_assessment(self):
        result = self._load_evidence()
        for f in result["findings"]:
            if f["finding_id"] == FINDING_SADDLE_GATE:
                self.assertIn("record_status", f["native_assessment"])
                self.assertIn("record_confidence", f["native_assessment"])
                return
        self.fail("saddle_gate finding not found")

    def test_deterministic_ids(self):
        result1 = answer_flight_unlock("PW-ENT-PAL-nitewing")
        result2 = answer_flight_unlock("PW-ENT-PAL-nitewing")
        finding_ids1 = [f["finding_id"] for f in result1["findings"]]
        finding_ids2 = [f["finding_id"] for f in result2["findings"]]
        self.assertEqual(finding_ids1, finding_ids2)
        citation_ids1 = [c["citation_id"] for c in result1["citations"]]
        citation_ids2 = [c["citation_id"] for c in result2["citations"]]
        self.assertEqual(citation_ids1, citation_ids2)
        artifact_ids1 = [a["artifact_id"] for a in result1["artifacts"]]
        artifact_ids2 = [a["artifact_id"] for a in result2["artifacts"]]
        self.assertEqual(artifact_ids1, artifact_ids2)

    def test_answerability_status(self):
        result = self._load_evidence()
        self.assertEqual(result["answerability"]["status"], "supported_with_caveat")
        self.assertIn(UNC_CATCH_FIRST, result["answerability"]["required_uncertainty_ids"])

    def test_catch_first_not_in_findings(self):
        result = self._load_evidence()
        for f in result["findings"]:
            self.assertNotEqual(f["finding_id"], UNC_CATCH_FIRST)

    def test_citation_finding_cross_references(self):
        result = self._load_evidence()
        finding_ids = {f["finding_id"] for f in result["findings"]}
        for c in result["citations"]:
            for fid in c["finding_ids"]:
                self.assertIn(fid, finding_ids, f"Citation {c['citation_id']} references missing finding {fid}")

    def test_artifact_finding_cross_references(self):
        result = self._load_evidence()
        finding_ids = {f["finding_id"] for f in result["findings"]}
        for a in result["artifacts"]:
            for fid in a["supports_finding_ids"]:
                self.assertIn(fid, finding_ids, f"Artifact {a['artifact_id']} references missing finding {fid}")

    def test_citation_artifact_cross_references(self):
        result = self._load_evidence()
        artifact_ids = {a["artifact_id"] for a in result["artifacts"]}
        for c in result["citations"]:
            self.assertIn(c["artifact_id"], artifact_ids, f"Citation {c['citation_id']} references missing artifact {c['artifact_id']}")

    def test_level1_indexed_entity_exists(self):
        index = load_entity_index()
        lamball = [e for e in index if e["id"] == "PW-ENT-PAL-lamball"]
        self.assertEqual(len(lamball), 1)
        self.assertEqual(lamball[0]["record_depth"], 1)

    def test_level1_indexed_passes_existence_check(self):
        from palworld_kb.evidence import _validate_entity_exists
        _validate_entity_exists("PW-ENT-PAL-lamball")

    def test_indexed_without_record_rejected_by_flight_unlock(self):
        with self.assertRaises(InvalidInput):
            answer_flight_unlock("PW-ENT-PAL-lamball")

    def test_fabricated_entity_rejected(self):
        with self.assertRaises(InvalidInput):
            answer_flight_unlock("PW-ENT-PAL-nonexistent")

    def test_invalid_entity_id_format(self):
        with self.assertRaises(ForbiddenInput):
            answer_flight_unlock("../../etc/passwd")
        with self.assertRaises((InvalidInput, InvalidIdentifier)):
            answer_flight_unlock("nitewing")

    def test_finding_count(self):
        result = self._load_evidence()
        self.assertGreaterEqual(len(result["findings"]), 4)

    def test_citation_count(self):
        result = self._load_evidence()
        self.assertGreaterEqual(len(result["citations"]), 4)

    def test_artifact_count(self):
        result = self._load_evidence()
        self.assertGreaterEqual(len(result["artifacts"]), 5)

    def test_uncertainty_count(self):
        result = self._load_evidence()
        self.assertEqual(len(result["uncertainties"]), 1)

    def test_earliest_flyer_cites_both(self):
        result = self._load_evidence()
        for f in result["findings"]:
            if f["finding_id"] == FINDING_EARLIEST_FLYER:
                self.assertIn(CITE_WIKI_RIDEABLE, f["citation_ids"])
                self.assertIn(CITE_YOUTUBE_DAY1, f["citation_ids"])
                return
        self.fail("earliest_flyer finding not found")

    def test_paldb_artifact_source_is_paldb(self):
        result = self._load_evidence()
        for a in result["artifacts"]:
            if a["artifact_id"] == ARTIFACT_STRUCTURED:
                self.assertEqual(a["source_id"], PALDB_NITEWING_SADDLE_SOURCE)
                return
        self.fail("PalDB structured artifact not found")

    def test_paldb_artifact_url_is_paldb(self):
        result = self._load_evidence()
        for a in result["artifacts"]:
            if a["artifact_id"] == ARTIFACT_STRUCTURED:
                self.assertIn("paldb.cc", a["external_url"])
                self.assertNotIn("wiki.gg", a["external_url"])
                return
        self.fail("PalDB structured artifact not found")

    def test_paldb_artifact_kind(self):
        result = self._load_evidence()
        for a in result["artifacts"]:
            if a["artifact_id"] == ARTIFACT_STRUCTURED:
                self.assertEqual(a["kind"], "structured_data")
                self.assertEqual(a["renderer"], "structured_data")
                return
        self.fail("PalDB structured artifact not found")

    def test_paldb_artifact_no_wiki_reference(self):
        result = self._load_evidence()
        for a in result["artifacts"]:
            if a["artifact_id"] == ARTIFACT_STRUCTURED:
                self.assertNotIn("wiki-gg", a["source_id"])
                self.assertNotIn("wiki.gg", a["external_url"])
                self.assertNotIn("Palworld Wiki", a.get("title", ""))
                return
        self.fail("PalDB structured artifact not found")

    def test_paldb_artifact_supports_saddle_gate(self):
        result = self._load_evidence()
        for a in result["artifacts"]:
            if a["artifact_id"] == ARTIFACT_STRUCTURED:
                self.assertIn(FINDING_SADDLE_GATE, a["supports_finding_ids"])
                return
        self.fail("PalDB structured artifact not found")


if __name__ == "__main__":
    unittest.main()
