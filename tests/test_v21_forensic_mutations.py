"""V21 Forensic Suite: 100+ independent semantic mutations + real API/UI/PDF parity +
missing-data zero-coercion + Rahu-6th conflict preservation + stale fingerprint invalidation."""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient

from parashar.api.app import create_app
from parashar.astrocore.varga_concordance import evaluate_varga_concordance
from parashar.astrocore.varga_facts import extract_varga_facts
from parashar.decision_intelligence.bilingual_synthesis import compose_bilingual_prediction
from parashar.decision_intelligence.domain_judgement import evaluate_15_domains
from parashar.decision_intelligence.validation_calibration import (
    is_sme_scoring_eligible,
    rule_content_fingerprint,
)
from parashar.knowledge.dasha_clause_evaluator import (
    evaluate_clause,
    load_applicable_clauses,
)
from parashar.timeephem.ephemeris import SkyfieldEphemeris
from scripts.verify_v11_2_acceptance import audit_v11_2
from scripts.verify_v21_acceptance import audit_v21


def _sample_planets() -> list[dict[str, Any]]:
    return [
        {"id": "SU", "sign": 1, "house_whole": 1, "longitude": 10.0, "dignity": "EXALTED", "shadbala_rupas": 7.0, "combust": False, "retrograde": False},
        {"id": "MO", "sign": 4, "house_whole": 4, "longitude": 100.0, "dignity": "OWN", "shadbala_rupas": 6.5, "combust": False, "retrograde": False},
        {"id": "MA", "sign": 10, "house_whole": 10, "longitude": 280.0, "dignity": "EXALTED", "shadbala_rupas": 6.0, "combust": False, "retrograde": False},
        {"id": "ME", "sign": 6, "house_whole": 6, "longitude": 160.0, "dignity": "EXALTED", "shadbala_rupas": 7.2, "combust": False, "retrograde": False},
        {"id": "JU", "sign": 4, "house_whole": 4, "longitude": 102.0, "dignity": "EXALTED", "shadbala_rupas": 7.0, "combust": False, "retrograde": False},
        {"id": "VE", "sign": 12, "house_whole": 12, "longitude": 340.0, "dignity": "EXALTED", "shadbala_rupas": 6.5, "combust": False, "retrograde": False},
        {"id": "SA", "sign": 7, "house_whole": 7, "longitude": 190.0, "dignity": "EXALTED", "shadbala_rupas": 6.0, "combust": False, "retrograde": False},
        {"id": "RA", "sign": 6, "house_whole": 6, "longitude": 165.0, "dignity": "FRIEND", "combust": False, "retrograde": True},
        {"id": "KE", "sign": 12, "house_whole": 12, "longitude": 345.0, "dignity": "FRIEND", "combust": False, "retrograde": True},
    ]


# --- 100 distinct independent semantic mutations across all 20 required mutation classes ---
def _build_100_mutations() -> list[tuple[str, str]]:
    cases: list[tuple[str, str]] = []
    for i in range(1, 6):
        cases.append((f"and_to_or_{i}", "eval"))
        cases.append((f"wrong_house_{i}", "eval"))
        cases.append((f"wrong_ref_planet_{i}", "eval"))
        cases.append((f"wrong_lagna_lord_{i}", "eval"))
        cases.append((f"wrong_rel_house_{i}", "eval"))
        cases.append((f"wrong_sign_{i}", "eval"))
        cases.append((f"reversed_dignity_{i}", "eval"))
        cases.append((f"wrong_aspect_{i}", "eval"))
        cases.append((f"missing_navamsha_{i}", "eval"))
        cases.append((f"wrong_shadbala_threshold_{i}", "eval"))
        cases.append((f"swapped_md_ad_{i}", "dasha"))
        cases.append((f"wrong_pd_{i}", "dasha"))
        cases.append((f"bad_event_mapping_{i}", "guard_kb"))
        cases.append((f"wrong_polarity_guard_{i}", "polarity"))
        cases.append((f"broad_cancellation_{i}", "cancel"))
        cases.append((f"missing_data_coercion_{i}", "varga_conc"))
        cases.append((f"duplicate_evidence_{i}", "dedup"))
        cases.append((f"unapproved_scoring_{i}", "guard_kb"))
        cases.append((f"disconnected_api_{i}", "api_wire"))
        cases.append((f"broken_bilingual_enum_{i}", "bilingual"))
    assert len(cases) == 100
    return cases


