import json
import os
import subprocess
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from palworld_kb.paths import is_path_like, get_repository_root
from palworld_kb.errors import ForbiddenInput, InvalidInput
from palworld_kb.aliases import resolve_entity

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


class TestPathRejection(unittest.TestCase):
    def test_absolute_path_etc_passwd(self):
        with self.assertRaises(ForbiddenInput):
            resolve_entity("/etc/passwd")

    def test_traversal(self):
        with self.assertRaises(ForbiddenInput):
            resolve_entity("../../etc/passwd")

    def test_home_expansion(self):
        with self.assertRaises(ForbiddenInput):
            resolve_entity("~/.ssh/id_rsa")

    def test_file_url(self):
        with self.assertRaises(ForbiddenInput):
            resolve_entity("file:///etc/passwd")

    def test_url_encoded_traversal(self):
        with self.assertRaises(ForbiddenInput):
            resolve_entity("..%2F..%2Fetc%2Fpasswd")

    def test_traversal_as_source_id(self):
        proc = run_cli({
            "contract_version": "palworld.cli.v1",
            "request_id": "req_test",
            "operation": "get_source",
            "source_id": "../../etc/passwd",
        })
        self.assertEqual(proc.returncode, 2)
        result = json.loads(proc.stdout)
        self.assertEqual(result["status"], "error")

    def test_traversal_as_entity_id(self):
        proc = run_cli({
            "contract_version": "palworld.cli.v1",
            "request_id": "req_test",
            "operation": "get_entity",
            "entity_id": "../../etc/passwd",
        })
        self.assertEqual(proc.returncode, 2)
        result = json.loads(proc.stdout)
        self.assertEqual(result["status"], "error")

    def test_traversal_as_video_id(self):
        proc = run_cli({
            "contract_version": "palworld.cli.v1",
            "request_id": "req_test",
            "operation": "get_transcript_segment",
            "video_id": "../../etc",
            "start_seconds": 0,
            "end_seconds": 10,
        })
        self.assertEqual(proc.returncode, 2)
        result = json.loads(proc.stdout)
        self.assertEqual(result["status"], "error")

    def test_kb_absolute_path_in_text(self):
        root = get_repository_root()
        proc = run_cli({
            "contract_version": "palworld.cli.v1",
            "request_id": "req_test",
            "operation": "resolve_entity",
            "text": os.path.join(root, "kb", "entities", "pals", "nitewing.md"),
        })
        self.assertEqual(proc.returncode, 2)
        result = json.loads(proc.stdout)
        self.assertEqual(result["error"]["code"], "forbidden_input")


class TestOperationAllowlist(unittest.TestCase):
    def test_write_operation_rejected(self):
        proc = run_cli({
            "contract_version": "palworld.cli.v1",
            "request_id": "req_test",
            "operation": "write",
        })
        self.assertEqual(proc.returncode, 3)
        result = json.loads(proc.stdout)
        self.assertEqual(result["error"]["code"], "unsupported_operation")

    def test_delete_operation_rejected(self):
        proc = run_cli({
            "contract_version": "palworld.cli.v1",
            "request_id": "req_test",
            "operation": "delete",
        })
        self.assertEqual(proc.returncode, 3)

    def test_network_fetch_rejected(self):
        proc = run_cli({
            "contract_version": "palworld.cli.v1",
            "request_id": "req_test",
            "operation": "fetch",
        })
        self.assertEqual(proc.returncode, 3)

    def test_shell_operation_rejected(self):
        proc = run_cli({
            "contract_version": "palworld.cli.v1",
            "request_id": "req_test",
            "operation": "exec",
        })
        self.assertEqual(proc.returncode, 3)


class TestSizeLimits(unittest.TestCase):
    def test_null_bytes_rejected(self):
        payload = (
            b'{"contract_version":"palworld.cli.v1","request_id":"req_test",'
            b'"operation":"resolve_entity","text":"test\\x00injection"}'
        )
        proc = subprocess.run(
            CLI_CMD,
            input=payload,
            capture_output=True,
            timeout=10,
            env=ENV,
        )
        self.assertEqual(proc.returncode, 2)
        result = json.loads(proc.stdout)
        self.assertEqual(result["error"]["code"], "malformed_json")


