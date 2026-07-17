import io
import json
import os
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../.."))

import palworld_kb.cli as cli
from palworld_kb.acquisition.youtube.models import (
    YouTubeArtifactBundle,
    YouTubeMetadata,
    YouTubeProvenance,
    YouTubeTranscript,
    YouTubeTranscriptSegment,
)


class FakeClient:
    def __init__(self, output_dir):
        self.output_dir = output_dir

    def health(self):
        return {"status": "ok", "metadata_credentials_present": True, "transcript_provider_ready": True}

    def fetch(self, video_id, metadata_only=False):
        metadata = YouTubeMetadata(
            video_id=video_id,
            title="Guide",
            channel="RageGamingVideos",
            channel_title="RageGamingVideos",
            channel_id="UC123",
            published_at="2026-07-12T00:00:00Z",
            duration_iso8601="PT2M30S",
            duration_seconds=150,
            description="desc",
            canonical_url=f"https://www.youtube.com/watch?v={video_id}",
            source_url=f"https://www.youtube.com/watch?v={video_id}",
            thumbnails=[],
            statistics={},
            fetched_at="2026-07-13T00:00:00Z",
        )
        transcript = None
        transcript_path = ""
        if not metadata_only:
            transcript = YouTubeTranscript(
                video_id=video_id,
                title=metadata.title,
                channel=metadata.channel,
                channel_title=metadata.channel_title,
                channel_id=metadata.channel_id,
                published_at=metadata.published_at,
                canonical_url=metadata.canonical_url,
                url=metadata.canonical_url,
                source_url=metadata.source_url,
                language="en",
                transcript_type="auto_generated",
                fetched_at="2026-07-13T00:00:00Z",
                segments=[
                    YouTubeTranscriptSegment(
                        index=0,
                        text="Nitewing is the earliest accessible flyer.",
                        start_seconds=349.0,
                        end_seconds=351.0,
                        duration_seconds=2.0,
                    )
                ],
            )
            transcript_path = str(Path(self.output_dir) / video_id / "normalized.json")
        provenance = YouTubeProvenance(
            video_id=video_id,
            source_url=metadata.source_url,
            retrieval_timestamp="2026-07-13T00:00:00Z",
            provider="youtube_data_api + youtube_transcript_api",
            acquisition_method="youtube_data_api.videos.list + youtube_transcript_api.fetch",
            metadata_status="ok",
            transcript_status="ok" if transcript is not None else "not_requested",
        )
        return YouTubeArtifactBundle(
            video_id=video_id,
            output_dir=self.output_dir,
            metadata=metadata,
            transcript=transcript,
            provenance=provenance,
            metadata_path=str(Path(self.output_dir) / video_id / "metadata.json"),
            metadata_raw_path=str(Path(self.output_dir) / video_id / "metadata_raw.json"),
            transcript_raw_path=str(Path(self.output_dir) / video_id / "raw.json"),
            transcript_normalized_path=transcript_path,
            provenance_path=str(Path(self.output_dir) / video_id / "provenance.json"),
            summary_path=str(Path(self.output_dir) / video_id / "_fetch_summary.json"),
            status="ok",
            metadata_status="ok",
            transcript_status="ok" if transcript is not None else "not_requested",
        )

    def fetch_transcript_only(self, video_id):
        transcript = YouTubeTranscript(
            video_id=video_id,
            title="Guide",
            channel="RageGamingVideos",
            channel_title="RageGamingVideos",
            channel_id="UC123",
            published_at="",
            canonical_url=f"https://www.youtube.com/watch?v={video_id}",
            url=f"https://www.youtube.com/watch?v={video_id}",
            source_url=f"https://www.youtube.com/watch?v={video_id}",
            language="en",
            transcript_type="auto_generated",
            fetched_at="2026-07-13T00:00:00Z",
            segments=[
                YouTubeTranscriptSegment(
                    index=0,
                    text="Nitewing is the earliest accessible flyer.",
                    start_seconds=349.0,
                    end_seconds=351.0,
                    duration_seconds=2.0,
                )
            ],
        )
        transcript_path = str(Path(self.output_dir) / video_id / "normalized.json")
        provenance = YouTubeProvenance(
            video_id=video_id,
            source_url=f"https://www.youtube.com/watch?v={video_id}",
            retrieval_timestamp="2026-07-13T00:00:00Z",
            provider="youtube_transcript_api",
            acquisition_method="youtube_transcript_api.fetch",
            metadata_status="not_attempted",
            transcript_status="ok",
        )
        return YouTubeArtifactBundle(
            video_id=video_id,
            output_dir=self.output_dir,
            metadata=None,
            transcript=transcript,
            provenance=provenance,
            metadata_path="",
            metadata_raw_path="",
            transcript_raw_path=str(Path(self.output_dir) / video_id / "raw.json"),
            transcript_normalized_path=transcript_path,
            provenance_path=str(Path(self.output_dir) / video_id / "provenance.json"),
            summary_path=str(Path(self.output_dir) / video_id / "_fetch_summary.json"),
            status="ok",
            metadata_status="not_attempted",
            transcript_status="ok",
        )


class TestYouTubeCLI(unittest.TestCase):
    def _run(self, argv):
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            original = cli._youtube_client_from_args
            try:
                cli._youtube_client_from_args = lambda args: FakeClient(args.output_dir)
                code = cli._youtube_main(argv)
            finally:
                cli._youtube_client_from_args = original
        return code, stdout.getvalue()

    def test_health(self):
        code, out = self._run(["health"])
        payload = json.loads(out)
        self.assertEqual(code, 0)
        self.assertEqual(payload["status"], "ok")

    def test_metadata(self):
        code, out = self._run(["metadata", "lbdRYOk37hc"])
        payload = json.loads(out)
        self.assertEqual(code, 0)
        self.assertEqual(payload["video_id"], "lbdRYOk37hc")
        self.assertIn("metadata", payload)

    def test_transcript(self):
        code, out = self._run(["transcript", "lbdRYOk37hc"])
        payload = json.loads(out)
        self.assertEqual(code, 0)
        self.assertEqual(payload["video_id"], "lbdRYOk37hc")
        self.assertIn("transcript", payload)

    def test_fetch(self):
        code, out = self._run(["fetch", "lbdRYOk37hc"])
        payload = json.loads(out)
        self.assertEqual(code, 0)
        self.assertEqual(payload["video_id"], "lbdRYOk37hc")
        self.assertIn("provenance", payload)


if __name__ == "__main__":
    unittest.main()
