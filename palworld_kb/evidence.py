from palworld_kb import EVIDENCE_CONTRACT_VERSION
from palworld_kb.errors import InvalidInput, RepositoryDataInvalid
from palworld_kb.paths import ENTITY_PATTERN, validate_safe_id
from palworld_kb.records import load_entity_index, load_entity_record
from palworld_kb.sources import get_source as load_source_doc
from palworld_kb.transcripts import get_segments

NITEWING_SADDLE_SOURCE = "doc-wiki-gg-nitewing-saddle"
RIDEABLE_PALS_SOURCE = "doc-wiki-gg-rideable-pals"
YOUTUBE_DAY1_SOURCE = "doc-yt-ragegaming-day1-guide"
GAME8_CATCH_FIRST_SOURCE = "doc-game8-nitewing-saddle"
PALDB_NITEWING_SADDLE_SOURCE = "doc-paldb-nitewing-saddle"
PALDB_NITEWING_SOURCE = "doc-paldb-nitewing"

YOUTUBE_VIDEO_ID = "lbdRYOk37hc"
YOUTUBE_START_SECONDS = 349
YOUTUBE_END_SECONDS = 355

FINDING_SADDLE_GATE = "flight.saddle_gate"
FINDING_TECH_POINTS = "flight.technology_points"
FINDING_WORKBENCH = "flight.workbench"
FINDING_MATERIALS = "flight.materials"
FINDING_EARLIEST_FLYER = "flight.earliest_flyer"

CITE_WIKI_SADDLE = "cite.wiki.saddle"
CITE_WIKI_RIDEABLE = "cite.wiki.rideable"
CITE_YOUTUBE_DAY1 = "cite.youtube.day1-349"
CITE_GAME8_CATCH_FIRST = "cite.game8.catch-first"

ARTIFACT_WIKI_SADDLE = "artifact.wiki.saddle"
ARTIFACT_WIKI_RIDEABLE = "artifact.wiki.rideable"
ARTIFACT_YOUTUBE_DAY1 = "artifact.youtube.day1-349"
ARTIFACT_GAME8_CATCH_FIRST = "artifact.game8.catch-first"
ARTIFACT_STRUCTURED = "artifact.structured.nitewing-saddle"
ARTIFACT_RECORD = "artifact.record.nitewing"

UNC_CATCH_FIRST = "unc.catch_first"


def _load_source(source_id):
    try:
        return load_source_doc(source_id)
    except Exception:
        raise RepositoryDataInvalid(f"Required source not loadable: {source_id}")


def _build_native_assessment(record, section_confidence=None):
    assessment = {
        "record_status": record.get("status", "needs-verification"),
        "record_confidence": section_confidence or record.get("confidence", "unverified"),
        "game_version": record.get("game_version", "1.0"),
    }
    last_reviewed = record.get("last_reviewed")
    if last_reviewed:
        assessment["last_reviewed"] = last_reviewed
    return assessment


def _build_saddle_gate(record, saddle_source):
    section = _find_section(record, "Fact: Saddle unlock")
    native = _build_native_assessment(record, section.get("confidence") if section else None)
    return {
        "finding_id": FINDING_SADDLE_GATE,
        "kind": "fact",
        "statement": "Flight requires the Nitewing Saddle, unlocked at Technology Level 15 costing 2 Technology Points and crafted at the Pal Gear Workbench.",
        "citation_ids": [CITE_WIKI_SADDLE],
        "required_in_response": True,
        "native_assessment": native,
    }


def _build_tech_points_finding(record):
    section = _find_section(record, "Fact: Saddle unlock")
    native = _build_native_assessment(record, section.get("confidence") if section else None)
    return {
        "finding_id": FINDING_TECH_POINTS,
        "kind": "fact",
        "statement": "The Nitewing Saddle costs 2 Technology Points to unlock.",
        "citation_ids": [CITE_WIKI_SADDLE],
        "required_in_response": False,
        "native_assessment": native,
    }


def _build_workbench_finding(record):
    section = _find_section(record, "Fact: Saddle unlock")
    native = _build_native_assessment(record, section.get("confidence") if section else None)
    return {
        "finding_id": FINDING_WORKBENCH,
        "kind": "fact",
        "statement": "The Nitewing Saddle is crafted at the Pal Gear Workbench.",
        "citation_ids": [CITE_WIKI_SADDLE],
        "required_in_response": False,
        "native_assessment": native,
    }


