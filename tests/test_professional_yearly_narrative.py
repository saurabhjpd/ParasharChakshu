from __future__ import annotations

import re
import unittest
from copy import deepcopy
from datetime import date
from typing import Any

from parashar.astrocore.narrative_lexicon import PLANETS
from parashar.astrocore.yearly_narrative import (
    _axis_summary,
    _double_transit,
    build_yearly_narrative,
    enrich_yearly_outlook_with_narratives,
)


class TestProfessionalYearlyNarrative(unittest.TestCase):
    def setUp(self) -> None:
        self.row = {
            "year": 2027,
            "md": "JU",
            "ad": "ME",
            "pd": "SA",
            "ju_sign": 5,
            "sa_sign": 1,
            "ju_bav": 4,
            "sa_bav": 4,
            "ju_sav": 27,
            "sa_sav": 31,
            "ju_house": 1,
            "sa_house": 9,
            "activated_domains": ["education", "wealth"],
        }
        self.planets = [
            {"id": "JU", "house_whole": 6, "dignity": "DEBILITATED", "retrograde": True},
            {"id": "ME", "house_whole": 12, "dignity": "OWN", "retrograde": False},
        ]

    def reading(self, **kwargs: Any) -> dict[str, Any]:
        args: dict[str, Any] = {
            "current_year": 2027,
            "asc_sign": 5,
            "planets": self.planets,
            "birth_date": date(1985, 7, 4),
        }
        args.update(kwargs)
        return enrich_yearly_outlook_with_narratives([self.row], **args)[0]

    def test_bilingual_localization_and_no_literal_markup(self) -> None:
        result = self.reading(
            current_year_evidence={
                "supporting_domains": ["career"],
                "caution_domains": ["wealth", "unknown_internal_code"],
            }
        )
        en, hi = result["narrative"]["en"], result["narrative"]["hi"]
        self.assertIn("Mahadasha", en)
        self.assertIn("महादशा", hi)
        self.assertIn("कार्यक्षेत्र", hi)
        self.assertIn("आर्थिक स्थिति", hi)
        self.assertIsNone(re.search(r"[A-Za-z]", hi))
        self.assertNotIn("unknown_internal_code", en)
        self.assertNotIn("**", en + hi)
        self.assertEqual(result["word_count_en"], len(en.split()))
        self.assertEqual(result["word_count_hi"], len(hi.split()))

    def test_all_double_transit_pairs(self) -> None:
        for ju in range(1, 13):
            for sa in range(1, 13):
                j = {h for h in range(1, 13) if (h - ju) % 12 in (0, 4, 6, 8)}
                s = {h for h in range(1, 13) if (h - sa) % 12 in (0, 2, 6, 9)}
                self.assertEqual(_double_transit(ju, sa), sorted(j & s))

    def test_double_transit_includes_occupied_house(self) -> None:
        self.assertIn(1, _double_transit(1, 1))
        self.assertEqual(_double_transit(1, 1), [1, 7])
        self.assertEqual(_double_transit(0, 1), [])

    def test_axis_exact_for_every_pair(self) -> None:
        for h1 in range(1, 13):
            for h2 in range(1, 13):
                expected = (h2 - h1) % 12 + 1
                self.assertEqual(_axis_summary(h1, h2)[0], expected)

    def test_snapshot_evidence_does_not_leak(self) -> None:
        rows = [{**self.row, "year": y} for y in (2026, 2027, 2028)]
        evidence = {"supporting_domains": ["career"], "caution_domains": ["wealth"]}
        results = enrich_yearly_outlook_with_narratives(
            rows, current_year=2027, asc_sign=5, planets=self.planets,
            current_year_evidence=evidence, health_domain_evidence={"timing_polarity": "MIXED"},
        )
        self.assertNotIn("evidence_trace", results[0])
        self.assertNotIn("evidence_trace", results[2])
        self.assertEqual(results[1]["evidence_trace"], evidence)
        self.assertIn("request-date", results[1]["narrative"]["en"])
        for row in (results[0], results[2]):
            self.assertNotIn("Health-domain timing", row["narrative"]["en"])
        direct = build_yearly_narrative(
            rows[2], current_year=2027, evidence_summary=evidence,
            health_domain_evidence={"timing_polarity": "MIXED"},
        )
        self.assertNotIn("evidence_trace", direct)
        self.assertNotIn("Health-domain timing", direct["narrative"]["en"])

    def test_preserve_input_and_calculated_fields(self) -> None:
        original = deepcopy(self.row)
        result = self.reading()
        self.assertEqual(self.row, original)
        for k, v in original.items():
            self.assertEqual(result[k], v)
        self.assertEqual(result, self.reading())

    def test_unknown_birth_age_does_not_assume_life_stage(self) -> None:
        result = self.reading(birth_date=None)
        self.assertEqual(result["life_stage"], "unknown")
        self.assertIsNone(result["age_at_year"])
        self.assertEqual(result["traditional_upaya"]["en"], [])

    def test_birth_date_boundary_and_prebirth(self) -> None:
        result = self.reading(birth_date=date(1992, 10, 15))
        self.assertEqual(result["age_at_year"], 34)
        self.assertEqual(result["life_stage"], "early_adult")
        result = self.reading(birth_date=date(2027, 8, 15))
        self.assertTrue(result["narrative_basis"]["prebirth"])
        self.assertNotIn("Jupiter Mahadasha", result["narrative"]["en"])
        self.assertEqual(result["solutions"]["en"], [])
        self.assertEqual(result["double_transit_houses"], [])

    def test_unstable_lagna_suppresses_house_interpretation_all_years(self) -> None:
        rows = [{**self.row, "year": y} for y in (2026, 2027, 2028)]
        results = enrich_yearly_outlook_with_narratives(
            rows, current_year=2027, asc_sign=5, planets=self.planets,
            current_year_evidence={"birth_time_confidence": {"confidence.lagna": 0.8}},
        )
        for result in results:
            self.assertFalse(result["narrative_basis"]["house_interpretations_available"])
            self.assertEqual(result["narrative_basis"]["focus"], [])
            self.assertEqual(result["double_transit_houses"], [])
            self.assertEqual(result["md_ad_axis"], 0)
            self.assertNotIn("lordship of", result["narrative"]["en"])
            self.assertNotIn("BAV", result["narrative"]["en"])

    def test_missing_values_no_fabrication(self) -> None:
        minimal = {"year": 2027, "md": "JU", "ad": "ME", "ju_sign": 5, "sa_sign": 1}
        result = build_yearly_narrative(minimal, current_year=2027)
        self.assertNotIn("BAV", result["narrative"]["en"])
        self.assertNotIn("SAV", result["narrative"]["en"])
        self.assertNotIn("Pratyantardasha", result["narrative"]["en"])
        self.assertNotIn("Health-domain timing", result["narrative"]["en"])

    def test_single_av_value_zero_and_legacy_sav_alias(self) -> None:
        row = {"year": 2027, "md": "JU", "ad": "ME", "pd": "SA",
               "ju_sign": 5, "sa_sign": 1, "ju_bav": 0, "sav_sa": 31}
        result = build_yearly_narrative(row, current_year=2027)
        self.assertIn("BAV 0/8", result["narrative"]["en"])
        self.assertIn("SAV 31", result["narrative"]["en"])

    def test_separate_guidance_optional_upaya(self) -> None:
        result = self.reading()
        for lang in ("en", "hi"):
            practical = result["practical_guidance"][lang]
            optional = result["traditional_upaya"][lang]
            self.assertTrue(practical)
            self.assertTrue(optional)
            self.assertEqual(result["solutions"][lang], practical + optional)
            for text in practical + optional:
                self.assertNotIn(text, result["narrative"][lang])
        self.assertTrue(result["traditional_upaya"]["optional"])
        self.assertEqual(self.reading(birth_date=date(2010, 1, 1))["traditional_upaya"]["en"], [])

    def test_same_period_composition_changes_deterministically(self) -> None:
        rows = [self.row, {**self.row, "year": 2028, "ju_sign": 6}]
        out = enrich_yearly_outlook_with_narratives(
            rows, current_year=2027, asc_sign=5, planets=self.planets,
        )
        self.assertFalse(out[0]["narrative_basis"]["same_period_as_previous_snapshot"])
        self.assertTrue(out[1]["narrative_basis"]["same_period_as_previous_snapshot"])
        self.assertIn("again shows", out[1]["narrative"]["en"])
        self.assertIn("preceding snapshot", out[1]["narrative"]["en"])
        self.assertNotIn("Jupiter enters", out[1]["narrative"]["en"])
        self.assertIsNone(re.search(r"[A-Za-z]", out[1]["narrative"]["hi"]))

    def test_reenrichment_removes_stale_evidence(self) -> None:
        rows = [{**self.row, "year": y, "evidence_trace": {"stale": True}}
                for y in (2026, 2027, 2028)]
        result = enrich_yearly_outlook_with_narratives(rows, current_year=2027)
        self.assertTrue(all("evidence_trace" not in row for row in result))

    def test_birth_year_only_does_not_compare_prebirth_snapshot(self) -> None:
        rows = [{**self.row, "year": y} for y in (2026, 2027)]
        result = enrich_yearly_outlook_with_narratives(
            rows, current_year=2027, birth_year=2027,
        )
        self.assertTrue(result[0]["narrative_basis"]["prebirth"])
        self.assertFalse(result[1]["narrative_basis"]["same_period_as_previous_snapshot"])

    def test_unknown_codes_fail_gracefully(self) -> None:
        row = {"year": 2027, "md": "UNKNOWN", "ad": None, "ju_sign": 13, "sa_sign": 0}
        result = build_yearly_narrative(row, current_year=2027)
        self.assertIn("incomplete", result["narrative"]["en"])
        self.assertNotIn("UNKNOWN", result["narrative"]["hi"])
        self.assertEqual(result["double_transit_houses"], [])

    def test_all_planet_pairs_both_languages(self) -> None:
        for asc in range(1, 13):
            for md in PLANETS:
                for ad in PLANETS:
                    row = {**self.row, "md": md, "ad": ad}
                    result = build_yearly_narrative(row, current_year=2027, asc_sign=asc)
                    self.assertTrue(result["narrative"]["en"])
                    self.assertTrue(result["narrative"]["hi"])
                    self.assertIsNone(re.search(r"[A-Za-z]", result["narrative"]["hi"]))


if __name__ == "__main__":
    unittest.main()