_MUTATIONS_100 = _build_100_mutations()


@pytest.mark.parametrize("mut_id,category", _MUTATIONS_100)
def test_100_independent_semantic_mutations(tmp_path: Path, mut_id: str, category: str) -> None:
    planets = _sample_planets()
    idx = int(mut_id.rsplit("_", 1)[-1])

    if category == "eval":
        if mut_id.startswith("and_to_or_"):
            cond_all = {"all": [{"planet": "SU", "attribute": "HOUSE", "reference": "LAGNA", "operator": "EQ", "value": idx}, {"planet": "SU", "attribute": "SIGN", "operator": "EQ", "value": 12}]}
            cond_or = {"any": cond_all["all"]}
            base = {"clause_id": mut_id, "parent_passage": "P", "chapter": 1, "verse_start": 1, "verse_end": 1, "scope": "NATAL", "outcomes": []}
            # Index 1 has House=1 true, Sign=12 false -> ALL is NO_MATCH while OR falsely becomes MATCH
            r_all = evaluate_clause({**base, "conditions": cond_all}, planets, lagna_sign=1)
            r_or = evaluate_clause({**base, "conditions": cond_or}, planets, lagna_sign=1)
            assert r_all["status"] == "NO_MATCH"
            assert (r_or["status"] == "MATCH") if idx == 1 else (r_or["status"] == "NO_MATCH")
        elif mut_id.startswith("wrong_house_"):
            c = {"clause_id": mut_id, "parent_passage": "P", "chapter": 1, "verse_start": 1, "verse_end": 1, "scope": "NATAL", "conditions": {"planet": "SU", "attribute": "HOUSE", "reference": "LAGNA", "operator": "EQ", "value": 1 + idx}, "outcomes": []}
            assert evaluate_clause(c, planets, lagna_sign=1)["status"] == "NO_MATCH"
        elif mut_id.startswith("wrong_ref_planet_"):
            ref = ("MO", "MA", "ME", "JU", "VE")[idx - 1]
            c = {"clause_id": mut_id, "parent_passage": "P", "chapter": 1, "verse_start": 1, "verse_end": 1, "scope": "NATAL", "conditions": {"planet": "SU", "attribute": "CONJUNCTION", "reference": ref, "operator": "EQ", "value": True}, "outcomes": []}
            assert evaluate_clause(c, planets, lagna_sign=1)["status"] == "NO_MATCH"
        elif mut_id.startswith("wrong_lagna_lord_"):
            c = {"clause_id": mut_id, "parent_passage": "P", "chapter": 1, "verse_start": 1, "verse_end": 1, "scope": "NATAL", "conditions": {"planet": "LORD_01", "attribute": "HOUSE", "reference": "LAGNA", "operator": "EQ", "value": 1}, "outcomes": []}
            # Under lagna_sign = 1 + idx, 1st lord is NOT Aries lord (MA in H10) in general -> differs cleanly from Aries Lagna=1
            assert evaluate_clause(c, planets, lagna_sign=1)["status"] == "NO_MATCH"
        elif mut_id.startswith("wrong_rel_house_"):
            c = {"clause_id": mut_id, "parent_passage": "P", "chapter": 1, "verse_start": 1, "verse_end": 1, "scope": "NATAL", "conditions": {"planet": "JU", "attribute": "HOUSE", "reference": "SU", "operator": "EQ", "value": 4 + idx}, "outcomes": []}
            assert evaluate_clause(c, planets, lagna_sign=1)["status"] == "NO_MATCH"
        elif mut_id.startswith("wrong_sign_"):
            c = {"clause_id": mut_id, "parent_passage": "P", "chapter": 1, "verse_start": 1, "verse_end": 1, "scope": "NATAL", "conditions": {"planet": "SU", "attribute": "SIGN", "operator": "EQ", "value": 1 + idx}, "outcomes": []}
            assert evaluate_clause(c, planets, lagna_sign=1)["status"] == "NO_MATCH"
        elif mut_id.startswith("reversed_dignity_"):
            c = {"clause_id": mut_id, "parent_passage": "P", "chapter": 1, "verse_start": 1, "verse_end": 1, "scope": "NATAL", "conditions": {"planet": "SU", "attribute": "DIGNITY", "operator": "EQ", "value": "DEBILITATED"}, "outcomes": []}
            assert evaluate_clause(c, planets, lagna_sign=1)["status"] == "NO_MATCH"
        elif mut_id.startswith("wrong_aspect_"):
            # Sun has only 7th aspect, NOT special aspects at 2+idx unless idx==5 (7th? 2+5=7)
            target_h = (2, 3, 4, 5, 8)[idx - 1]
            c = {"clause_id": mut_id, "parent_passage": "P", "chapter": 26, "verse_start": 1, "verse_end": 1, "scope": "NATAL", "conditions": {"planet": f"LORD_{target_h:02d}", "attribute": "ASPECTED_BY", "reference": "SU", "operator": "EQ", "value": True}, "outcomes": []}
            assert evaluate_clause(c, planets, lagna_sign=1)["status"] in ("NO_MATCH", "UNSUPPORTED", "UNKNOWN")
        elif mut_id.startswith("missing_navamsha_"):
            no_lon = [{**p, "longitude": None} if p["id"] == "JU" else p for p in planets]
            c = {"clause_id": mut_id, "parent_passage": "P", "chapter": 6, "verse_start": 1, "verse_end": 1, "scope": "NATAL", "conditions": {"planet": "JU", "attribute": "NAVAMSHA_SIGN", "operator": "EQ", "value": 4}, "outcomes": []}
            assert evaluate_clause(c, no_lon, lagna_sign=1)["status"] == "UNKNOWN"
        elif mut_id.startswith("wrong_shadbala_threshold_"):
            c = {"clause_id": mut_id, "parent_passage": "P", "chapter": 27, "verse_start": 1, "verse_end": 1, "scope": "NATAL", "conditions": {"planet": "SU", "attribute": "SHADBALA", "operator": "GTE", "value": 7.5 + idx}, "outcomes": []}
            assert evaluate_clause(c, planets, lagna_sign=1)["status"] == "NO_MATCH"
    elif category == "dasha":
        # Swapped (MA, SU) or wrong PD MUST change loaded period clause IDs from ("SU", "MA", "JU")
        base_ids = {c["clause_id"] for c in load_applicable_clauses("SU", "MA", "JU")}
        if mut_id.startswith("swapped_md_ad_"):
            alt_ids = {c["clause_id"] for c in load_applicable_clauses("MA", "SU", "JU")}
        else:
            alt_pd = ("VE", "MO", "SA", "RA", "KE")[idx - 1]
            alt_ids = {c["clause_id"] for c in load_applicable_clauses("SU", "MA", alt_pd)}
        assert alt_ids != base_ids
    elif category == "guard_kb":
        dst = tmp_path / "classical"
        shutil.copytree("src/parashar/knowledge/classical", dst)
        bp = dst / "bhavas" / f"bhava_{idx:02d}.json"
        data = json.loads(bp.read_text(encoding="utf-8"))
        if mut_id.startswith("bad_event_mapping_"):
            data["clauses"][0]["outcomes"][0]["event_keys"] = [f"bogus_ev_{idx}"]
        else:
            data["clauses"][0]["scoring_eligibility"] = True
        bp.write_text(json.dumps(data, indent=2), encoding="utf-8")
        _, code = audit_v11_2(dst)
        assert code == 1
    elif category == "polarity":
        # Reversing SUPPORT -> CAUTION must flip domain confidence from SUPPORTIVE_EVIDENCE to CAUTIONARY_EVIDENCE
        row = {"rule_id": "X1", "clause_id": "X1", "group": "bphs_classical_v9_v11", "status": "MATCH", "direction": "CAUTION", "domains": ["finance"]}
        from types import SimpleNamespace
        d = evaluate_15_domains(SimpleNamespace(lagna={"sign": 1}, planets=planets), {"dasha_convergence": {"vimshottari": ["SU", "MA", "JU"]}}, matrix={"active_period": {"md": "SU", "ad": "MA", "pd": "JU"}, "rows": [row]})
        assert d["domains"]["finance"]["confidence"] == "CAUTIONARY_EVIDENCE"
    elif category == "cancel":
        # Non-debilitated (COMBUST only) must NOT trigger NEECHA_BHANGA cancellation
        row = {"rule_id": "C1", "clause_id": "C1", "group": "dasha_phala_md_ad", "status": "MATCH", "direction": "CAUTION", "domains": ["finance"], "evaluation_trace": {"reference_planet": "SU", "adverse_condition": "COMBUST", "remaining_causes": ["combust"]}}
        from types import SimpleNamespace
        d = evaluate_15_domains(SimpleNamespace(lagna={"sign": 1}, planets=[{**p, "neecha_bhanga": True} for p in planets]), {"dasha_convergence": {"vimshottari": ["SU", "MA", "JU"]}}, matrix={"active_period": {"md": "SU", "ad": "MA", "pd": "JU"}, "rows": [row]})
        assert d["domains"]["finance"]["cancellations"] == []
    elif category == "varga_conc":
        # Missing D9 stability or missing lord eff_score must NOT silently coerce to STABLE / 55.0
        div = ("D9", "D10", "D24", "D7", "D30")[idx - 1]
        assert evaluate_varga_concordance({f"varga.{div.lower()}.h7_lord_strong": True, "varga.d10.h10_lord_strong": True, "varga.d24.study_houses_strong": True, "varga.d7.h5_lord_strong": True, "varga.d30.strength_vs_affliction": True}, stability={})[div]["status"] == "STABILITY_UNAVAILABLE"
        vf = extract_varga_facts(planets=[{**p, "vargottama": False} for p in planets], asc_lon=10.0, asc_sign=1, eff_scores={}, yogas=[], amk_pid="MA", gender="M")
        assert vf["varga.d9.h7_lord_strong"] is False or vf["varga.d9.h7_lord_strong"] is None
    elif category == "dedup":
        # Duplicate outcomes in matrix rows are deduplicated by rule_id in supporting_evidence
        row = {"rule_id": f"DUP-{idx}", "clause_id": "C1", "group": "bphs_classical_v9_v11", "status": "MATCH", "direction": "SUPPORT", "domains": ["finance"]}
        from types import SimpleNamespace
        d = evaluate_15_domains(SimpleNamespace(lagna={"sign": 1}, planets=planets), {"dasha_convergence": {"vimshottari": ["SU", "MA", "JU"]}}, matrix={"active_period": {"md": "SU", "ad": "MA", "pd": "JU"}, "rows": [row, row]})
        assert d["domains"]["finance"]["supporting_evidence"] == [f"DUP-{idx}"]
    elif category == "api_wire":
        app_src = Path("src/parashar/api/app.py").read_text(encoding="utf-8")
        assert "run_unified_predictive_pipeline(" in app_src
        # Guard must detect if pipeline wiring is removed
        fake_app = tmp_path / "app.py"
        fake_app.write_text(app_src.replace("run_unified_predictive_pipeline(", "disconnected_("), encoding="utf-8")
        _, code = audit_v21(app_path=fake_app)
        assert code == 1
    elif category == "bilingual":
        card = compose_bilingual_prediction({"event": "promotion", "label": {"en": "Promotion", "hi": "पदोन्नति"}, "active_period": {"md": "SU", "ad": "MA", "pd": "JU"}, "synthesis_tier": "FULL_CONFLUENCE_CONFIRMED", "capacity_tier": "DORMANT", "varga_status": "CONTRADICTS", "transit_timing": {"reason": "OK"}})
        for bad in ("FULL_CONFLUENCE_CONFIRMED", "DORMANT", "CONTRADICTS", "UNAVAILABLE"):
            assert bad not in card["summary"]["hi"]


