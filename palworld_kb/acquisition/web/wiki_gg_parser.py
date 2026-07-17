"""
wiki.gg HTML infobox and section parser for Pal pages.

Parses the rendered HTML returned by the MediaWiki API `action=parse` endpoint.
Targets the Druid infobox CSS classes used by the wiki.gg Pal template.
"""

from __future__ import annotations

import html as html_module
import re
from typing import Any

from bs4 import BeautifulSoup


WORK_TYPE_MAP = {
    "Kindling": "Kindling",
    "Watering": "Watering",
    "Planting": "Planting",
    "GeneratingElectricity": "Generating Electricity",
    "Handiwork": "Handiwork",
    "Gathering": "Gathering",
    "Lumbering": "Lumbering",
    "Mining": "Mining",
    "MedicineProduction": "Medicine Production",
    "Cooling": "Cooling",
    "Transporting": "Transporting",
    "Farming": "Farming",
}


def parse_infobox(html_text: str) -> dict[str, Any]:
    soup = BeautifulSoup(html_text, "html.parser")
    infobox = soup.find("aside", class_="druid-infobox")
    if not infobox:
        infobox = soup.find("div", class_="druid-infobox")
    if not infobox:
        return {"_parse_error": "infobox not found"}

    data: dict[str, Any] = {}
    unrecognized: list[str] = []
    warnings: list[str] = []

    for row in infobox.find_all("div", class_="druid-row"):
        row_classes = row.get("class", [])
        row_key = _extract_row_key(row_classes)
        if not row_key:
            continue

        label_el = row.find("div", class_="druid-label")
        label = label_el.get_text(" ", strip=True) if label_el else row_key

        toggleables = row.find_all("div", class_="druid-toggleable-data")
        value = None
        for td in toggleables:
            text = td.get_text(" ", strip=True)
            td_classes = td.get("class", [])
            is_empty = "druid-toggleable-data-empty" in td_classes
            if text and not is_empty:
                value = text
                break

        if value is None:
            continue

        mapped = _map_druid_row(row_key, label, value, row, warnings)
        if mapped is not None:
            key, parsed_value = mapped
            data[key] = parsed_value
        else:
            unrecognized.append(f"{row_key} ({label}): {value[:80]}")

    ws = _parse_work_suitability_grid(infobox)
    if ws is not None:
        data["work_suitability"] = ws
    else:
        warnings.append("Work Suitability grid section not found")

    data["_unrecognized_fields"] = unrecognized
    data["_parse_warnings"] = warnings
    return data


def _parse_work_suitability_grid(infobox) -> list[dict[str, Any]] | None:
    grid_section = infobox.find("div", class_="druid-grid-section-WorkSuitability")
    if not grid_section:
        return None

    results: list[dict[str, Any]] = []
    grid_items = grid_section.find_all(
        "div", class_=lambda c: c and any(cls.startswith("druid-grid-item-") for cls in (c if isinstance(c, list) else [c]))
    )
    for item in grid_items:
        classes = item.get("class", [])
        if isinstance(classes, str):
            classes = [classes]
        ws_class = next((c for c in classes if c.startswith("druid-grid-item-")), None)
        if not ws_class:
            continue
        ws_type_css = ws_class[len("druid-grid-item-"):]
        type_name = WORK_TYPE_MAP.get(ws_type_css, ws_type_css)
        if ws_type_css not in WORK_TYPE_MAP:
            pass

        toggleable = item.find("div", class_="druid-toggleable-data-nonempty")
        if not toggleable:
            toggleable = item.find("div", class_="druid-toggleable-data")
        if not toggleable:
            continue
        text = toggleable.get_text(" ", strip=True)
        level_match = re.search(r'Lv\.?\s*(\d+)', text)
        if not level_match:
            continue
        results.append({"type": type_name, "level": int(level_match.group(1))})

    return results if results else None


def _extract_row_key(classes: list[str]) -> str | None:
    for cls in classes:
        if cls.startswith("druid-row-") and cls != "druid-row":
            return cls[len("druid-row-"):]
    return None