def _build_materials_finding(record):
    section = _find_section(record, "Fact: Saddle unlock")
    native = _build_native_assessment(record, section.get("confidence") if section else None)
    return {
        "finding_id": FINDING_MATERIALS,
        "kind": "fact",
        "statement": "Crafting materials: Leather 20, Cloth 10, Ingot 15, Fiber 20, Paldium Fragment 20.",
        "citation_ids": [CITE_WIKI_SADDLE],
        "required_in_response": False,
        "native_assessment": native,
    }


def _build_earliest_flyer_finding(record):
    section = _find_section(record, "Fact: Overview")
    native = _build_native_assessment(record, section.get("confidence") if section else None)
    return {
        "finding_id": FINDING_EARLIEST_FLYER,
        "kind": "recommendation",
        "statement": "Nitewing is the earliest accessible flying mount at Level 15, providing a significant exploration upgrade.",
        "citation_ids": [CITE_WIKI_RIDEABLE, CITE_YOUTUBE_DAY1],
        "required_in_response": False,
        "native_assessment": native,
    }


def _find_section(record, heading):
    for s in record.get("sections", []):
        if s.get("heading") == heading:
            return s
    return None


def _build_citation_wiki_saddle(record, saddle_source):
    return {
        "citation_id": CITE_WIKI_SADDLE,
        "source_id": NITEWING_SADDLE_SOURCE,
        "finding_ids": [FINDING_SADDLE_GATE, FINDING_TECH_POINTS, FINDING_WORKBENCH, FINDING_MATERIALS],
        "source_type": "wiki_page",
        "title": saddle_source.get("title", "Nitewing Saddle \u2014 Palworld Wiki"),
        "publisher": saddle_source.get("publisher_title", "Palworld Wiki"),
        "excerpt": "Technology Information: Required Level 15, Point Cost 2. Crafted at Pal Gear Workbench.",
        "locator": {"kind": "heading", "heading": "Technology Information"},
        "external_url": saddle_source.get("external_url", "https://palworld.wiki.gg/wiki/Nitewing_Saddle"),
        "artifact_id": ARTIFACT_WIKI_SADDLE,
        "native_assessment": _build_native_assessment(record, "source_confirmed"),
        "ingested_at": saddle_source.get("ingestion_date") or "2026-07-12",
    }


def _build_citation_rideable(record, rideable_source):
    return {
        "citation_id": CITE_WIKI_RIDEABLE,
        "source_id": RIDEABLE_PALS_SOURCE,
        "finding_ids": [FINDING_EARLIEST_FLYER],
        "source_type": "wiki_page",
        "title": rideable_source.get("title", "Rideable Pals \u2014 Palworld Wiki"),
        "publisher": rideable_source.get("publisher_title", "Palworld Wiki"),
        "excerpt": "Nitewing is the first Flying Mount available to the Player, with the Technology for its required Pal Gear unlocked at Level 15.",
        "locator": {"kind": "heading", "heading": "Nitewing"},
        "external_url": rideable_source.get("external_url", "https://palworld.wiki.gg/wiki/Rideable_Pals"),
        "artifact_id": ARTIFACT_WIKI_RIDEABLE,
        "native_assessment": _build_native_assessment(record, "source_confirmed"),
        "ingested_at": rideable_source.get("ingestion_date") or "2026-07-12",
    }


def _build_citation_youtube(record, yt_source):
    return {
        "citation_id": CITE_YOUTUBE_DAY1,
        "source_id": YOUTUBE_DAY1_SOURCE,
        "finding_ids": [FINDING_EARLIEST_FLYER],
        "source_type": "youtube_video",
        "title": yt_source.get("title", "Palworld 1.0 - Best Day 1 Guide"),
        "publisher": yt_source.get("publisher_title", "RageGamingVideos"),
        "excerpt": "The earliest accessible flyer, unless 1.0 changes this, is Nitewing - whose saddle is in the tech tree unlocked at level 15.",
        "locator": {
            "kind": "timestamp",
            "video_id": YOUTUBE_VIDEO_ID,
            "start_seconds": YOUTUBE_START_SECONDS,
            "end_seconds": YOUTUBE_END_SECONDS,
        },
        "external_url": f"https://www.youtube.com/watch?v={YOUTUBE_VIDEO_ID}&t={YOUTUBE_START_SECONDS}s",
        "artifact_id": ARTIFACT_YOUTUBE_DAY1,
        "native_assessment": _build_native_assessment(record, "source_confirmed"),
        "ingested_at": yt_source.get("ingestion_date") or "2026-07-12",
    }


