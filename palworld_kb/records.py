import os
import yaml

from palworld_kb.paths import get_repository_root
from palworld_kb.frontmatter import parse_frontmatter, parse_sections
from palworld_kb.errors import RepositoryDataInvalid, ForbiddenInput


ENTITY_INDEX_DIRS = [
    ("kb", "entities", "pals"),
    ("kb", "entities", "items"),
    ("kb", "entities", "structures"),
    ("kb", "entities", "locations"),
]


def _load_single_index(index_dir: str) -> list[dict]:
    root = get_repository_root()
    path = os.path.join(root, index_dir, "_index.yaml")
    if not os.path.isfile(path):
        return []
    with open(path) as f:
        data = yaml.safe_load(f)
    if not isinstance(data, dict):
        return []
    entities = data.get("entities", [])
    if not isinstance(entities, list):
        return []
    for entry in entities:
        entry["_index_dir"] = index_dir
    return entities


def load_all_entity_indexes() -> list[dict]:
    seen_ids: dict[str, str] = {}
    result = []
    for parts in ENTITY_INDEX_DIRS:
        index_dir = os.path.join(*parts)
        entries = _load_single_index(index_dir)
        for entry in entries:
            eid = entry.get("id", "")
            if not eid:
                raise RepositoryDataInvalid(f"Entity missing id in index {index_dir}")
            if eid in seen_ids:
                raise RepositoryDataInvalid(
                    f"Duplicate entity ID '{eid}' in indexes: "
                    f"'{seen_ids[eid]}' and '{index_dir}'"
                )
            seen_ids[eid] = index_dir
            result.append(entry)
    return result


def _validate_index_path(path: str | None) -> str | None:
    if path is None:
        return None
    if os.path.isabs(path):
        raise RepositoryDataInvalid(f"Index contains absolute path: {path}")
    if ".." in path.split(os.sep):
        raise RepositoryDataInvalid(f"Index contains directory traversal: {path}")
    return path


def find_index_entry(entity_id: str) -> dict | None:
    index = load_all_entity_indexes()
    for entry in index:
        if entry.get("id") == entity_id:
            return entry
    return None


def resolve_entity_path(entity_id: str) -> str | None:
    entry = find_index_entry(entity_id)
    if entry is None:
        return None
    path = entry.get("path")
    if path is None:
        return None
    path = _validate_index_path(path)
    if path is None:
        return None
    index_dir = entry.get("_index_dir", "")
    root = get_repository_root()
    full_path = os.path.join(root, index_dir, path)
    full_path = os.path.normpath(full_path)
    if not full_path.startswith(os.path.join(root, "kb", "entities")):
        raise RepositoryDataInvalid(
            f"Resolved path outside entity directory: {full_path}"
        )
    return full_path


def load_entity_index():
    index = load_all_entity_indexes()
    pal_index = [e for e in index if e.get("id", "").startswith("PW-ENT-PAL-")]
    ids_seen = {}
    titles_seen = {}
    result = []
    for entry in pal_index:
        eid = entry.get("id", "")
        title = entry.get("title", "")
        if not eid or not title:
            continue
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


def load_entity_record(entity_id):
    full_path = resolve_entity_path(entity_id)
    if full_path is None:
        entry = find_index_entry(entity_id)
        if entry is None:
            return None
        record_depth = entry.get("record_depth", 1)
        if record_depth == 1:
            return {
                "id": entry.get("id", entity_id),
                "title": entry.get("title", ""),
                "record_depth": 1,
                "entity_type": entry.get("entity_type", ""),
                "record_type": entry.get("record_type", "entity"),
                "has_full_record": False,
            }
        return None
    if not os.path.isfile(full_path):
        raise RepositoryDataInvalid(
            f"Index path resolves to non-existent file: {full_path}"
        )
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
        "stats": fm.get("stats"),
        "movement": fm.get("movement"),
        "work_suitability": fm.get("work_suitability"),
        "mount": fm.get("mount"),
        "partner_skill": fm.get("partner_skill"),
        "active_skills": fm.get("active_skills"),
        "drops": fm.get("drops"),
        "internal_codes": fm.get("internal_codes"),
        "technology": fm.get("technology"),
        "crafting": fm.get("crafting"),
        "function": fm.get("function"),
        "item_category": fm.get("item_category"),
        "pal_id": fm.get("pal_id"),
        "mounting_mechanic_id": fm.get("mounting_mechanic_id"),
        "has_full_record": True,
    }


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
