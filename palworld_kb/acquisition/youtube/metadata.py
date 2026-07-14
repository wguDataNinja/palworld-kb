from __future__ import annotations

import json
import os
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import requests
import yaml

from palworld_kb.acquisition.youtube.errors import (
    MetadataNotFound,
    MetadataProviderError,
    MetadataTransportError,
    MissingCredentialsError,
)
from palworld_kb.acquisition.youtube.models import YouTubeMetadata
from palworld_kb.paths import VIDEO_ID_PATTERN


DEFAULT_API_CONFIG_PATH = Path("config") / "api_config.yaml"
DEFAULT_API_BASE_URL = "https://www.googleapis.com/youtube/v3"
DEFAULT_TIMEOUT_SECONDS = 20.0
DEFAULT_MAX_ATTEMPTS = 3
DEFAULT_BACKOFF_SECONDS = 0.5
YOUTUBE_VIDEO_URL = "https://www.youtube.com/watch?v={video_id}"


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _read_api_key_from_config(path: Path) -> str:
    if not path.exists():
        return ""
    try:
        payload = yaml.safe_load(path.read_text(encoding="utf-8"))
    except Exception:
        return ""
    if not isinstance(payload, dict):
        return ""
    for key_name in ("YOUTUBE_API_KEY", "YT_API_KEY"):
        value = payload.get(key_name)
        if isinstance(value, str) and value.strip():
            return value.strip()
    return ""


def load_api_key(explicit_api_key: str | None = None) -> str:
    if explicit_api_key is not None:
        return explicit_api_key.strip()

    env_value = (os.getenv("YOUTUBE_API_KEY", "") or os.getenv("YT_API_KEY", "")).strip()
    if env_value:
        return env_value

    configured_path = os.getenv("YT_API_CONFIG_PATH", "").strip()
    if configured_path:
        key = _read_api_key_from_config(Path(configured_path))
        if key:
            return key

    return _read_api_key_from_config(DEFAULT_API_CONFIG_PATH)


def _redact_api_key(value: str) -> str:
    return re.sub(r"([?&]key=)[^&\s]+", r"\1***", value)


def _parse_iso8601_duration(duration: str | None) -> int | None:
    if not duration:
        return None
    pattern = re.compile(
        r"^P(?:(?P<days>\d+)D)?"
        r"(?:T(?:(?P<hours>\d+)H)?(?:(?P<minutes>\d+)M)?(?:(?P<seconds>\d+(?:\.\d+)?)S)?)?$"
    )
    match = pattern.match(duration)
    if not match:
        return None
    days = int(match.group("days") or 0)
    hours = int(match.group("hours") or 0)
    minutes = int(match.group("minutes") or 0)
    seconds = float(match.group("seconds") or 0)
    total = days * 86400 + hours * 3600 + minutes * 60 + seconds
    return int(round(total))


def _normalize_thumbnails(thumbnails: dict[str, Any]) -> list[dict[str, Any]]:
    if not isinstance(thumbnails, dict):
        return []
    preferred_order = ("maxres", "standard", "high", "medium", "default")
    normalized: list[dict[str, Any]] = []
    seen: set[str] = set()
    for quality in preferred_order:
        payload = thumbnails.get(quality)
        if isinstance(payload, dict) and isinstance(payload.get("url"), str):
            normalized.append(
                {
                    "quality": quality,
                    "url": payload.get("url", ""),
                    "width": payload.get("width"),
                    "height": payload.get("height"),
                }
            )
            seen.add(quality)
    for quality in sorted(k for k in thumbnails.keys() if k not in seen):
        payload = thumbnails.get(quality)
        if isinstance(payload, dict) and isinstance(payload.get("url"), str):
            normalized.append(
                {
                    "quality": quality,
                    "url": payload.get("url", ""),
                    "width": payload.get("width"),
                    "height": payload.get("height"),
                }
            )
    return normalized


def normalize_metadata_payload(
    payload: dict[str, Any],
    *,
    fetched_at: str | None = None,
) -> YouTubeMetadata:
    if not isinstance(payload, dict):
        raise MetadataProviderError("metadata payload must be a JSON object")
    items = payload.get("items")
    if not isinstance(items, list) or not items:
        raise MetadataNotFound("YouTube metadata payload did not contain any items")

    item = items[0]
    if not isinstance(item, dict):
        raise MetadataProviderError("YouTube metadata item must be a JSON object")

    snippet = item.get("snippet", {})
    content_details = item.get("contentDetails", {})
    statistics = item.get("statistics", {})
    status = item.get("status", {})

    if not isinstance(snippet, dict):
        snippet = {}
    if not isinstance(content_details, dict):
        content_details = {}
    if not isinstance(statistics, dict):
        statistics = {}
    if not isinstance(status, dict):
        status = {}

    video_id = str(item.get("id", "")).strip()
    canonical_url = YOUTUBE_VIDEO_URL.format(video_id=video_id)
    channel_title = str(snippet.get("channelTitle", "")).strip()
    channel_id = str(snippet.get("channelId", "")).strip()
    duration_iso8601 = str(content_details.get("duration", "")).strip()
    duration_seconds = _parse_iso8601_duration(duration_iso8601)
    published_at = str(snippet.get("publishedAt", "")).strip()
    title = str(snippet.get("title", "")).strip()
    description = str(snippet.get("description", "")).strip()
    thumbnails = _normalize_thumbnails(snippet.get("thumbnails", {}))
    source_url = canonical_url

    return YouTubeMetadata(
        video_id=video_id,
        title=title,
        channel=channel_title,
        channel_title=channel_title,
        channel_id=channel_id,
        published_at=published_at,
        duration_iso8601=duration_iso8601,
        duration_seconds=duration_seconds,
        description=description,
        canonical_url=canonical_url,
        source_url=source_url,
        thumbnails=thumbnails,
        statistics=statistics,
        fetched_at=fetched_at or _utc_now_iso(),
    )