def _build_citation_catch_first(record, game8_source):
    return {
        "citation_id": CITE_GAME8_CATCH_FIRST,
        "source_id": GAME8_CATCH_FIRST_SOURCE,
        "finding_ids": [],
        "source_type": "guide_page",
        "title": game8_source.get("title", "Nitewing Saddle \u2014 Game8"),
        "publisher": game8_source.get("publisher_title", "Game8"),
        "excerpt": "The Nitewing Saddle unlocks at level 15 if you've caught Nitewing.",
        "locator": {"kind": "heading", "heading": "Unlock Information"},
        "external_url": game8_source.get("external_url", "https://game8.co/games/Palworld/archives/440978"),
        "artifact_id": ARTIFACT_GAME8_CATCH_FIRST,
        "native_assessment": {
            "record_status": "needs-verification",
            "record_confidence": "unverified",
            "game_version": "1.0",
        },
        "ingested_at": game8_source.get("ingestion_date") or "2026-07-12",
    }


def _build_artifact_wiki_saddle(saddle_source):
    return {
        "artifact_id": ARTIFACT_WIKI_SADDLE,
        "kind": "website",
        "title": saddle_source.get("title", "Nitewing Saddle \u2014 Palworld Wiki"),
        "source_id": NITEWING_SADDLE_SOURCE,
        "renderer": "website",
        "locator": {"kind": "heading", "heading": "Technology Information"},
        "external_url": saddle_source.get("external_url", "https://palworld.wiki.gg/wiki/Nitewing_Saddle"),
        "supports_finding_ids": [FINDING_SADDLE_GATE, FINDING_TECH_POINTS, FINDING_WORKBENCH, FINDING_MATERIALS],
        "presentation": {"open_automatically": True},
    }


def _build_artifact_rideable(rideable_source):
    return {
        "artifact_id": ARTIFACT_WIKI_RIDEABLE,
        "kind": "website",
        "title": rideable_source.get("title", "Rideable Pals \u2014 Palworld Wiki"),
        "source_id": RIDEABLE_PALS_SOURCE,
        "renderer": "website",
        "locator": {"kind": "heading", "heading": "Nitewing"},
        "external_url": rideable_source.get("external_url", "https://palworld.wiki.gg/wiki/Rideable_Pals"),
        "supports_finding_ids": [FINDING_EARLIEST_FLYER],
        "presentation": {"open_automatically": False},
    }


def _build_artifact_youtube(yt_source):
    return {
        "artifact_id": ARTIFACT_YOUTUBE_DAY1,
        "kind": "youtube_transcript",
        "title": yt_source.get("title", "Palworld 1.0 - Best Day 1 Guide"),
        "source_id": YOUTUBE_DAY1_SOURCE,
        "renderer": "youtube",
        "locator": {
            "kind": "timestamp",
            "video_id": YOUTUBE_VIDEO_ID,
            "start_seconds": YOUTUBE_START_SECONDS,
            "end_seconds": YOUTUBE_END_SECONDS,
        },
        "external_url": f"https://www.youtube.com/watch?v={YOUTUBE_VIDEO_ID}&t={YOUTUBE_START_SECONDS}s",
        "supports_finding_ids": [FINDING_EARLIEST_FLYER],
        "presentation": {
            "open_automatically": False,
            "highlight": "the tech tree unlocked at level 15",
        },
    }


def _build_artifact_catch_first(game8_source):
    return {
        "artifact_id": ARTIFACT_GAME8_CATCH_FIRST,
        "kind": "website",
        "title": game8_source.get("title", "Nitewing Saddle \u2014 Game8"),
        "source_id": GAME8_CATCH_FIRST_SOURCE,
        "renderer": "website",
        "locator": {"kind": "heading", "heading": "Unlock Information"},
        "external_url": game8_source.get("external_url", "https://game8.co/games/Palworld/archives/440978"),
        "supports_finding_ids": [],
        "presentation": {"open_automatically": False},
    }


def _build_artifact_structured(paldb_saddle_source, paldb_nitewing_source):
    return {
        "artifact_id": ARTIFACT_STRUCTURED,
        "kind": "structured_data",
        "title": "Nitewing Saddle \u2014 PalDB",
        "source_id": PALDB_NITEWING_SADDLE_SOURCE,
        "renderer": "structured_data",
        "locator": {"kind": "heading", "heading": "Technology Information"},
        "external_url": paldb_saddle_source.get("external_url", "https://paldb.cc/en/Nitewing_Saddle"),
        "supports_finding_ids": [FINDING_SADDLE_GATE, FINDING_WORKBENCH],
        "presentation": {"open_automatically": False},
    }


