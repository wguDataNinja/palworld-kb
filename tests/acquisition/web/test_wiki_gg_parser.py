import json
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))

from palworld_kb.acquisition.web.wiki_gg_parser import parse_infobox, extract_source_fields


FIXTURE_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "..", "_internal", "raw", "wiki-gg", "pilot")


def _load_html(slug):
    path = os.path.join(FIXTURE_DIR, slug, "response.json")
    if not os.path.isfile(path):
        return None
    with open(path) as f:
        data = json.load(f)
    return data.get("parse", {}).get("text", {}).get("*", "")


class TestWikiGGParser(unittest.TestCase):

    def test_nitewing_infobox_parses(self):
        html = _load_html("nitewing")
        self.assertIsNotNone(html)
        parsed = parse_infobox(html)
        self.assertNotIn("_parse_error", parsed)
        fields = extract_source_fields(parsed)
        self.assertEqual(fields.get("hp"), 100)
        self.assertEqual(fields.get("attack"), 95)
        self.assertEqual(fields.get("defense"), 80)

    def test_nitewing_movement(self):
        html = _load_html("nitewing")
        parsed = parse_infobox(html)
        fields = extract_source_fields(parsed)
        self.assertEqual(fields.get("walk_speed"), 150)
        self.assertEqual(fields.get("run_speed"), 600)
        self.assertEqual(fields.get("ride_sprint_speed"), 750)
        self.assertEqual(fields.get("stamina"), 100)

    def test_nitewing_elements(self):
        html = _load_html("nitewing")
        parsed = parse_infobox(html)
        fields = extract_source_fields(parsed)
        self.assertEqual(fields.get("elements"), ["Neutral"])

    def test_nitewing_paldeck(self):
        html = _load_html("nitewing")
        parsed = parse_infobox(html)
        fields = extract_source_fields(parsed)
        self.assertEqual(fields.get("paldeck_number"), "51")

    def test_vanwyrm_dual_elements(self):
        html = _load_html("vanwyrm")
        self.assertIsNotNone(html)
        parsed = parse_infobox(html)
        fields = extract_source_fields(parsed)
        self.assertIn("Fire", fields.get("elements", []))
        self.assertIn("Dark", fields.get("elements", []))
        self.assertEqual(len(fields.get("elements", [])), 2)

    def test_vanwyrm_stats(self):
        html = _load_html("vanwyrm")
        parsed = parse_infobox(html)
        fields = extract_source_fields(parsed)
        self.assertEqual(fields.get("hp"), 90)
        self.assertEqual(fields.get("attack"), 115)
        self.assertEqual(fields.get("defense"), 90)
        self.assertEqual(fields.get("ride_sprint_speed"), 850)
        self.assertEqual(fields.get("run_speed"), 700)

    def test_lamball_minimal(self):
        html = _load_html("lamball")
        self.assertIsNotNone(html)
        parsed = parse_infobox(html)
        fields = extract_source_fields(parsed)
        self.assertEqual(fields.get("hp"), 70)
        self.assertEqual(fields.get("paldeck_number"), "1")

    def test_jetragon_legendary(self):
        html = _load_html("jetragon")
        self.assertIsNotNone(html)
        parsed = parse_infobox(html)
        fields = extract_source_fields(parsed)
        self.assertEqual(fields.get("elements"), ["Dragon"])
        self.assertEqual(fields.get("ride_sprint_speed"), 3300)
        self.assertEqual(fields.get("run_speed"), 1700)

    def test_unrecognized_fields_captured(self):
        html = _load_html("nitewing")
        parsed = parse_infobox(html)
        unrecognized = parsed.get("_unrecognized_fields", [])
        self.assertGreater(len(unrecognized), 0)
        has_active_skills = any("ActiveSkillsList" in u for u in unrecognized)
        self.assertTrue(has_active_skills)

    def test_infobox_has_data(self):
        html = _load_html("nitewing")
        parsed = parse_infobox(html)
        fields = extract_source_fields(parsed)
        self.assertGreater(len(fields), 5)

    def test_no_parse_errors(self):
        for slug in ["nitewing", "vanwyrm", "beakon", "ragnahawk", "lamball", "cattiva", "jetragon", "verdash", "anubis", "foxparks-cryst"]:
            html = _load_html(slug)
            if html is None:
                continue
            parsed = parse_infobox(html)
            self.assertNotIn("_parse_error", parsed, f"Parse error for {slug}")

    # ── Work Suitability tests ──

    def test_nitewing_work_suitability(self):
        html = _load_html("nitewing")
        parsed = parse_infobox(html)
        ws = parsed.get("work_suitability", [])
        self.assertGreater(len(ws), 0)
        gathering = next((w for w in ws if w["type"] == "Gathering"), None)
        self.assertIsNotNone(gathering)
        self.assertEqual(gathering["level"], 2)

    def test_anubis_work_suitability_high_levels(self):
        html = _load_html("anubis")
        parsed = parse_infobox(html)
        ws = parsed.get("work_suitability", [])
        handiwork = next((w for w in ws if w["type"] == "Handiwork"), None)
        self.assertEqual(handiwork["level"], 6)
        mining = next((w for w in ws if w["type"] == "Mining"), None)
        self.assertEqual(mining["level"], 6)

    def test_jetragon_work_suitability_high(self):
        html = _load_html("jetragon")
        parsed = parse_infobox(html)
        ws = parsed.get("work_suitability", [])
        gathering = next((w for w in ws if w["type"] == "Gathering"), None)
        self.assertEqual(gathering["level"], 8)

    def test_all_12_work_types_present(self):
        expected = {"Kindling", "Watering", "Planting", "Generating Electricity",
                    "Handiwork", "Gathering", "Lumbering", "Mining",
                    "Medicine Production", "Cooling", "Transporting", "Farming"}
        for slug in ["nitewing", "vanwyrm", "lamball", "anubis", "jetragon"]:
            html = _load_html(slug)
            parsed = parse_infobox(html)
            ws = parsed.get("work_suitability", [])
            types = {w["type"] for w in ws}
            self.assertEqual(types, expected, f"{slug} missing: {expected - types}")

    def test_work_suitability_zero_levels_included(self):
        html = _load_html("lamball")
        parsed = parse_infobox(html)
        ws = parsed.get("work_suitability", [])
        kindling = next((w for w in ws if w["type"] == "Kindling"), None)
        self.assertEqual(kindling["level"], 0)

    # ── Partner Skill tests ──

    def test_nitewing_partner_skill(self):
        html = _load_html("nitewing")
        parsed = parse_infobox(html)
        fields = extract_source_fields(parsed)
        self.assertEqual(fields.get("partner_skill_name"), "Travel Companion")
        desc = fields.get("partner_skill_description", "")
        self.assertIn("mount", desc.lower())
        self.assertEqual(fields.get("required_gear"), "Nitewing Saddle")

    def test_lamball_no_gear(self):
        html = _load_html("lamball")
        parsed = parse_infobox(html)
        fields = extract_source_fields(parsed)
        self.assertEqual(fields.get("partner_skill_name"), "Fluffy Shield")
        self.assertIsNone(fields.get("required_gear"))

    def test_jetragon_partner_skill(self):
        html = _load_html("jetragon")
        parsed = parse_infobox(html)
        fields = extract_source_fields(parsed)
        self.assertEqual(fields.get("partner_skill_name"), "Aerial Missile")
        desc = fields.get("partner_skill_description", "")
        self.assertIn("missile", desc.lower())
        self.assertEqual(fields.get("required_gear"), "Jetragon's Missile Launcher")

    def test_all_pages_have_partner_skill(self):
        for slug in ["nitewing", "vanwyrm", "beakon", "ragnahawk", "jetragon",
                      "lamball", "cattiva", "anubis", "foxparks-cryst", "verdash"]:
            html = _load_html(slug)
            parsed = parse_infobox(html)
            fields = extract_source_fields(parsed)
            self.assertIn("partner_skill_name", fields, f"{slug} missing PS name")
            self.assertIn("partner_skill_description", fields, f"{slug} missing PS description")

    def test_verdash_work_suitability_dense(self):
        html = _load_html("verdash")
        parsed = parse_infobox(html)
        ws = parsed.get("work_suitability", [])
        non_zero = [w for w in ws if w["level"] > 0]
        self.assertGreaterEqual(len(non_zero), 4)
        planting = next((w for w in ws if w["type"] == "Planting"), None)
        self.assertEqual(planting["level"], 4)

    def test_foxparks_cryst_has_gear(self):
        html = _load_html("foxparks-cryst")
        parsed = parse_infobox(html)
        fields = extract_source_fields(parsed)
        self.assertIn("Cryst", fields.get("required_gear", ""))


if __name__ == "__main__":
    unittest.main()
