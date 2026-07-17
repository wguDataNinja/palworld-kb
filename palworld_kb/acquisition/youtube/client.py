from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from palworld_kb.acquisition.youtube.errors import (
    ArtifactValidationError,
    MissingCredentialsError,
    TranscriptDisabled,
    TranscriptNotFound,
    TranscriptProviderError,
    TranscriptTransportError,
)
from palworld_kb.acquisition.youtube.metadata import (
    YouTubeMetadataProvider,
    load_api_key,
    normalize_metadata_payload,
)
from palworld_kb.acquisition.youtube.models import (
    YouTubeArtifactBundle,
    YouTubeMetadata,
    YouTubeProvenance,
    YouTubeTranscript,
)
from palworld_kb.acquisition.youtube.transcripts import (
    YouTubeTranscriptProvider,
    load_normalized_transcript_artifact,
    normalize_transcript_payload,
)


DEFAULT_OUTPUT_DIR = Path("data") / "raw" / "youtube" / "transcripts"
DEFAULT_RETRY_ATTEMPTS = 3
DEFAULT_RETRY_DELAY_SECONDS = 0.5
YOUTUBE_URL = "https://www.youtube.com/watch?v={video_id}"


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _canonical_json(payload: Any) -> str:
    return json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _sha256(payload: Any) -> str:
    return hashlib.sha256(_canonical_json(payload).encode("utf-8")).hexdigest()


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True), encoding="utf-8")


def _extract_metadata_source_url(normalized: YouTubeMetadata | None, video_id: str) -> str:
    if normalized is not None and normalized.source_url:
        return normalized.source_url
    return YOUTUBE_URL.format(video_id=video_id)


def _build_provenance(
    *,
    video_id: str,
    source_url: str,
    provider: str,
    acquisition_method: str,
    metadata_status: str,
    transcript_status: str,
    metadata_sha256: str = "",
    transcript_sha256: str = "",
    normalized_sha256: str = "",
) -> YouTubeProvenance:
    return YouTubeProvenance(
        video_id=video_id,
        source_url=source_url,
        retrieval_timestamp=_utc_now_iso(),
        provider=provider,
        acquisition_method=acquisition_method,
        metadata_status=metadata_status,
        transcript_status=transcript_status,
        metadata_sha256=metadata_sha256,
        transcript_sha256=transcript_sha256,
        normalized_sha256=normalized_sha256,
    )


@dataclass(frozen=True)
class YouTubeFetchPaths:
    video_dir: Path
    metadata_raw: Path
    metadata_normalized: Path
    transcript_raw: Path
    transcript_normalized: Path
    provenance: Path
    summary: Path


