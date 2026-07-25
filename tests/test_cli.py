import json
import os
import subprocess
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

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


class TestCLI(unittest.TestCase):
    def test_health(self):
        proc = run_cli({
            "contract_version": "palworld.cli.v1",
            "request_id": "req_test",
            "operation": "health",
        })
        self.assertEqual(proc.returncode, 0)
        result = json.loads(proc.stdout)
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["operation"], "health")
        self.assertEqual(result["result"]["status"], "ok")

    def test_capabilities(self):
        proc = run_cli({
            "contract_version": "palworld.cli.v1",
            "request_id": "req_test",
            "operation": "capabilities",
        })
        self.assertEqual(proc.returncode, 0)
        result = json.loads(proc.stdout)
        self.assertEqual(result["status"], "ok")
        ops = result["result"]["operations"]
        self.assertIn("resolve_entity", ops)
        self.assertIn("get_entity", ops)
        self.assertIn("get_source", ops)
        self.assertIn("get_transcript_segment", ops)
        self.assertIn("health", ops)
        self.assertIn("capabilities", ops)
        self.assertEqual(ops, result["result"]["public_operations"])
        self.assertEqual(result["result"]["experimental_operations"], [])
        self.assertIn("answer_flight_unlock", ops)

    def test_progression_operation_is_not_public_cli_surface(self):
        request = {
            "contract_version": "palworld.cli.v1",
            "request_id": "req_progression_rejected",
            "operation": "progression_next",
        }
        proc = run_cli(request)
        self.assertEqual(proc.returncode, 3)
        response = json.loads(proc.stdout)
        self.assertEqual(response["error"]["code"], "unsupported_operation")

    def test_resolve_nitewing(self):
        proc = run_cli({
            "contract_version": "palworld.cli.v1",
            "request_id": "req_test",
            "operation": "resolve_entity",
            "text": "Nitewing",
        })
        self.assertEqual(proc.returncode, 0)
        result = json.loads(proc.stdout)
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["result"]["match_type"], "canonical_exact")
        self.assertEqual(result["result"]["entity_id"], "PW-ENT-PAL-nitewing")

    def test_resolve_nightwing_unresolved(self):
        proc = run_cli({
            "contract_version": "palworld.cli.v1",
            "request_id": "req_test",
            "operation": "resolve_entity",
            "text": "Nightwing",
        })
        self.assertEqual(proc.returncode, 0)
        result = json.loads(proc.stdout)
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["result"]["match_type"], "unresolved")

    def test_resolve_unresolved(self):
        proc = run_cli({
            "contract_version": "palworld.cli.v1",
            "request_id": "req_test",
            "operation": "resolve_entity",
            "text": "unknown-pal-xyz",
        })
        self.assertEqual(proc.returncode, 0)
        result = json.loads(proc.stdout)
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["result"]["match_type"], "unresolved")

    def test_get_entity_nitewing(self):
        proc = run_cli({
            "contract_version": "palworld.cli.v1",
            "request_id": "req_test",
            "operation": "get_entity",
            "entity_id": "PW-ENT-PAL-nitewing",
        })
        self.assertEqual(proc.returncode, 0)
        result = json.loads(proc.stdout)
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["result"]["title"], "Nitewing")
        self.assertIn("sections", result["result"])

    def test_get_source_wiki_saddle(self):
        proc = run_cli({
            "contract_version": "palworld.cli.v1",
            "request_id": "req_test",
            "operation": "get_source",
            "source_id": "doc-wiki-gg-nitewing-saddle",
        })
        self.assertEqual(proc.returncode, 0)
        result = json.loads(proc.stdout)
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["result"]["source_type"], "wiki_page")

    def test_get_transcript_segment(self):
        proc = run_cli({
            "contract_version": "palworld.cli.v1",
            "request_id": "req_test",
            "operation": "get_transcript_segment",
            "video_id": "lbdRYOk37hc",
            "start_seconds": 345,
            "end_seconds": 360,
        })
        self.assertEqual(proc.returncode, 0)
        result = json.loads(proc.stdout)
        self.assertEqual(result["status"], "ok")
        self.assertGreater(result["result"]["segment_count"], 0)

    def test_malformed_json(self):
        proc = subprocess.run(
            CLI_CMD,
            input=b"not valid json",
            capture_output=True,
            timeout=10,
            env=ENV,
        )
        self.assertEqual(proc.returncode, 2)
        result = json.loads(proc.stdout)
        self.assertEqual(result["status"], "error")
        self.assertEqual(result["error"]["code"], "malformed_json")

    def test_invalid_contract_version(self):
        proc = run_cli({
            "contract_version": "palworld.cli.v99",
            "request_id": "req_test",
            "operation": "health",
        })
        self.assertEqual(proc.returncode, 2)
        result = json.loads(proc.stdout)
        self.assertEqual(result["status"], "error")
        self.assertEqual(result["error"]["code"], "unsupported_contract_version")

    def test_unknown_operation(self):
        proc = run_cli({
            "contract_version": "palworld.cli.v1",
            "request_id": "req_test",
            "operation": "unknown_op",
        })
        self.assertEqual(proc.returncode, 3)
        result = json.loads(proc.stdout)
        self.assertEqual(result["status"], "error")
        self.assertEqual(result["error"]["code"], "unsupported_operation")

    def test_stdout_stderr_separation(self):
        proc = run_cli({
            "contract_version": "palworld.cli.v1",
            "request_id": "req_test",
            "operation": "health",
        })
        stdout_only = proc.stdout.decode() if isinstance(proc.stdout, bytes) else proc.stdout
        stderr_only = proc.stderr.decode() if isinstance(proc.stderr, bytes) else proc.stderr
        self.assertIn("contract_version", stdout_only)
        self.assertEqual(proc.returncode, 0)

    def test_error_envelope_on_stdout(self):
        proc = run_cli({
            "contract_version": "palworld.cli.v1",
            "request_id": "req_test",
            "operation": "resolve_entity",
            "text": "../../etc/passwd",
        })
        self.assertEqual(proc.returncode, 2)
        result = json.loads(proc.stdout)
        self.assertEqual(result["status"], "error")
        self.assertEqual(result["error"]["code"], "forbidden_input")


if __name__ == "__main__":
    unittest.main()
