#!/usr/bin/env python3
"""
Minimal YouTube transcript fetcher for palworld-kb.

Adapted from yt-video-analysis/src/yt_video_analysis/youtube_transcript_api_provider.py

Usage:
    python scripts/sources/youtube/fetch_transcript.py <video_id> [--output-dir <path>]

Output:
    {output_dir}/{video_id}/raw.json       — raw API response (segments with start+duration+text)
    {output_dir}/{video_id}/normalized.json — normalized shape with metadata + timestamped segments
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from youtube_transcript_api import (
    CouldNotRetrieveTranscript,
    InvalidVideoId,
    NoTranscriptFound,
    TranscriptsDisabled,
    VideoUnavailable,
    YouTubeRequestFailed,
    YouTubeTranscriptApi,
)


ROOT = Path(__file__).resolve().parents[3]
DEFAULT_OUTPUT = ROOT / "data" / "raw" / "youtube" / "transcripts"
_DEFAULT_LANGUAGES = ["en", "en-US", "en-GB"]


def _segments_to_dicts(segments: object) -> list[dict[str, Any]]:
    if isinstance(segments, list):
        output: list[dict[str, Any]] = []
        for item in segments:
            if isinstance(item, dict):
                output.append(item)
            else:
                output.append({
                    "text": str(getattr(item, "text", "")),
                    "start": float(getattr(item, "start", 0.0)),
                    "duration": float(getattr(item, "duration", 0.0)),
                })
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


def _get_transcript_type(video_id: str) -> str:
    try:
        api = _api()
        tl = api.list(video_id)
        for t in tl:
            if t.language_code and t.language_code.startswith("en"):
                return "auto_generated" if t.is_generated else "creator_provided"
        return "auto_generated"
    except Exception:
        return "unknown"


def fetch_transcript(video_id: str, languages: list[str] | None = None) -> dict[str, Any]:
    if languages is None:
        languages = list(_DEFAULT_LANGUAGES)
    api = _api()
    transcript_type = _get_transcript_type(video_id)
    try:
        segments = _segments_to_dicts(api.fetch(video_id, languages=languages))
        language = languages[0] if languages else "en"
        return {
            "video_id": video_id,
            "language": language,
            "transcript_type": transcript_type,
            "segments": segments,
        }
    except NoTranscriptFound:
        try:
            tl = api.list(video_id)
            chosen = None
            for t in tl:
                if t.language_code and t.language_code.startswith("en") and not t.is_generated:
                    chosen = t
                    break
            if chosen is None:
                for t in tl:
                    if t.language_code and t.language_code.startswith("en"):
                        chosen = t
                        break
            if chosen is None:
                raise NoTranscriptFound("No English transcript tracks available")
            transcript_type = "auto_generated" if chosen.is_generated else "creator_provided"
            try:
                translated = chosen.translate("en")
                return {
                    "video_id": video_id,
                    "language": "en",
                    "transcript_type": f"{transcript_type}_translated",
                    "segments": _segments_to_dicts(translated.fetch()),
                }
            except Exception:
                return {
                    "video_id": video_id,
                    "language": str(chosen.language_code),
                    "transcript_type": transcript_type,
                    "segments": _segments_to_dicts(chosen.fetch()),
                }
        except NoTranscriptFound as exc:
            raise ValueError(f"No transcript found: {exc}") from exc
        except (CouldNotRetrieveTranscript, YouTubeRequestFailed) as exc:
            raise ValueError(f"Transcript transport error: {exc}") from exc
        except (VideoUnavailable, InvalidVideoId) as exc:
            raise ValueError(f"Video unavailable: {exc}") from exc
        except TranscriptsDisabled as exc:
            raise ValueError(f"Transcripts disabled: {exc}") from exc
    except TranscriptsDisabled as exc:
        raise ValueError(f"Transcripts disabled: {exc}") from exc
    except (VideoUnavailable, InvalidVideoId) as exc:
        raise ValueError(f"Video unavailable: {exc}") from exc
    except (CouldNotRetrieveTranscript, YouTubeRequestFailed) as exc:
        raise ValueError(f"Transcript transport error: {exc}") from exc


def build_normalized(
    video_id: str,
    raw: dict[str, Any],
    title: str = "",
    channel: str = "",
    published_at: str = "",
) -> dict[str, Any]:
    segments = raw.get("segments", [])
    normalized_segments = []
    for seg in segments:
        start = float(seg.get("start", 0))
        duration = float(seg.get("duration", 0))
        text = seg.get("text", "").strip()
        normalized_segments.append({
            "start_seconds": start,
            "end_seconds": round(start + duration, 1),
            "text": text,
        })

    return {
        "video_id": video_id,
        "title": title,
        "channel": channel,
        "url": f"https://www.youtube.com/watch?v={video_id}",
        "published_at": published_at,
        "fetched_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "language": raw.get("language", "en"),
        "transcript_type": raw.get("transcript_type", "unknown"),
        "segment_count": len(normalized_segments),
        "segments": normalized_segments,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Fetch a YouTube transcript for palworld-kb")
    parser.add_argument("video_id", help="YouTube video ID")
    parser.add_argument("--output-dir", default=str(DEFAULT_OUTPUT), help="Output directory")
    parser.add_argument("--title", default="", help="Video title (for normalized output)")
    parser.add_argument("--channel", default="", help="Channel name (for normalized output)")
    parser.add_argument("--published-at", default="", help="Publication date (ISO 8601)")

    args = parser.parse_args()
    video_id = args.video_id
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    vid_dir = out_dir / video_id
    vid_dir.mkdir(parents=True, exist_ok=True)

    try:
        raw = fetch_transcript(video_id)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    except Exception as exc:
        print(f"UNEXPECTED ERROR: {exc}", file=sys.stderr)
        return 1

    raw_path = vid_dir / "raw.json"
    with open(raw_path, "w", encoding="utf-8") as f:
        json.dump(raw, f, ensure_ascii=False, indent=2)
    print(f"Raw transcript -> {raw_path} ({len(raw.get('segments', []))} segments)")

    normalized = build_normalized(
        video_id=video_id,
        raw=raw,
        title=args.title,
        channel=args.channel,
        published_at=args.published_at,
    )
    norm_path = vid_dir / "normalized.json"
    with open(norm_path, "w", encoding="utf-8") as f:
        json.dump(normalized, f, ensure_ascii=False, indent=2)
    print(f"Normalized -> {norm_path} ({normalized['segment_count']} segments)")

    summary = {
        "video_id": video_id,
        "title": args.title or "(unknown)",
        "channel": args.channel or "(unknown)",
        "language": normalized["language"],
        "transcript_type": normalized["transcript_type"],
        "segments": normalized["segment_count"],
        "timestamps_preserved": True,
        "fetch_success": True,
    }
    summary_path = vid_dir / "_fetch_summary.json"
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    print(f"Summary -> {summary_path}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
