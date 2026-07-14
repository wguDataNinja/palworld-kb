import os
import sys
import unittest
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../.."))

from palworld_kb.acquisition.youtube.errors import MetadataProviderError, MetadataTransportError, MissingCredentialsError
from palworld_kb.acquisition.youtube.metadata import (
    YouTubeMetadataProvider,
    normalize_metadata_payload,
)


class FakeResponse:
    def __init__(self, status_code, payload=None, text=""):
        self.status_code = status_code
        self._payload = payload or {}
        self.text = text

    def json(self):
        return self._payload


class TestYouTubeMetadata(unittest.TestCase):
    def test_normalize_metadata_payload(self):
        payload = {
            "items": [
                {
                    "id": "lbdRYOk37hc",
                    "snippet": {
                        "title": "Guide",
                        "channelTitle": "RageGamingVideos",
                        "channelId": "UC123",
                        "publishedAt": "2026-07-12T00:00:00Z",
                        "description": "desc",
                        "thumbnails": {
                            "default": {"url": "https://img.example/default.jpg", "width": 120, "height": 90},
                            "high": {"url": "https://img.example/high.jpg", "width": 480, "height": 360},
                        },
                    },
                    "contentDetails": {"duration": "PT2M30S"},
                    "statistics": {"viewCount": "123"},
                }
            ]
        }
        metadata = normalize_metadata_payload(payload, fetched_at="2026-07-13T00:00:00Z")
        self.assertEqual(metadata.video_id, "lbdRYOk37hc")
        self.assertEqual(metadata.title, "Guide")
        self.assertEqual(metadata.channel, "RageGamingVideos")
        self.assertEqual(metadata.published_at, "2026-07-12T00:00:00Z")
        self.assertEqual(metadata.duration_seconds, 150)
        self.assertEqual(len(metadata.thumbnails), 2)

    def test_invalid_video_id_rejected(self):
        provider = YouTubeMetadataProvider(api_key="abc")
        with self.assertRaises(MetadataProviderError):
            provider.fetch_video_metadata("bad-id")

    def test_missing_credentials_rejected(self):
        provider = YouTubeMetadataProvider(api_key="")
        with self.assertRaises(MissingCredentialsError):
            provider.fetch_video_metadata("lbdRYOk37hc")

    def test_retry_on_transport_error(self):
        provider = YouTubeMetadataProvider(api_key="abc", max_attempts=2, backoff_seconds=0.0)
        calls = [
            FakeResponse(429, text="rate limited"),
            FakeResponse(
                200,
                payload={
                    "items": [
                        {
                            "id": "lbdRYOk37hc",
                            "snippet": {"title": "Guide", "channelTitle": "Channel", "publishedAt": "2026-07-12T00:00:00Z"},
                            "contentDetails": {"duration": "PT1M"},
                        }
                    ]
                },
            ),
        ]

        def fake_get(*args, **kwargs):
            del args, kwargs
            return calls.pop(0)

        provider._session = SimpleNamespace(get=fake_get)
        with patch("palworld_kb.acquisition.youtube.metadata.time.sleep") as sleep_mock:
            payload = provider.fetch_video_metadata("lbdRYOk37hc")
        self.assertEqual(payload["items"][0]["id"], "lbdRYOk37hc")
        sleep_mock.assert_called()

    def test_metadata_transport_error_is_retryable(self):
        err = MetadataTransportError("temporary")
        self.assertTrue(err.retryable)


if __name__ == "__main__":
    unittest.main()
