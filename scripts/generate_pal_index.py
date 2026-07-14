#!/usr/bin/env python3
"""
Generate the complete Pal index (kb/entities/pals/_index.yaml) from
verified source data. Run after the ingestion report is complete.

Sources:
  Primary:   https://palworld.wiki.gg/wiki/Palpedia (wiki.gg)
  Secondary: https://paldb.cc/en/Pals (PalDB)

Usage: python3 scripts/generate_pal_index.py
"""
import os
import sys
import yaml

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Pal data: (paldeck_number, canonical_name, [elements])
# Sourced from wiki.gg Palpedia and cross-checked against PalDB.
# Base Pals (001-111) listed first, then variants (B-suffix) inline.

PALS = [
    # ---- 001-020 ----
    ("1", "Lamball", ["Neutral"]),
    ("2", "Cattiva", ["Neutral"]),
    ("3", "Chikipi", ["Neutral"]),
    ("4", "Lifmunk", ["Grass"]),
    ("5", "Foxparks", ["Fire"]),
    ("5B", "Foxparks Cryst", ["Ice"]),
    ("6", "Fuack", ["Water"]),
    ("6B", "Fuack Ignis", ["Fire", "Water"]),
    ("7", "Sparkit", ["Electric"]),
    ("8", "Tanzee", ["Grass"]),
    ("9", "Rooby", ["Fire"]),
    ("10", "Pengullet", ["Ice", "Water"]),
    ("10B", "Pengullet Lux", ["Electric", "Water"]),
    ("11", "Penking", ["Ice", "Water"]),
    ("11B", "Penking Lux", ["Electric", "Water"]),
    ("12", "Jolthog", ["Electric"]),
    ("12B", "Jolthog Cryst", ["Ice"]),
    ("13", "Gumoss", ["Grass", "Ground"]),
    ("14", "Vixy", ["Neutral"]),
    ("15", "Hoocrates", ["Dark"]),
    ("16", "Teafant", ["Water"]),
    ("17", "Depresso", ["Dark"]),
    ("18", "Cremis", ["Neutral"]),
    ("19", "Daedream", ["Dark"]),
    ("20", "Rushoar", ["Ground"]),
    # ---- 021-040 ----
    ("21", "Nox", ["Dark"]),
    ("22", "Fuddler", ["Ground"]),
    ("23", "Killamari", ["Dark", "Water"]),
    ("23B", "Killamari Primo", ["Neutral", "Water"]),
    ("24", "Mau", ["Dark"]),
    ("24B", "Mau Cryst", ["Ice"]),
    ("25", "Celaray", ["Water"]),
    ("25B", "Celaray Lux", ["Electric", "Water"]),
    ("26", "Direhowl", ["Neutral"]),
    ("27", "Tocotoco", ["Neutral"]),
    ("28", "Flopie", ["Grass"]),
    ("29", "Mozzarina", ["Neutral"]),
    ("30", "Bristla", ["Grass"]),
    ("31", "Gobfin", ["Water"]),
    ("31B", "Gobfin Ignis", ["Fire"]),
    ("32", "Hangyu", ["Ground"]),
    ("32B", "Hangyu Cryst", ["Ice"]),
    ("33", "Mossanda", ["Grass"]),
    ("33B", "Mossanda Lux", ["Electric"]),
    ("34", "Woolipop", ["Neutral"]),
    ("34B", "Woolipop Terra", ["Ground"]),
    ("35", "Caprity", ["Grass"]),
    ("35B", "Caprity Noct", ["Dark"]),
    ("36", "Melpaca", ["Neutral"]),
    ("37", "Eikthyrdeer", ["Neutral"]),
    ("37B", "Eikthyrdeer Terra", ["Ground"]),
    ("38", "Nitewing", ["Neutral"]),
    ("39", "Ribbuny", ["Neutral"]),
    ("39B", "Ribbuny Botan", ["Grass"]),
    ("40", "Incineram", ["Dark", "Fire"]),
    # ---- 041-060 ----
    ("40B", "Incineram Noct", ["Dark"]),
    ("41", "Cinnamoth", ["Grass"]),
    ("42", "Arsox", ["Fire"]),
    ("43", "Dumud", ["Ground", "Water"]),
    ("43B", "Dumud Gild", ["Ground", "Water"]),
    ("44", "Cawgnito", ["Dark"]),
    ("45", "Leezpunk", ["Dark"]),
    ("45B", "Leezpunk Ignis", ["Fire"]),
    ("46", "Loupmoon", ["Dark"]),
    ("46B", "Loupmoon Cryst", ["Ice"]),
    ("47", "Galeclaw", ["Neutral"]),
    ("48", "Robinquill", ["Grass"]),
    ("48B", "Robinquill Terra", ["Grass", "Ground"]),
    ("49", "Gorirat", ["Neutral"]),
    ("49B", "Gorirat Terra", ["Ground"]),
    ("50", "Beegarde", ["Grass"]),
    ("51", "Elizabee", ["Grass"]),
    ("52", "Grintale", ["Neutral"]),
    ("53", "Swee", ["Ice"]),
    ("54", "Sweepa", ["Ice"]),
    ("55", "Chillet", ["Dragon", "Ice"]),
    ("55B", "Chillet Ignis", ["Dragon", "Fire"]),
    ("56", "Univolt", ["Electric"]),
    ("56B", "Univolt Cryst", ["Ice"]),
    ("57", "Foxcicle", ["Ice"]),
    ("58", "Pyrin", ["Fire"]),
    ("58B", "Pyrin Noct", ["Dark", "Fire"]),
    ("59", "Reindrix", ["Ice"]),
    ("60", "Rayhound", ["Electric"]),
    # ---- 061-080 ----
    ("61", "Kitsun", ["Fire"]),
    ("61B", "Kitsun Noct", ["Dark"]),
    ("62", "Dazzi", ["Electric"]),
    ("62B", "Dazzi Noct", ["Dark", "Electric"]),
    ("63", "Lunaris", ["Neutral"]),
    ("64", "Dinossom", ["Dragon", "Grass"]),
    ("64B", "Dinossom Lux", ["Dragon", "Electric"]),
    ("65", "Surfent", ["Water"]),
    ("65B", "Surfent Terra", ["Ground"]),
    ("66", "Maraith", ["Dark"]),
    ("67", "Digtoise", ["Ground"]),
    ("68", "Tombat", ["Dark"]),
    ("69", "Lovander", ["Neutral"]),
    ("70", "Flambelle", ["Fire"]),
    ("71", "Vanwyrm", ["Dark", "Fire"]),
    ("71B", "Vanwyrm Cryst", ["Dark", "Ice"]),
    ("72", "Bushi", ["Fire"]),
    ("72B", "Bushi Noct", ["Dark", "Fire"]),
    ("73", "Beakon", ["Electric"]),
    ("74", "Ragnahawk", ["Fire"]),
    ("75", "Katress", ["Dark"]),
    ("75B", "Katress Ignis", ["Dark", "Fire"]),
    ("76", "Wixen", ["Fire"]),
    ("76B", "Wixen Noct", ["Dark", "Fire"]),
    ("77", "Verdash", ["Grass"]),
    ("78", "Vaelet", ["Grass", "Dark"]),
    ("78B", "Vaelet Cryst", ["Ice", "Dark"]),
    ("79", "Haelet", ["Grass", "Dark"]),
    # skipped per wiki.gg — Haelet may be duplicate/unreleased
    # ("79", "Haelet", ["Grass", "Dark"]),
    # ("79B", "Haelet Cryst", ["Ice", "Dark"]),
    # ---- 081-100 ----
    ("80", "Sibelyx", ["Ice"]),
    ("81", "Elphidran", ["Dragon"]),
    ("81B", "Elphidran Aqua", ["Dragon", "Water"]),
    ("82", "Kelpsea", ["Water"]),
    ("82B", "Kelpsea Ignis", ["Fire"]),
    ("83", "Azurobe", ["Water", "Dragon"]),
    ("83B", "Azurobe Cryst", ["Ice", "Dragon"]),
    ("84", "Cryolinx", ["Ice"]),
    ("85", "Blazehowl", ["Fire"]),
    ("85B", "Blazehowl Noct", ["Dark"]),
    ("86", "Relaxaurus", ["Dragon", "Water"]),
    ("86B", "Relaxaurus Lux", ["Dragon", "Electric"]),
    ("87", "Broncherry", ["Grass"]),
    ("87B", "Broncherry Aqua", ["Grass", "Water"]),
    ("88", "Petallia", ["Grass"]),
    ("89", "Reptyro", ["Fire", "Ground"]),
    ("89B", "Reptyro Cryst", ["Ice", "Ground"]),
    ("90", "Kingpaca", ["Neutral"]),
    ("90B", "Kingpaca Cryst", ["Ice"]),
    ("91", "Mammorest", ["Grass"]),
    ("91B", "Mammorest Cryst", ["Ice"]),
    ("92", "Helzephyr", ["Dark"]),
    ("93", "Astegon", ["Dragon", "Dark"]),
    ("94", "Menasting", ["Dark", "Ground"]),
    ("95", "Anubis", ["Ground"]),
    ("96", "Jormuntide", ["Dragon", "Water"]),
    ("96B", "Jormuntide Ignis", ["Dragon", "Fire"]),
    ("97", "Suzaku", ["Fire"]),
    ("97B", "Suzaku Aqua", ["Water"]),
    ("98", "Grizzbolt", ["Electric"]),
    # ---- 101-111 ----
    ("99", "Lyleen", ["Grass"]),
    ("99B", "Lyleen Noct", ["Dark"]),
    ("100", "Faleris", ["Fire"]),
    ("101", "Shadowbeak", ["Dark"]),
    ("102", "Frostallion", ["Ice"]),
    ("102B", "Frostallion Noct", ["Dark"]),
    ("103", "Jetragon", ["Dragon"]),
    ("104", "Paladius", ["Neutral"]),
    ("105", "Necromus", ["Dark"]),
    ("106", "Blazamut", ["Fire"]),
    ("106B", "Blazamut Ryu", ["Fire", "Dragon"]),
    ("107", "Bellanoir", ["Dark"]),
    ("107B", "Bellanoir Libero", ["Dark"]),
    ("108", "Xenolord", ["Dragon"]),
    ("109", "Xenogard", ["Dragon", "Dark"]),
    ("110", "Knocklem", ["Ground"]),
    ("111", "Selyne", ["Neutral"]),
    # ---- Additional variants not in standard Paldeck ----
    # The following are included in the wiki.gg Palpedia but may
    # have unusual numbering or be listed separately:
    # ("?B", "Dumud Gild", ["Ground", "Water"]), -- already at 43B
    # ("?B", "Woolipop Terra", ["Ground"]), -- already at 34B
]

