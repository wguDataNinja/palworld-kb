from __future__ import annotations

import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from youtube_transcript_api import (
    CouldNotRetrieveTranscript,
    InvalidVideoId,
    IpBlocked,
    NoTranscriptFound,
    RequestBlocked,
    TranscriptsDisabled,
    VideoUnavailable,
    VideoUnplayable,
    YouTubeRequestFailed,
    YouTubeTranscriptApi,
    YouTubeTranscriptApiException,
)

from palworld_kb.acquisition.youtube.errors import (
    TranscriptDisabled,
    TranscriptNotFound,
    TranscriptProviderError,
    TranscriptTransportError,
)
from palworld_kb.acquisition.youtube.models import YouTubeTranscript, YouTubeTranscriptSegment
from palworld_kb.paths import VIDEO_ID_PATTERN


DEFAULT_LANGUAGES = ["en", "en-US", "en-GB"]
DEFAULT_MAX_ATTEMPTS = 3
DEFAULT_BACKOFF_SECONDS = 0.5
TEST_FIXTURE_ENV = "PALWORLD_YOUTUBE_TRANSCRIPTS_DIR"
DATA_ROOT = Path("data") / "raw" / "youtube" / "transcripts"
TEST_FIXTURE_ROOT = Path("tests") / "fixtures" / "youtube" / "transcripts"
YOUTUBE_URL = "https://www.youtube.com/watch?v={video_id}"


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _segments_to_dicts(segments: object) -> list[dict[str, Any]]:
    if isinstance(segments, list):
        output: list[dict[str, Any]] = []
        for item in segments:
            if isinstance(item, dict):
                output.append(item)
            else:
                output.append(
                    {
                        "text": str(getattr(item, "text", "")),
                        "start": float(getattr(item, "start", 0.0)),
                        "duration": float(getattr(item, "duration", 0.0)),
                    }
                )
        return output
    try:
        return [
            {
                "text": str(getattr(seg, "text", "")),
                "start": float(getattr(seg, "start", 0.0)),
                "duration": float(getattr(seg, "duration", 0.0)),
            }
            for seg in segments
        ]
    except Exception as exc:
        raise ValueError(f"Unsupported segment type: {type(segments).__name__}") from exc


def _api() -> YouTubeTranscriptApi:
    return YouTubeTranscriptApi()


def _compat_list_transcripts(video_id: str) -> object:
    api = _api()
    if hasattr(api, "list"):
        return api.list(video_id)
    if hasattr(YouTubeTranscriptApi, "list_transcripts"):
        return YouTubeTranscriptApi.list_transcripts(video_id)
    raise NoTranscriptFound(f"list_transcripts unavailable for video_id={video_id}")


def _select_transcript(transcripts: object) -> object:
    manual = None
    generated = None
    for transcript in transcripts:
        if getattr(transcript, "is_generated", False):
            if generated is None:
                generated = transcript
        elif manual is None:
            manual = transcript
    chosen = manual or generated
    if chosen is None:
        raise NoTranscriptFound("No transcript tracks available")
    return chosen


def _normalize_transcript_type(transcript: object) -> str:
    if getattr(transcript, "is_generated", False):
        return "auto_generated"
    return "creator_provided"


def _extract_language(transcript: object) -> str:
    language_code = getattr(transcript, "language_code", None) or getattr(transcript, "language", None)
    if isinstance(language_code, str) and language_code.strip():
        return language_code.strip()
    return "unknown"


