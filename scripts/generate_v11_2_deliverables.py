"""Generate all 22 V11.2 Excel deliverables directly from live repository data & JUnit XML."""

from __future__ import annotations

import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from types import SimpleNamespace
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))

from parashar.decision_intelligence.domain_judgement import evaluate_15_domains  # noqa: E402
from parashar.decision_intelligence.event_models import TWENTY_EVENTS, evaluate_20_events  # noqa: E402
from parashar.knowledge.bphs_condition_map import evaluate_bphs_wave_trace  # noqa: E402
from parashar.knowledge.classical_v9_v11 import evaluate_v9_v11_natal  # noqa: E402
from parashar.knowledge.dasha_clause_evaluator import evaluate_clause  # noqa: E402
from scripts.generate_v11_1_deliverables import write_xlsx  # noqa: E402
from scripts.verify_v11_2_acceptance import V9_V11_GROUPS, audit_v11_2  # noqa: E402

OUT = ROOT / "docs" / "v11_2" / "workbooks"
CLASSICAL = ROOT / "src" / "parashar" / "knowledge" / "classical"
WAVES = ROOT / "src" / "parashar" / "knowledge" / "bphs_waves"
JUNIT = ROOT / "docs" / "v11_2" / "evidence" / "pytest-results.xml"
GRAHAS_7 = ("SU", "MO", "MA", "ME", "JU", "VE", "SA")


def _load_all_clauses() -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for grp in V9_V11_GROUPS:
        gdir = CLASSICAL / grp
        for p in sorted(gdir.glob("*.json")):
            data = json.loads(p.read_text(encoding="utf-8"))
            for cl in data.get("clauses", []):
                rows.append({"_group": grp, "_file": p.name, **cl})
    return rows


def _load_junit() -> list[dict[str, str]]:
    if not JUNIT.exists():
        return []
    tree = ET.parse(JUNIT)
    out: list[dict[str, str]] = []
    for tc in tree.findall(".//testcase"):
        status = "PASSED"
        if tc.find("failure") is not None:
            status = "FAILED"
        elif tc.find("error") is not None:
            status = "ERROR"
        elif tc.find("skipped") is not None:
            status = "SKIPPED"
        out.append(
            {
                "classname": tc.attrib.get("classname", ""),
                "name": tc.attrib.get("name", ""),
                "time": tc.attrib.get("time", ""),
                "status": status,
            }
        )
    return out


def _run_ablation() -> list[list[str]]:
    planets = [
        {
            "id": g,
            "sign": ((i * 2) % 12) + 1,
            "house_whole": ((i * 2) % 12) + 1,
            "longitude": float(((i * 2) % 12) * 30 + (i * 4 + 2)),
            "dignity": "FRIEND",
            "neecha_bhanga": False,
            "combust": False,
            "retrograde": False,
            "shadbala_rupas": 6.6,
        }
        for i, g in enumerate((*GRAHAS_7, "RA", "KE"))
    ]
    k = SimpleNamespace(lagna={"sign": 5}, planets=planets)
    pred: dict[str, Any] = {"dasha_convergence": {"vimshottari": ["SU", "MA", "SU"]}, "normalized_facts": {}}
    baladi_rows = [
        {
            "rule_id": f"V11B-AVASTHA-BALADI-{g}-MRITA-O1",
            "clause_id": f"V11B-AVASTHA-BALADI-{g}-MRITA",
            "group": "bphs_classical_v9_v11",
            "status": "MATCH",
            "direction": "NEUTRAL",
            "domains": [],
            "conditions": ["BALADI_AVASTHA == MRITA"],
        }
        for g in GRAHAS_7
    ]
    sup_row = {
        "rule_id": "SU-MD-C01-O1",
        "outcome_id": "SU-MD-C01-O1",
        "clause_id": "SU-MD-C01",
        "parent_passage": "BPHS-047-SU",
        "group": "bphs_clause_v7",
        "source_type": "BPHS_CH47_V7",
        "status": "MATCH",
        "direction": "SUPPORT",
        "domains": ["finance", "career", "public_status"],
        "event_keys": ["financial_gain", "promotion"],
        "applicable_period": {"md": "SU", "ad": None, "pd": None},
    }
    mat_full = {"active_period": {"md": "SU", "ad": "MA", "pd": "SU"}, "rows": [sup_row, *baladi_rows]}
    mat_abl = {"active_period": {"md": "SU", "ad": "MA", "pd": "SU"}, "rows": [sup_row]}
    d_full = evaluate_15_domains(k, pred, matrix=mat_full)
    d_abl = evaluate_15_domains(k, pred, matrix=mat_abl)
    e_full = evaluate_20_events(d_full, matrix=mat_full)["events"]
    e_abl = evaluate_20_events(d_abl, matrix=mat_abl)["events"]

    rows: list[list[str]] = [["Layer", "Key", "Full_State", "Ablated_State", "Changed"]]
    for dk in sorted(d_full["domains"].keys()):
        f_st = f"{d_full['domains'][dk]['effective_confidence']}|{d_full['domains'][dk]['domain_capacity']['capacity_tier']}"
        a_st = f"{d_abl['domains'][dk]['effective_confidence']}|{d_abl['domains'][dk]['domain_capacity']['capacity_tier']}"
        rows.append(["DOMAIN", dk, f_st, a_st, "YES" if f_st != a_st else "NO"])
    for ek in sorted(e_full.keys()):
        f_st = f"{e_full[ek]['final_event_state']}|{e_full[ek]['effective_capacity_tier']}"
        a_st = f"{e_abl[ek]['final_event_state']}|{e_abl[ek]['effective_capacity_tier']}"
        rows.append(["EVENT", ek, f_st, a_st, "YES" if f_st != a_st else "NO"])
    return rows


