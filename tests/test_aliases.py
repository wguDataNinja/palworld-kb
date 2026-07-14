import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from palworld_kb.aliases import load_alias_index, resolve_entity
from palworld_kb.errors import InvalidInput, ForbiddenInput


class TestAliases(unittest.TestCase):
    def setUp(self):
        self.index = load_alias_index()

    def test_nitewing_canonical_exact(self):
        result = resolve_entity("Nitewing", alias_index=self.index)
        self.assertEqual(result["match_type"], "canonical_exact")
        self.assertEqual(result["canonical_title"], "Nitewing")
        self.assertEqual(result["entity_id"], "PW-ENT-PAL-nitewing")

    def test_nightwing_alias(self):
        result = resolve_entity("Nightwing", alias_index=self.index)
        self.assertEqual(result["match_type"], "exact_alias")
        self.assertEqual(result["canonical_title"], "Nitewing")
        self.assertEqual(result["entity_id"], "PW-ENT-PAL-nitewing")

    def test_nitewing_case_insensitive(self):
        result = resolve_entity("nitewing", alias_index=self.index)
        self.assertEqual(result["match_type"], "canonical_exact")

    def test_nitewing_uppercase(self):
        result = resolve_entity("NITEWING", alias_index=self.index)
        self.assertEqual(result["match_type"], "canonical_exact")

    def test_unknown_pal(self):
        result = resolve_entity("unknown-pal", alias_index=self.index)
        self.assertEqual(result["match_type"], "unresolved")
        self.assertIsNone(result["entity_id"])

    def test_path_injection_rejected(self):
        with self.assertRaises(ForbiddenInput):
            resolve_entity("../../nitewing", alias_index=self.index)

    def test_empty_text_rejected(self):
        with self.assertRaises(InvalidInput):
            resolve_entity("", alias_index=self.index)

    def test_lamball_exists(self):
        result = resolve_entity("Lamball", alias_index=self.index)
        self.assertEqual(result["match_type"], "canonical_exact")
        self.assertEqual(result["entity_id"], "PW-ENT-PAL-lamball")

    def test_vanwyrm_exists(self):
        result = resolve_entity("vanwyrm", alias_index=self.index)
        self.assertEqual(result["match_type"], "canonical_exact")
        self.assertEqual(result["entity_id"], "PW-ENT-PAL-vanwyrm")


if __name__ == "__main__":
    unittest.main()
