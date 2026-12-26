"""Independent tests for V54-V60 canonical fact providers."""

from __future__ import annotations

from datetime import UTC, datetime

from parashar.decision_intelligence.v54_v58_providers import (
    dasha_direction,
    dashavarga_vaisheshikamsha,
    deeptadi_avastha,
    is_d60_krura,
    upagraha_slot_instants,
)


def test_d60_krura_odd_even_reversal() -> None:
    # Aries 0.1° (odd sign, idx 0 = Ghora = Krura)
    assert is_d60_krura(0.1) is True
    # Taurus 0.1° (even sign, reversed idx 59 = Indurekha = Saumya)
    assert is_d60_krura(30.1) is False
    # Circular wrap 360.1° == 0.1°
    assert is_d60_krura(360.1) is True


def test_dashavarga_vaisheshikamsha_exalted_and_nodes() -> None:
    # Sun at 10° Aries (exalted D1, D9 in Gemini, etc.) must have >=1 auspicious division
    dv = dashavarga_vaisheshikamsha("SU", 10.0)
    assert dv["count"] >= 1
    assert dv["shadvarga_count"] >= 1
    assert dv["name"] in {
        "NONE",
        "PARIJATA",
        "UTTAMA",
        "GOPURA",
        "SIMHASANA",
        "PARAVATA",
        "DEVALOKA",
        "BRAHMALOKA",
        "AIRAVATA",
        "VAISHESHIKA",
    }
    # Nodes return NONE honestly without fabricated counts
    assert dashavarga_vaisheshikamsha("RA", 10.0)["count"] == 0
    assert dashavarga_vaisheshikamsha("KE", 10.0)["name"] == "NONE"


def test_deeptadi_avastha_precedence_and_all_states() -> None:
    assert deeptadi_avastha("SU", 1, combust=True) == "KOPI"
    assert deeptadi_avastha("MA", 10, defeated_in_war=True) == "KHALA"
    assert deeptadi_avastha("JU", 4, conjunct_malefic=True) == "VIKALA"
    assert deeptadi_avastha("SU", 1) == "DIPTA"  # Exalted
    assert deeptadi_avastha("SU", 5) == "SVASTHA"  # Own sign
    assert deeptadi_avastha("SU", 4) == "MUDITA"  # Friend Moon
    assert deeptadi_avastha("SU", 7) == "DUHKHITA"  # Enemy Saturn (precedes debil)
    assert deeptadi_avastha("JU", 12) == "SVASTHA"  # Own sign
    assert deeptadi_avastha("ME", 1) == "SHANTA"  # Neutral Mars
    assert deeptadi_avastha("RA", 1) is None  # Unsupported for nodes


def test_dasha_direction_arohini_avarohini() -> None:
    # Jupiter: exalt=4 (Cancer), debil=10 (Capricorn)
    assert dasha_direction("JU", 4) == "EXALTED_PEAK"
    assert dasha_direction("JU", 10) == "DEBILITATED_NADIR"
    assert dasha_direction("JU", 1) == "AROHINI"  # CP -> AQ -> PI -> AR -> ... -> CN
    assert dasha_direction("JU", 7) == "AVAROHINI"  # CN -> LE -> VI -> LI -> ... -> CP


def test_upagraha_slot_instants_day_and_night_non_12h() -> None:
    sr = "1985-07-04T00:00:00+00:00"
    ss = "1985-07-04T13:20:00+00:00"  # 13h20m daytime (not fixed 12h!)
    # Day birth (Thursday = mon0=3)
    day_slots = upagraha_slot_instants(sr, ss, datetime(1985, 7, 4, 3, 40, tzinfo=UTC), 3)
    assert day_slots is not None
    # Mandi must be strictly after Gulika start (midpoint of Saturn's part)
    assert day_slots["mandi"] > day_slots["gulika"]
    assert day_slots["gulika"] >= datetime.fromisoformat(sr)
    assert day_slots["mandi"] <= datetime.fromisoformat(ss)
    # Night birth must also succeed cleanly
    night_slots = upagraha_slot_instants(
        sr, ss, datetime(1985, 7, 4, 18, 0, tzinfo=UTC), 3, datetime(1985, 7, 5, 0, 4, tzinfo=UTC)
    )
    assert night_slots is not None
    assert night_slots["mandi"] > night_slots["gulika"]
    # Missing sunrise returns None (never fabricates 12h!)
    assert upagraha_slot_instants(None, ss, datetime(1985, 7, 4, 3, 40, tzinfo=UTC), 3) is None