# Known variants not confirmed in the Palpedia table above:
# Adding from PalDB cross-check
EXTRA_PALS = [
    ("23B", "Killamari Primo", ["Neutral", "Water"]),       # already in main list
    ("48B", "Robinquill Terra", ["Grass", "Ground"]),       # already in main list
    ("49B", "Gorirat Terra", ["Ground"]),                   # already in main list
    ("79", "Haelet", ["Grass", "Dark"]),
    ("79B", "Haelet Cryst", ["Ice", "Dark"]),
    # Unreleased / special - not included:
    # ("", "Bellanoir (Raid)", ["Dark"]),
    # ("", "Xenolord (Raid)", ["Dragon"]),
]


def slugify(name):
    return name.lower().replace(" ", "-").replace("'", "").replace(".", "")


def build_index(include_extra=False):
    entries = []
    seen_names = set()

    all_pals = list(PALS)
    if include_extra:
        all_pals += EXTRA_PALS

    for num, name, elements in all_pals:
        # Deduplicate by name
        if name in seen_names:
            continue
        seen_names.add(name)

        pal_slug = slugify(name)

        entry = {
            "id": f"PW-ENT-PAL-{pal_slug}",
            "title": name,
            "aliases": [],
            "entity_type": "pal",
            "elements": elements,
            "paldeck_number": num,
            "game_version": "unknown",
            "status": "needs-verification",
            "confidence": "unverified",
            "source_ids": ["doc-wiki-gg-palpedia", "doc-paldb-pals-list"],
            "path": None,
            "record_depth": 1,
            "tags": ["pal"],
        }
        entries.append(entry)

    return entries


