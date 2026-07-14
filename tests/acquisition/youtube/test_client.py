import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../.."))

from palworld_kb.acquisition.youtube.client import YouTubeAcquisitionClient
from palworld_kb.acquisition.youtube.models import (
    YouTubeMetadata,
    YouTubeProvenance,
    YouTubeTranscript,
    YouTubeTranscriptSegment,
)
from palworld_kb.acquisition.youtube.errors import TranscriptNotFound


class FakeMetadataProvider:
    def fetch_video_metadata(self, video_id, *, request_params=None):
        del request_params
        return {
            "items": [
                {
                    "id": video_id,
                    "snippet": {
                        "title": "Guide",
                        "channelTitle": "RageGamingVideos",
                        "channelId": "UC123",
                        "publishedAt": "2026-07-12T00:00:00Z",
                        "description": "desc",
                        "thumbnails": {
                            "default": {"url": "https://img.example/default.jpg", "width": 120, "height": 90}
                        },
                    },
                    "contentDetails": {"duration": "PT2M30S"},
                    "statistics": {"viewCount": "123"},
                }
            ]
        }


class FakeTranscriptProvider:
    def __init__(self, mode="ok"):
        self.mode = mode

    def fetch_transcript(self, video_id, *, request_params=None):
        del request_params
        if self.mode == "missing":
            raise TranscriptNotFound(video_id)
        return {
            "video_id": video_id,
            "language": "en",
            "transcript_type": "auto_generated",
            "provider": "youtube_transcript_api",
            "acquisition_method": "youtube_transcript_api.fetch",
            "source_url": f"https://www.youtube.com/watch?v={video_id}",
            "retrieved_at": "2026-07-13T00:00:00Z",
            "segments": [
                {"text": "Nitewing is the earliest accessible flyer.", "start": 349.0, "duration": 2.0},
                {"text": "Its saddle unlocks at level 15.", "start": 351.0, "duration": 2.2},
            ],
        }


class TestYouTubeClient(unittest.TestCase):
    def test_fetch_writes_artifacts(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            client = YouTubeAcquisitionClient(
                metadata_provider=FakeMetadataProvider(),
                transcript_provider=FakeTranscriptProvider(),
                output_dir=tmpdir,
            )
            bundle = client.fetch("lbdRYOk37hc")
            self.assertEqual(bundle.status, "ok")
            self.assertIsNotNone(bundle.transcript)
            self.assertTrue(Path(bundle.metadata_path).exists())
            self.assertTrue(Path(bundle.transcript_normalized_path).exists())
            self.assertTrue(Path(bundle.provenance_path).exists())
            summary = json.loads(Path(bundle.summary_path).read_text(encoding="utf-8"))
            self.assertEqual(summary["video_id"], "lbdRYOk37hc")
            self.assertTrue(summary["timestamps_preserved"])
            provenance = json.loads(Path(bundle.provenance_path).read_text(encoding="utf-8"))
            self.assertEqual(provenance["source_url"], "https://www.youtube.com/watch?v=lbdRYOk37hc")

    def test_fetch_handles_missing_transcript(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            client = YouTubeAcquisitionClient(
                metadata_provider=FakeMetadataProvider(),
                transcript_provider=FakeTranscriptProvider(mode="missing"),
                output_dir=tmpdir,
            )
            bundle = client.fetch("lbdRYOk37hc")
            self.assertEqual(bundle.status, "partial")
            self.assertIsNone(bundle.transcript)
            self.assertTrue(Path(bundle.metadata_path).exists())
            self.assertTrue(Path(bundle.provenance_path).exists())
            summary = json.loads(Path(bundle.summary_path).read_text(encoding="utf-8"))
            self.assertIn("not_found", summary["transcript_status"])

    def test_health_reports_missing_credentials(self):
        client = YouTubeAcquisitionClient(
            metadata_provider=FakeMetadataProvider(),
            transcript_provider=FakeTranscriptProvider(),
            output_dir=tempfile.mkdtemp(),
        )
        health = client.health()
        self.assertIn("status", health)


if __name__ == "__main__":
    unittest.main()
