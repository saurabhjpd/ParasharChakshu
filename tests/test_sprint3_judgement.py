"""Sprint 3 Acceptance Tests: Graha, Bhava, Dasha, Varga Concordance, Domain & Evidence Graph."""

from __future__ import annotations

from datetime import datetime

from parashar.astrocore.evidence_graph import build_integrated_evidence_graph
from parashar.astrocore.kundali import BirthInput, compute_kundali
from parashar.astrocore.predictor import predict_comprehensive
from parashar.astrocore.sensitivity import calculate_stability
from parashar.contracts.ports import EphemerisConfig
from parashar.timeephem.ephemeris import SkyfieldEphemeris


def test_sprint3_integrated_evidence_graph_all_grahas_bhavas_domains() -> None:
    eph = SkyfieldEphemeris()
    cfg = EphemerisConfig()
    inp = BirthInput(
        local=datetime(1990, 5, 15, 10, 30),
        latitude=28.6139,
        longitude=77.2090,
        zone="Asia/Kolkata",
    )
    k = compute_kundali(inp, eph, cfg)
    pred = predict_comprehensive(k, eph, cfg, 28.6139, 77.2090)
    stab = calculate_stability(inp, eph, cfg, 15)

    eg = build_integrated_evidence_graph(k, pred, stab)

    # All 9 Grahas
    assert set(eg["grahas"].keys()) == {"SU", "MO", "MA", "ME", "JU", "VE", "SA", "RA", "KE"}
    for g in eg["grahas"].values():
        assert {
            "functional_profile",
            "dignity",
            "strength",
            "dispositor_chain",
            "nakshatra_relationship",
            "varga_confirmation",
        } <= set(g.keys())

    # All 12 Bhavas with 5 separated evidence groups
    assert set(eg["bhavas"].keys()) == set(range(1, 13))
    for b in eg["bhavas"].values():
        assert set(b["evidence_groups"].keys()) == {
            "supporting",
            "opposing",
            "qualifying",
            "protective",
            "unstable_or_unavailable",
        }

    # D1-Varga concordance
    assert set(eg["varga_concordance"].keys()) == {"D9", "D10", "D24", "D7", "D30"}
    assert eg["varga_concordance"]["D9"]["status"] == "UNSTABLE"

    # Dasha judgement
    dj = eg["dasha_judgement"]
    assert set(dj["lords"].keys()) >= {"md", "ad", "pd"}
    assert dj["overall_tone"] in (
        "SUPPORTIVE",
        "MIXED_CONSTRUCTIVE",
        "CHALLENGING_REQUIRES_DISCIPLINE",
        "MIXED_CONTEXTUAL",
    )

    # All 5 Domains
    assert set(eg["domains"].keys()) == {"career", "wealth", "relationships", "education", "family"}
    assert set(eg["domains"]["career"]["orientations"].keys()) == {
        "employment",
        "business",
        "professional_practice",
        "foreign_work",
        "leadership",
    }
    assert "expenditure_obligations" in eg["domains"]["wealth"]
    assert "compatibility_and_jaimini" in eg["domains"]["relationships"]