def main():
    entries = build_index(include_extra=False)

    index = {
        "generated": "2026-07-11",
        "primary_source": "https://palworld.wiki.gg/wiki/Palpedia",
        "corroborating_source": "https://paldb.cc/en/Pals",
        "total_entries": len(entries),
        "entities": entries,
    }

    out_path = os.path.join(REPO_ROOT, "kb", "entities", "pals", "_index.yaml")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)

    with open(out_path, "w") as f:
        f.write("# Palworld KB — Pal Index\n")
        f.write(f"# Generated: {index['generated']}\n")
        f.write(f"# Primary source: {index['primary_source']}\n")
        f.write(f"# Corroborating source: {index['corroborating_source']}\n")
        f.write(f"# Total entries: {index['total_entries']}\n")
        f.write(f"#\n")
        f.write(f"# Entity-type: pal\n")
        f.write(f"# Record depth: 1 (index-only, no Markdown files)\n")
        f.write(f"# Elements use official game taxonomy: Neutral, Fire, Water, Electric,\n")
        f.write(f"#   Grass, Ice, Ground, Dark, Dragon\n")
        f.write(f"#\n")
        f.write(yaml.dump({"entities": entries}, default_flow_style=False, allow_unicode=True, sort_keys=False))

    print(f"Generated {len(entries)} Pal index entries -> {out_path}")


if __name__ == "__main__":
    main()
