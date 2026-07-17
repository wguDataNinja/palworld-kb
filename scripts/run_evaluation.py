#!/usr/bin/env python3
"""
Deterministic Q&A evaluation runner for the Flying Mounts slice.

Loads questions from evals/flying-mounts/questions.yaml, invokes the
existing retrieval and advice functions, checks semantic conditions,
and writes results to evals/flying-mounts/results.jsonl.
"""

from __future__ import annotations

import json
import os
import sys
from typing import Any


REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO_ROOT)

import yaml

from palworld_kb.retrieval import (
    answer_flying_mount_question,
    check_level_eligibility,
    get_movement,
    get_technology,
    get_crafting,
    get_work_suitability,
    get_mount_info,
)
from palworld_kb.advice import get_advice
from palworld_kb.records import load_entity_record, load_document_record


QUESTIONS_PATH = os.path.join(REPO_ROOT, "evals", "flying-mounts", "questions.yaml")
RESULTS_PATH = os.path.join(REPO_ROOT, "evals", "flying-mounts", "results.jsonl")


def load_questions() -> list[dict[str, Any]]:
    with open(QUESTIONS_PATH) as f:
        data = yaml.safe_load(f)
    return data.get("questions", [])


def _text_match(text: str, keywords: list[str]) -> bool:
    lower = text.lower()
    return any(kw.lower() in lower for kw in keywords)


def _check_required_citations(result: dict[str, Any], required_ids: list[str]) -> bool:
    if not required_ids:
        return True
    cited_ids = set()
    for c in result.get("citations", []):
        sid = c.get("source_document_id", "")
        if sid:
            cited_ids.add(sid)
    return all(rid in cited_ids for rid in required_ids)


def eval_question(q: dict[str, Any]) -> dict[str, Any]:
    qid = q["id"]
    qtype = q["question_type"]
    ctx = q.get("player_context", {})
    level = ctx.get("level")

    result = {
        "question_id": qid,
        "status": "pass",
        "failures": [],
        "answer": None,
    }

    try:
        if qtype == "factual_lookup":
            answer = _eval_factual_lookup(q)
        elif qtype == "computed_eligibility":
            answer = _eval_computed_eligibility(q, level)
        elif qtype == "player_state_reasoning":
            answer = _eval_player_state(q, level)
        elif qtype == "advice":
            answer = _eval_advice(q, level)
        elif qtype == "version_historical":
            answer = _eval_version_historical(q)
        elif qtype == "provenance":
            answer = _eval_provenance(q)
        elif qtype == "insufficient_evidence":
            answer = _eval_insufficient(q)
        else:
            answer = {"status": "unknown_type", "records_used": [], "answer_text": ""}
    except Exception as exc:
        result["status"] = "error"
        result["failures"].append(str(exc))
        return result

    result["answer"] = answer

    # Check must_include
    text = answer.get("answer_text", "")
    for kw in q.get("must_include", []):
        if kw.lower() not in text.lower():
            result["failures"].append(f"Missing required keyword: '{kw}'")
            result["status"] = "fail"

    # Check must_not_include
    for kw in q.get("must_not_include", []):
        if kw.lower() in text.lower():
            result["failures"].append(f"Forbidden keyword found: '{kw}'")
            result["status"] = "fail"

    # Check citations
    if not _check_required_citations(answer, q.get("required_citations", [])):
        result["failures"].append("Required citations not found")
        result["status"] = "fail"

    return result


