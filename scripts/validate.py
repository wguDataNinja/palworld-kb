#!/usr/bin/env python3
"""
Palworld KB — Lightweight validation script.
Checks frontmatter, IDs, source documents, links, and conventions.

Adapted from SJC_intel's validate.py pattern.
"""
import os
import re
import sys
import yaml

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
exit_code = 0

VALID_RECORD_TYPES = {"topic", "mechanic", "progression", "entity", "troubleshooting", "version"}
VALID_ENTITY_TYPES = {"pal", "item", "structure", "location"}
VALID_RECORD_DEPTHS = {1, 2, 3}
VALID_STATUSES = {"current", "partially-current", "version-unknown", "superseded", "historical", "needs-verification"}
VALID_CONFIDENCES = {"unverified", "source_confirmed", "cross_referenced", "contested"}
VALID_PUBLISHER_TYPES = {"official_developer", "platform", "wiki", "news", "guide", "community", "youtuber", "database"}
VALID_CLAIM_STATUSES = {"active", "superseded", "deprecated", "experimental", "disputed"}
VALID_VERIFICATION_METHODS = {"official", "wiki", "direct-test", "community-testing", "reddit-consensus", "youtube-guide", "inferred"}
VALID_ELEMENTS = {"Neutral", "Fire", "Water", "Electric", "Grass", "Ice", "Ground", "Dark", "Dragon"}

REQUIRED_FRONTMATTER_KB = {"id", "title", "record_type", "game_version", "status", "confidence", "record_depth", "last_reviewed"}
REQUIRED_FRONTMATTER_PUBLISHER = {"id", "title", "url", "publisher_type", "confidence", "last_reviewed"}
REQUIRED_FRONTMATTER_DOCUMENT = {"id", "publisher_id", "title", "url", "source_type", "summary"}

SECTION_TYPE_PREFIXES = ["## Fact:", "## Procedure:", "## Recommendation:", "## Anecdote:", "## Open Question:"]
SOURCE_TAG_RE = re.compile(r'\{source:\s*([^}]+)\}')
CONFIDENCE_TAG_RE = re.compile(r'\{confidence:\s*([^}]+)\}')
CLAIM_STATUS_TAG_RE = re.compile(r'\{claim_status:\s*([^}]+)\}')
VERIFICATION_METHOD_TAG_RE = re.compile(r'\{verification_method:\s*\[([^\]]+)\]\}')
GAME_VERSION_TAG_RE = re.compile(r'\{game_version:\s*([^}]+)\}')
ID_RE = re.compile(r'^PW-(TOP|MECH|PROC|ENT-PAL|ENT-ITEM|ENT-STR|ENT-LOC|TROUBLE|VER)-[a-z0-9-]+$')
DOC_ID_RE = re.compile(r'^doc-[a-z0-9-]+$')
PUBLISHER_ID_RE = re.compile(r'^publisher-[a-z0-9-]+$')
INTERNAL_LINK_RE = re.compile(r'\]\(([^)]+)\)')


def check(description, ok, detail=""):
    global exit_code
    status = "PASS" if ok else "FAIL"
    if not ok:
        exit_code = 1
    print(f"  [{status}] {description}" + (f" — {detail}" if detail else ""))


def get_all_kb_files():
    kb_dir = os.path.join(REPO_ROOT, "kb")
    files = []
    for root, dirs, fnames in os.walk(kb_dir):
        for fname in fnames:
            if fname.endswith(".md") and fname not in ("_index.yaml", "README.md"):
                files.append(os.path.join(root, fname))
    return sorted(files)


def get_all_publisher_files():
    pub_dir = os.path.join(REPO_ROOT, "sources", "publishers")
    files = []
    if os.path.isdir(pub_dir):
        for fname in sorted(os.listdir(pub_dir)):
            if fname.endswith(".md"):
                files.append(os.path.join(pub_dir, fname))
    return files


def get_all_document_files():
    doc_dir = os.path.join(REPO_ROOT, "sources", "documents")
    files = []
    if os.path.isdir(doc_dir):
        for fname in sorted(os.listdir(doc_dir)):
            if fname.endswith(".md") and fname != "README.md":
                files.append(os.path.join(doc_dir, fname))
    return files


def parse_frontmatter(path):
    try:
        with open(path) as f:
            content = f.read()
    except Exception as e:
        return None, None, str(e)

    if not content.startswith("---"):
        return None, content, "No frontmatter (must start with ---)"

    parts = content.split("---", 2)
    if len(parts) < 3:
        return None, content, "Incomplete frontmatter delimiters"

    try:
        fm = yaml.safe_load(parts[1])
    except Exception as e:
        return None, parts[2], f"YAML parse error: {e}"

    if not isinstance(fm, dict):
        return None, parts[2], "Frontmatter is not a dictionary"

    return fm, parts[2], None