class YouTubeTranscriptProvider:
    def __init__(
        self,
        *,
        languages: list[str] | None = None,
        max_attempts: int = DEFAULT_MAX_ATTEMPTS,
        backoff_seconds: float = DEFAULT_BACKOFF_SECONDS,
    ) -> None:
        self.languages = list(languages or DEFAULT_LANGUAGES)
        self.max_attempts = max(1, int(max_attempts))
        self.backoff_seconds = float(backoff_seconds)

    def _fetch_attempt(self, video_id: str) -> dict[str, Any]:
        api = _api()
        try:
            fetcher = getattr(api, "fetch", None)
            if callable(fetcher):
                segments = fetcher(video_id, languages=self.languages)
            else:
                segments = YouTubeTranscriptApi.get_transcript(video_id, languages=self.languages)  # type: ignore[attr-defined]
            return {
                "video_id": video_id,
                "language": self.languages[0] if self.languages else "en",
                "transcript_type": "auto_generated",
                "segments": _segments_to_dicts(segments),
                "provider": "youtube_transcript_api",
                "acquisition_method": "youtube_transcript_api.fetch",
                "source_url": YOUTUBE_URL.format(video_id=video_id),
                "retrieved_at": _utc_now_iso(),
            }
        except NoTranscriptFound:
            try:
                transcripts = _compat_list_transcripts(video_id)
                chosen = _select_transcript(transcripts)
                transcript_type = _normalize_transcript_type(chosen)
                language = _extract_language(chosen)
                try:
                    translated = chosen.translate("en")
                    return {
                        "video_id": video_id,
                        "language": "en",
                        "transcript_type": f"{transcript_type}_translated",
                        "segments": _segments_to_dicts(translated.fetch()),
                        "provider": "youtube_transcript_api",
                        "acquisition_method": "youtube_transcript_api.translate.fetch",
                        "source_url": YOUTUBE_URL.format(video_id=video_id),
                        "retrieved_at": _utc_now_iso(),
                    }
                except Exception:
                    return {
                        "video_id": video_id,
                        "language": language,
                        "transcript_type": transcript_type,
                        "segments": _segments_to_dicts(chosen.fetch()),
                        "provider": "youtube_transcript_api",
                        "acquisition_method": "youtube_transcript_api.fetch",
                        "source_url": YOUTUBE_URL.format(video_id=video_id),
                        "retrieved_at": _utc_now_iso(),
                    }
            except NoTranscriptFound as exc:
                raise TranscriptNotFound(str(exc)) from exc
            except (CouldNotRetrieveTranscript, YouTubeRequestFailed, RequestBlocked, IpBlocked) as exc:
                raise TranscriptTransportError(str(exc)) from exc
            except (VideoUnavailable, VideoUnplayable, InvalidVideoId) as exc:
                raise TranscriptNotFound(str(exc)) from exc
            except TranscriptsDisabled as exc:
                raise TranscriptDisabled(str(exc)) from exc
            except YouTubeTranscriptApiException as exc:
                raise TranscriptProviderError(str(exc)) from exc
        except TranscriptsDisabled as exc:
            raise TranscriptDisabled(str(exc)) from exc
        except (VideoUnavailable, VideoUnplayable, InvalidVideoId) as exc:
            raise TranscriptNotFound(str(exc)) from exc
        except (CouldNotRetrieveTranscript, YouTubeRequestFailed, RequestBlocked, IpBlocked) as exc:
            raise TranscriptTransportError(str(exc)) from exc
        except YouTubeTranscriptApiException as exc:
            raise TranscriptProviderError(str(exc)) from exc

    def fetch_transcript(self, video_id: str, *, request_params: dict[str, Any] | None = None) -> dict[str, Any]:
        if not isinstance(video_id, str) or not video_id.strip():
            raise TranscriptProviderError("video_id must be a non-empty string")
        if not VIDEO_ID_PATTERN.match(video_id.strip()):
            raise TranscriptProviderError(f"Invalid video_id format: {video_id}")
        if request_params and isinstance(request_params.get("languages"), list):
            languages = [str(item) for item in request_params["languages"] if isinstance(item, (str, bytes))]
        else:
            languages = list(self.languages)

        last_error: Exception | None = None
        for attempt in range(1, self.max_attempts + 1):
            try:
                provider = YouTubeTranscriptProvider(languages=languages, max_attempts=1, backoff_seconds=self.backoff_seconds)
                return provider._fetch_attempt(video_id.strip())
            except TranscriptTransportError as exc:
                last_error = exc
                if attempt < self.max_attempts:
                    time.sleep(self.backoff_seconds * attempt)
                    continue
                raise
        assert last_error is not None
        raise last_error


