#!/usr/bin/env python3
"""
Batch-fetch variant-form Pal pages from wiki.gg.

Fetches the 45 variant forms (Cryst, Ignis, Noct, Terra, Lux, Aqua,
Botan, Primo) that were not included in the original base-form acquisition.
Writes raw snapshots and proposals to the same locations used by
the full acquisition (wiki-gg-pal-all).

Usage:
    uv run python scripts/fetch_variant_batch.py
"""

from __future__ import annotations

import os
import sys
import time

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

# Match the full acquisition paths
RAW_OUTPUT_DIR = os.path.join(REPO_ROOT, "_internal", "raw", "wiki-gg", "pal-all")
PROPOSALS_DIR = os.path.join(REPO_ROOT, "_internal", "proposals", "factual", "wiki-gg-pal-all")

# Variant Pal titles to fetch (from _index.yaml gap analysis)
VARIANT_TITLES = [
    "Azurobe Cryst",
    "Blazehowl Noct",
    "Broncherry Aqua",
    "Bushi Noct",
    "Caprity Noct",
    "Celaray Lux",
    "Chillet Ignis",
    "Dazzi Noct",
    "Dinossom Lux",
    "Eikthyrdeer Terra",
    "Elphidran Aqua",
    "Foxparks Cryst",
    "Frostallion Noct",
    "Fuack Ignis",
    "Gobfin Ignis",
    "Gorirat Terra",
    "Hangyu Cryst",
    "Incineram Noct",
    "Jolthog Cryst",
    "Jormuntide Ignis",
    "Katress Ignis",
    "Kelpsea Ignis",
    "Killamari Primo",
    "Kingpaca Cryst",
    "Kitsun Noct",
    "Leezpunk Ignis",
    "Loupmoon Cryst",
    "Lyleen Noct",
    "Mammorest Cryst",
    "Mau Cryst",
    "Mossanda Lux",
    "Pengullet Lux",
    "Penking Lux",
    "Pyrin Noct",
    "Relaxaurus Lux",
    "Reptyro Cryst",
    "Ribbuny Botan",
    "Robinquill Terra",
    "Surfent Terra",
    "Suzaku Aqua",
    "Univolt Cryst",
    "Vaelet Cryst",
    "Vanwyrm Cryst",
    "Wixen Noct",
    "Woolipop Terra",
]


def _title_to_entity_id(title: str) -> str:
    slug = title.lower().replace(" ", "-").replace("'", "")
    return f"PW-ENT-PAL-{slug}"


def process_page(client: WikiGGClient, page_title: str) -> dict:
    slug = page_title.lower().replace(" ", "-").replace("'", "")
    result = {"page_title": page_title, "slug": slug, "status": "ok"}

    try:
        api_response = client.fetch_page(page_title)
    except Exception as exc:
        result["status"] = "fetch_failed"
        result["error"] = str(exc)
        return result

    metadata = client.extract_metadata(api_response, page_title)
    paths = client.save_raw_snapshot(RAW_OUTPUT_DIR, slug, api_response, metadata)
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


def main() -> int:
    print(f"=== Variant Batch Acquisition ===")
    print(f"Target: {len(VARIANT_TITLES)} variant Pal forms")
    print(f"Raw output: {RAW_OUTPUT_DIR}")
    print(f"Proposals output: {PROPOSALS_DIR}")
    print()

    client = WikiGGClient()
    results = []
    passed = 0
    failed = 0

    for i, page_title in enumerate(VARIANT_TITLES):
        print(f"[{i+1}/{len(VARIANT_TITLES)}] {page_title} ... ", end="", flush=True)
        result = process_page(client, page_title)
        results.append(result)

        if result["status"] == "ok":
            passed += 1
            fields = len(result.get("normalized_fields", {}))
            warnings = len(result.get("warnings", [])) + len(result.get("normalize_warnings", []))
            unmapped = len(result.get("unmapped", [])) + len(result.get("unrecognized", []))
            print(f"OK  fields={fields} warnings={warnings} unmapped={unmapped}")
        else:
            failed += 1
            print(f"FAIL ({result.get('status')}): {result.get('error', 'unknown')}")

        # Rate-limit: be nice to wiki.gg
        time.sleep(0.5)

    print()
    print("=== Summary ===")
    print(f"Passed: {passed}/{len(VARIANT_TITLES)}")
    print(f"Failed: {failed}/{len(VARIANT_TITLES)}")
    print()

    if failed > 0:
        print("Failed pages:")
        for r in results:
            if r["status"] != "ok":
                print(f"  {r['page_title']}: {r.get('error', r['status'])}")

    # Write batch summary
    summary_path = os.path.join(PROPOSALS_DIR, "variant-batch-summary.yaml")
    summary = {
        "batch": "variant-forms",
        "date": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "total": len(VARIANT_TITLES),
        "passed": passed,
        "failed": failed,
        "results": [
            {
                "page_title": r["page_title"],
                "status": r["status"],
                "field_count": len(r.get("normalized_fields", {})),
                "warnings": r.get("warnings", []) + r.get("normalize_warnings", []),
                "proposal_path": r.get("proposal_path", ""),
            }
            for r in results
        ],
    }
    with open(summary_path, "w") as f:
        yaml.dump(summary, f, default_flow_style=False, sort_keys=True)
    print(f"Summary written to: {summary_path}")

    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
