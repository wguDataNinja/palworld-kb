# YouTube Acquisition Helpers

This directory is kept for compatibility and artifact validation, but the supported acquisition path now lives in `palworld_kb/acquisition/youtube/` and is exposed through the repo-local CLI.

## Preferred commands

```bash
cp .env.example .env
# Populate YOUTUBE_API_KEY or YT_API_CONFIG_PATH in .env
uv sync
uv run palworld-kb youtube health
uv run palworld-kb youtube metadata <VIDEO_ID>
uv run palworld-kb youtube transcript <VIDEO_ID>
uv run palworld-kb youtube fetch <VIDEO_ID>
```

## Artifact layout

```
data/raw/youtube/transcripts/
└── {video_id}/
    ├── metadata_raw.json
    ├── metadata.json
    ├── raw.json
    ├── normalized.json
    ├── provenance.json
    └── _fetch_summary.json
```

## Validation

```bash
uv run python scripts/sources/youtube/validate_transcript.py <VIDEO_ID> --data-dir data/raw/youtube/transcripts
```

## Notes

- Local transcript dumps are ignored by Git.
- Use compact sanitized fixtures under `tests/fixtures/youtube/transcripts/` for tests.
- Do not depend on the sibling `yt-video-analysis` checkout at runtime.
