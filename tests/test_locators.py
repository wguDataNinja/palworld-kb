import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from palworld_kb.locators import validate_locator
from palworld_kb.errors import InvalidInput


class TestLocators(unittest.TestCase):
    def test_heading_locator_valid(self):
        self.assertTrue(validate_locator({"kind": "heading", "heading": "Technology Information"}))

    def test_timestamp_locator_valid(self):
        self.assertTrue(validate_locator({
            "kind": "timestamp",
            "video_id": "lbdRYOk37hc",
            "start_seconds": 349,
            "end_seconds": 355,
        }))

    def test_timestamp_locator_bad_video_id(self):
        with self.assertRaises(InvalidInput):
            validate_locator({
                "kind": "timestamp",
                "video_id": "../../etc",
                "start_seconds": 0,
                "end_seconds": 10,
            })

    def test_timestamp_locator_negative_start(self):
        with self.assertRaises(InvalidInput):
            validate_locator({
                "kind": "timestamp",
                "video_id": "lbdRYOk37hc",
                "start_seconds": -1,
                "end_seconds": 10,
            })

    def test_timestamp_locator_end_before_start(self):
        with self.assertRaises(InvalidInput):
            validate_locator({
                "kind": "timestamp",
                "video_id": "lbdRYOk37hc",
                "start_seconds": 10,
                "end_seconds": 5,
            })

    def test_record_section_locator_valid(self):
        self.assertTrue(validate_locator({
            "kind": "record_section",
            "record_id": "PW-ENT-PAL-nitewing",
            "heading": "Fact: Saddle unlock",
        }))

    def test_missing_kind(self):
        with self.assertRaises(InvalidInput):
            validate_locator({"heading": "Test"})

    def test_unknown_kind(self):
        with self.assertRaises(InvalidInput):
            validate_locator({"kind": "unknown"})


if __name__ == "__main__":
    unittest.main()