def _map_druid_row(row_key: str, label: str, value_text: str, row, warnings: list[str]):
    rk = row_key.lower()

    if rk == "no.":
        m = re.search(r'#?0*(\d+)', value_text)
        return ("paldeck_number", m.group(1) if m else value_text)

    if rk == "element" or rk.startswith("element"):
        links = row.find_all("a")
        elements = [a.get_text(" ", strip=True) for a in links if a.get_text(" ", strip=True)]
        return ("elements", elements if elements else [value_text])

    if rk == "hp":
        m = re.search(r'(\d+)', value_text)
        return ("hp", int(m.group(1)) if m else _invalid(rk, value_text, warnings))

    if rk == "attack":
        m = re.search(r'(\d+)', value_text)
        return ("attack", int(m.group(1)) if m else _invalid(rk, value_text, warnings))

    if rk == "defense":
        m = re.search(r'(\d+)', value_text)
        return ("defense", int(m.group(1)) if m else _invalid(rk, value_text, warnings))

    if rk in ("stamina",):
        m = re.search(r'(\d+)', value_text)
        return ("stamina", int(m.group(1)) if m else _invalid(rk, value_text, warnings))

    if rk in ("ridingsprintspeed",):
        m = re.search(r'(\d+)', value_text)
        return ("ride_sprint_speed", int(m.group(1)) if m else _invalid(rk, value_text, warnings))

    if rk in ("runspeed",):
        m = re.search(r'(\d+)', value_text)
        return ("run_speed", int(m.group(1)) if m else _invalid(rk, value_text, warnings))

    if rk in ("walkspeed",):
        m = re.search(r'(\d+)', value_text)
        return ("walk_speed", int(m.group(1)) if m else _invalid(rk, value_text, warnings))

    if rk in ("sellprice",):
        m = re.search(r'(\d+)', value_text)
        return ("sell_price", int(m.group(1)) if m else _invalid(rk, value_text, warnings))

    if rk in ("partnerskillname", "partnerskill"):
        bold = row.find("b")
        if bold:
            return ("partner_skill_name", bold.get_text(" ", strip=True))
        links = row.find_all("a")
        for a in links:
            if a.get_text(" ", strip=True):
                return ("partner_skill_name", a.get_text(" ", strip=True))
        return None

    if rk in ("partnerskilldescription",):
        toggleable = row.find("div", class_="druid-toggleable-data-nonempty")
        if toggleable:
            desc_div = toggleable.find(
                "div", class_=lambda c: c and isinstance(c, str) and "partnerskill" in c and "desc" in c
            )
            if desc_div:
                text = desc_div.get_text(" ", strip=True)
                text = html_module.unescape(text)
                return ("partner_skill_description", text[:500])
        return None

    if rk in ("palgear", "requiredgear"):
        toggleable = row.find("div", class_="druid-toggleable-data-nonempty")
        if toggleable:
            links = toggleable.find_all("a")
            for link in links:
                t = link.get_text(" ", strip=True)
                if t:
                    return ("required_gear", t[:100])
        return None

    if rk == "hunger":
        count = value_text.lower().count("on")
        return ("hunger", count)

    if rk == "nocturnal":
        return ("nocturnal", "true" in value_text.lower())

    if rk in ("palsize",):
        return ("size", value_text.strip())

    return None


def _invalid(field: str, value: str, warnings: list[str]):
    warnings.append(f"Cannot parse {field} from '{value}'")
    return None


def parse_sections(html_text: str, sections_meta: list[dict]) -> dict[str, str]:
    soup = BeautifulSoup(html_text, "html.parser")
    section_texts: dict[str, str] = {}
    for sec in sections_meta:
        title = sec.get("title", "")
        index = sec.get("index", "")
        if not title or not index:
            continue
        heading = soup.find(["h2", "h3"], id=lambda x: x and x.replace("_", " ").strip().lower() == title.lower().replace(" ", "_"))
        if heading:
            texts = []
            for sibling in heading.find_next_siblings():
                if sibling.name and sibling.name.startswith("h"):
                    break
                texts.append(sibling.get_text(" ", strip=True))
            section_texts[title] = " ".join(texts)
    return section_texts


def extract_source_fields(source_parsed: dict[str, Any]) -> dict[str, Any]:
    fields = {}
    for key, value in source_parsed.items():
        if not key.startswith("_"):
            fields[key] = value
    return fields


def get_unrecognized(source_parsed: dict[str, Any]) -> list[str]:
    return source_parsed.get("_unrecognized_fields", [])


def get_warnings(source_parsed: dict[str, Any]) -> list[str]:
    return source_parsed.get("_parse_warnings", [])
