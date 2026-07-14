import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

FIXTURE_ROOT = os.path.join(os.path.dirname(__file__), "fixtures", "youtube", "transcripts")
os.environ["PALWORLD_YOUTUBE_TRANSCRIPTS_DIR"] = FIXTURE_ROOT

from palworld_kb.transcripts import load_transcript, get_segments, validate_range
from palworld_kb.errors import TranscriptNotFound, InvalidInput


class TestTranscripts(unittest.TestCase):
    def test_load_real_transcript(self):
        data = load_transcript("lbdRYOk37hc")
        self.assertEqual(data["video_id"], "lbdRYOk37hc")
        self.assertEqual(data["segment_count"], 4)
        self.assertIn("segments", data)

    def test_get_segments_nitewing_range(self):
        result = get_segments("lbdRYOk37hc", 345, 360)
        self.assertEqual(result["video_id"], "lbdRYOk37hc")
        self.assertGreater(result["segment_count"], 0)
        texts = " ".join(s["text"] for s in result["segments"])
        self.assertIn("Nitewing", texts)

    def test_get_segments_349_355(self):
        result = get_segments("lbdRYOk37hc", 349, 355)
        self.assertGreater(result["segment_count"], 0)
        texts = " ".join(s["text"] for s in result["segments"])
        self.assertIn("level 15", texts)

    def test_unknown_video(self):
        with self.assertRaises(TranscriptNotFound):
            load_transcript("unknownxyz1")

    def test_invalid_video_id_format_short(self):
        with self.assertRaises(InvalidInput):
            load_transcript("short")

    def test_negative_start_seconds(self):
        with self.assertRaises(InvalidInput):
            validate_range(-1, 10)

    def test_end_before_start(self):
        with self.assertRaises(InvalidInput):
            validate_range(10, 5)

    def test_excessively_broad_range(self):
        with self.assertRaises(InvalidInput):
            validate_range(0, 5000)

    def test_invalid_video_id_format(self):
        with self.assertRaises(InvalidInput):
            get_segments("../../etc", 0, 10)

    def test_segment_ordering(self):
        result = get_segments("lbdRYOk37hc", 0, 60)
        segments = result["segments"]
        for i in range(len(segments) - 1):
            self.assertLessEqual(
                segments[i]["start_seconds"],
                segments[i + 1]["start_seconds"],
                f"Segment {i} starts after segment {i + 1}",
            )


if __name__ == "__main__":
    unittest.main()