def test_night_requires_measured_following_sunrise():
    sr = "1985-07-04T00:00:00+00:00"
    ss = "1985-07-04T13:20:00+00:00"
    birth = datetime(1985, 7, 4, 18, tzinfo=UTC)
    assert upagraha_slot_instants(sr, ss, birth, 3) is None
    slots = upagraha_slot_instants(sr, ss, birth, 3, datetime(1985, 7, 5, 0, 0, tzinfo=UTC))
    assert slots and slots["gulika"] == datetime(1985, 7, 4, 20, 0, tzinfo=UTC)


def test_no_occupancy_strength_or_md_leakage():
    from parashar.decision_intelligence.v54_v58_providers import enrich_v55_v58_facts
    from parashar.knowledge.v45_chart_facts import extract_chart_facts

    signs = {"SU": 1, "MO": 2, "MA": 8, "ME": 3, "JU": 4, "VE": 7, "SA": 10, "RA": 6, "KE": 12}
    facts = extract_chart_facts(1, signs, md_lord="JU", ad_lord="VE")
    facts["planet.contexts"] = [{"planet.code": "JU"}, {"planet.code": "SU"}]
    enrich_v55_v58_facts(facts, signs, {p: (s - 1) * 30 + 2.0 for p, s in signs.items()})
    for key in (
        "career.strongest_reference_point",
        "planet.dashavarga_count",
        "transit.dasha_lord_dignity",
        "MO.is_full",
        "JU.avastha",
        "RA.dashavarga_count",
    ):
        assert key not in facts
    for ctx in facts["planet.contexts"]:
        assert ctx["planet.dashavarga_count"] == facts[ctx["planet.code"] + ".dashavarga_count"]
    assert isinstance(facts["moon.aspected_by_planet"], bool)


def test_purnima_and_shadbala_tier_and_transit_combustion() -> None:
    from fastapi.testclient import TestClient

    from parashar.api.app import create_app

    client = TestClient(create_app(enable_candidate_research=True))
    resp = client.post(
        "/v1/kundali/predict",
        params={"as_of_utc": "2026-07-04T06:30:00Z"},
        json={
            "local": "1985-07-04T09:10:00",
            "latitude": 23.3432,
            "longitude": 85.3094,
            "zone": "Asia/Kolkata",
            "gender": "M",
        },
    )
    assert resp.status_code == 200
    cr = resp.json()["candidate_research"]
    unresolved = cr["unresolved"]
    # All three newly wired facts must be resolved (absent from missing keys)
    for resolved_key in ("MO.is_full", "dasha.md_lord.shadbala_tier", "transit.dasha_lord_combust"):
        assert not any(resolved_key in keys for keys in unresolved.values()), resolved_key
    assert any("MO.is_full=exact Purnima tithi" in c for c in cr["conventions"])
    assert any("shadbala_tier=" in c for c in cr["conventions"])


def test_list_overlap_in_and_value_fact_evaluator() -> None:
    from parashar.knowledge.universal_condition_engine import eval_condition_tree

    assert (
        eval_condition_tree(
            {"op": "IN", "fact": "owned", "value": [6, 8, 12]},
            {"owned": [2, 8]},
        ).status
        == "MATCH"
    )
    assert (
        eval_condition_tree(
            {"op": "IN", "fact": "owned", "value": [6, 8, 12]},
            {"owned": [1, 4]},
        ).status
        == "NO_MATCH"
    )
    assert (
        eval_condition_tree(
            {"op": "NOT_IN", "fact": "owned", "value": [6, 8, 12]},
            {"owned": [1, 4]},
        ).status
        == "MATCH"
    )
    assert (
        eval_condition_tree(
            {"op": "GT", "fact": "a", "value_fact": "b"},
            {"a": 7.5, "b": 6.2},
        ).status
        == "MATCH"
    )
    assert (
        eval_condition_tree(
            {"op": "GT", "fact": "a", "value_fact": "b"},
            {"a": 7.5},
        ).status
        == "UNKNOWN"
    )