class YouTubeMetadataProvider:
    def __init__(
        self,
        *,
        api_key: str | None = None,
        base_url: str = DEFAULT_API_BASE_URL,
        timeout_s: float = DEFAULT_TIMEOUT_SECONDS,
        max_attempts: int = DEFAULT_MAX_ATTEMPTS,
        backoff_seconds: float = DEFAULT_BACKOFF_SECONDS,
    ) -> None:
        self.api_key = load_api_key(api_key)
        self.base_url = base_url.rstrip("/")
        self.timeout_s = timeout_s
        self.max_attempts = max(1, int(max_attempts))
        self.backoff_seconds = float(backoff_seconds)
        self._session = requests.Session()

    def has_credentials(self) -> bool:
        return bool(self.api_key)

    def _require_api_key(self) -> str:
        if not self.api_key:
            raise MissingCredentialsError(
                "YouTube API key is required. Set YOUTUBE_API_KEY (or YT_API_KEY) in the local environment."
            )
        return self.api_key

    def _request_json(self, url: str, params: dict[str, Any]) -> dict[str, Any]:
        api_key = self._require_api_key()
        request_params = dict(params)
        request_params["key"] = api_key

        last_error: Exception | None = None
        for attempt in range(1, self.max_attempts + 1):
            try:
                response = self._session.get(url, params=request_params, timeout=self.timeout_s)
            except requests.RequestException as exc:
                last_error = exc
                if attempt < self.max_attempts:
                    time.sleep(self.backoff_seconds * attempt)
                    continue
                raise MetadataTransportError(_redact_api_key(str(exc))) from exc

            if 200 <= response.status_code < 300:
                try:
                    payload = response.json()
                except ValueError as exc:
                    raise MetadataProviderError("YouTube Data API returned invalid JSON") from exc
                if not isinstance(payload, dict):
                    raise MetadataProviderError("YouTube Data API response must be a JSON object")
                return payload

            message = response.text.strip()[:240]
            if response.status_code in {429, 500, 502, 503, 504}:
                last_error = MetadataTransportError(
                    f"YouTube Data API temporary failure: HTTP {response.status_code}: {message}"
                )
                if attempt < self.max_attempts:
                    time.sleep(self.backoff_seconds * attempt)
                    continue
                raise last_error

            raise MetadataProviderError(f"YouTube Data API HTTP {response.status_code}: {message}")

        assert last_error is not None
        raise MetadataTransportError(_redact_api_key(str(last_error))) from last_error

    def fetch_video_metadata(self, video_id: str, *, request_params: dict[str, Any] | None = None) -> dict[str, Any]:
        if not isinstance(video_id, str) or not video_id.strip():
            raise MetadataProviderError("video_id must be a non-empty string")
        if not VIDEO_ID_PATTERN.match(video_id.strip()):
            raise MetadataProviderError(f"Invalid video_id format: {video_id}")
        params = dict(request_params or {})
        params.setdefault("part", "snippet,contentDetails,statistics")
        params["id"] = video_id.strip()
        return self._request_json(f"{self.base_url}/videos", params)

    def fetch_video_metadata_batch(
        self, video_ids: list[str], *, request_params: dict[str, Any] | None = None
    ) -> dict[str, dict[str, Any]]:
        if not video_ids:
            return {}
        results: dict[str, dict[str, Any]] = {}
        for batch_start in range(0, len(video_ids), 50):
            batch = [video_id.strip() for video_id in video_ids[batch_start : batch_start + 50]]
            params = dict(request_params or {})
            params.setdefault("part", "snippet,contentDetails,statistics")
            params["id"] = ",".join(batch)
            payload = self._request_json(f"{self.base_url}/videos", params)
            items = payload.get("items")
            if isinstance(items, list):
                for item in items:
                    if isinstance(item, dict):
                        vid = item.get("id")
                        if isinstance(vid, str):
                            results[vid] = payload
        return results
