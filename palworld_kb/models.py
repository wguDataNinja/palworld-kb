from dataclasses import dataclass, field
from typing import Optional


@dataclass
class EntityIndexEntry:
    id: str
    title: str
    aliases: list[str]
    entity_type: str
    elements: list[str] = field(default_factory=list)
    paldeck_number: Optional[str] = None
    game_version: str = "unknown"
    status: str = "needs-verification"
    confidence: str = "unverified"
    record_depth: int = 1
    path: Optional[str] = None
    tags: list[str] = field(default_factory=list)
    source_ids: list[str] = field(default_factory=list)


@dataclass
class EntityRecord:
    id: str
    title: str
    aliases: list[str]
    entity_type: str
    record_type: str
    game_version: str
    status: str
    confidence: str
    record_depth: int
    last_reviewed: str
    elements: list[str] = field(default_factory=list)
    source_ids: list[str] = field(default_factory=list)
    sections: list[dict] = field(default_factory=list)


@dataclass
class Section:
    heading: str
    kind: str
    body_text: str
    source_ids: list[str] = field(default_factory=list)
    confidence: str = "unverified"
    claim_status: str = "active"
    verification_method: list[str] = field(default_factory=list)
    game_version: Optional[str] = None


@dataclass
class PublisherRecord:
    id: str
    title: str
    url: str
    publisher_type: str
    confidence: str
    last_reviewed: str


@dataclass
class DocumentRecord:
    id: str
    publisher_id: str
    title: str
    url: str
    source_type: str
    summary: str
    published_date: Optional[str] = None
    ingestion_date: Optional[str] = None
    game_version: Optional[str] = None
    topics: list[str] = field(default_factory=list)
    relevant_sections: list[str] = field(default_factory=list)
    contradictions_or_concerns: str = ""
    kb_files: list[str] = field(default_factory=list)


@dataclass
class TranscriptSegment:
    start_seconds: float
    end_seconds: float
    text: str


@dataclass
class Transcript:
    video_id: str
    title: str
    channel: str
    url: str
    language: str
    transcript_type: str
    segments: list[TranscriptSegment]
    segment_count: int
