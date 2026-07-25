#!/usr/bin/env python3
"""
Generate missing source document records for Pal entity files.

Each untracked Pal record in kb/entities/pals/ contains a 'sources' frontmatter
field with the page_title, url, revision_id, page_id, and retrieved_at from the
wiki.gg acquisition. The corresponding source document record at
sources/documents/doc-wiki-gg-{slug}.md was never created.

This script reads the Pal records, collects all unique missing source document
references, and generates the source documents deterministically from the
retained provenance data.

Usage:
    python3 scripts/generate_missing_source_docs.py
"""
from __future__ import annotations

import os
import sys
from datetime import datetime

import yaml

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PALS_DIR = os.path.join(REPO_ROOT, "kb", "entities", "pals")
DOCS_DIR = os.path.join(REPO_ROOT, "sources", "documents")

PUBLISHER_ID = "publisher-wiki-gg"
SOURCE_TYPE = "wiki_page"


def _load_frontmatter(path: str) -> dict | None:
    with open(path) as f:
        content = f.read()
    if not content.startswith("---"):
        return None
    parts = content.split("---", 2)
    if len(parts) < 3:
        return None
    fm = yaml.safe_load(parts[1])
    return fm if isinstance(fm, dict) else None


def _make_title_from_slug(slug: str) -> str:
    """Convert 'azurobe-cryst' to 'Azurobe Cryst — Palworld Wiki'."""
    name = slug.replace("-", " ").title()
    return f"{name} — Palworld Wiki"


def _make_source_id(slug: str) -> str:
    return f"doc-wiki-gg-{slug}"


def _existing_doc_ids() -> set[str]:
    ids = set()
    if not os.path.isdir(DOCS_DIR):
        return ids
    for f in os.listdir(DOCS_DIR):
        if f.endswith(".md"):
            ids.add(f.replace(".md", ""))
    return ids


def generate_missing_docs(dry_run: bool = False) -> list[dict]:
    existing = _existing_doc_ids()
    missing_pal_data: dict[str, dict] = {}
    records_created = []

    for fname in sorted(os.listdir(PALS_DIR)):
        if not fname.endswith(".md"):
            continue
        slug = fname.replace(".md", "")
        source_id = _make_source_id(slug)

        if source_id in existing:
            continue

        fm = _load_frontmatter(os.path.join(PALS_DIR, fname))
        if not fm:
            continue

        sources = fm.get("sources", [])
        pal_id = fm.get("id", "")
        pal_title = fm.get("title", "")

        source_data = None
        for s in sources if isinstance(sources, list) else []:
            if isinstance(s, dict) and s.get("source_document_id") == source_id:
                source_data = s
                break

        if source_data is None and sources and isinstance(sources[0], dict):
            source_data = sources[0]

        if source_data is None:
            print(f"  WARNING: {slug} has no matching source data in 'sources' field, skipping")
            continue

        missing_pal_data[source_id] = {
            "slug": slug,
            "pal_id": pal_id,
            "pal_title": pal_title,
            "source_data": source_data,
        }

    print(f"Found {len(missing_pal_data)} missing source document records")

    for source_id, pal_data in sorted(missing_pal_data.items()):
        sd = pal_data["source_data"]
        page_title = sd.get("page_title", _make_title_from_slug(pal_data["slug"]))
        url = sd.get("url", f"https://palworld.wiki.gg/wiki/{page_title.replace(' ', '_')}")
        revision_id = sd.get("revision_id", "")
        retrieved_raw = sd.get("retrieved_at", "")

        ingestion_date = retrieved_raw[:10] if retrieved_raw else ""
        if not ingestion_date:
            ingestion_date = "2026-07-17"

        summary = f"Wiki page for {page_title}: acquired via wiki.gg API during base acquisition."

        kb_files = [pal_data["pal_id"]] if pal_data["pal_id"] else []
        topics = [pal_data["slug"], "pals"]

        doc = {
            "id": source_id,
            "publisher_id": PUBLISHER_ID,
            "title": f"{page_title} — Palworld Wiki",
            "url": url,
            "source_type": SOURCE_TYPE,
            "published_date": None,
            "ingestion_date": ingestion_date,
            "game_version": None,
            "summary": summary,
            "topics": topics,
            "relevant_sections": [],
            "contradictions_or_concerns": [],
            "kb_files": kb_files,
        }

        if revision_id:
            doc["revision_id"] = str(revision_id)

        filepath = os.path.join(DOCS_DIR, f"{source_id}.md")
        records_created.append({"path": filepath, "doc": doc})

        if not dry_run:
            frontmatter_yaml = yaml.dump(
                doc,
                sort_keys=False,
                Dumper=yaml.SafeDumper,
                default_flow_style=False,
                allow_unicode=True,
            )
            with open(filepath, "w") as f:
                f.write(f"---\n{frontmatter_yaml}---\n")
            print(f"  CREATED {source_id}.md")

    return records_created


if __name__ == "__main__":
    dry_run = "--dry-run" in sys.argv
    if dry_run:
        print("DRY RUN — no files will be created")
    else:
        os.makedirs(DOCS_DIR, exist_ok=True)
    print(f"Scanning Pal records in {PALS_DIR}")
    print(f"Scanning existing docs in {DOCS_DIR}")
    generate_missing_docs(dry_run=dry_run)
    print("Done")