class TestReadOnly(unittest.TestCase):
    def test_no_write_operations_in_dispatch(self):
        from palworld_kb.cli import ALLOWED_OPERATIONS
        write_like = {"write", "update", "delete", "create", "patch", "put", "upload"}
        self.assertEqual(ALLOWED_OPERATIONS & write_like, set())

    def _protected_paths(self):
        from palworld_kb.paths import get_repository_root
        root = get_repository_root()
        return [
            os.path.join(root, "kb", "entities", "pals", "nitewing.md"),
            os.path.join(root, "kb", "mechanics", "glossary.md"),
            os.path.join(root, "sources", "documents", "doc-wiki-gg-nitewing-saddle.md"),
            os.path.join(root, "sources", "documents", "doc-wiki-gg-rideable-pals.md"),
            os.path.join(root, "sources", "publishers", "publisher-wiki-gg.md"),
            os.path.join(root, "fixtures", "evidence-nitewing-flight-unlock.md"),
        ]

    def _hash_protected_paths(self, root):
        import hashlib
        hashes = {}
        for path in self._protected_paths():
            if os.path.isfile(path):
                h = hashlib.sha256()
                with open(path, "rb") as f:
                    h.update(f.read())
                rel = os.path.relpath(path, root)
                hashes[rel] = h.hexdigest()
        return hashes

    def test_canonical_files_not_modified_after_resolve(self):
        import hashlib
        from palworld_kb.paths import get_repository_root
        root = get_repository_root()
        before = self._hash_protected_paths(root)
        proc = run_cli({
            "contract_version": "palworld.cli.v1",
            "request_id": "req_test",
            "operation": "resolve_entity",
            "text": "Nitewing",
        })
        self.assertEqual(proc.returncode, 0)
        after = self._hash_protected_paths(root)
        self.assertEqual(before, after)

    def test_canonical_files_not_modified_after_evidence(self):
        root = None
        from palworld_kb.paths import get_repository_root as grr
        root = grr()
        before = self._hash_protected_paths(root)
        proc = run_cli({
            "contract_version": "palworld.cli.v1",
            "request_id": "req_test",
            "operation": "answer_flight_unlock",
            "entity_id": "PW-ENT-PAL-nitewing",
        })
        self.assertEqual(proc.returncode, 0)
        after = self._hash_protected_paths(root)
        self.assertEqual(before, after)


class TestExitCodes(unittest.TestCase):
    def test_success_exit_code(self):
        proc = run_cli({
            "contract_version": "palworld.cli.v1",
            "request_id": "req_test",
            "operation": "health",
        })
        self.assertEqual(proc.returncode, 0)

    def test_malformed_json_exit_code_2(self):
        proc = subprocess.run(
            CLI_CMD,
            input=b"{bad json",
            capture_output=True,
            timeout=10,
            env=ENV,
        )
        self.assertEqual(proc.returncode, 2)

    def test_unsupported_version_exit_code_2(self):
        proc = run_cli({
            "contract_version": "unknown.v1",
            "request_id": "req_test",
            "operation": "health",
        })
        self.assertEqual(proc.returncode, 2)

    def test_unknown_operation_exit_code_3(self):
        proc = run_cli({
            "contract_version": "palworld.cli.v1",
            "request_id": "req_test",
            "operation": "unknown",
        })
        self.assertEqual(proc.returncode, 3)

    def test_path_injection_exit_code_2(self):
        proc = run_cli({
            "contract_version": "palworld.cli.v1",
            "request_id": "req_test",
            "operation": "resolve_entity",
            "text": "../../etc/passwd",
        })
        self.assertEqual(proc.returncode, 2)


if __name__ == "__main__":
    unittest.main()
