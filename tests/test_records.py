import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from palworld_kb.records import load_entity_index, load_entity_record, load_document_record, load_publisher_record
from palworld_kb.errors import RepositoryDataInvalid


class TestRecords(unittest.TestCase):
    def test_entity_index_loads(self):
        index = load_entity_index()
        self.assertGreater(len(index), 100)
        ids = [e["id"] for e in index]
        self.assertIn("PW-ENT-PAL-nitewing", ids)
        self.assertIn("PW-ENT-PAL-lamball", ids)

    def test_entity_index_no_duplicates(self):
        index = load_entity_index()
        ids = [e["id"] for e in index]
        self.assertEqual(len(ids), len(set(ids)))

    def test_nitewing_record_loads(self):
        record = load_entity_record("PW-ENT-PAL-nitewing")
        self.assertIsNotNone(record)
        self.assertEqual(record["title"], "Nitewing")
        self.assertEqual(record["id"], "PW-ENT-PAL-nitewing")
        self.assertEqual(record["aliases"], [])
        self.assertGreater(len(record["sections"]), 0)

    def test_nitewing_has_saddle_requirement_section(self):
        record = load_entity_record("PW-ENT-PAL-nitewing")
        sections = record["sections"]
        headings = [s["heading"] for s in sections]
        self.assertIn("Fact: Saddle requirement", headings)

    def test_nitewing_saddle_record_loads(self):
        record = load_entity_record("PW-ENT-ITEM-nitewing-saddle")
        self.assertIsNotNone(record)
        self.assertEqual(record["title"], "Nitewing Saddle")
        self.assertEqual(record["entity_type"], "item")
        self.assertEqual(record["id"], "PW-ENT-ITEM-nitewing-saddle")
        self.assertGreater(len(record["sections"]), 0)

    def test_nitewing_saddle_has_technology_section(self):
        record = load_entity_record("PW-ENT-ITEM-nitewing-saddle")
        sections = record["sections"]
        headings = [s["heading"] for s in sections]
        self.assertIn("Fact: Technology requirement", headings)
        self.assertIn("Fact: Crafting", headings)

    def test_unknown_entity_returns_none(self):
        record = load_entity_record("PW-ENT-PAL-nonexistent")
        self.assertIsNone(record)

    def test_document_record_loads(self):
        doc = load_document_record("doc-wiki-gg-nitewing-saddle")
        self.assertIsNotNone(doc)
        self.assertEqual(doc["publisher_id"], "publisher-wiki-gg")
        self.assertEqual(doc["source_type"], "wiki_page")

    def test_publisher_record_loads(self):
        pub = load_publisher_record("publisher-wiki-gg")
        self.assertIsNotNone(pub)
        self.assertEqual(pub["publisher_type"], "wiki")

    def test_game8_document_loads(self):
        doc = load_document_record("doc-game8-nitewing-saddle")
        self.assertIsNotNone(doc)
        self.assertEqual(doc["source_type"], "guide_page")

    def test_youtube_document_loads(self):
        doc = load_document_record("doc-yt-ragegaming-day1-guide")
        self.assertIsNotNone(doc)
        self.assertEqual(doc["source_type"], "youtube_video")


if __name__ == "__main__":
    unittest.main()
