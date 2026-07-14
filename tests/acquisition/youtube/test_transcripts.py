import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../.."))

from palworld_kb.acquisition.youtube.errors import TranscriptNotFound, TranscriptProviderError
from palworld_kb.acquisition.youtube.transcripts import (
    YouTubeTranscriptProvider,
    normalize_transcript_payload,
)


class TestYouTubeTranscripts(unittest.TestCase):
    def test_normalize_transcript_payload(self):
        payload = {
            "video_id": "lbdRYOk37hc",
            "language": "en",
            "transcript_type": "auto_generated",
            "segments": [
                {"text": "The earliest accessible flyer is Nitewing.", "start": 349.0, "duration": 2.0},
                {"text": "Its saddle unlocks at level 15.", "start": 351.0, "duration": 2.2},
            ],
        }
        transcript = normalize_transcript_payload(
            payload,
            metadata={"title": "Guide", "channel": "RageGamingVideos", "published_at": "2026-07-12T00:00:00Z"},
            fetched_at="2026-07-13T00:00:00Z",
        )
        self.assertEqual(transcript.video_id, "lbdRYOk37hc")
        self.assertEqual(transcript.segment_count, 2)
        self.assertEqual(transcript.segments[0].start_seconds, 349.0)
        self.assertEqual(transcript.segments[1].end_seconds, 353.2)
        self.assertEqual(transcript.channel, "RageGamingVideos")

    def test_invalid_video_id_rejected(self):
        provider = YouTubeTranscriptProvider()
        with self.assertRaises(TranscriptProviderError):
            provider.fetch_transcript("bad-id")

    def test_unavailable_transcript_can_be_signal(self):
        err = TranscriptNotFound("missing")
        self.assertFalse(err.retryable)


if __name__ == "__main__":
    unittest.main()
