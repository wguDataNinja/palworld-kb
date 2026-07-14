import os
import yaml

from palworld_kb.paths import get_repository_root
from palworld_kb.frontmatter import parse_frontmatter, parse_sections
from palworld_kb.errors import RepositoryDataInvalid


ENTITIES_INDEX_PATH = os.path.join("kb", "entities", "pals", "_index.yaml")


def load_entity_index():
    root = get_repository_root()
    path = os.path.join(root, ENTITIES_INDEX_PATH)
    if not os.path.isfile(path):
        raise RepositoryDataInvalid(f"Entity index not found: {ENTITIES_INDEX_PATH}")
    with open(path) as f:
        data = yaml.safe_load(f)
    if not isinstance(data, dict):
        raise RepositoryDataInvalid("Entity index is not a YAML dictionary")
    entities = data.get("entities", [])
    if not isinstance(entities, list):
        raise RepositoryDataInvalid("Entity index 'entities' is not a list")
    ids_seen = {}
    titles_seen = {}
    result = []
    for entry in entities:
        if not isinstance(entry, dict):
            raise RepositoryDataInvalid("Entity index entry is not a dict")
        eid = entry.get("id")
        title = entry.get("title")
        if not eid or not title:
            raise RepositoryDataInvalid(f"Entity missing id or title: {entry}")
        if eid in ids_seen:
            raise RepositoryDataInvalid(f"Duplicate entity ID: {eid}")
        ids_seen[eid] = True
        normalized_title = title.strip().lower()
        if normalized_title in titles_seen:
            raise RepositoryDataInvalid(f"Duplicate entity title: {title}")
        titles_seen[normalized_title] = eid
        result.append(entry)
    return result


def find_entity_in_index(eid, index):
    for entry in index:
        if entry.get("id") == eid:
            return entry
    return None


ALLOWED_ENTITY_PATHS = {
    "nitewing": os.path.join("kb", "entities", "pals", "nitewing.md"),
}


def load_entity_record(entity_id):
    slug = _entity_id_to_slug(entity_id)
    if slug not in ALLOWED_ENTITY_PATHS:
        return None
    rel_path = ALLOWED_ENTITY_PATHS[slug]
    root = get_repository_root()
    full_path = os.path.join(root, rel_path)
    if not os.path.isfile(full_path):
        return None
    fm, body, err = parse_frontmatter(full_path)
    if err or fm is None:
        raise RepositoryDataInvalid(f"Failed to parse entity record {entity_id}: {err}")
    sections = parse_sections(body) if body else []
    return {
        "id": fm.get("id", entity_id),
        "title": fm.get("title", ""),
        "aliases": fm.get("aliases", []),
        "entity_type": fm.get("entity_type", ""),
        "record_type": fm.get("record_type", "entity"),
        "game_version": fm.get("game_version", "unknown"),
        "status": fm.get("status", "needs-verification"),
        "confidence": fm.get("confidence", "unverified"),
        "record_depth": fm.get("record_depth", 1),
        "last_reviewed": fm.get("last_reviewed", ""),
        "elements": fm.get("elements", []),
        "source_ids": fm.get("sources", []),
        "sections": sections,
    }


def _entity_id_to_slug(entity_id):
    prefix = "PW-ENT-PAL-"
    if entity_id.startswith(prefix):
        return entity_id[len(prefix):]
    return entity_id.lower()


def load_glossary():
    root = get_repository_root()
    path = os.path.join(root, "kb", "mechanics", "glossary.md")
    if not os.path.isfile(path):
        raise RepositoryDataInvalid("Glossary not found")
    fm, body, err = parse_frontmatter(path)
    if err or fm is None:
        raise RepositoryDataInvalid(f"Failed to parse glossary: {err}")
    sections = parse_sections(body) if body else []
    return {"frontmatter": fm, "sections": sections}


PUBLISHERS_DIR = os.path.join("sources", "publishers")
DOCUMENTS_DIR = os.path.join("sources", "documents")


def load_publisher_record(publisher_id):
    root = get_repository_root()
    path = os.path.join(root, PUBLISHERS_DIR, f"{publisher_id}.md")
    if not os.path.isfile(path):
        return None
    fm, body, err = parse_frontmatter(path)
    if err or fm is None:
        return None
    return {
        "id": fm.get("id", publisher_id),
        "title": fm.get("title", ""),
        "url": fm.get("url", ""),
        "publisher_type": fm.get("publisher_type", ""),
        "confidence": fm.get("confidence", "unverified"),
        "last_reviewed": fm.get("last_reviewed", ""),
    }


def load_document_record(document_id):
    root = get_repository_root()
    path = os.path.join(root, DOCUMENTS_DIR, f"{document_id}.md")
    if not os.path.isfile(path):
        return None
    fm, body, err = parse_frontmatter(path)
    if err or fm is None:
        return None
    return {
        "id": fm.get("id", document_id),
        "publisher_id": fm.get("publisher_id", ""),
        "title": fm.get("title", ""),
        "url": fm.get("url", ""),
        "source_type": fm.get("source_type", ""),
        "summary": fm.get("summary", ""),
        "published_date": fm.get("published_date"),
        "ingestion_date": fm.get("ingestion_date"),
        "game_version": fm.get("game_version"),
        "topics": fm.get("topics", []),
        "relevant_sections": fm.get("relevant_sections", []),
        "contradictions_or_concerns": fm.get("contradictions_or_concerns", ""),
        "kb_files": fm.get("kb_files", []),
    }