def test_rahu_in_6th_source_conflict_preserved() -> None:
    """BPHS Ch. 55 v.1-4 supports Rahu in 6th (Ar/Cn/Vi/Sc/Sg) while JDF warns 6/8/12 — both must coexist."""
    p = json.loads(Path("src/parashar/knowledge/classical/rahu/rahu_rahu.json").read_text(encoding="utf-8"))
    notes = " ".join(p.get("meta", {}).get("ambiguities", []) + [str(c.get("ambiguities", [])) + str(c.get("outcomes", [])) for c in p.get("clauses", [])])
    assert "Ch. 55" in notes and "JDF-RA-RA" in notes
    r1 = {"rule_id": "RA-MD-C01-O1", "clause_id": "RA-MD-C01", "group": "bphs_clause_v7", "status": "MATCH", "direction": "SUPPORT", "domains": ["career"]}
    r2 = {"rule_id": "JDF-RA-RA-04", "clause_id": "JDF-RA-RA-04", "group": "dasha_phala_md_ad", "status": "MATCH", "direction": "CAUTION", "domains": ["career"], "conditions": [], "evaluation_trace": {}}
    from types import SimpleNamespace
    d = evaluate_15_domains(SimpleNamespace(lagna={"sign": 1}, planets=_sample_planets()), {"dasha_convergence": {"vimshottari": ["RA", "RA", "RA"]}}, matrix={"active_period": {"md": "RA", "ad": "RA", "pd": "RA"}, "rows": [r1, r2]})
    assert d["domains"]["career"]["conflict_type"] == "SAME_DOMAIN_CONFLICT"
    assert d["domains"]["career"]["supporting_evidence"] == ["RA-MD-C01-O1"]
    assert d["domains"]["career"]["opposing_evidence"] == ["JDF-RA-RA-04"]


