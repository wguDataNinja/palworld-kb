import argparse
import json
import os
import sys
import traceback

from palworld_kb import CLI_CONTRACT_VERSION
from palworld_kb.acquisition.youtube.client import YouTubeAcquisitionClient
from palworld_kb.acquisition.youtube.errors import YouTubeAcquisitionError
from palworld_kb.contracts import load_cli_schema, validate_request_schema, validate_response_schema
from palworld_kb.errors import (
    CLIError, InternalError, MalformedJSON, RequestTooLarge,
    UnsupportedContractVersion, UnsupportedOperation, InvalidInput,
    write_error_response, EXIT_SUCCESS, EXIT_INVALID_REQUEST,
    EXIT_UNSUPPORTED_OPERATION, EXIT_NOT_FOUND, EXIT_REPOSITORY_ERROR,
    EXIT_INTERNAL_ERROR,
)
from palworld_kb.paths import validate_safe_id, validate_safe_text, ENTITY_PATTERN
from palworld_kb.records import load_entity_index, load_entity_record
from palworld_kb.aliases import load_alias_index, resolve_entity
from palworld_kb.sources import get_source
from palworld_kb.transcripts import get_segments
from palworld_kb.evidence import answer_flight_unlock

MAX_REQUEST_SIZE = 64 * 1024
DEFAULT_YOUTUBE_OUTPUT_DIR = os.path.join("data", "raw", "youtube", "transcripts")
ALLOWED_OPERATIONS = {
    "health",
    "capabilities",
    "resolve_entity",
    "get_entity",
    "get_source",
    "get_transcript_segment",
    "answer_flight_unlock",
    "progression_assess",
    "progression_plan",
    "progression_next",
}

SUPPORTED_CONTRACT_VERSIONS = {"palworld.cli.v1"}


def _write_shell_json(payload):
    json.dump(payload, sys.stdout, ensure_ascii=False, indent=2, sort_keys=True)
    sys.stdout.write("\n")
    sys.stdout.flush()


def _youtube_client_from_args(args):
    return YouTubeAcquisitionClient(output_dir=args.output_dir)


def _youtube_health(args):
    client = _youtube_client_from_args(args)
    result = client.health()
    _write_shell_json(result)
    return 0 if result.get("status") == "ok" else 1


def _youtube_metadata(args):
    client = _youtube_client_from_args(args)
    bundle = client.fetch(args.video_id, metadata_only=True)
    payload = {
        "status": bundle.status,
        "video_id": bundle.video_id,
        "metadata": bundle.metadata.to_dict() if bundle.metadata else None,
        "provenance": bundle.provenance.to_dict(),
        "artifacts": {
            "metadata_path": bundle.metadata_path,
            "metadata_raw_path": bundle.metadata_raw_path,
            "provenance_path": bundle.provenance_path,
            "summary_path": bundle.summary_path,
        },
    }
    _write_shell_json(payload)
    return 0


def _youtube_transcript(args):
    client = _youtube_client_from_args(args)
    bundle = client.fetch_transcript_only(args.video_id)
    payload = {
        "status": bundle.status,
        "video_id": bundle.video_id,
        "transcript": bundle.transcript.to_dict() if bundle.transcript else None,
        "provenance": bundle.provenance.to_dict(),
        "artifacts": {
            "transcript_raw_path": bundle.transcript_raw_path,
            "transcript_normalized_path": bundle.transcript_normalized_path,
            "provenance_path": bundle.provenance_path,
            "summary_path": bundle.summary_path,
        },
    }
    _write_shell_json(payload)
    return 0 if bundle.transcript is not None else 1


def _youtube_fetch(args):
    client = _youtube_client_from_args(args)
    bundle = client.fetch(args.video_id)
    _write_shell_json(bundle.to_dict())
    return 0 if bundle.transcript is not None else 1