def test_v60_1_review_defects_fixed() -> None:
    from parashar.decision_intelligence.v54_v58_providers import (
        enrich_sc08_and_house_lord_facts,
        enrich_wave_e_facts,
    )
    from parashar.knowledge.universal_condition_engine import eval_condition_tree
    from parashar.knowledge.v45_chart_facts import extract_chart_facts

    # Defect 1: EQ/NEQ with list-valued actual & scalar expected must not produce false NO_MATCH
    assert (
        eval_condition_tree(
            {"op": "EQ", "fact": "transit.sign_or_trine_of", "value": "sphuta.jupiter_plus_rahu"},
            {"transit.sign_or_trine_of": ["natal.8th_lord", "sphuta.jupiter_plus_rahu"]},
        ).status
        == "MATCH"
    )
    assert (
        eval_condition_tree(
            {"op": "EQ", "fact": "transit.sign_or_trine_of", "value": "sphuta.jupiter_plus_rahu"},
            {"transit.sign_or_trine_of": ["natal.8th_lord"]},
        ).status
        == "NO_MATCH"
    )
    assert (
        eval_condition_tree(
            {"op": "NEQ", "fact": "transit.sign_or_trine_of", "value": "sphuta.jupiter_plus_rahu"},
            {"transit.sign_or_trine_of": ["natal.8th_lord"]},
        ).status
        == "MATCH"
    )

    # Defect 2 & 3: real D3 lord computation + no hardcoded transit.in_drekkana_of="NONE"
    from parashar.astrocore.vargas import varga_sign

    signs = {"SU": 1, "MO": 2, "MA": 8, "ME": 3, "JU": 4, "VE": 7, "SA": 10, "RA": 6, "KE": 12}
    lon = {p: (s - 1) * 30.0 + 12.0 for p, s in signs.items()}
    facts = extract_chart_facts(
        1,
        signs,
        md_lord="JU",
        ad_lord="VE",
        planet_d9_signs={p: varga_sign(v, 9) for p, v in lon.items()},
    )
    facts["transit.contexts"] = {"JUPITER": {}, "SATURN": {}, "MOON": {}, "SUN": {}}
    # Missing Shadbala & aprakasha -> must omit D3 lord flags and transit.in_drekkana_of
    enrich_wave_e_facts(facts, signs, lon, {}, {}, {"JU": 100.0, "SA": 280.0}, md="JU", ad="VE")
    assert "stronger_luminary.d3_lord.present" not in facts
    assert "transit.in_drekkana_of" not in facts["transit.contexts"]["SATURN"]
    # With Shadbala & 5 aprakasha longitudes -> actually computes D3 lord & Drekkana check
    facts["_aprakasha_longitudes"] = {"dhooma": 10.0, "vyatipata": 20.0, "parivesha": 30.0, "indrachapa": 40.0, "upaketu": 50.0}
    enrich_wave_e_facts(facts, signs, lon, {}, {"SU": 7.0, "MO": 5.0}, {"JU": 100.0, "SA": 152.0}, md="JU", ad="VE")
    assert "stronger_luminary.d3_lord.code" in facts
    assert facts["stronger_luminary.d3_lord.present"] is True
    assert facts["stronger_luminary.d3_lord.dignity_evaluated"] is True
    assert facts["transit.contexts"]["SATURN"]["transit.in_drekkana_of"] == "sphuta.dhuma_five_upagraha_sum"

    # Defect 4: missing prerequisite facts must not silently coerce to False
    facts2 = extract_chart_facts(
        1,
        signs,
        md_lord="JU",
        ad_lord="VE",
        planet_d9_signs={p: varga_sign(v, 9) for p, v in lon.items()},
    )
    enrich_sc08_and_house_lord_facts(facts2, signs, lon)
    assert "house_1_lord.in_gopuramsha" not in facts2
    assert "house_lord_1.in_vaisheshikamsha" not in facts2
    assert "house_1_lord.in_cruel_shashtyamsha" not in facts2
