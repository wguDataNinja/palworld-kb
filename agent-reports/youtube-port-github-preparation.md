# YouTube Acquisition Port + GitHub Readiness

## Summary

`palworld-kb` now owns a repo-local YouTube acquisition subsystem. The port covers metadata lookup, transcript retrieval, timestamp preservation, transcript segmentation, raw-response normalization, provenance generation, retry/failure handling, and deterministic output artifacts.

The implementation is intentionally self-contained. It does not depend at runtime on a sibling `yt-video-analysis` checkout.

## Relationship To STS Workbench

`sts-workbench` is the contract and evidence surface.

- STS owns the read-only CLI contracts, validation expectations, and evidence-assembly workflow.
- `palworld-kb` owns the knowledge base, source acquisition, canonical transcript artifacts, and provenance-bearing source records.
- The YouTube acquisition port belongs in `palworld-kb`, not in STS, because it is part of the KB's source-ingestion boundary.

That division matches the current repo documentation in the STS workbench: STS should not become the knowledge store, and KB source acquisition should stay in `palworld-kb`.

## Ported Surface

Implemented under `palworld_kb/acquisition/youtube/`:

- `client.py`
- `metadata.py`
- `transcripts.py`
- `models.py`
- `errors.py`

Also added:

- `palworld-kb youtube health`
- `palworld-kb youtube metadata <video-id>`
- `palworld-kb youtube transcript <video-id>`
- `palworld-kb youtube fetch <video-id>`
- `.env.example`
- `.gitignore` exclusions for local secrets and transcript dumps
- `tests/fixtures/youtube/transcripts/` compact sanitized fixtures
- `scripts/sources/youtube/validate_transcript.py` compatibility update

## Credentials

Credentials remain local-only.

- Committed: `.env.example`
- Not committed: `.env`, `.env.local`, `credentials.json`, `tokens.json`, `client_secret*.json`
- Supported env vars: `YOUTUBE_API_KEY`, `YT_API_KEY`, `YT_API_CONFIG_PATH`

During validation, a local config file referenced through `YT_API_CONFIG_PATH` was used only as a credential source. Nothing from that file was copied into Git.

## Validation Performed

Repository setup:

- `uv sync`

Repository-local readiness:

- `YT_API_CONFIG_PATH=/path/to/local/api_config.yaml uv run palworld-kb youtube health`

End-to-end acquisition:

- `YT_API_CONFIG_PATH=/path/to/local/api_config.yaml uv run palworld-kb youtube fetch lbdRYOk37hc --output-dir /tmp/palworld-youtube-check-2`

Artifact validation:

- `uv run python scripts/sources/youtube/validate_transcript.py lbdRYOk37hc --data-dir /tmp/palworld-youtube-check-2`

Regression checks:

- `uv run python -m pytest tests/acquisition/youtube -q`
- `uv run python -m pytest tests/test_transcripts.py tests/test_cli.py tests/test_evidence_integrity.py tests/test_security.py -q`
- `uv run python scripts/validate.py`

## Results

- Metadata fetch succeeded.
- Transcript fetch succeeded.
- Timestamps were preserved in the normalized transcript artifact.
- Provenance artifact was generated.
- The transcript validator passed on the freshly fetched artifact.
- Existing transcript, CLI, evidence, and security tests passed.

## Readiness Assessment

The repository is ready for GitHub publication from the YouTube-acquisition standpoint.

Confirmed properties:

- Fresh clone can install dependencies with `uv sync`.
- `uv run palworld-kb youtube health` reports readiness when local credentials are configured.
- `uv run palworld-kb youtube fetch <video-id>` produces canonical transcript and provenance artifacts.
- Transcript artifacts are deterministic enough for fixture-backed tests.
- The repo does not need a sibling checkout at runtime.

## Remaining Work

- Continue sourcing and validating additional videos as KB coverage expands.
- Keep local credentials out of Git.
- Promote fetched transcript evidence into canonical KB records only after source review.
