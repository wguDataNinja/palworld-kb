#!/usr/bin/env python3
"""
wiki.gg entity fetcher and parser for the Palworld KB.

Fetches a wiki.gg page via the MediaWiki API, parses the infobox,
and writes source-shaped + normalized proposal artifacts.

Usage:
    uv run python scripts/fetch_wiki_entity.py <page-title> [--output-dir <path>]

Pilot batch:
    uv run python scripts/fetch_wiki_entity.py --pilot
"""

from __future__ import annotations

import argparse
import os
import sys
from typing import Any


REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO_ROOT)

import yaml

from palworld_kb.acquisition.web.wiki_gg_client import WikiGGClient
from palworld_kb.acquisition.web.wiki_gg_parser import (
    parse_infobox,
    extract_source_fields,
    get_unrecognized,
    get_warnings,
)
from palworld_kb.acquisition.web.wiki_gg_normalizer import normalize_pal_source, build_proposal


DEFAULT_OUTPUT = os.path.join(REPO_ROOT, "_internal", "raw", "wiki-gg", "pilot")
PROPOSALS_DIR = os.path.join(REPO_ROOT, "_internal", "proposals", "factual", "wiki-gg-pal-pilot")

PILOT_PALS = [
    "Nitewing",
    "Vanwyrm",
    "Beakon",
    "Ragnahawk",
    "Lamball",
    "Cattiva",
    "Jetragon",
    "Verdash",
    "Anubis",
    "Foxparks Cryst",
]


def process_page(client: WikiGGClient, page_title: str, output_dir: str) -> dict[str, Any]:
    slug = page_title.lower().replace(" ", "-").replace("'", "")
    result: dict[str, Any] = {"page_title": page_title, "slug": slug, "status": "ok"}

    try:
        api_response = client.fetch_page(page_title)
    except Exception as exc:
        result["status"] = "fetch_failed"
        result["error"] = str(exc)
        return result

    metadata = client.extract_metadata(api_response, page_title)
    paths = client.save_raw_snapshot(output_dir, slug, api_response, metadata)
    result["raw_snapshot"] = paths

    html = api_response.get("parse", {}).get("text", {}).get("*", "")
    if not html:
        result["status"] = "no_html"
        return result

    parsed = parse_infobox(html)
    result["parse_error"] = parsed.get("_parse_error")
    result["warnings"] = get_warnings(parsed)
    result["unrecognized"] = get_unrecognized(parsed)

    source_fields = extract_source_fields(parsed)
    result["source_fields"] = source_fields

    normalized = normalize_pal_source(source_fields, metadata)
    result["normalized_fields"] = normalized["normalized_fields"]
    result["evidence"] = normalized["evidence"]
    result["normalize_warnings"] = normalized["parse_warnings"]
    result["unmapped"] = normalized["unmapped_source_fields"]

    # Build entity ID
    entity_id = _title_to_entity_id(page_title)
    proposal = build_proposal(
        entity_id=entity_id,
        canonical_name=page_title,
        normalized_fields=normalized["normalized_fields"],
        source_metadata=metadata,
        evidence=normalized["evidence"],
        parse_warnings=normalized["parse_warnings"] + get_warnings(parsed),
        unmapped_source_fields=normalized["unmapped_source_fields"] + get_unrecognized(parsed),
    )

    os.makedirs(PROPOSALS_DIR, exist_ok=True)
    proposal_path = os.path.join(PROPOSALS_DIR, f"{slug}.yaml")
    with open(proposal_path, "w") as f:
        yaml.dump(proposal, f, default_flow_style=False, sort_keys=True, allow_unicode=True)
    result["proposal_path"] = proposal_path

    return result


def _title_to_entity_id(title: str) -> str:
    slug = title.lower().replace(" ", "-").replace("'", "")
    if title == "Foxparks Cryst":
        return "PW-ENT-PAL-foxparks-cryst"
    return f"PW-ENT-PAL-{slug}"


def run_pilot(output_dir: str) -> None:
    client = WikiGGClient()
    results = []
    for i, page_title in enumerate(PILOT_PALS):
        print(f"[{i+1}/{len(PILOT_PALS)}] Fetching: {page_title}")
        result = process_page(client, page_title, output_dir)
        results.append(result)
        status = "OK" if result["status"] == "ok" else f"FAIL ({result.get('status')})"
        fields = len(result.get("normalized_fields", {}))
        warnings = len(result.get("warnings", [])) + len(result.get("normalize_warnings", []))
        print(f"  → {status} | fields={fields} | warnings={warnings}")
        if result.get("unrecognized"):
            for u in result["unrecognized"][:3]:
                print(f"    unrecognized: {u}")

    summary_path = os.path.join(PROPOSALS_DIR, "pilot-summary.yaml")
    summary = {
        "pilot_pals": PILOT_PALS,
        "results": [
            {
                "page_title": r["page_title"],
                "status": r["status"],
                "field_count": len(r.get("normalized_fields", {})),
                "warnings": r.get("warnings", []) + r.get("normalize_warnings", []),
                "unrecognized": r.get("unrecognized", []),
                "proposal_path": r.get("proposal_path", ""),
            }
            for r in results
        ],
    }
    with open(summary_path, "w") as f:
        yaml.dump(summary, f, default_flow_style=False, sort_keys=True)
    print(f"\nPilot summary: {summary_path}")

    passed = sum(1 for r in results if r["status"] == "ok")
    print(f"Passed: {passed}/{len(PILOT_PALS)}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Fetch and parse a wiki.gg entity page")
    parser.add_argument("page_title", nargs="?", help="Wiki.gg page title")
    parser.add_argument("--output-dir", default=DEFAULT_OUTPUT, help="Raw snapshot output directory")
    parser.add_argument("--pilot", action="store_true", help="Run the 10-Pal pilot batch")
    args = parser.parse_args()

    if args.pilot:
        run_pilot(args.output_dir)
        return 0

    if not args.page_title:
        parser.print_help()
        return 1

    client = WikiGGClient()
    result = process_page(client, args.page_title, args.output_dir)
    print(f"Status: {result['status']}")
    if result.get("normalized_fields"):
        print(yaml.dump(result["normalized_fields"], default_flow_style=False))
    if result.get("warnings"):
        for w in result["warnings"]:
            print(f"WARNING: {w}")
    if result.get("unmapped"):
        for u in result["unmapped"]:
            print(f"UNMAPPED: {u}")
    return 0 if result["status"] == "ok" else 1


if __name__ == "__main__":
    raise SystemExit(main())
