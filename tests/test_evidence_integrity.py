import json
import os
import subprocess
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from palworld_kb.evidence import answer_flight_unlock
from palworld_kb import EVIDENCE_CONTRACT_VERSION

CLI_CMD = [sys.executable, "-m", "palworld_kb.cli"]
ENV = os.environ.copy()
ENV["PALWORLD_YOUTUBE_TRANSCRIPTS_DIR"] = os.path.join(
    os.path.dirname(__file__), "fixtures", "youtube", "transcripts"
)
ENV["STS_CONTRACT_DIR"] = os.path.join(
    os.path.dirname(__file__), "..", "..", "sts-workbench", "v1", "contracts"
)


def run_cli(request_dict):
    proc = subprocess.run(
        CLI_CMD,
        input=json.dumps(request_dict).encode("utf-8"),
        capture_output=True,
        timeout=10,
        env=ENV,
    )
    return proc


class TestEvidenceIntegrity(unittest.TestCase):
    def test_schema_valid(self):
        try:
            import jsonschema
        except ImportError:
            self.skipTest("jsonschema not available")
        result = answer_flight_unlock("PW-ENT-PAL-nitewing", request_id="req_schema_test_001")
        schema_dir = ENV["STS_CONTRACT_DIR"]
        schema_path = os.path.join(schema_dir, "palworld-evidence-v1.schema.json")
        with open(schema_path) as f:
            schema = json.load(f)
        jsonschema.validate(instance=result, schema=schema)

    def test_cli_invocation_success(self):
        proc = run_cli({
            "contract_version": "palworld.cli.v1",
            "request_id": "req_evidence_test",
            "operation": "answer_flight_unlock",
            "entity_id": "PW-ENT-PAL-nitewing",
            "context": {"game_version": "1.0"},
        })
        self.assertEqual(proc.returncode, 0)
        response = json.loads(proc.stdout)
        self.assertEqual(response["status"], "ok")
        self.assertEqual(response["operation"], "answer_flight_unlock")
        result = response["result"]
        self.assertEqual(result["contract_version"], EVIDENCE_CONTRACT_VERSION)
        self.assertEqual(result["query_family"], "flight_unlock")
        self.assertEqual(result["entity"]["entity_id"], "PW-ENT-PAL-nitewing")

    def test_cli_saddle_gate_present(self):
        proc = run_cli({
            "contract_version": "palworld.cli.v1",
            "request_id": "req_test",
            "operation": "answer_flight_unlock",
            "entity_id": "PW-ENT-PAL-nitewing",
        })
        self.assertEqual(proc.returncode, 0)
        result = json.loads(proc.stdout)["result"]
        finding_ids = {f["finding_id"] for f in result["findings"]}
        self.assertIn("flight.saddle_gate", finding_ids)

    def test_cli_technology_level_present(self):
        proc = run_cli({
            "contract_version": "palworld.cli.v1",
            "request_id": "req_test",
            "operation": "answer_flight_unlock",
            "entity_id": "PW-ENT-PAL-nitewing",
        })
        result = json.loads(proc.stdout)["result"]
        for f in result["findings"]:
            if f["finding_id"] == "flight.saddle_gate":
                self.assertIn("Level 15", f["statement"])
                return
        self.fail("saddle_gate finding not found")

    def test_cli_tech_points_present(self):
        proc = run_cli({
            "contract_version": "palworld.cli.v1",
            "request_id": "req_test",
            "operation": "answer_flight_unlock",
            "entity_id": "PW-ENT-PAL-nitewing",
        })
        result = json.loads(proc.stdout)["result"]
        finding_ids = {f["finding_id"] for f in result["findings"]}
        self.assertIn("flight.technology_points", finding_ids)

    def test_cli_workbench_present(self):
        proc = run_cli({
            "contract_version": "palworld.cli.v1",
            "request_id": "req_test",
            "operation": "answer_flight_unlock",
            "entity_id": "PW-ENT-PAL-nitewing",
        })
        result = json.loads(proc.stdout)["result"]
        finding_ids = {f["finding_id"] for f in result["findings"]}
        self.assertIn("flight.workbench", finding_ids)

    def test_cli_materials_present(self):
        proc = run_cli({
            "contract_version": "palworld.cli.v1",
            "request_id": "req_test",
            "operation": "answer_flight_unlock",
            "entity_id": "PW-ENT-PAL-nitewing",
        })
        result = json.loads(proc.stdout)["result"]
        finding_ids = {f["finding_id"] for f in result["findings"]}
        self.assertIn("flight.materials", finding_ids)

    def test_cli_catch_first_uncertainty(self):
        proc = run_cli({
            "contract_version": "palworld.cli.v1",
            "request_id": "req_test",
            "operation": "answer_flight_unlock",
            "entity_id": "PW-ENT-PAL-nitewing",
        })
        result = json.loads(proc.stdout)["result"]
        uncertainty_ids = {u["uncertainty_id"] for u in result["uncertainties"]}
        self.assertIn("unc.catch_first", uncertainty_ids)

    def test_cli_catch_first_not_finding(self):
        proc = run_cli({
            "contract_version": "palworld.cli.v1",
            "request_id": "req_test",
            "operation": "answer_flight_unlock",
            "entity_id": "PW-ENT-PAL-nitewing",
        })
        result = json.loads(proc.stdout)["result"]
        for f in result["findings"]:
            self.assertNotEqual(f["finding_id"], "unc.catch_first")

    def test_cli_primary_artifact_wiki_saddle(self):
        proc = run_cli({
            "contract_version": "palworld.cli.v1",
            "request_id": "req_test",
            "operation": "answer_flight_unlock",
            "entity_id": "PW-ENT-PAL-nitewing",
        })
        result = json.loads(proc.stdout)["result"]
        for a in result["artifacts"]:
            if a["artifact_id"] == "artifact.wiki.saddle":
                self.assertTrue(a["presentation"]["open_automatically"])
                return
        self.fail("Primary wiki saddle artifact not found or not set as primary")

    def test_cli_youtube_locator(self):
        proc = run_cli({
            "contract_version": "palworld.cli.v1",
            "request_id": "req_test",
            "operation": "answer_flight_unlock",
            "entity_id": "PW-ENT-PAL-nitewing",
        })
        result = json.loads(proc.stdout)["result"]
        for c in result["citations"]:
            if c["citation_id"] == "cite.youtube.day1-349":
                loc = c["locator"]
                self.assertEqual(loc["kind"], "timestamp")
                self.assertEqual(loc["video_id"], "lbdRYOk37hc")
                self.assertEqual(loc["start_seconds"], 349)
                self.assertEqual(loc["end_seconds"], 355)
                self.assertIn("t=349s", c["external_url"])
                return
        self.fail("YouTube citation not found")

    def test_cli_native_state(self):
        proc = run_cli({
            "contract_version": "palworld.cli.v1",
            "request_id": "req_test",
            "operation": "answer_flight_unlock",
            "entity_id": "PW-ENT-PAL-nitewing",
        })
        result = json.loads(proc.stdout)["result"]
        na = result["native_assessment"]
        self.assertIn("record_status", na)
        self.assertIn("record_confidence", na)

    def test_cli_indexed_entity_without_record(self):
        proc = run_cli({
            "contract_version": "palworld.cli.v1",
            "request_id": "req_test",
            "operation": "answer_flight_unlock",
            "entity_id": "PW-ENT-PAL-lamball",
        })
        self.assertEqual(proc.returncode, 2)
        response = json.loads(proc.stdout)
        self.assertEqual(response["status"], "error")

    def test_cli_fabricated_entity_id_rejected(self):
        proc = run_cli({
            "contract_version": "palworld.cli.v1",
            "request_id": "req_test",
            "operation": "answer_flight_unlock",
            "entity_id": "PW-ENT-PAL-nonexistent",
        })
        self.assertEqual(proc.returncode, 2)
        response = json.loads(proc.stdout)
        self.assertEqual(response["status"], "error")

    def test_cli_invalid_entity_id(self):
        proc = run_cli({
            "contract_version": "palworld.cli.v1",
            "request_id": "req_test",
            "operation": "answer_flight_unlock",
            "entity_id": "../../etc/passwd",
        })
        self.assertEqual(proc.returncode, 2)

    def test_deterministic_across_runs(self):
        proc1 = run_cli({
            "contract_version": "palworld.cli.v1",
            "request_id": "req_det1",
            "operation": "answer_flight_unlock",
            "entity_id": "PW-ENT-PAL-nitewing",
        })
        proc2 = run_cli({
            "contract_version": "palworld.cli.v1",
            "request_id": "req_det2",
            "operation": "answer_flight_unlock",
            "entity_id": "PW-ENT-PAL-nitewing",
        })
        res1 = json.loads(proc1.stdout)
        res2 = json.loads(proc2.stdout)
        del res1["request_id"]
        del res2["request_id"]
        # Also clear request_id inside result
        res1["result"].pop("request_id", None)
        res2["result"].pop("request_id", None)
        self.assertEqual(res1, res2)

    def test_cli_exit_code_0(self):
        proc = run_cli({
            "contract_version": "palworld.cli.v1",
            "request_id": "req_test",
            "operation": "answer_flight_unlock",
            "entity_id": "PW-ENT-PAL-nitewing",
        })
        self.assertEqual(proc.returncode, 0)
        response = json.loads(proc.stdout)
        self.assertEqual(response["status"], "ok")

    def test_cli_stderr_silent_success(self):
        proc = run_cli({
            "contract_version": "palworld.cli.v1",
            "request_id": "req_test",
            "operation": "answer_flight_unlock",
            "entity_id": "PW-ENT-PAL-nitewing",
        })
        self.assertEqual(proc.returncode, 0)
        stderr = proc.stderr.decode() if isinstance(proc.stderr, bytes) else proc.stderr
        self.assertEqual(stderr.strip(), "")


if __name__ == "__main__":
    unittest.main()