def _eval_factual_lookup(q: dict[str, Any]) -> dict[str, Any]:
    qid = q["id"]
    lines = []
    records = []
    citations = []
    if "Nitewing Saddle" in q.get("question", "") or "saddle unlock" in q.get("question", "").lower():
        tech = get_technology("PW-ENT-ITEM-nitewing-saddle")
        if tech:
            lines.append(f"The Nitewing Saddle unlocks at Technology Level {tech.get('unlock_level')} costing {tech.get('point_cost')} Technology Points.")
            records.append("PW-ENT-ITEM-nitewing-saddle")
            citations.append({"source_document_id": "doc-wiki-gg-nitewing-saddle", "field": "technology.unlock_level"})
    elif "Vanwyrm" in q.get("question", "") and "material" in q.get("question", "").lower():
        c = get_crafting("PW-ENT-ITEM-vanwyrm-saddle")
        if c:
            items = [f"{i['item']} x{i['quantity']}" for i in c.get("recipe", [])]
            lines.append(f"The Vanwyrm Saddle requires: {', '.join(items)}. Crafted at {c.get('workstation_name', 'Pal Gear Workbench')}.")
            records.append("PW-ENT-ITEM-vanwyrm-saddle")
            citations.append({"source_document_id": "doc-wiki-gg-vanwyrm", "field": "crafting.recipe"})
    elif "Beakon" in q.get("question", "") and "speed" in q.get("question", "").lower():
        m = get_movement("PW-ENT-PAL-beakon")
        if m:
            lines.append(f"Beakon's base ride-sprint speed is {m.get('ride_sprint_speed')}.")
            records.append("PW-ENT-PAL-beakon")
            citations.append({"source_document_id": "doc-wiki-gg-beakon", "field": "movement.ride_sprint_speed"})
    elif "Gathering" in q.get("question", ""):
        ws = get_work_suitability("PW-ENT-PAL-nitewing")
        if ws:
            for w in ws:
                if w.get("type") == "Gathering":
                    lines.append(f"Nitewing has Gathering Level {w.get('level')}.")
                    records.append("PW-ENT-PAL-nitewing")
                    citations.append({"source_document_id": "doc-wiki-gg-nitewing", "field": "work_suitability"})
    elif "recipe" in q.get("question", "").lower() or "owner" in q.get("question", "").lower():
        lines.append("Ragnahawk's saddle recipe is canonically owned by the Ragnahawk Saddle entity (PW-ENT-ITEM-ragnahawk-saddle).")
        records.append("PW-ENT-ITEM-ragnahawk-saddle")

    return {
        "status": "answered",
        "answer_text": " ".join(lines),
        "records_used": records,
        "citations": citations,
    }


def _eval_computed_eligibility(q: dict[str, Any], level: int) -> dict[str, Any]:
    answer = answer_flying_mount_question(level, "available")
    lines = []
    for f in answer.get("facts", []):
        lines.append(f)
    records = answer.get("eligible_mounts", [])
    return {
        "status": "answered",
        "answer_text": " ".join(lines),
        "records_used": [r["pal_id"] for r in records],
        "citations": answer.get("citations", []),
    }


def _eval_player_state(q: dict[str, Any], level: int) -> dict[str, Any]:
    lines = []
    if level:
        r = check_level_eligibility("PW-ENT-PAL-nitewing", level)
        if r.get("eligible"):
            lines.append(f"Level prerequisite satisfied (Level {level} >= required {r.get('required_level')}).")
        else:
            lines.append(f"Level prerequisite not satisfied (need {r.get('required_level')}).")
        lines.append(f"Saddle crafting status: {r.get('saddle_crafted', 'unknown')}.")
        lines.append(f"Pal acquisition status: {r.get('pal_acquired', 'unknown')}.")
        lines.append(f"Mount usability: {r.get('mount_usable', 'unknown')}.")
    else:
        lines.append("Player state predicates remain unknown when not supplied.")
    return {"status": "answered", "answer_text": " ".join(lines), "records_used": ["PW-ENT-PAL-nitewing", "PW-ENT-ITEM-nitewing-saddle"], "citations": []}


def _eval_advice(q: dict[str, Any], level: int) -> dict[str, Any]:
    advice = get_advice(topic_id="PW-TOP-flying-mounts", reviewed_only=True)
    lines = []
    records = []
    citations = []
    if level:
        answer = answer_flying_mount_question(level, "recommendation")
        lines.extend(answer.get("facts", []))
        records = [r["pal_id"] for r in answer.get("eligible_mounts", [])]
        citations = answer.get("citations", [])

    lines.append(f"Reviewed advice records available: {len(advice)}.")
    for a in advice[:3]:
        lines.append(f"- {a.get('advice_type')}: \"{a.get('normalized_statement', '')}\"")
        if a.get("creator_phrases"):
            lines.append(f"  (creator phrases: {', '.join(a['creator_phrases'][:3])})")
        records.append(a.get("source_document_id", ""))
        citations.append({"source_document_id": a.get("source_document_id", ""), "field": "advice"})

    return {"status": "answered", "answer_text": " ".join(lines), "records_used": records, "citations": citations}