def _youtube_main(argv):
    parser = argparse.ArgumentParser(prog="palworld-kb youtube")
    subparsers = parser.add_subparsers(dest="command", required=True)

    health_parser = subparsers.add_parser("health", help="Check local readiness for YouTube acquisition")
    health_parser.add_argument(
        "--output-dir",
        default=DEFAULT_YOUTUBE_OUTPUT_DIR,
        help="Artifact output directory",
    )
    health_parser.set_defaults(func=_youtube_health)

    metadata_parser = subparsers.add_parser("metadata", help="Fetch YouTube metadata only")
    metadata_parser.add_argument("video_id", help="YouTube video ID")
    metadata_parser.add_argument(
        "--output-dir",
        default=DEFAULT_YOUTUBE_OUTPUT_DIR,
        help="Artifact output directory",
    )
    metadata_parser.set_defaults(func=_youtube_metadata)

    transcript_parser = subparsers.add_parser("transcript", help="Fetch a YouTube transcript")
    transcript_parser.add_argument("video_id", help="YouTube video ID")
    transcript_parser.add_argument(
        "--output-dir",
        default=DEFAULT_YOUTUBE_OUTPUT_DIR,
        help="Artifact output directory",
    )
    transcript_parser.set_defaults(func=_youtube_transcript)

    fetch_parser = subparsers.add_parser("fetch", help="Fetch YouTube metadata and transcript")
    fetch_parser.add_argument("video_id", help="YouTube video ID")
    fetch_parser.add_argument(
        "--output-dir",
        default=DEFAULT_YOUTUBE_OUTPUT_DIR,
        help="Artifact output directory",
    )
    fetch_parser.set_defaults(func=_youtube_fetch)

    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except YouTubeAcquisitionError as exc:
        _write_shell_json({
            "status": "error",
            "error": {
                "type": type(exc).__name__,
                "message": str(exc),
                "retryable": bool(getattr(exc, "retryable", False)),
            },
        })
        return 1
    except Exception as exc:  # pragma: no cover - defensive
        _write_shell_json({
            "status": "error",
            "error": {
                "type": type(exc).__name__,
                "message": str(exc),
                "retryable": False,
            },
        })
        return 1


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "youtube":
        sys.exit(_youtube_main(sys.argv[2:]))
    request_id = None
    operation = None
    try:
        stdin_data = sys.stdin.buffer.read()
        if len(stdin_data) > MAX_REQUEST_SIZE:
            err = InternalError(
                f"Request size {len(stdin_data)} exceeds {MAX_REQUEST_SIZE} bytes"
            )
            write_error_response(err, request_id="", operation="")
            sys.exit(EXIT_INVALID_REQUEST)
        try:
            body = stdin_data.decode("utf-8")
            request = json.loads(body)
        except (json.JSONDecodeError, UnicodeDecodeError) as e:
            err = MalformedJSON(str(e))
            write_error_response(err)
            sys.exit(EXIT_INVALID_REQUEST)
        request_id = request.get("request_id", "")
        operation = request.get("operation", "")
        cv = request.get("contract_version", "")
        if cv not in SUPPORTED_CONTRACT_VERSIONS:
            err = UnsupportedContractVersion(cv)
            write_error_response(err, request_id=request_id, operation=operation)
            sys.exit(EXIT_INVALID_REQUEST)
        if operation not in ALLOWED_OPERATIONS:
            err = UnsupportedOperation(operation)
            write_error_response(err, request_id=request_id, operation=operation)
            sys.exit(EXIT_UNSUPPORTED_OPERATION)
        schema = load_cli_schema()
        validate_request_schema(request, schema)
        result = _dispatch(request)
        response = {
            "contract_version": CLI_CONTRACT_VERSION,
            "request_id": request_id,
            "operation": operation,
            "status": "ok",
            "result": result,
        }
        validate_response_schema(response, schema)
        json.dump(response, sys.stdout, ensure_ascii=False)
        sys.stdout.write("\n")
        sys.stdout.flush()
        sys.exit(EXIT_SUCCESS)
    except CLIError as e:
        write_error_response(e, request_id=request_id, operation=operation)
        sys.stderr.write(f"[palworld-cli] Error: {e.message}\n")
        sys.stderr.flush()
        sys.exit(e.exit_code)
    except Exception as e:
        traceback.print_exc(file=sys.stderr)
        err = InternalError(str(e))
        write_error_response(err, request_id=request_id, operation=operation)
        sys.exit(EXIT_INTERNAL_ERROR)


def _dispatch(request):
    operation = request["operation"]
    if operation == "health":
        return _handle_health(request)
    elif operation == "capabilities":
        return _handle_capabilities(request)
    elif operation == "resolve_entity":
        return _handle_resolve_entity(request)
    elif operation == "get_entity":
        return _handle_get_entity(request)
    elif operation == "get_source":
        return _handle_get_source(request)
    elif operation == "get_transcript_segment":
        return _handle_get_transcript_segment(request)
    elif operation == "answer_flight_unlock":
        return _handle_answer_flight_unlock(request)
    elif operation == "progression_assess":
        return _handle_progression_assess(request)
    elif operation == "progression_plan":
        return _handle_progression_plan(request)
    elif operation == "progression_next":
        return _handle_progression_next(request)
    else:
        raise UnsupportedOperation(operation)