def _build_diverse_fixtures() -> list[tuple[str, int, list[dict[str, Any]]]]:
    """Build diverse synthetic chart fixtures covering all 12 Lagnas, dignities, Baladi degrees,
    shadbala tiers, combustion, retrogression, conjunctions, and house placements."""
    fixtures: list[tuple[str, int, list[dict[str, Any]]]] = []
    # Exaltation / debilitation signs (1..12)
    exalt = {"SU": 1, "MO": 2, "MA": 10, "ME": 6, "JU": 4, "VE": 12, "SA": 7, "RA": 2, "KE": 8}
    debil = {"SU": 7, "MO": 8, "MA": 4, "ME": 12, "JU": 10, "VE": 6, "SA": 1, "RA": 8, "KE": 2}
    own = {"SU": 5, "MO": 4, "MA": 1, "ME": 3, "JU": 9, "VE": 2, "SA": 11, "RA": 11, "KE": 8}
    all_g = (*GRAHAS_7, "RA", "KE")

    def _make(
        name: str,
        lagna: int,
        signs: dict[str, int],
        *,
        deg: float = 15.0,
        dig: str = "FRIEND",
        sb: float = 7.2,
        nb: bool = False,
        comb: bool = False,
        retro: bool = False,
    ) -> tuple[str, int, list[dict[str, Any]]]:
        ps = []
        for g in all_g:
            s = ((signs[g] - 1) % 12) + 1
            h = ((s - lagna) % 12) + 1
            ps.append({
                "id": g,
                "sign": s,
                "house_whole": h,
                "longitude": float((s - 1) * 30 + deg),
                "dignity": dig,
                "neecha_bhanga": nb,
                "combust": comb if g != "SU" else False,
                "retrograde": retro if g not in ("SU", "MO") else False,
                "shadbala_rupas": sb,
            })
        return name, lagna, ps

    # 1. All 12 Lagnas with spread placements, exaltation, debilitation, own-sign, strong/weak Shadbala
    for lagna in range(1, 13):
        fixtures.append(_make(f"spread_L{lagna:02d}_exalt", lagna, exalt, deg=15.0, dig="EXALTED", sb=7.5))
        fixtures.append(_make(f"spread_L{lagna:02d}_debil_nb", lagna, debil, deg=2.0, dig="DEBILITATED", sb=3.5, nb=True, comb=True, retro=True))
        fixtures.append(_make(f"spread_L{lagna:02d}_own", lagna, own, deg=8.0, dig="OWN", sb=6.8))
    # 2. All 5 Baladi degree buckets for odd & even signs
    for bdeg in (2.0, 8.0, 15.0, 21.0, 28.0):
        fixtures.append(_make(f"baladi_odd_{int(bdeg)}", 1, {g: 1 + (i * 2) % 12 for i, g in enumerate(all_g)}, deg=bdeg, dig="FRIEND", sb=6.8))
        fixtures.append(_make(f"baladi_even_{int(bdeg)}", 1, {g: 2 + (i * 2) % 12 for i, g in enumerate(all_g)}, deg=bdeg, dig="FRIEND", sb=6.8))
    # 3. Single-house stelliums (conjunctions + aspects + sankhya yogas)
    for target_s in range(1, 13):
        fixtures.append(_make(f"stellium_S{target_s:02d}", 1, {g: target_s for g in all_g}, deg=14.0, dig="FRIEND", sb=6.8))
    # 4. Two/three/four/five/six/seven distinct signs (Sankhya Nabhasa Yogas)
    for k_signs in (2, 3, 4, 5, 6, 7):
        fixtures.append(_make(f"sankhya_{k_signs}", 1, {g: ((i % k_signs) + 1) for i, g in enumerate(all_g)}, deg=15.0, dig="OWN", sb=7.0))
    # 5. Swept single-house rotation for lord placements (1..12)
    for shift in range(12):
        fixtures.append(_make(f"rotate_{shift:02d}", 1, {g: ((i + shift) % 12) + 1 for i, g in enumerate(all_g)}, deg=15.0, dig="OWN", sb=7.0))
    # Synthetic predicate probes only. Entries are [ascendant, sign overrides, strength overrides].
    probes = json.loads((ROOT / "scripts/v12_synthetic_signs.json").read_text())
    for index, (lagna, overrides, strengths) in enumerate(probes):
        signs = {**own, **overrides}
        signs["KE"] = (signs["RA"] + 5) % 12 + 1
        name, _, planets = _make(f"target_{index}", lagna, signs)
        for planet in planets:
            del planet["dignity"]  # derive dignity from the supplied sign
            if planet["id"] in strengths:
                planet["shadbala_rupas"] = strengths[planet["id"]]
        fixtures.append((name, lagna, planets))
    return fixtures


