from palworld_kb.records import load_document_record, load_publisher_record
from palworld_kb.paths import DOC_PATTERN, validate_safe_id
from palworld_kb.errors import SourceNotFound


def get_source(source_id):
    validate_safe_id("source_id", source_id, pattern=DOC_PATTERN)
    doc = load_document_record(source_id)
    if doc is None:
        raise SourceNotFound(source_id)
    pub = load_publisher_record(doc["publisher_id"]) if doc["publisher_id"] else None
    source_type = doc.get("source_type", "")
    return {
        "source_id": doc["id"],
        "publisher_id": doc["publisher_id"],
        "publisher_title": pub["title"] if pub else "",
        "title": doc["title"],
        "source_type": source_type,
        "external_url": doc["url"],
        "published_date": doc.get("published_date"),
        "ingestion_date": doc.get("ingestion_date"),
        "game_version": doc.get("game_version"),
        "summary": doc["summary"],
        "relevant_sections": doc.get("relevant_sections", []),
        "concerns": doc.get("contradictions_or_concerns", ""),
    }