def _handle_health(request):
    from palworld_kb.paths import find_repository_root
    root = find_repository_root()
    index_path = os.path.join(root, "kb", "entities", "pals", "_index.yaml")
    repo_ok = os.path.isfile(index_path)
    return {
        "status": "ok" if repo_ok else "degraded",
        "cli_version": "palworld.cli.v1",
        "evidence_version": "palworld.evidence.v1",
        "repository_available": repo_ok,
        "supported_operations": sorted(ALLOWED_OPERATIONS),
    }


def _handle_capabilities(request):
    return {
        "contract_versions": sorted(SUPPORTED_CONTRACT_VERSIONS),
        "operations": sorted(ALLOWED_OPERATIONS),
        "max_request_size": MAX_REQUEST_SIZE,
        "entity_pattern": "^PW-ENT-PAL-[a-z0-9-]+$",
        "source_pattern": "^doc-[a-z0-9-]+$",
        "video_id_pattern": "^[A-Za-z0-9_-]{11}$",
        "max_transcript_segments": 100,
        "max_range_seconds": 600,
    }


def _handle_resolve_entity(request):
    text = request.get("text", "")
    alias_index = load_alias_index()
    result = resolve_entity(text, alias_index=alias_index)
    return result


def _handle_get_entity(request):
    entity_id = request.get("entity_id", "")
    validate_safe_id("entity_id", entity_id, pattern=ENTITY_PATTERN)
    record = load_entity_record(entity_id)
    if record is None:
        raise InvalidInput(f"Entity not supported: {entity_id}")
    return {
        "entity_id": record["id"],
        "title": record["title"],
        "aliases": record["aliases"],
        "record_type": record["record_type"],
        "entity_type": record["entity_type"],
        "game_version": record["game_version"],
        "status": record["status"],
        "confidence": record["confidence"],
        "record_depth": record["record_depth"],
        "last_reviewed": record["last_reviewed"],
        "elements": record["elements"],
        "source_ids": record["source_ids"],
        "sections": record["sections"],
    }


def _handle_get_source(request):
    source_id = request.get("source_id", "")
    result = get_source(source_id)
    return result


def _handle_get_transcript_segment(request):
    video_id = request.get("video_id", "")
    start_seconds = float(request.get("start_seconds", 0))
    end_seconds = float(request.get("end_seconds", 0))
    result = get_segments(video_id, start_seconds, end_seconds)
    return result


def _handle_answer_flight_unlock(request):
    entity_id = request.get("entity_id", "")
    request_id = request.get("request_id", "")
    context = request.get("context", {}) or {}
    game_version = context.get("game_version", "1.0") if isinstance(context, dict) else "1.0"
    result = answer_flight_unlock(entity_id, game_version=game_version, request_id=request_id)
    return result


def _handle_progression_assess(request):
    from palworld_kb.progression.state import load_player_state
    from palworld_kb.progression.planner import ProgressionPlanner
    state_data = request.get("state", {})
    state = load_player_state(state_data)
    planner = ProgressionPlanner()
    assessment = planner.assess(state)
    return assessment.to_dict()


def _handle_progression_plan(request):
    from palworld_kb.progression.state import load_player_state
    from palworld_kb.progression.capabilities import Goal, GoalType
    from palworld_kb.progression.planner import ProgressionPlanner
    state_data = request.get("state", {})
    state = load_player_state(state_data)
    goal_type = request.get("goal_type", "general_progression")
    target = request.get("target", "")
    max_depth = request.get("max_depth", 5)
    max_actions = request.get("max_actions", 10)
    optimization = request.get("optimization", "balanced")
    goal = Goal(
        goal_type=GoalType(goal_type),
        target=target,
        planning_depth=max_depth,
        max_actions=max_actions,
        optimization=optimization,
    )
    planner = ProgressionPlanner()
    plan = planner.plan(state, goal=goal, max_depth=max_depth, max_actions=max_actions)
    return plan.to_dict()


def _handle_progression_next(request):
    from palworld_kb.progression.state import load_player_state
    from palworld_kb.progression.capabilities import Goal, GoalType
    from palworld_kb.progression.planner import ProgressionPlanner
    state_data = request.get("state", {})
    state = load_player_state(state_data)
    limit = request.get("limit", 5)
    goal_type = request.get("goal_type", "general_progression")
    planner = ProgressionPlanner()
    goal = Goal(goal_type=GoalType(goal_type), max_actions=limit)
    plan = planner.plan(state, goal=goal, max_depth=1, max_actions=limit)
    return {
        "state_level": state.player_level,
        "actions": [a.to_dict() for a in plan.immediate_actions],
        "stop_reason": plan.stop_reason,
    }


if __name__ == "__main__":
    main()