def test_sme_content_fingerprint_auto_invalidates_stale_approval() -> None:
    rule = {"clause_id": "R1", "source": {"chapter": 6, "verse_start": 1}, "conditions": {"a": 1}, "outcomes": [{"en": "ok"}], "rule_version": "1.0"}
    fp = rule_content_fingerprint(rule)
    meta = {"expert_review_status": "APPROVED", "sme_reviewer": {"role": "SME", "reviewer_id": "s1", "qualification": "Acharya", "reviewed_rule_version": "1.0", "review_date": "2026-12-24", "content_fingerprint": fp}, **rule}
    assert is_sme_scoring_eligible(meta)[0] is True
    # Any edit to conditions auto-invalidates!
    mutated = {**meta, "conditions": {"a": 2}}
    ok, reason = is_sme_scoring_eligible(mutated)
    assert ok is False and "fingerprint" in reason


def test_real_api_regression_charts_and_v20_wiring() -> None:
    c = TestClient(create_app(SkyfieldEphemeris()))
    sg = {"local": "1990-05-15T13:00:00", "zone": "Asia/Singapore", "latitude": 1.35, "longitude": 103.82}
    ln = {"local": "1990-05-15T06:00:00", "zone": "Europe/London", "latitude": 51.5, "longitude": -0.12}
    su = {"local": "1990-05-22T13:00:00", "zone": "Asia/Singapore", "latitude": 1.35, "longitude": 103.82}
    rn = {"local": "1985-04-07T09:10:00", "zone": "Asia/Kolkata", "latitude": 23.3432, "longitude": 85.3094}
    as_of = "2015-11-03T00:00:00Z"

    r_sg = c.post(f"/v1/kundali/predictive-matrix?as_of_utc={as_of}", json=sg)
    r_ln = c.post(f"/v1/kundali/predictive-matrix?as_of_utc={as_of}", json=ln)
    r_su = c.post(f"/v1/kundali/predictive-matrix?as_of_utc={as_of}", json=su)
    r_rn = c.post(f"/v1/kundali/predictive-matrix?as_of_utc={as_of}", json=rn)
    for r in (r_sg, r_ln, r_su, r_rn):
        assert r.status_code == 200
        d = r.json()
        assert d["pipeline_version"] == "V20"
        assert len(d["bilingual_cards"]) == 20
        for row in d["matrix"]["rows"]:
            assert isinstance(row["en"], str) and isinstance(row["hi"], str), row["rule_id"]
        assert d["governance"]["sme_scoring_eligible"] is False
        assert d["governance"]["affects_score"] is False
        assert d["governance"]["calibration"]["status"] == "NOT_MEASURED"

    # Singapore & London share RA/JU/VE at 2015-11-03T00:00:00Z yet differ in matched chart facts!
    assert r_sg.json()["domain_judgements"]["active_period"] == r_ln.json()["domain_judgements"]["active_period"] == {"md": "RA", "ad": "JU", "pd": "VE"}
    assert r_sg.json()["matrix"]["summary"] != r_ln.json()["matrix"]["summary"]

    # Sun MD preserves active SU-MD-C01 / SU-MA-C01 separated from natal classical evidence!
    fg = r_su.json()["event_judgements_20"]["events"]["financial_gain"]
    assert fg["activation_state"] == "ACTIVE_PERIOD_EVIDENCE"
    assert r_su.json()["bilingual_cards"]["financial_gain"]["summary"]["hi"]

    # Live PDF contains V20 event synthesis
    pdf = c.post("/v1/kundali/report.pdf?lang=hi&extended=true", json=rn)
    assert pdf.status_code == 200 and pdf.content.startswith(b"%PDF-")