def normalize_transcript_payload(
    payload: dict[str, Any],
    *,
    metadata: dict[str, Any] | None = None,
    fetched_at: str | None = None,
) -> YouTubeTranscript:
    if not isinstance(payload, dict):
        raise TranscriptProviderError("transcript payload must be a JSON object")
    segments = payload.get("segments", [])
    if not isinstance(segments, list):
        raise TranscriptProviderError("transcript payload must contain a list of segments")

    meta = metadata or {}
    video_id = str(payload.get("video_id", meta.get("video_id", ""))).strip()
    title = str(meta.get("title", payload.get("title", ""))).strip()
    channel = str(meta.get("channel", payload.get("channel", ""))).strip()
    channel_title = str(meta.get("channel_title", channel)).strip()
    channel_id = str(meta.get("channel_id", payload.get("channel_id", ""))).strip()
    published_at = str(meta.get("published_at", payload.get("published_at", ""))).strip()
    canonical_url = str(meta.get("canonical_url", payload.get("url", YOUTUBE_URL.format(video_id=video_id)))).strip()
    url = str(payload.get("url", canonical_url)).strip()
    source_url = str(meta.get("source_url", payload.get("source_url", canonical_url))).strip()
    language = str(payload.get("language", "en")).strip() or "en"
    transcript_type = str(payload.get("transcript_type", "unknown")).strip() or "unknown"
    normalized_segments: list[YouTubeTranscriptSegment] = []
    for index, item in enumerate(segments):
        if not isinstance(item, dict):
            raise TranscriptProviderError("transcript segments must be JSON objects")
        text = str(item.get("text", "")).strip()
        start_seconds = float(item.get("start", item.get("start_seconds", 0.0)))
        duration_seconds = float(item.get("duration", item.get("duration_seconds", 0.0)))
        end_seconds = float(item.get("end_seconds", start_seconds + duration_seconds))
        if end_seconds < start_seconds:
            end_seconds = start_seconds + duration_seconds
        normalized_segments.append(
            YouTubeTranscriptSegment(
                index=index,
                text=text,
                start_seconds=round(start_seconds, 3),
                end_seconds=round(end_seconds, 3),
                duration_seconds=round(duration_seconds, 3),
            )
        )

    fetched_at = fetched_at or str(payload.get("retrieved_at", payload.get("fetched_at", _utc_now_iso())))
    return YouTubeTranscript(
        video_id=video_id,
        title=title,
        channel=channel,
        channel_title=channel_title,
        channel_id=channel_id,
        published_at=published_at,
        canonical_url=canonical_url,
        url=url or canonical_url,
        source_url=source_url,
        language=language,
        transcript_type=transcript_type,
        fetched_at=fetched_at,
        provider=str(payload.get("provider", "youtube_transcript_api")),
        acquisition_method=str(payload.get("acquisition_method", "youtube_transcript_api.fetch")),
        segments=normalized_segments,
    )


def locate_transcript_root(video_id: str) -> Path | None:
    env_root = os.getenv(TEST_FIXTURE_ENV, "").strip()
    candidate_roots = []
    if env_root:
        candidate_roots.append(Path(env_root))
    candidate_roots.append(DATA_ROOT)
    candidate_roots.append(TEST_FIXTURE_ROOT)
    for root in candidate_roots:
        normalized_path = root / video_id / "normalized.json"
        if normalized_path.exists():
            return root
    return None


def load_normalized_transcript_artifact(video_id: str) -> dict[str, Any]:
    root = locate_transcript_root(video_id)
    if root is None:
        raise TranscriptNotFound(video_id)
    path = root / video_id / "normalized.json"
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise TranscriptProviderError(f"Invalid transcript artifact at {path}")
    return payload