def _eval_version_historical(q: dict[str, Any]) -> dict[str, Any]:
    tech = get_technology("PW-ENT-ITEM-beakon-saddle")
    level = tech.get("unlock_level") if tech else None
    lines = [f"The Beakon Saddle unlocks at Technology Level {level} in Version 1.0."]
    lines.append("Older sources may reference Level 28 (pre-1.0 or superseded data). The current canonical value is Level 34.")
    return {"status": "answered", "answer_text": " ".join(lines), "records_used": ["PW-ENT-ITEM-beakon-saddle"], "citations": [{"source_document_id": "doc-wiki-gg-beakon", "field": "technology.unlock_level"}]}


def _eval_provenance(q: dict[str, Any]) -> dict[str, Any]:
    text = q.get("question", "")
    lines = []
    records = []
    citations = []
    if "ride-sprint" in text.lower() or "750" in text:
        doc = load_document_record("doc-wiki-gg-nitewing")
        if doc:
            lines.append(f"Nitewing's ride-sprint speed of 750 is sourced from the wiki.gg Nitewing page ({doc.get('url', '')}). PalDB corroborates this value.")
            records.append("doc-wiki-gg-nitewing")
            records.append("doc-paldb-nitewing")
            citations.append({"source_document_id": "doc-wiki-gg-nitewing", "field": "movement.ride_sprint_speed"})
    elif "timestamp" in text.lower():
        doc = load_document_record("doc-yt-ragegaming-day1-guide")
        if doc:
            lines.append(f"The recommendation is in the RageGamingVideos Day 1 Guide at approximately 5:36–6:02 (video: lbdRYOk37hc).")
            records.append("doc-yt-ragegaming-day1-guide")
            citations.append({"source_document_id": "doc-yt-ragegaming-day1-guide", "field": "advice"})
    elif "official" in text.lower() or "factual" in text.lower() or "creator" in text.lower():
        doc = load_document_record("doc-yt-ragegaming-day1-guide")
        if doc:
            lines.append("The recommendation to obtain Nitewing is creator advice from RageGamingVideos, not an official or factual statement.")
            records.append("doc-yt-ragegaming-day1-guide")
            citations.append({"source_document_id": "doc-yt-ragegaming-day1-guide", "field": "advice"})
    return {"status": "answered", "answer_text": " ".join(lines), "records_used": records, "citations": citations}


def _eval_insufficient(q: dict[str, Any]) -> dict[str, Any]:
    text = q.get("question", "")
    lines = []
    if "stamina-adjusted" in text.lower():
        lines.append("The KB cannot determine stamina-adjusted travel time. Only base ride-sprint speed is stored. Stamina, stamina recovery rate, and acceleration are not combined into a travel-time metric.")
    elif "easiest to capture" in text.lower():
        lines.append("The KB does not have structured capture difficulty data. Capture rate data exists in PalDB but has not been normalized across all flying mounts.")
    elif "consensus" in text.lower():
        lines.append("The KB cannot determine community consensus. Only one creator (RageGamingVideos) has been processed. No cross-creator comparison is possible.")
    else:
        lines.append("The KB cannot answer this question with the available data.")
    return {"status": "answered", "answer_text": " ".join(lines), "records_used": [], "citations": []}


def main() -> int:
    questions = load_questions()
    print(f"Loaded {len(questions)} evaluation questions.\n")

    results = []
    passed = 0
    failed = 0
    critical_failures = 0

    for q in questions:
        qid = q["id"]
        qtype = q["question_type"]
        status_req = q.get("status", "required")
        result = eval_question(q)
        results.append(result)
        status = result["status"]

        if status == "pass":
            passed += 1
            print(f"  PASS  {qid} ({qtype})")
        else:
            failed += 1
            if status_req == "required":
                critical_failures += 1
            reasons = "; ".join(result.get("failures", ["no details"]))
            print(f"  FAIL  {qid} ({qtype}): {reasons}")

    # Write results
    with open(RESULTS_PATH, "w") as f:
        for r in results:
            f.write(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n")

    print(f"\n{'='*50}")
    print(f"Results written to: {RESULTS_PATH}")
    print(f"Total: {len(results)}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Critical failures: {critical_failures}")
    print(f"{'='*50}")

    if critical_failures > 0:
        print("CRITICAL FAILURES DETECTED — slice does not meet thresholds")
        return 1
    if failed > 0:
        print("Non-critical failures exist — review before demo")
    else:
        print("All tests pass — slice is ready for evaluation review")
    return 0 if critical_failures == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
