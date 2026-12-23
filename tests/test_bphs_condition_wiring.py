"""Positive, negative, and UNKNOWN condition-wiring tests for BPHS & Dasha rules."""

from datetime import datetime, timezone

from parashar.astrocore.kundali import BirthInput, compute_kundali
from parashar.astrocore.predictor import predict_comprehensive
from parashar.contracts.ports import EphemerisConfig
from parashar.decision_intelligence.dasha_phala import _checks
from parashar.decision_intelligence.matrix import build_predictive_matrix
from parashar.knowledge.bphs_condition_map import eval_bphs_wave_condition
from parashar.timeephem.ephemeris import SkyfieldEphemeris


def test_universal_checks_positive_negative_and_unknown():
    # Positive + negative checks for Mars in Capricorn (exalted, house 10 kendra+upachaya)
    planets = [
        {
            "id": "MA",
            "sign": 10,
            "house_whole": 10,
            "longitude": 298.0,
            "dignity": "EXALTED",
            "combust": False,
            "retrograde": False,
            "lordships": [1, 8],
            "shadbala_rupas": 6.2,
            "bav": 5,
            "parivartana": True,
            "neecha_bhanga": False,
        },
        {"id": "SU", "sign": 10, "house_whole": 10},  # malefic join
        {"id": "JU", "sign": 2, "house_whole": 2},  # Jupiter 9th aspect to Capricorn (sign 10)
    ]
    c = _checks("MA", planets, md="JU")
    assert c["exalted"][2] is True
    assert c["kendra"][2] is True
    assert c["upachaya"][2] is True
    assert c["dusthana"][2] is False
    assert c["dusthana_lord"][2] is True
    assert c["shadbala_strong"][2] is True
    assert c["ashtakavarga_strong"][2] is True
    assert c["parivartana"][2] is True
    assert c["neecha_bhanga"][2] is False
    assert c["malefic_join"][2] is True and c["malefic_join"][3] == ["SU"]
    assert c["benefic_aspect"][2] is True and c["benefic_aspect"][3] == ["JU"]
    assert c["dashanath_friendly"][2] is True  # sign 2 -> sign 10 is 9th (trikona)

    # Missing fields must return None (UNKNOWN), never False
    sparse = _checks("MA", [{"id": "MA"}])
    for key in ("own", "exalted", "kendra", "combust", "shadbala_strong", "dashanath_friendly"):
        assert sparse[key][2] is None


def test_bphs_wave_condition_map_and_matrix_prose_separation():
    assert eval_bphs_wave_condition(
        {"condition": "Taurus Lagna with Saturn owning 9th and 10th houses"},
        {"lagna.sign": 2},
    ) == ("MATCH", ["lagna.sign"])
    assert eval_bphs_wave_condition(
        {"condition": "Taurus Lagna with Saturn owning 9th and 10th houses"},
        {"lagna.sign": 5},
    ) == ("NO_MATCH", ["lagna.sign"])
    assert eval_bphs_wave_condition(
        {"condition": "Taurus Lagna with Saturn owning 9th and 10th houses"},
        {},
    ) == ("UNKNOWN", ["lagna.sign"])
    assert eval_bphs_wave_condition(
        {"condition": "Overview of Shanti and Upaya as reflective balance"},
        {"lagna.sign": 2},
    ) == ("NOT_APPLICABLE", [])
    assert eval_bphs_wave_condition(
        {"condition": "mahadasha_rahu_18_years"},
        {"dasha.vimshottari.md": "RA"},
    ) == ("MATCH", ["dasha.vimshottari.md"])
    assert eval_bphs_wave_condition(
        {"condition": "mahadasha_saturn_19_years"},
        {"dasha.vimshottari.md": "RA"},
    ) == ("NO_MATCH", ["dasha.vimshottari.md"])
    assert eval_bphs_wave_condition(
        {"condition": "ad_rahu_jupiter"},
        {"dasha.vimshottari.md": "RA", "dasha.vimshottari.ad": "JU"},
    ) == ("MATCH", ["dasha.vimshottari.md", "dasha.vimshottari.ad"])
    assert eval_bphs_wave_condition(
        {"condition": "ad_saturn_venus"},
        {"dasha.vimshottari.md": "RA", "dasha.vimshottari.ad": "JU"},
    ) == ("NO_MATCH", ["dasha.vimshottari.md", "dasha.vimshottari.ad"])

    eng = SkyfieldEphemeris()
    cfg = EphemerisConfig()
    k = compute_kundali(
        BirthInput(
            local=datetime(1990, 5, 15, 10, 30, 0),
            latitude=28.6139,
            longitude=77.2090,
            zone="Asia/Kolkata",
        ),
        eng,
        cfg,
    )
    pred = predict_comprehensive(
        k,
        eng,
        cfg,
        28.6139,
        77.2090,
        as_of_utc=datetime(2015, 11, 3, 10, 55, 11, tzinfo=timezone.utc),
    )
    mat = build_predictive_matrix(k, pred, include_bphs_waves=True)
    assert mat["summary"]["prose_only"] < 700
    assert mat["summary"]["no_match"] > 80
    assert mat["summary"]["unknown"] < 15