def _build_artifact_record(record):
    return {
        "artifact_id": ARTIFACT_RECORD,
        "kind": "local_markdown",
        "title": "Nitewing Record",
        "source_id": record.get("id", "PW-ENT-PAL-nitewing"),
        "renderer": "markdown",
        "locator": {
            "kind": "record_section",
            "record_id": record.get("id", "PW-ENT-PAL-nitewing"),
            "heading": "Fact: Saddle unlock",
        },
        "external_url": "",
        "supports_finding_ids": [FINDING_SADDLE_GATE],
        "presentation": {"open_automatically": False},
    }


def _build_uncertainty():
    return {
        "uncertainty_id": UNC_CATCH_FIRST,
        "kind": "coverage",
        "message": "Game8 reports a catch-first condition for the Nitewing Saddle technology visibility. This has not been independently confirmed by wiki.gg or PalDB sources.",
        "severity": "medium",
        "required_in_response": True,
        "citation_ids": [CITE_GAME8_CATCH_FIRST],
    }


def _validate_entity_exists(entity_id: str) -> None:
    index = load_entity_index()
    for entry in index:
        if entry.get("id") == entity_id:
            return
    raise InvalidInput(f"Entity not found in index: {entity_id}")

def answer_flight_unlock(entity_id, game_version="1.0", request_id=None):
    validate_safe_id("entity_id", entity_id, pattern=ENTITY_PATTERN)
    _validate_entity_exists(entity_id)
    record = load_entity_record(entity_id)
    if record is None:
        raise InvalidInput(f"Entity not found in index: {entity_id}")
    if not record.get("has_full_record"):
        raise InvalidInput(f"Entity record requires a Level 2+ Markdown file (indexed at Level 1): {entity_id}")
    saddle_source = _load_source(NITEWING_SADDLE_SOURCE)
    rideable_source = _load_source(RIDEABLE_PALS_SOURCE)
    yt_source = _load_source(YOUTUBE_DAY1_SOURCE)
    game8_source = _load_source(GAME8_CATCH_FIRST_SOURCE)
    paldb_saddle_source = _load_source(PALDB_NITEWING_SADDLE_SOURCE)
    paldb_nitewing_source = _load_source(PALDB_NITEWING_SOURCE)
    findings = [
        _build_saddle_gate(record, saddle_source),
        _build_tech_points_finding(record),
        _build_workbench_finding(record),
        _build_materials_finding(record),
        _build_earliest_flyer_finding(record),
    ]
    citations = [
        _build_citation_wiki_saddle(record, saddle_source),
        _build_citation_rideable(record, rideable_source),
        _build_citation_youtube(record, yt_source),
        _build_citation_catch_first(record, game8_source),
    ]
    artifacts = [
        _build_artifact_wiki_saddle(saddle_source),
        _build_artifact_rideable(rideable_source),
        _build_artifact_youtube(yt_source),
        _build_artifact_catch_first(game8_source),
        _build_artifact_structured(paldb_saddle_source, paldb_nitewing_source),
        _build_artifact_record(record),
    ]
    uncertainties = [_build_uncertainty()]
    native_assessment = {
        "record_status": record.get("status", "needs-verification"),
        "record_confidence": record.get("confidence", "unverified"),
        "game_version": record.get("game_version", game_version),
    }
    last_reviewed = record.get("last_reviewed")
    if last_reviewed:
        native_assessment["last_reviewed"] = last_reviewed
    return {
        "contract_version": EVIDENCE_CONTRACT_VERSION,
        "request_id": request_id or "",
        "query_family": "flight_unlock",
        "interpreted_question": "When can the player fly using Nitewing?",
        "entity": {
            "entity_id": record.get("id", entity_id),
            "title": record.get("title", "Nitewing"),
        },
        "answerability": {
            "status": "supported_with_caveat",
            "summary": "Multi-source evidence supports the saddle gate; the record itself awaits verification.",
            "required_uncertainty_ids": [UNC_CATCH_FIRST],
        },
        "findings": findings,
        "citations": citations,
        "artifacts": artifacts,
        "uncertainties": uncertainties,
        "native_assessment": native_assessment,
    }
