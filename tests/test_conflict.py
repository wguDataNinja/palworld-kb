from __future__ import annotations

import pytest

from palworld_kb.promotion.conflict import (
    compare_fields,
    compare_mount_speeds,
    generate_conflict_report,
    CONFLICT_CLASS_AGREEMENT,
    CONFLICT_CLASS_NUMERIC_DIFFERENCE,
    CONFLICT_CLASS_CATEGORICAL_DIFFERENCE,
    CONFLICT_CLASS_MISSING_IN_SOURCE,
    CONFLICT_CLASS_AMBIGUOUS,
)


class TestConflictAnalysis:
    def test_equal_numeric_values(self):
        result = compare_fields("PW-ENT-PAL-nitewing", "stats.hp", {
            "wiki-gg": 100,
            "paldb": 100,
        })
        assert result.conflict_class == CONFLICT_CLASS_AGREEMENT
        assert result.selected_value == 100
        assert result.confidence == "cross_referenced"

    def test_different_numeric_values(self):
        result = compare_fields("PW-ENT-PAL-nitewing", "movement.ride_sprint_speed", {
            "wiki-gg": 750,
            "paldb": 800,
        })
        assert result.conflict_class == CONFLICT_CLASS_NUMERIC_DIFFERENCE
        assert result.selected_value is not None

    def test_list_normalization_order_independence(self):
        result = compare_fields("PW-ENT-PAL-lamball", "work_suitability", {
            "wiki-gg": [{"type": "Handiwork", "level": 1}, {"type": "Transporting", "level": 1}],
            "paldb": [{"type": "Transporting", "level": 1}, {"type": "Handiwork", "level": 1}],
        })
        assert result.conflict_class in (CONFLICT_CLASS_AGREEMENT, CONFLICT_CLASS_AMBIGUOUS)

    def test_missing_source_value(self):
        result = compare_fields("PW-ENT-PAL-vanwyrm", "movement.stamina", {
            "wiki-gg": 150,
            "paldb": None,
        })
        assert result.conflict_class == CONFLICT_CLASS_MISSING_IN_SOURCE
        assert result.selected_value == 150

    def test_boolean_agreement(self):
        result = compare_fields("PW-ENT-PAL-lamball", "nocturnal", {
            "wiki-gg": False,
            "paldb": False,
        })
        assert result.conflict_class == CONFLICT_CLASS_AGREEMENT
        assert result.selected_value is False

    def test_boolean_disagreement(self):
        result = compare_fields("PW-ENT-PAL-lamball", "nocturnal", {
            "wiki-gg": False,
            "paldb": True,
        })
        assert result.conflict_class == CONFLICT_CLASS_CATEGORICAL_DIFFERENCE

    def test_source_precedence_resolution(self):
        wiki_value = 100
        paldb_value = 110
        result = compare_fields("PW-ENT-PAL-nitewing", "stats.hp", {
            "doc-wiki-gg-nitewing": wiki_value,
            "doc-paldb-nitewing": paldb_value,
        })
        assert result.conflict_class == CONFLICT_CLASS_NUMERIC_DIFFERENCE
        assert result.selected_source == "doc-wiki-gg-nitewing"

    def test_generate_conflict_report_empty(self):
        report = generate_conflict_report([])
        assert "No conflicts found" in report

    def test_generate_conflict_report_with_conflicts(self):
        result = compare_fields("PW-ENT-PAL-nitewing", "stats.hp", {
            "wiki-gg": 100,
            "paldb": 110,
        })
        report = generate_conflict_report([result])
        assert "PW-ENT-PAL-nitewing" in report
        assert "stats.hp" in report

    def test_deterministic_output(self):
        result1 = compare_fields("PW-ENT-PAL-nitewing", "stats.attack", {
            "wiki-gg": 95,
            "paldb": 100,
        })
        result2 = compare_fields("PW-ENT-PAL-nitewing", "stats.attack", {
            "wiki-gg": 95,
            "paldb": 100,
        })
        assert result1.to_dict() == result2.to_dict()

    def test_unresolved_conflict_stays_visible(self):
        result = compare_fields("PW-ENT-PAL-nitewing", "stats.defense", {
            "wiki-gg": 80,
            "paldb": 85,
        })
        assert result.selection_reason != "unresolved — requires human review"
        assert result.conflict_class != CONFLICT_CLASS_AGREEMENT
        assert result.review_status == "unreviewed"