class YouTubeAcquisitionClient:
    def __init__(
        self,
        *,
        metadata_provider: YouTubeMetadataProvider | None = None,
        transcript_provider: YouTubeTranscriptProvider | None = None,
        output_dir: Path | str = DEFAULT_OUTPUT_DIR,
        retry_attempts: int = DEFAULT_RETRY_ATTEMPTS,
        retry_delay_seconds: float = DEFAULT_RETRY_DELAY_SECONDS,
    ) -> None:
        self.metadata_provider = metadata_provider or YouTubeMetadataProvider()
        self.transcript_provider = transcript_provider or YouTubeTranscriptProvider()
        self.output_dir = Path(output_dir)
        self.retry_attempts = max(1, int(retry_attempts))
        self.retry_delay_seconds = float(retry_delay_seconds)

    def health(self) -> dict[str, Any]:
        api_key = load_api_key(None)
        transcript_ready = True
        transcript_error = ""
        try:
            YouTubeTranscriptProvider()
        except Exception as exc:
            transcript_ready = False
            transcript_error = str(exc)
        missing = []
        if not api_key:
            missing.append("YOUTUBE_API_KEY (metadata only)")
        if not transcript_ready:
            missing.append("youtube-transcript-api")
        status = "ok" if transcript_ready else "not_ready"
        return {
            "status": status,
            "metadata_credentials_present": bool(api_key),
            "transcript_provider_ready": transcript_ready,
            "transcript_provider_works_without_key": transcript_ready,
            "missing": missing,
            "transcript_error": transcript_error,
            "output_dir": str(self.output_dir),
        }

    def _paths(self, video_id: str) -> YouTubeFetchPaths:
        video_dir = self.output_dir / video_id
        return YouTubeFetchPaths(
            video_dir=video_dir,
            metadata_raw=video_dir / "metadata_raw.json",
            metadata_normalized=video_dir / "metadata.json",
            transcript_raw=video_dir / "raw.json",
            transcript_normalized=video_dir / "normalized.json",
            provenance=video_dir / "provenance.json",
            summary=video_dir / "_fetch_summary.json",
        )

    def fetch_metadata(self, video_id: str) -> dict[str, Any]:
        payload = self.metadata_provider.fetch_video_metadata(video_id)
        normalized = normalize_metadata_payload(payload)
        return {
            "raw": payload,
            "normalized": normalized,
            "metadata": normalized.to_dict(),
            "retrieved_at": normalized.fetched_at,
        }

    def fetch_transcript(
        self,
        video_id: str,
        *,
        metadata: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        payload = self.transcript_provider.fetch_transcript(video_id)
        normalized = normalize_transcript_payload(payload, metadata=metadata)
        return {
            "raw": payload,
            "normalized": normalized,
            "transcript": normalized.to_dict(),
            "retrieved_at": normalized.fetched_at,
        }

    def fetch_transcript_only(self, video_id: str) -> YouTubeArtifactBundle:
        paths = self._paths(video_id)
        paths.video_dir.mkdir(parents=True, exist_ok=True)

        transcript: YouTubeTranscript | None = None
        transcript_raw: dict[str, Any] | None = None
        transcript_status = "ok"
        try:
            transcript_result = self.fetch_transcript(video_id)
            transcript = transcript_result["normalized"]
            transcript_raw = transcript_result["raw"]
            _write_json(paths.transcript_raw, transcript_raw)
            _write_json(paths.transcript_normalized, transcript.to_dict())
        except TranscriptDisabled as exc:
            transcript_status = f"disabled: {exc}"
        except TranscriptNotFound as exc:
            transcript_status = f"not_found: {exc}"
        except TranscriptProviderError as exc:
            transcript_status = f"error: {exc}"
        except Exception as exc:
            transcript_status = f"error: {exc}"

        source_url = YOUTUBE_URL.format(video_id=video_id)
        provider = "youtube_transcript_api"
        acquisition_method = "youtube_transcript_api.fetch"
        transcript_sha256 = _sha256(transcript_raw) if transcript_raw is not None else ""
        provenance = _build_provenance(
            video_id=video_id,
            source_url=source_url,
            provider=provider,
            acquisition_method=acquisition_method,
            metadata_status="not_attempted",
            transcript_status=transcript_status,
            transcript_sha256=transcript_sha256,
        )
        _write_json(paths.provenance, provenance.to_dict())
        summary = {
            "video_id": video_id,
            "status": "ok" if transcript is not None else "partial",
            "metadata_status": "not_attempted",
            "transcript_status": transcript_status,
            "fetched_at": provenance.retrieval_timestamp,
            "source_url": source_url,
            "transcript_raw_path": str(paths.transcript_raw) if transcript_raw is not None else "",
            "transcript_normalized_path": str(paths.transcript_normalized) if transcript is not None else "",
            "provenance_path": str(paths.provenance),
            "segment_count": transcript.segment_count if transcript is not None else 0,
            "timestamps_preserved": transcript is not None,
        }
        _write_json(paths.summary, summary)

        return YouTubeArtifactBundle(
            video_id=video_id,
            output_dir=str(paths.video_dir),
            metadata=None,
            transcript=transcript,
            provenance=provenance,
            metadata_path="",
            metadata_raw_path="",
            transcript_raw_path=str(paths.transcript_raw) if transcript_raw is not None else "",
            transcript_normalized_path=str(paths.transcript_normalized) if transcript is not None else "",
            provenance_path=str(paths.provenance),
            summary_path=str(paths.summary),
            status=summary["status"],
            metadata_status="not_attempted",
            transcript_status=transcript_status,
        )

    def fetch(
        self,
        video_id: str,
        *,
        metadata_only: bool = False,
    ) -> YouTubeArtifactBundle:
        paths = self._paths(video_id)
        paths.video_dir.mkdir(parents=True, exist_ok=True)

        metadata_result = self.fetch_metadata(video_id)
        metadata = metadata_result["normalized"]
        metadata_raw = metadata_result["raw"]
        _write_json(paths.metadata_raw, metadata_raw)
        _write_json(paths.metadata_normalized, metadata.to_dict())

        transcript: YouTubeTranscript | None = None
        transcript_raw: dict[str, Any] | None = None
        transcript_status = "not_requested" if metadata_only else "ok"
        if not metadata_only:
            try:
                transcript_result = self.fetch_transcript(video_id, metadata=metadata.to_dict())
                transcript = transcript_result["normalized"]
                transcript_raw = transcript_result["raw"]
                _write_json(paths.transcript_raw, transcript_raw)
                _write_json(paths.transcript_normalized, transcript.to_dict())
            except TranscriptDisabled as exc:
                transcript_status = f"disabled: {exc}"
            except TranscriptNotFound as exc:
                transcript_status = f"not_found: {exc}"
            except TranscriptProviderError as exc:
                transcript_status = f"error: {exc}"
            except Exception as exc:
                transcript_status = f"error: {exc}"

        source_url = _extract_metadata_source_url(metadata, video_id)
        provider = "youtube_data_api + youtube_transcript_api" if transcript is not None else "youtube_data_api"
        acquisition_method = "youtube_data_api.videos.list + youtube_transcript_api.fetch"
        metadata_sha256 = _sha256(metadata_raw)
        transcript_sha256 = _sha256(transcript_raw) if transcript_raw is not None else ""
        normalized_sha256 = _sha256(transcript.to_dict() if transcript is not None else metadata.to_dict())
        provenance = _build_provenance(
            video_id=video_id,
            source_url=source_url,
            provider=provider,
            acquisition_method=acquisition_method,
            metadata_status="ok",
            transcript_status=transcript_status,
            metadata_sha256=metadata_sha256,
            transcript_sha256=transcript_sha256,
            normalized_sha256=normalized_sha256,
        )
        _write_json(paths.provenance, provenance.to_dict())
        summary = {
            "video_id": video_id,
            "status": "ok" if transcript is not None or metadata_only else "partial",
            "metadata_status": "ok",
            "transcript_status": transcript_status,
            "fetched_at": provenance.retrieval_timestamp,
            "retrieved_at": provenance.retrieval_timestamp,
            "source_url": source_url,
            "metadata_path": str(paths.metadata_normalized),
            "metadata_raw_path": str(paths.metadata_raw),
            "transcript_raw_path": str(paths.transcript_raw) if transcript_raw is not None else "",
            "transcript_normalized_path": str(paths.transcript_normalized) if transcript is not None else "",
            "provenance_path": str(paths.provenance),
            "segment_count": transcript.segment_count if transcript is not None else 0,
            "timestamps_preserved": transcript is not None,
            "canonical_url": metadata.canonical_url,
        }
        _write_json(paths.summary, summary)

        return YouTubeArtifactBundle(
            video_id=video_id,
            output_dir=str(paths.video_dir),
            metadata=metadata,
            transcript=transcript,
            provenance=provenance,
            metadata_path=str(paths.metadata_normalized),
            metadata_raw_path=str(paths.metadata_raw),
            transcript_raw_path=str(paths.transcript_raw) if transcript_raw is not None else "",
            transcript_normalized_path=str(paths.transcript_normalized) if transcript is not None else "",
            provenance_path=str(paths.provenance),
            summary_path=str(paths.summary),
            status=summary["status"],
            metadata_status="ok",
            transcript_status=transcript_status,
        )


def health_check(*, output_dir: Path | str | None = None) -> dict[str, Any]:
    client = YouTubeAcquisitionClient(output_dir=output_dir or DEFAULT_OUTPUT_DIR)
    return client.health()


def fetch_youtube_bundle(
    video_id: str,
    *,
    output_dir: Path | str | None = None,
    metadata_only: bool = False,
) -> YouTubeArtifactBundle:
    client = YouTubeAcquisitionClient(output_dir=output_dir or DEFAULT_OUTPUT_DIR)
    return client.fetch(video_id, metadata_only=metadata_only)
