import os
import unicodedata

from palworld_kb.records import load_entity_index
from palworld_kb.paths import get_repository_root, validate_safe_text
from palworld_kb.frontmatter import parse_frontmatter


def _normalize(text):
    text = unicodedata.normalize("NFKC", text)
    return text.strip()


def _casefold(text):
    return _normalize(text).casefold()


ENTITY_MD_DIR = os.path.join("kb", "entities", "pals")


def _find_entity_md_file(eid):
    slug = eid.replace("PW-ENT-PAL-", "", 1) if eid.startswith("PW-ENT-PAL-") else eid
    root = get_repository_root()
    path = os.path.join(root, ENTITY_MD_DIR, f"{slug}.md")
    if os.path.isfile(path):
        return path
    return None


def _load_entity_aliases_from_md(eid, title):
    path = _find_entity_md_file(eid)
    if not path:
        return []
    fm, _, _ = parse_frontmatter(path)
    if not fm:
        return []
    file_aliases = fm.get("aliases", [])
    if not isinstance(file_aliases, list):
        return []
    return file_aliases


def load_alias_index(index_data=None):
    if index_data is None:
        index_data = load_entity_index()
    alias_map = {}
    for entry in index_data:
        eid = entry.get("id", "")
        title = entry.get("title", "")
        aliases = list(entry.get("aliases", []) or [])
        file_aliases = _load_entity_aliases_from_md(eid, title)
        seen = set()
        for a in aliases:
            seen.add(_casefold(a))
        for a in file_aliases:
            if _casefold(a) not in seen:
                aliases.append(a)
                seen.add(_casefold(a))
        _add_to_alias_map(alias_map, _casefold(title), eid, title, "canonical_exact")
        for alias in aliases:
            _add_to_alias_map(alias_map, _casefold(alias), eid, title, "exact_alias")
    return alias_map


def _add_to_alias_map(alias_map, key, eid, title, match_type):
    if key not in alias_map:
        alias_map[key] = []
    alias_map[key].append({
        "entity_id": eid,
        "canonical_title": title,
        "match_type": match_type,
    })


def resolve_entity(text, alias_index=None):
    raw_text = validate_safe_text("text", text, min_length=1, max_length=120)
    if alias_index is None:
        alias_index = load_alias_index()
    normalized = _casefold(raw_text)
    matches = alias_index.get(normalized, [])
    if len(matches) == 0:
        return {
            "raw_text": raw_text,
            "matched_text": None,
            "canonical_title": None,
            "entity_id": None,
            "match_type": "unresolved",
            "ambiguity": [],
            "unresolved_terms": [raw_text],
        }
    if len(matches) > 1:
        ambiguity = [
            {"canonical_title": m["canonical_title"], "entity_id": m["entity_id"]}
            for m in matches
        ]
        return {
            "raw_text": raw_text,
            "matched_text": None,
            "canonical_title": None,
            "entity_id": None,
            "match_type": "ambiguous",
            "ambiguity": ambiguity,
            "unresolved_terms": [],
        }
    match = matches[0]
    return {
        "raw_text": raw_text,
        "matched_text": raw_text,
        "canonical_title": match["canonical_title"],
        "entity_id": match["entity_id"],
        "match_type": match["match_type"],
        "ambiguity": [],
        "unresolved_terms": [],
    }