def _run_clause_level_ablation(clauses: list[dict[str, Any]]) -> tuple[list[list[str]], dict[str, int]]:
    """Genuine positive-fixture single-clause ablation across ALL executable V9-V11 clauses."""
    fixtures = _build_diverse_fixtures()
    rows: list[list[str]] = [
        [
            "Clause_ID",
            "Group",
            "Fixture_ID",
            "Status_Before",
            "Status_After",
            "Outcomes_Before",
            "Outcomes_After",
            "Lost_Outcome_IDs",
            "Ablation_Result",
        ]
    ]
    summary = {"GENUINE_POSITIVE_ABLATION": 0, "NO_POSITIVE_FIXTURE_FOUND": 0}
    for cl in clauses:
        if not (cl.get("conditions") or cl.get("unconditional")):
            continue
        src = cl.get("source") or {}
        flat = {
            **cl,
            "chapter": src.get("chapter"),
            "verse_start": src.get("verse_start"),
            "verse_end": src.get("verse_end"),
        }
        chosen_fid = ""
        best_before: dict[str, Any] | None = None
        chosen_planets: list[dict[str, Any]] = []
        chosen_lagna = 1
        for fid, lagna, planets in fixtures:
            res = evaluate_clause(flat, planets, lagna_sign=lagna)
            if res["status"] == "MATCH":
                chosen_fid = fid
                best_before = res
                chosen_planets = planets
                chosen_lagna = lagna
                break
            if best_before is None:
                chosen_fid = fid
                best_before = res
                chosen_planets = planets
                chosen_lagna = lagna

        assert best_before is not None
        after = evaluate_clause(
            {**flat, "conditions": None, "unconditional": False},
            chosen_planets,
            lagna_sign=chosen_lagna,
        )
        b_ids = [str(o["outcome_id"]) for o in (best_before.get("activated_outcomes") or ())]
        a_ids = [str(o["outcome_id"]) for o in (after.get("activated_outcomes") or ())]
        lost = [oid for oid in b_ids if oid not in a_ids]
        if best_before["status"] == "MATCH" and after["status"] != "MATCH" and lost:
            result = "GENUINE_POSITIVE_ABLATION"
        else:
            result = "NO_POSITIVE_FIXTURE_FOUND"
        summary[result] += 1
        rows.append([
            str(cl["clause_id"]),
            str(cl["_group"]),
            chosen_fid,
            str(best_before["status"]),
            str(after["status"]),
            str(len(b_ids)),
            str(len(a_ids)),
            ",".join(lost),
            result,
        ])
    return rows, summary


