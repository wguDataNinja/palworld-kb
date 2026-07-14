from palworld_kb.acquisition.youtube.errors import TranscriptNotFound as YouTubeTranscriptNotFound
from palworld_kb.acquisition.youtube.transcripts import load_normalized_transcript_artifact
from palworld_kb.paths import VIDEO_ID_PATTERN
from palworld_kb.errors import TranscriptNotFound, InvalidInput


MAX_SEGMENTS_PER_REQUEST = 100
MAX_RANGE_SECONDS = 600.0


def load_transcript(video_id):
    if not VIDEO_ID_PATTERN.match(video_id):
        raise InvalidInput(f"Invalid video_id format: {video_id}")
    try:
        data = load_normalized_transcript_artifact(video_id)
    except YouTubeTranscriptNotFound as exc:
        raise TranscriptNotFound(video_id) from exc
    segments = data.get("segments", [])
    if not isinstance(segments, list):
        raise InvalidInput(f"Invalid transcript structure for {video_id}")
    return data


def validate_range(start_seconds, end_seconds):
    if not isinstance(start_seconds, (int, float)) or start_seconds < 0:
        raise InvalidInput("start_seconds must be a non-negative number")
    if not isinstance(end_seconds, (int, float)) or end_seconds < 0:
        raise InvalidInput("end_seconds must be a non-negative number")
    if end_seconds < start_seconds:
        raise InvalidInput("end_seconds must be >= start_seconds")
    if end_seconds - start_seconds > MAX_RANGE_SECONDS:
        raise InvalidInput(
            f"Time range exceeds maximum of {MAX_RANGE_SECONDS} seconds"
        )


def get_segments(video_id, start_seconds, end_seconds):
    validate_range(start_seconds, end_seconds)
    data = load_transcript(video_id)
    all_segments = data.get("segments", [])
    selected = []
    for seg in all_segments:
        s = seg.get("start_seconds", 0)
        e = seg.get("end_seconds", 0)
        if s < end_seconds and e > start_seconds:
            selected.append(seg)
    if len(selected) > MAX_SEGMENTS_PER_REQUEST:
        selected = selected[:MAX_SEGMENTS_PER_REQUEST]
    return {
        "source_id": data.get("source_id", f"transcript:{video_id}"),
        "video_id": video_id,
        "start_seconds": start_seconds,
        "end_seconds": end_seconds,
        "segments": selected,
        "segment_count": len(selected),
        "total_available": len(all_segments),
        "title": data.get("title", ""),
        "channel": data.get("channel", ""),
        "language": data.get("language", "en"),
        "transcript_type": data.get("transcript_type", "auto_generated"),
        "url": data.get("url", f"https://www.youtube.com/watch?v={video_id}"),
        "timestamped_url": f"https://www.youtube.com/watch?v={video_id}&t={int(start_seconds)}s",
    }
