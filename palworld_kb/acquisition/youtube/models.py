from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Any


@dataclass(frozen=True)
class YouTubeMetadata:
    video_id: str
    title: str
    channel: str
    channel_title: str
    channel_id: str
    published_at: str
    duration_iso8601: str
    duration_seconds: int | None
    description: str
    canonical_url: str
    source_url: str
    thumbnails: list[dict[str, Any]] = field(default_factory=list)
    statistics: dict[str, Any] = field(default_factory=dict)
    fetched_at: str = ""
    provider: str = "youtube_data_api"
    acquisition_method: str = "youtube_v3.videos.list"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class YouTubeTranscriptSegment:
    index: int
    text: str
    start_seconds: float
    end_seconds: float
    duration_seconds: float

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class YouTubeTranscript:
    video_id: str
    title: str
    channel: str
    channel_title: str
    channel_id: str
    published_at: str
    canonical_url: str
    url: str
    source_url: str
    language: str
    transcript_type: str
    fetched_at: str
    provider: str = "youtube_transcript_api"
    acquisition_method: str = "youtube_transcript_api.fetch"
    segments: list[YouTubeTranscriptSegment] = field(default_factory=list)

    @property
    def segment_count(self) -> int:
        return len(self.segments)

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["segment_count"] = self.segment_count
        return data


@dataclass(frozen=True)
class YouTubeProvenance:
    video_id: str
    source_url: str
    retrieval_timestamp: str
    provider: str
    acquisition_method: str
    metadata_status: str
    transcript_status: str
    metadata_sha256: str = ""
    transcript_sha256: str = ""
    normalized_sha256: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class YouTubeArtifactBundle:
    video_id: str
    output_dir: str
    metadata: YouTubeMetadata | None
    transcript: YouTubeTranscript | None
    provenance: YouTubeProvenance
    metadata_path: str = ""
    metadata_raw_path: str = ""
    transcript_raw_path: str = ""
    transcript_normalized_path: str = ""
    provenance_path: str = ""
    summary_path: str = ""
    status: str = "ok"
    metadata_status: str = "ok"
    transcript_status: str = "ok"

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        if self.metadata is not None:
            data["metadata"] = self.metadata.to_dict()
        if self.transcript is not None:
            data["transcript"] = self.transcript.to_dict()
        data["provenance"] = self.provenance.to_dict()
        return data
