import datetime
import os
import re

import yaml

SECTION_HEADING_RE = re.compile(r"^##\s+(Fact|Procedure|Recommendation|Anecdote|Open Question|Overview|Related):?\s*(.*)$", re.MULTILINE)
SECTION_TYPE_PREFIXES = {"Fact", "Procedure", "Recommendation", "Anecdote", "Open Question", "Overview", "Related"}
SOURCE_TAG_RE = re.compile(r"\{source:\s*([^}]+)\}")
CONFIDENCE_TAG_RE = re.compile(r"\{confidence:\s*([^}]+)\}")
CLAIM_STATUS_TAG_RE = re.compile(r"\{claim_status:\s*([^}]+)\}")
VERIFICATION_METHOD_TAG_RE = re.compile(r"\{verification_method:\s*\[([^\]]+)\]\}")
GAME_VERSION_TAG_RE = re.compile(r"\{game_version:\s*([^}]+)\}")


def parse_frontmatter(path):
    with open(path) as f:
        content = f.read()
    if not content.startswith("---"):
        return None, content, "No frontmatter"
    parts = content.split("---", 2)
    if len(parts) < 3:
        return None, content, "Incomplete frontmatter"
    try:
        fm = yaml.safe_load(parts[1])
    except yaml.YAMLError as e:
        return None, parts[2], f"YAML error: {e}"
    if not isinstance(fm, dict):
        return None, parts[2], "Frontmatter not a dict"
    fm = _serialize_dates(fm)
    return fm, parts[2], None


def _serialize_dates(obj):
    if isinstance(obj, dict):
        return {k: _serialize_dates(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [_serialize_dates(v) for v in obj]
    elif isinstance(obj, datetime.date):
        return obj.isoformat()
    return obj


def parse_sections(body):
    sections = []
    lines = body.split("\n")
    current_heading = None
    current_kind = None
    current_lines = []
    for line in lines:
        m = SECTION_HEADING_RE.match(line)
        if m:
            if current_heading is not None:
                sections.append(_make_section(current_heading, current_kind, current_lines))
            kind = m.group(1)
            rest = m.group(2).strip()
            current_heading = f"{kind}: {rest}" if rest else kind
            current_kind = kind.lower()
            current_lines = []
        else:
            current_lines.append(line)
    if current_heading is not None:
        sections.append(_make_section(current_heading, current_kind, current_lines))
    return sections


def _make_section(heading, kind, lines):
    text = "\n".join(lines).strip()
    source_ids = [s.strip() for s in SOURCE_TAG_RE.findall(text)] if text else []
    confidence = _find_tag(text, CONFIDENCE_TAG_RE)
    claim_status = _find_tag(text, CLAIM_STATUS_TAG_RE, "active")
    verification_raw = VERIFICATION_METHOD_TAG_RE.findall(text) if text else []
    verification = []
    for v in verification_raw:
        verification.extend(m.strip() for m in v.split(","))
    game_version = _find_tag(text, GAME_VERSION_TAG_RE)
    clean = _strip_inline_tags(text)
    return {
        "heading": heading,
        "kind": kind,
        "body_text": clean,
        "source_ids": source_ids,
        "confidence": confidence or "unverified",
        "claim_status": claim_status or "active",
        "verification_method": verification,
        "game_version": game_version,
    }


def _find_tag(text, pattern, default=None):
    if not text:
        return default
    matches = pattern.findall(text)
    return matches[0].strip() if matches else default


def _strip_inline_tags(text):
    if not text:
        return ""
    for pattern in [SOURCE_TAG_RE, CONFIDENCE_TAG_RE, CLAIM_STATUS_TAG_RE,
                    VERIFICATION_METHOD_TAG_RE, GAME_VERSION_TAG_RE]:
        text = pattern.sub("", text)
    lines = [l.rstrip() for l in text.split("\n")]
    lines = [l for l in lines if l.strip()]
    return "\n".join(lines)