def extract_source_ids(body):
    return SOURCE_TAG_RE.findall(body)


def extract_confidence_tags(body):
    return CONFIDENCE_TAG_RE.findall(body)


def extract_internal_links(body):
    return INTERNAL_LINK_RE.findall(body)


def main():
    global exit_code
    print("Palworld KB Validation")
    print("=" * 60)

    # Collect all file sets
    kb_files = get_all_kb_files()
    publisher_files = get_all_publisher_files()
    document_files = get_all_document_files()

    # Build ID maps
    publisher_ids = set()
    document_ids = set()
    all_known_ids = set()

    for fpath in publisher_files:
        fm, body, err = parse_frontmatter(fpath)
        if fm:
            fid = fm.get("id")
            if fid:
                publisher_ids.add(fid)
                all_known_ids.add(fid)

    for fpath in document_files:
        fm, body, err = parse_frontmatter(fpath)
        if fm:
            fid = fm.get("id")
            if fid:
                document_ids.add(fid)
                all_known_ids.add(fid)

    for fpath in kb_files:
        fm, body, err = parse_frontmatter(fpath)
        if fm:
            fid = fm.get("id")
            if fid:
                all_known_ids.add(fid)

    # =============================================
    # 1. Validate publisher files
    # =============================================
    print("\n1. Publisher Record Validation")
    for fpath in publisher_files:
        fname = os.path.basename(fpath)
        fm, body, err = parse_frontmatter(fpath)

        if err:
            check(f"  {fname}: {err}", False)
            continue

        check(f"  {fname}: frontmatter parses", True)

        for field in REQUIRED_FRONTMATTER_PUBLISHER:
            if field not in fm or fm[field] is None:
                check(f"    Missing required field: {field}", False)

        conf = fm.get("confidence")
        if conf and conf not in VALID_CONFIDENCES:
            check(f"    Invalid confidence: {conf}", False)

        ptype = fm.get("publisher_type")
        if ptype and ptype not in VALID_PUBLISHER_TYPES:
            check(f"    Invalid publisher_type: {ptype}", False)

        expected_id = fname.replace(".md", "")
        actual_id = fm.get("id")
        if actual_id and actual_id != expected_id:
            check(f"    ID mismatch: frontmatter '{actual_id}' != filename '{expected_id}'", False)

    # =============================================
    # 2. Validate document files
    # =============================================
    print("\n2. Document Record Validation")
    for fpath in document_files:
        fname = os.path.basename(fpath)
        fm, body, err = parse_frontmatter(fpath)

        if err:
            check(f"  {fname}: {err}", False)
            continue

        check(f"  {fname}: frontmatter parses", True)

        for field in REQUIRED_FRONTMATTER_DOCUMENT:
            if field not in fm or fm[field] is None:
                check(f"    Missing required field: {field}", False)

        # Document ID format
        did = fm.get("id")
        if did and not DOC_ID_RE.match(did):
            check(f"    Invalid document ID format: {did}", False)

        # Publisher ID exists
        pid = fm.get("publisher_id")
        if pid and pid not in publisher_ids:
            check(f"    Unknown publisher_id: {pid}", False)

        expected_id = fname.replace(".md", "")
        actual_id = fm.get("id")
        if actual_id and actual_id != expected_id:
            check(f"    ID mismatch: frontmatter '{actual_id}' != filename '{expected_id}'", False)

    # =============================================
    # 3. Validate KB files
    # =============================================
    print("\n3. KB File Frontmatter Validation")
    for fpath in kb_files:
        rel_path = os.path.relpath(fpath, REPO_ROOT)
        fm, body, err = parse_frontmatter(fpath)

        if err:
            check(f"  {rel_path}: {err}", False)
            continue

        check(f"  {rel_path}: frontmatter parses", True)

        for field in REQUIRED_FRONTMATTER_KB:
            if field not in fm or fm[field] is None:
                check(f"    Missing required field: {field}", False)

        rt = fm.get("record_type")
        if rt and rt not in VALID_RECORD_TYPES:
            check(f"    Invalid record_type: {rt}", False)

        if rt == "entity":
            et = fm.get("entity_type")
            if not et:
                check(f"    Entity missing entity_type", False)
            elif et not in VALID_ENTITY_TYPES:
                check(f"    Invalid entity_type: {et}", False)

        status = fm.get("status")
        if status and status not in VALID_STATUSES:
            check(f"    Invalid status: {status}", False)

        conf = fm.get("confidence")
        if conf and conf not in VALID_CONFIDENCES:
            check(f"    Invalid confidence: {conf}", False)

        fid = fm.get("id")
        if fid:
            if not ID_RE.match(fid):
                check(f"    Invalid ID format: {fid}", False)

        # Record depth
        rd = fm.get("record_depth")
        if rd is not None:
            try:
                rd_int = int(rd)
                if rd_int not in VALID_RECORD_DEPTHS:
                    check(f"    Invalid record_depth: {rd}", False)
            except (ValueError, TypeError):
                check(f"    record_depth must be an integer", False)

        # Elements validation (plural)
        elements = fm.get("elements")
        if elements is not None:
            if not isinstance(elements, list):
                check(f"    elements must be a list", False)
            else:
                for elem in elements:
                    if elem not in VALID_ELEMENTS:
                        check(f"    Invalid element: '{elem}'", False)

        # Aliases (optional, no warning on empty)
        aliases = fm.get("aliases")
        if aliases is not None and not isinstance(aliases, list):
            check(f"    aliases must be a list", False)

        related = fm.get("related")
        if related is not None and not isinstance(related, list):
            check(f"    related must be a list", False)

        # path validation for Level 1 index-only records
        # (path check is done in a separate pass using _index.yaml entries)

    # =============================================
    # 4. Path validation for _index.yaml entries
    # =============================================
    print("\n4. Index Path Validation")
    index_dirs = [
        os.path.join(REPO_ROOT, "kb", "entities"),
        os.path.join(REPO_ROOT, "kb", "topics"),
        os.path.join(REPO_ROOT, "kb", "mechanics"),
        os.path.join(REPO_ROOT, "kb", "progression"),
        os.path.join(REPO_ROOT, "kb", "troubleshooting"),
        os.path.join(REPO_ROOT, "kb", "versions"),
    ]
    for idx_dir in index_dirs:
        idx_path = os.path.join(idx_dir, "_index.yaml")
        if not os.path.exists(idx_path):
            continue
        with open(idx_path) as f:
            try:
                idx_data = yaml.safe_load(f)
            except Exception:
                continue
        if not idx_data:
            continue
        # Determine the record list key
        for list_key in ("entities", "topics", "mechanics", "progression", "troubleshooting", "versions"):
            entries = idx_data.get(list_key, [])
            for entry in entries:
                p = entry.get("path")
                rd = entry.get("record_depth", 1)
                if rd == 1:
                    # Level 1: path must be null
                    if p is not None:
                        check(f"    {entry.get('id')}: Level 1 but path is not null ('{p}')", False)
                else:
                    # Level 2+: path must exist
                    if not p:
                        check(f"    {entry.get('id')}: Level {rd} but path is null/missing", False)
                    else:
                        full_path = os.path.normpath(os.path.join(idx_dir, p))
                        if not os.path.exists(full_path):
                            check(f"    {entry.get('id')}: path '{p}' resolves to missing file", False)

    # =============================================
    # 5. Duplicate ID Check
    # =============================================
    print("\n4. Duplicate ID Check")
    seen_ids = {}
    dupes_found = False
    all_files = kb_files + publisher_files + document_files
    for fpath in all_files:
        rel_path = os.path.relpath(fpath, REPO_ROOT)
        fm, body, err = parse_frontmatter(fpath)
        if fm and fm.get("id"):
            fid = fm["id"]
            if fid in seen_ids:
                check(f"  Duplicate ID '{fid}' in {rel_path} and {seen_ids[fid]}", False)
                dupes_found = True
            else:
                seen_ids[fid] = rel_path
    if not dupes_found:
        check("  No duplicate IDs found", True)

    # =============================================
    # 5. Source reference validation (KB -> documents)
    # =============================================
    print("\n6. KB Source Reference Validation")
    for fpath in kb_files:
        rel_path = os.path.relpath(fpath, REPO_ROOT)
        fm, body, err = parse_frontmatter(fpath)
        if err or body is None:
            continue

        source_refs = extract_source_ids(body)
        for src in source_refs:
            src = src.strip()
            if src and src not in document_ids:
                check(f"  {rel_path}: unknown document source '{src}'", False)

    # =============================================
    # 6. Confidence tag validation
    # =============================================
    print("\n7. Confidence Tag Validation")
    for fpath in kb_files:
        rel_path = os.path.relpath(fpath, REPO_ROOT)
        fm, body, err = parse_frontmatter(fpath)
        if err or body is None:
            continue

        conf_tags = extract_confidence_tags(body)
        for tag in conf_tags:
            tag = tag.strip()
            if tag and tag not in VALID_CONFIDENCES:
                check(f"  {rel_path}: invalid confidence value '{tag}'", False)

    # =============================================
    # 7. superseded_by resolution
    # =============================================
    print("\n8. superseded_by Resolution")
    for fpath in all_files:
        rel_path = os.path.relpath(fpath, REPO_ROOT)
        fm, body, err = parse_frontmatter(fpath)
        if fm:
            sb = fm.get("superseded_by")
            if sb and sb.strip() and sb not in all_known_ids:
                check(f"  {rel_path}: superseded_by '{sb}' not found", False)

    # =============================================
    # 8. claim_status tag validation
    # =============================================
    print("\n9. claim_status Tag Validation")
    for fpath in kb_files:
        rel_path = os.path.relpath(fpath, REPO_ROOT)
        fm, body, err = parse_frontmatter(fpath)
        if err or body is None:
            continue

        cs_tags = CLAIM_STATUS_TAG_RE.findall(body)
        for tag in cs_tags:
            tag = tag.strip()
            if tag and tag not in VALID_CLAIM_STATUSES:
                check(f"  {rel_path}: invalid claim_status '{tag}'", False)

    # =============================================
    # 9. verification_method tag validation
    # =============================================
    print("\n10. verification_method Tag Validation")
    for fpath in kb_files:
        rel_path = os.path.relpath(fpath, REPO_ROOT)
        fm, body, err = parse_frontmatter(fpath)
        if err or body is None:
            continue

        vm_tags = VERIFICATION_METHOD_TAG_RE.findall(body)
        for tag_str in vm_tags:
            methods = [m.strip() for m in tag_str.split(",")]
            for m in methods:
                if m and m not in VALID_VERIFICATION_METHODS:
                    check(f"  {rel_path}: invalid verification_method '{m}'", False)

    # =============================================
    # 10. Internal link validation
    # =============================================
    print("\n11. Internal Link Validation")
    for fpath in all_files:
        rel_path = os.path.relpath(fpath, REPO_ROOT)
        fm, body, err = parse_frontmatter(fpath)
        if err or body is None:
            continue

        links = extract_internal_links(body)
        for link in links:
            if link.startswith("http") or link.startswith("#") or link.startswith("mailto:"):
                continue
            link_dir = os.path.dirname(fpath)
            target = os.path.normpath(os.path.join(link_dir, link))
            if not os.path.exists(target):
                check(f"  {rel_path}: broken link '{link}' -> {os.path.relpath(target, REPO_ROOT)}", False)

    # =============================================
    # 9. Section type prefix check
    # =============================================
    print("\n12. Section Type Prefix Check")
    for fpath in kb_files:
        rel_path = os.path.relpath(fpath, REPO_ROOT)
        fm, body, err = parse_frontmatter(fpath)
        if err or body is None:
            continue

        lines = body.strip().split("\n")
        for line in lines:
            stripped = line.strip()
            if stripped.startswith("## ") and not any(stripped.startswith(p) for p in SECTION_TYPE_PREFIXES):
                if stripped != "## Overview" and stripped != "## Related":
                    check(f"  {rel_path}: non-prefixed section '{stripped}'", True)

    # =============================================
    # 10. Version tag counts
    # =============================================
    print("\n13. Game Version Tags")
    version_tagged_sections = 0
    total_version_specific = 0
    for fpath in kb_files:
        fm, body, err = parse_frontmatter(fpath)
        if err or body is None:
            continue

        gv_tags = GAME_VERSION_TAG_RE.findall(body)
        total_version_specific += len(gv_tags)

        fm_gv = fm.get("game_version")
        if fm_gv and fm_gv not in ("unknown", "0.x.x"):
            version_tagged_sections += 1

    check(f"  Frontmatter version set on {version_tagged_sections}/{len(kb_files)} files", True)
    check(f"  Found {total_version_specific} section-level version tags", True)

    # =============================================
    # Summary
    # =============================================
    print(f"\n{'=' * 60}")
    total_files = len(kb_files) + len(publisher_files) + len(document_files)
    print(f"Files checked: {total_files} ({len(kb_files)} KB, {len(publisher_files)} publisher, {len(document_files)} document)")
    print(f"Result: {'ALL CHECKS PASSED' if exit_code == 0 else f'{exit_code} FAILURES DETECTED'}")

    # Operational evidence is part of the repository's normal validation surface.
    from validate_agent_outputs import main as validate_agent_outputs
    if validate_agent_outputs():
        exit_code = 1
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