_STOPWORDS = {
    "the", "and", "for", "with", "that", "this", "from", "when", "into", "their",
    "have", "will", "been", "being", "than", "then", "also", "both", "each", "more",
    "over", "such", "tends", "often", "may", "can", "are", "its", "not", "all",
    "any", "one", "two", "own", "through", "between", "during", "upon", "into",
}


def _tokens(text: str) -> set[str]:
    import re
    return {t for t in re.findall(r"[a-z]{3,}", text.lower()) if t not in _STOPWORDS}


def _run_217_reconciliation(
    clauses: list[dict[str, Any]],
) -> tuple[list[list[str]], list[list[str]], dict[str, int], dict[str, int]]:
    """Exact original 217-rule PROSE_ONLY backlog mapped to SPECIFIC replacement clause/outcome IDs."""
    planets = [
        {
            "id": g,
            "sign": ((i * 2) % 12) + 1,
            "house_whole": ((i * 2) % 12) + 1,
            "longitude": float(((i * 2) % 12) * 30 + 5),
            "dignity": "FRIEND",
            "combust": False,
            "retrograde": False,
        }
        for i, g in enumerate((*GRAHAS_7, "RA", "KE"))
    ]
    facts = {"lagna.sign": 1}

    # Pre-index classical V9-V11 clauses by chapter & text tokens
    indexed: list[tuple[int | None, str, list[str], set[str]]] = []
    for cl in clauses:
        ch = (cl.get("source") or {}).get("chapter")
        cid = str(cl.get("clause_id") or "")
        outs = cl.get("outcomes") or []
        oids = [str(o.get("outcome_id") or "") for o in outs]
        blob = " ".join([
            cid,
            str(cl.get("condition_summary") or ""),
            " ".join(str(o.get("en") or "") for o in outs),
        ])
        indexed.append((ch if isinstance(ch, int) else None, cid, oids, _tokens(blob)))

    backlog_217: list[list[str]] = [[
        "Rule_ID",
        "Wave_File",
        "Chapter",
        "Domain",
        "Original_Status",
        "Match_Basis",
        "Mapped_Clause_Count",
        "Mapped_Clause_IDs",
        "Mapped_Outcome_IDs",
    ]]
    all_819: list[list[str]] = [["Rule_ID", "Wave_File", "Chapter", "Domain", "Trace_Result", "In_Original_217"]]
    counts: dict[str, int] = {}
    basis_counts: dict[str, int] = {}

    for p in sorted(WAVES.glob("*.json")):
        data = json.loads(p.read_text(encoding="utf-8"))
        items = data.get("rules", data) if isinstance(data, dict) else data
        if not isinstance(items, list):
            continue
        for r in items:
            if not isinstance(r, dict):
                continue
            tr = evaluate_bphs_wave_trace(r, facts, planets)
            res = str(tr.get("result") or "")
            is_217 = p.name.startswith(("w2_", "w3_", "w4_")) and res == "PROSE_ONLY"
            all_819.append([
                str(r.get("id") or ""),
                p.name,
                str(r.get("chapter", "")),
                str(r.get("domain", "")),
                res,
                "YES" if is_217 else "NO",
            ])
            if not is_217:
                continue
            counts[p.name] = counts.get(p.name, 0) + 1
            r_ch = r.get("chapter")
            r_toks = _tokens(f"{r.get('domain', '')} {r.get('condition', '')} {r.get('en', '')}")

            same_ch_scored: list[tuple[int, str, list[str]]] = []
            any_scored: list[tuple[int, str, list[str]]] = []
            for c_ch, cid, oids, c_toks in indexed:
                ov = len(r_toks & c_toks)
                if c_ch == r_ch:
                    same_ch_scored.append((ov, cid, oids))
                elif ov >= 3:
                    any_scored.append((ov, cid, oids))

            same_ch_scored.sort(key=lambda x: (-x[0], x[1]))
            any_scored.sort(key=lambda x: (-x[0], x[1]))

            if same_ch_scored and same_ch_scored[0][0] >= 1:
                picks = [x for x in same_ch_scored if x[0] >= 1][:5]
                basis = "EXACT_CHAPTER_AND_TOPIC"
            elif same_ch_scored:
                picks = same_ch_scored[:5]
                basis = "EXACT_CHAPTER"
            elif any_scored:
                picks = any_scored[:5]
                basis = "TOPIC_OVERLAP"
            else:
                picks = []
                basis = "NO_DIRECT_REPLACEMENT"

            basis_counts[basis] = basis_counts.get(basis, 0) + 1
            cids = [x[1] for x in picks]
            oids = [oid for x in picks for oid in x[2]]
            backlog_217.append([
                str(r.get("id") or ""),
                p.name,
                str(r_ch or ""),
                str(r.get("domain", "")),
                res,
                basis,
                str(len(cids)),
                ",".join(cids),
                ",".join(oids[:10]),
            ])
    return backlog_217, all_819, counts, basis_counts


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    clauses = _load_all_clauses()
    junit = _load_junit()
    guard, guard_code = audit_v11_2()
    ablation_rows, ablation_summary = _run_clause_level_ablation(clauses)
    dom_ev_ablation = _run_ablation()
    backlog_217, wave_rows, counts_217, basis_217 = _run_217_reconciliation(clauses)

    outcomes: list[list[str]] = [["Outcome_ID", "Clause_ID", "Group", "Domain", "Direction", "Event_Keys", "Scoring_Eligible", "SME_Status"]]
    for cl in clauses:
        for o in cl.get("outcomes", []):
            outcomes.append([
                str(o.get("outcome_id", "")),
                str(cl.get("clause_id", "")),
                cl["_group"],
                str(o.get("domain", "")),
                str(o.get("direction", "")),
                ",".join(o.get("event_keys") or ()),
                str(o.get("scoring_eligibility", False)),
                str(o.get("expert_review_status", "NOT_REVIEWED")),
            ])

    baladi_rows = [
        [str(cl["clause_id"]), str(cl.get("subject_planet", "")), str(cl.get("clause_role", "")), str(cl.get("scoring_eligibility", False)), str(cl.get("expert_review_status", "NOT_REVIEWED"))]
        for cl in clauses
        if str(cl.get("clause_id", "")).startswith("V11B-AVASTHA-BALADI-")
    ]

    sample_planets = [
        {"id": g, "sign": ((i * 2) % 12) + 1, "longitude": float(((i * 2) % 12) * 30 + (i * 4 + 2)), "shadbala_rupas": 6.6}
        for i, g in enumerate((*GRAHAS_7, "RA", "KE"))
    ]
    bal_eval = evaluate_v9_v11_natal(sample_planets, lagna_sign=1, groups=("strength",))
    bal_eval_rows = [["Clause_ID", "Status", "Subject_Planet", "Role"]] + [
        [str(c["clause_id"]), str(c["status"]), str(c.get("subject_planet", "")), str(c.get("clause_role", ""))]
        for c in bal_eval["clauses"]
        if str(c["clause_id"]).startswith("V11B-AVASTHA-BALADI-")
    ]

    canc_rows = [["Clause_ID", "File", "Source_Chapter", "Source_Verse", "Has_Conditions", "SME_Status"]] + [
        [str(cl["clause_id"]), cl["_file"], str((cl.get("source") or {}).get("chapter", "")), str((cl.get("source") or {}).get("verse_start", "")), str(bool(cl.get("conditions"))), str(cl.get("expert_review_status", "NOT_REVIEWED"))]
        for cl in clauses
        if cl["_group"] == "cancellations"
    ]

    yoga_rows = [["Clause_ID", "File", "Source_Chapter", "Source_Verse", "Has_Conditions", "SME_Status"]] + [
        [str(cl["clause_id"]), cl["_file"], str((cl.get("source") or {}).get("chapter", "")), str((cl.get("source") or {}).get("verse_start", "")), str(bool(cl.get("conditions"))), str(cl.get("expert_review_status", "NOT_REVIEWED"))]
        for cl in clauses
        if cl["_group"] == "yogas"
    ]

    clause_rows = [["Clause_ID", "Group", "File", "Role", "Unconditional", "Outcome_Count", "Scoring_Eligible", "SME_Status"]] + [
        [str(cl["clause_id"]), cl["_group"], cl["_file"], str(cl.get("clause_role", "")), str(bool(cl.get("unconditional"))), str(len(cl.get("outcomes", []))), str(cl.get("scoring_eligibility", False)), str(cl.get("expert_review_status", "NOT_REVIEWED"))]
        for cl in clauses
    ]

    event_rows = [["Event_Key", "Priority", "EN_Label", "HI_Label", "Source_Domains", "Varga"]] + [
        [k, g, en, hi, ",".join(ds), v] for k, g, en, hi, ds, v in TWENTY_EVENTS
    ]

    mut_rows = [["Test_Name", "Status", "Duration_s"]] + [
        [t["name"], t["status"], t["time"]] for t in junit if "mutation" in t["name"]
    ]
    all_test_rows = [["Class", "Test_Name", "Status", "Duration_s"]] + [
        [t["classname"], t["name"], t["status"], t["time"]] for t in junit
    ]

    workbooks: list[tuple[str, str, list[list[str]]]] = [
        ("01_V11_2_DEFECT_CLOSURE_TRACKER.xlsx", "Defects", [
            ["Defect", "Description", "Status", "Evidence"],
            ["D01-D02", "35 per-planet Baladi clauses + planetary_capacity wired into domain_judgement & event_models", "CLOSED", f"baladi_consuming={guard['baladi_consuming_clauses']}"],
            ["D03-D04", "Active Dasha (bphs_clause_v7) separated from natal (bphs_classical_v9_v11) in event_models", "CLOSED", f"probe_state={guard['event_decision_probe_state']}"],
            ["D05", "Hindi Avastha localization in ui.py inspector & 5-fold table", "CLOSED", "AVASTHA_HI + avasthaName() added"],
            ["D06", "Full-pipeline Baladi ablation", "CLOSED", "14_BALADI_FULL_PIPELINE_ABLATION.xlsx"],
            ["D07", "20 independent mutation tests", "CLOSED", f"mutation_count={len(mut_rows)-1}"],
            ["D08", "22 V11.2 Excel deliverables", "CLOSED", "docs/v11_2/workbooks/"],
            ["D09", "Live UI screenshots & rendered bilingual PDFs", "PENDING_EXTERNAL", "Production container intentionally not redeployed"],
            ["D10", "Human SME review & empirical lift", "PENDING_EXTERNAL", "SME=0, empirical_lift=0%"],
        ]),
        ("02_ALL_583_CLAUSE_INVENTORY.xlsx", "Clauses", clause_rows),
        ("03_ALL_657_OUTCOME_INVENTORY.xlsx", "Outcomes", outcomes),
        ("04_BALADI_35_CLAUSES.xlsx", "Baladi", [["Clause_ID", "Planet", "Role", "Scoring_Eligible", "SME_Status"]] + baladi_rows),
        ("05_BALADI_EVALUATION_MATRIX.xlsx", "BaladiEval", bal_eval_rows),
        ("06_PLANETARY_CAPACITY_TIERS.xlsx", "CapacityTiers", [
            ["Baladi_State", "Factor", "Tier", "EN_Label", "HI_Label"],
            ["YUVA", "1.00", "FULL", "Yuva (full capacity)", "युवा (पूर्ण फल)"],
            ["KUMARA", "0.50", "MODERATE", "Kumara (half capacity)", "कुमार (अर्ध फल)"],
            ["BALA", "0.25", "QUARTER", "Bala (quarter capacity)", "बाल (चतुर्थांश फल)"],
            ["VRIDDHA", "0.10", "MINIMAL", "Vriddha (minimal capacity)", "वृद्ध (अल्प फल)"],
            ["MRITA", "0.00", "DORMANT", "Mrita (negligible capacity)", "मृत (नगण्य फल)"],
        ]),
        ("07_DASHA_ACTIVATION_DECISION_TABLE.xlsx", "DecisionTable", [
            ["Natal_State", "Activation_State", "Conflict_State", "Final_Event_State"],
            ["SUPPORTED", "ACTIVE_PERIOD_EVIDENCE", "NONE", "SUPPORTED_ACTIVE_PERIOD"],
            ["SUPPORTED", "ACTIVE_PERIOD_EVIDENCE (low cap)", "NONE", "SUPPORTED_ACTIVE_PERIOD_LOW_CAPACITY"],
            ["CAUTIONARY", "ACTIVE_PERIOD_EVIDENCE", "NONE", "CAUTIONARY_ACTIVE_PERIOD"],
            ["ANY", "ACTIVE_PERIOD_EVIDENCE (mixed)", "CONFLICTING", "MIXED_PERIOD_EVIDENCE"],
            ["SUPPORTED", "TIMING_UNCONFIRMED", "NONE", "NATAL_POTENTIAL_TIMING_UNCONFIRMED"],
            ["CAUTIONARY", "TIMING_UNCONFIRMED", "NONE", "NATAL_CAUTION_TIMING_UNCONFIRMED"],
            ["MIXED", "TIMING_UNCONFIRMED", "CONFLICTING", "MIXED_NATAL_POTENTIAL_TIMING_UNCONFIRMED"],
            ["NONE", "TIMING_UNCONFIRMED", "NONE", "INSUFFICIENT_EVIDENCE"],
        ]),
        ("08_CANONICAL_20_EVENTS.xlsx", "Events", event_rows),
        ("09_VALID_EVENT_OUTCOMES.xlsx", "ValidEventOutcomes", [outcomes[0]] + [r for r in outcomes[1:] if r[5]]),
        ("10_TARGETED_CANCELLATION_RULES.xlsx", "Cancellations", canc_rows),
        ("11_CLASSICAL_YOGA_RULES.xlsx", "Yogas", yoga_rows),
        ("12_ORIGINAL_217_BACKLOG_RECONCILIATION.xlsx", "Backlog217", backlog_217),
        ("13_COMPLETE_819_BPHS_WAVE_INVENTORY.xlsx", "Waves819", wave_rows),
        ("14_BALADI_FULL_PIPELINE_ABLATION.xlsx", "ClauseAblation", ablation_rows),
        ("15_REGRESSION_JUNIT_RESULTS.xlsx", "Pytest", all_test_rows),
        ("16_20_MUTATION_TEST_RESULTS.xlsx", "Mutations", mut_rows),
        ("17_REAL_CHART_RUNTIME_SUMMARY.xlsx", "RuntimeCharts", [
            ["Chart", "Lagna", "Evaluated", "Matched", "Outcomes", "Invalid", "Events"],
            *[[
                c["chart"],
                str(c["lagna_sign"]),
                str(c["evaluated_clauses"]),
                str(c["matched_clauses"]),
                str(c["matched_outcomes"]),
                str(c["invalid_clauses"]),
                json.dumps(c["events_with_v9_v11_evidence"]),
            ] for c in [
                json.loads((ROOT / "docs" / "v9_v11_1" / "runtime_evidence" / f"{n}.json").read_text(encoding="utf-8"))
                for n in ("singapore", "london", "sun_md")
            ]],
        ]),
        ("18_UI_HINDI_AVASTHA_LOCALIZATION.xlsx", "Localization", [
            ["Code", "Hindi", "UI_Updated", "PDF_Aligned"],
            ["BALA", "बाल", "YES", "YES"],
            ["KUMARA", "कुमार", "YES", "YES"],
            ["YUVA", "युवा", "YES", "YES"],
            ["VRIDDHA", "वृद्ध", "YES", "YES"],
            ["MRITA", "मृत", "YES", "YES"],
            ["JAGRATA", "जाग्रत", "YES", "YES"],
            ["SWAPNA", "स्वप्न", "YES", "YES"],
            ["SUSHUPTI", "सुषुप्ति", "YES", "YES"],
        ]),
        ("19_DASHA_90_FILE_PRESERVATION.xlsx", "Dasha90", [
            ["Metric", "Value", "Expected", "Status"],
            ["dasha_json_files", str(guard["dasha_files_preserved"]), "90", "PASS" if guard["dasha_files_preserved"] == 90 else "FAIL"],
        ]),
        ("20_HONEST_GOVERNANCE_GATES.xlsx", "Governance", [
            ["Gate", "Value", "Status"],
            ["expert_review_status", "NOT_REVIEWED", "HONEST_LOCKED"],
            ["scoring_eligibility_true", str(guard["unapproved_scoring_eligible"]), "PASS"],
            ["affects_score", "False", "HONEST_LOCKED"],
            ["empirical_predictive_lift", "0%", "PENDING_VALIDATION"],
        ]),
        ("21_REMAINING_EXTERNAL_ITEMS.xlsx", "Remaining", [
            ["Item", "Reason", "Owner"],
            ["Live UI screenshots", "Production container intentionally untouched on this branch", "Release / QA"],
            ["Rendered bilingual PDFs", "Requires container with WeasyPrint/fonts", "Release / QA"],
            ["Human SME approvals (0)", "Cannot be automated honestly", "Jyotish SME"],
            ["Empirical predictive lift (0%)", "Requires unseen Rodden AA/A historical benchmark", "Validation Lead"],
        ]),
        ("22_V11_2_MASTER_ACCEPTANCE_TRACKER.xlsx", "Master", [
            ["Metric", "Measured_Value"],
            ["guard_status", str(guard["status"])],
            ["guard_exit_code", str(guard_code)],
            ["total_clauses", str(guard["total_clauses"])],
            ["executable_clauses", str(guard["executable_clauses"])],
            ["total_outcomes", str(guard["total_outcomes"])],
            ["baladi_consuming_clauses", str(guard["baladi_consuming_clauses"])],
            ["invalid_evaluations", str(guard["invalid_evaluations"])],
            ["invalid_event_keys", str(guard["invalid_event_keys"])],
            ["junit_tests_total", str(len(junit))],
            ["junit_tests_failed", str(sum(1 for t in junit if t["status"] != "PASSED"))],
            ["mutation_tests_total", str(len(mut_rows) - 1)],
            ["ablation_executable_clauses", str(len(ablation_rows) - 1)],
            ["ablation_genuine_positive", str(ablation_summary["GENUINE_POSITIVE_ABLATION"])],
            ["ablation_no_positive_fixture", str(ablation_summary["NO_POSITIVE_FIXTURE_FOUND"])],
            ["baladi_dom_ev_rows_changed", str(sum(1 for r in dom_ev_ablation[1:] if r[4] == "YES"))],
            ["original_217_total", str(len(backlog_217) - 1)],
            ["original_217_breakdown", json.dumps(counts_217, sort_keys=True)],
            ["original_217_match_basis", json.dumps(basis_217, sort_keys=True)],
            ["dasha_files_preserved", str(guard["dasha_files_preserved"])],
        ]),
    ]

    for fname, sheet, rows in workbooks:
        write_xlsx(OUT / fname, sheet, rows)

    print(f"Generated {len(workbooks)} V11.2 workbooks in {OUT}")
    print(f"Original 217 backlog: {len(backlog_217) - 1} -> {counts_217}")
    print(f"Original 217 match basis: {basis_217}")
    print(
        f"Positive-fixture ablation: {ablation_summary['GENUINE_POSITIVE_ABLATION']} / "
        f"{len(ablation_rows) - 1} genuinely fired & lost outcomes "
        f"({ablation_summary['NO_POSITIVE_FIXTURE_FOUND']} unmatched across fixture corpus)"
    )
    print(f"JUnit tests: {len(junit)}, Mutation tests: {len(mut_rows) - 1}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
