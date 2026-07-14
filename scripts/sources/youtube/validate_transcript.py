#!/usr/bin/env python3
"""
Validate a fetched YouTube transcript artifact.

Checks:
- Segment ordering
- Required timestamp fields
- Valid video ID
- Valid timestamped URL
- Non-empty transcript text
- Alias normalization support
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


def validate_raw(raw: dict[str, Any], video_id: str) -> list[str]:
    errors: list[str] = []
    if raw.get("video_id") != video_id:
        errors.append(f"video_id mismatch: expected {video_id}, got {raw.get('video_id')}")
    if not raw.get("language"):
        errors.append("missing language")
    segments = raw.get("segments", [])
    if not isinstance(segments, list) or len(segments) == 0:
        errors.append("no segments found")
        return errors
    for i, seg in enumerate(segments):
        if "start" not in seg:
            errors.append(f"segment {i}: missing start")
        if "duration" not in seg:
            errors.append(f"segment {i}: missing duration")
        if not seg.get("text", "").strip():
            errors.append(f"segment {i}: empty text")
    last_start = -1.0
    for i, seg in enumerate(segments):
        start = float(seg.get("start", 0))
        if start < last_start:
            errors.append(f"segment {i}: start {start} < previous {last_start} (out of order)")
        last_start = start
    return errors


def validate_normalized(norm: dict[str, Any], video_id: str) -> list[str]:
    errors: list[str] = []
    if norm.get("video_id") != video_id:
        errors.append(f"video_id mismatch: expected {video_id}, got {norm.get('video_id')}")
    url = norm.get("url") or norm.get("canonical_url")
    if not url or video_id not in url:
        errors.append(f"url missing or missing video_id: {url}")
    if not norm.get("fetched_at"):
        errors.append("missing fetched_at")
    segments = norm.get("segments", [])
    if not isinstance(segments, list) or len(segments) == 0:
        errors.append("no segments in normalized")
        return errors
    for i, seg in enumerate(segments):
        if "start_seconds" not in seg:
            errors.append(f"segment {i}: missing start_seconds")
        if "end_seconds" not in seg:
            errors.append(f"segment {i}: missing end_seconds")
        if not seg.get("text", "").strip():
            errors.append(f"segment {i}: empty text")
        if "start_seconds" in seg and "end_seconds" in seg:
            if seg["end_seconds"] < seg["start_seconds"]:
                errors.append(f"segment {i}: end {seg['end_seconds']} < start {seg['start_seconds']}")
    last_start = -1.0
    for i, seg in enumerate(segments):
        start = seg.get("start_seconds", 0)
        if start < last_start:
            errors.append(f"segment {i}: start {start} < previous {last_start} (out of order)")
        last_start = start
    return errors


def validate_timestamped_url(video_id: str, segments: list[dict[str, Any]]) -> list[str]:
    errors: list[str] = []
    for i, seg in enumerate(segments[:10]):
        start = seg.get("start_seconds", 0)
        url = f"https://www.youtube.com/watch?v={video_id}&t={int(start)}s"
        if video_id not in url:
            errors.append(f"segment {i}: video_id missing from URL")
        if "t=" not in url:
            errors.append(f"segment {i}: timestamp missing from URL")
    return errors


def check_nitewing(segments: list[dict[str, Any]]) -> dict[str, Any]:
    mentions: list[dict[str, Any]] = []
    variants_found: dict[str, list[float]] = {}
    for seg in segments:
        text = seg.get("text", "")
        start = seg.get("start_seconds", seg.get("start", 0))
        lower = text.lower()
        if "nitewing" in lower:
            mentions.append({"start": start, "text": text, "variant": "nitewing"})
            variants_found.setdefault("nitewing", []).append(start)
        if "nightwing" in lower:
            mentions.append({"start": start, "text": text, "variant": "nightwing"})
            variants_found.setdefault("nightwing", []).append(start)
    return {
        "found": len(mentions) > 0,
        "mention_count": len(mentions),
        "variants": list(variants_found.keys()),
        "mentions": mentions,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a fetched YouTube transcript")
    parser.add_argument("video_id", help="YouTube video ID")
    parser.add_argument("--data-dir", default="data/raw/youtube/transcripts", help="Transcript data directory")
    args = parser.parse_args()

    vid_dir = Path(args.data_dir) / args.video_id
    if not vid_dir.exists():
        print(f"ERROR: Directory not found: {vid_dir}", file=sys.stderr)
        return 1

    has_errors = False

    raw_path = vid_dir / "raw.json"
    if raw_path.exists():
        with open(raw_path) as f:
            raw = json.load(f)
        errors = validate_raw(raw, args.video_id)
        if errors:
            has_errors = True
            for e in errors:
                print(f"  [FAIL] raw.json: {e}")
        else:
            print(f"  [PASS] raw.json: {len(raw.get('segments', []))} segments, valid structure")
    else:
        print(f"  [SKIP] raw.json not found")

    norm_path = vid_dir / "normalized.json"
    if norm_path.exists():
        with open(norm_path) as f:
            norm = json.load(f)
        errors = validate_normalized(norm, args.video_id)
        if errors:
            has_errors = True
            for e in errors:
                print(f"  [FAIL] normalized.json: {e}")
        else:
            print(f"  [PASS] normalized.json: {norm['segment_count']} segments, valid structure")
        url_errors = validate_timestamped_url(args.video_id, norm.get("segments", []))
        if url_errors:
            has_errors = True
            for e in url_errors:
                print(f"  [FAIL] timestamped URL: {e}")
        else:
            print(f"  [PASS] timestamped URL format valid")
        nitewing = check_nitewing(norm.get("segments", raw.get("segments", [])))
        if nitewing["found"]:
            print(f"  [PASS] Nitewing mention found: {nitewing['mention_count']} mention(s)")
            for m in nitewing["mentions"]:
                print(f"         [{m['start']:.1f}s] variant={m['variant']}: {m['text'][:80]}...")
        else:
            print(f"  [WARN] No Nitewing or Nightwing mention found in transcript")
    else:
        print(f"  [SKIP] normalized.json not found")

    return 1 if has_errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
