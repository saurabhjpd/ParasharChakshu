"""V22: Complete Rule-Driven Monthly Prediction Engine.

Replaces static Antardasha/Saturn-house template selection with:
- Exact [start_utc, end_utc_exclusive) local-month partitioning.
- Automatic detection & bisection of intra-month MD/AD/PD & Jupiter/Saturn sign transitions.
- Full pipeline evaluation (matrix -> 15 domains -> 20 events -> Varga -> Gochara/Ashtakavarga).
- Bilingual plain + professional narratives grounded in actual matched evidence.
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from parashar.astrocore.annual_timing import PredictionDateError, offset
from parashar.astrocore.dasha import running_at
from parashar.astrocore.kundali import Kundali
from parashar.astrocore.predictor import predict_comprehensive
from parashar.astrocore.vargas import whole_sign_house
from parashar.contracts.ports import EphemerisConfig, EphemerisPort
from parashar.decision_intelligence.event_timing_v25 import classify_timing_state
from parashar.decision_intelligence.matrix import build_predictive_matrix
from parashar.decision_intelligence.narrative_composer_v26 import compose_v26_narratives
from parashar.decision_intelligence.pipeline_v20 import run_unified_predictive_pipeline
from parashar.knowledge.hindi_jyotish_dict import GRAHA_NAMES_EN, GRAHA_NAMES_HI
from parashar.timeephem.timeconv import julian_day_ut

_SIGN_EN = (
    "",
    "Aries",
    "Taurus",
    "Gemini",
    "Cancer",
    "Leo",
    "Virgo",
    "Libra",
    "Scorpio",
    "Sagittarius",
    "Capricorn",
    "Aquarius",
    "Pisces",
)
_SIGN_HI = (
    "",
    "मेष",
    "वृषभ",
    "मिथुन",
    "कर्क",
    "सिंह",
    "कन्या",
    "तुला",
    "वृश्चिक",
    "धनु",
    "मकर",
    "कुंभ",
    "मीन",
)
_HI_MONTHS = (
    "",
    "जनवरी",
    "फरवरी",
    "मार्च",
    "अप्रैल",
    "मई",
    "जून",
    "जुलाई",
    "अगस्त",
    "सितंबर",
    "अक्टूबर",
    "नवंबर",
    "दिसंबर",
)
_EN_MONTHS = (
    "",
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
)
_PD_PRIMARY_DOM: dict[str, str] = {
    "SU": "career",
    "MO": "health",
    "MA": "property",
    "ME": "education",
    "JU": "wealth",
    "VE": "relationships",
    "SA": "career",
    "RA": "siblings",
    "KE": "general",
}
_HOUSE_DOMAIN_MAP: dict[int, str] = {
    1: "health",
    2: "wealth",
    3: "siblings",
    4: "property",
    5: "education",
    6: "health",
    7: "relationships",
    8: "health",
    9: "general",
    10: "career",
    11: "wealth",
    12: "general",
}
_PD_UPAYA_HI: dict[str, tuple[str, str]] = {
    "SU": (
        "प्रातः सूर्य को अर्घ्य दें और पिता/वरिष्ठों का सम्मान करें।",
        "Offer morning water (Arghya) to the Sun and respect elders.",
    ),
    "MO": (
        "सोमवार को श्वेत वस्तु या जल का दान करें और मन शांत रखें।",
        "Donate white items on Monday and maintain emotional calm.",
    ),
    "MA": (
        "मंगलवार को हनुमान चालीसा पाठ करें और वाणी में संयम रखें।",
        "Recite Hanuman Chalisa on Tuesday and avoid hasty reactions.",
    ),
    "ME": (
        "बुधवार को हरी मूँग/पौधे की सेवा करें और दस्तावेज़ ध्यान से पढ़ें।",
        "Donate green moong on Wednesday and verify documents carefully.",
    ),
    "JU": (
        "गुरुवार को पीली वस्तु या चने की दाल का दान करें।",
        "Donate yellow items or chana dal on Thursday.",
    ),
    "VE": (
        "शुक्रवार को स्वच्छता व श्वेत मिष्ठान का दान करें।",
        "Maintain harmony and donate white sweets on Friday.",
    ),
    "SA": (
        "शनिवार को तिल/तेल का दान करें और परिश्रम में निरंतरता रखें।",
        "Donate sesame/oil on Saturday and stay disciplined in work.",
    ),
    "RA": (
        "अनावश्यक जोखिम व भ्रम से बचें; शनिवार को पक्षियों को दाना डालें।",
        "Avoid speculative risks and feed birds on Saturdays.",
    ),
    "KE": (
        "ध्यान/प्रार्थना का अभ्यास करें और बुजुर्गों की सेवा करें।",
        "Practice quiet meditation and serve elders.",
    ),
}


_PD_PRACTICAL_GUIDE: dict[str, tuple[str, str]] = {
    "SU": (
        "वरिष्ठों के साथ स्पष्ट संवाद रखें और निर्णय अहंकार से नहीं, तथ्यों से लें।",
        "Communicate clearly with seniors and base decisions on facts.",
    ),
    "MO": (
        "नींद, दिनचर्या और मानसिक संतुलन पर ध्यान दें; भावुक होकर बड़ा वादा न करें।",
        "Protect rest and routine; avoid emotional commitments.",
    ),
    "MA": (
        "जल्दबाजी, बहस और जोखिमभरे कदमों से बचें; ऊर्जा को व्यवस्थित काम में लगाएँ।",
        "Avoid haste or conflict; channel energy into structured execution.",
    ),
    "ME": (
        "अनुबंध, ईमेल, दस्तावेज़ और हिसाब-किताब दो बार जाँचकर ही सहमति दें।",
        "Double-check contracts, documents, and accounting before signing.",
    ),
    "JU": (
        "दीर्घकालिक लक्ष्य तय करें और अनुभवी मार्गदर्शक से सलाह लेकर कदम बढ़ाएँ।",
        "Focus on long-term priorities and consult an experienced mentor.",
    ),
    "VE": (
        "संबंधों, कार्य-संतुलन और बजट में मधुरता व संयम बनाए रखें।",
        "Maintain harmony in relationships, work-life balance, and budgets.",
    ),
    "SA": (
        "लंबित कार्य चरणबद्ध ढंग से निपटाएँ और धैर्यपूर्वक नियमित परिश्रम जारी रखें।",
        "Clear pending work methodically with steady, patient discipline.",
    ),
    "RA": (
        "सट्टा, अपुष्ट जानकारी और जल्द मुनाफे के प्रस्तावों से दूरी रखें।",
        "Avoid speculation, unverified offers, and shortcut schemes.",
    ),
    "KE": (
        "अनावश्यक दिखावे से बचकर आत्म-मंथन, शोध व जरूरी सुधारों पर ध्यान दें।",
        "Step back from noise and focus on research and essentials.",
    ),
}


def _dasha_lords_at(k: Kundali, dt_utc: datetime) -> tuple[str, str, str]:
    path = running_at(k.dasha, offset(dt_utc, k.birth_utc))
    if dt_utc < k.birth_utc or len(path) < 3:
        raise PredictionDateError("No complete Dasha covers this instant.")
    md, ad, pd = path[2].lords
    return md, ad, pd


def _transit_signs_at(
    eph: EphemerisPort, cfg: EphemerisConfig, dt_utc: datetime
) -> tuple[int, int]:
    jd = float(julian_day_ut(dt_utc))
    pos = {p.body: p for p in eph.positions(jd, cfg)}
    ju_s = int(pos["JU"].longitude // 30.0) + 1
    sa_s = int(pos["SA"].longitude // 30.0) + 1
    return ju_s, sa_s


def _bisect_transition(
    fn: Any,
    t0: datetime,
    t1: datetime,
    val0: Any,
    steps: int = 38,
) -> datetime:
    lo, hi = t0, t1
    for _ in range(steps):
        mid = lo + (hi - lo) / 2
        if fn(mid) == val0:
            lo = mid
        else:
            hi = mid
    return hi


def _month_bounds_utc(year: int, month: int, zone: str) -> tuple[datetime, datetime]:
    tz = ZoneInfo(zone)
    start_local = datetime(year, month, 1, 0, 0, 0, tzinfo=tz)
    next_yr = year + (1 if month == 12 else 0)
    next_mo = 1 if month == 12 else month + 1
    end_local = datetime(next_yr, next_mo, 1, 0, 0, 0, tzinfo=tz)
    return start_local.astimezone(UTC), end_local.astimezone(UTC)


def _partition_month_intervals(
    k: Kundali,
    eph: EphemerisPort,
    cfg: EphemerisConfig,
    start_utc: datetime,
    end_utc: datetime,
) -> tuple[list[tuple[datetime, datetime]], list[dict[str, Any]], list[dict[str, Any]]]:
    """Split [start_utc, end_utc) on exact MD/AD/PD or Jupiter/Saturn ingress transitions."""

    def _state(dt: datetime) -> tuple[tuple[str, str, str], tuple[int, int]]:
        return _dasha_lords_at(k, dt), _transit_signs_at(eph, cfg, dt)

    boundaries = [start_utc]
    period_transitions: list[dict[str, Any]] = []
    transit_changes: list[dict[str, Any]] = []

    cur_t = start_utc
    cur_d, cur_tr = _state(cur_t)
    while cur_t < end_utc:
        nxt_t = min(end_utc, cur_t + timedelta(hours=12))
        if nxt_t == end_utc:
            # Check right before end_utc_exclusive
            probe = end_utc - timedelta(microseconds=1)
        else:
            probe = nxt_t
        nxt_d, nxt_tr = _state(probe)
        if nxt_d != cur_d:
            exact = _bisect_transition(lambda dt: _dasha_lords_at(k, dt), cur_t, probe, cur_d)
            boundaries.append(exact)
            period_transitions.append(
                {
                    "at_utc": exact.isoformat(),
                    "from": {"md": cur_d[0], "ad": cur_d[1], "pd": cur_d[2]},
                    "to": {"md": nxt_d[0], "ad": nxt_d[1], "pd": nxt_d[2]},
                }
            )
            cur_d = nxt_d
        for index, planet in enumerate(("JU", "SA")):
            if nxt_tr[index] != cur_tr[index]:

                def transit(dt: datetime, i: int = index) -> int:
                    return _transit_signs_at(eph, cfg, dt)[i]

                exact = _bisect_transition(transit, cur_t, probe, cur_tr[index])
                boundaries.append(exact)
                transit_changes.append(
                    {
                        "planet": planet,
                        "at_utc": exact.isoformat(),
                        "from_sign": cur_tr[index],
                        "to_sign": nxt_tr[index],
                    }
                )
        cur_tr = nxt_tr
        cur_t = nxt_t

    boundaries.append(end_utc)
    boundaries = sorted(set(boundaries))
    intervals = [
        (boundaries[i], boundaries[i + 1])
        for i in range(len(boundaries) - 1)
        if boundaries[i] < boundaries[i + 1]
    ]
    return intervals, period_transitions, sorted(transit_changes, key=lambda t: t["at_utc"])


def generate_rule_driven_monthly(
    k: Kundali,
    eph: EphemerisPort,
    cfg: EphemerisConfig,
    *,
    latitude: float,
    longitude: float,
    zone: str,
    start_year: int,
    start_month: int,
    months: int = 12,
    gender: str = "U",
    varga_stability: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    """V22 rule-driven monthly predictions with intra-month interval splitting & full pipeline."""
    lagna_sign = int(k.lagna["sign"])
    moon_sign = int(next(p for p in k.planets if p["id"] == "MO")["sign"])
    tz = ZoneInfo(zone)

    results: list[dict[str, Any]] = []
    prev_sig: tuple[tuple[str, ...], tuple[str, ...], tuple[str, ...], tuple[int, int]] | None = (
        None
    )

    for idx in range(months):
        cur_mo = ((start_month - 1 + idx) % 12) + 1
        cur_yr = start_year + ((start_month - 1 + idx) // 12)
        m_start_utc, m_end_utc = _month_bounds_utc(cur_yr, cur_mo, zone)

        if m_end_utc <= k.birth_utc:
            continue
        m_start_utc = max(m_start_utc, k.birth_utc)
        intervals, period_trans, transit_trans = _partition_month_intervals(
            k, eph, cfg, m_start_utc, m_end_utc
        )
        sub_evals: list[dict[str, Any]] = []
        sup_ev_all: list[str] = []
        cau_ev_all: list[str] = []
        active_periods: list[dict[str, Any]] = []
        src_refs: list[str] = []
        event_preds: dict[str, dict[str, Any]] = {}

        for iv_start, iv_end in intervals:
            mid = iv_start + (iv_end - iv_start) / 2
            pred = predict_comprehensive(
                k, eph, cfg, latitude, longitude, as_of_utc=mid, gender=gender
            )
            if varga_stability is not None:
                pred["varga_stability"] = varga_stability
            mat = build_predictive_matrix(k, pred, include_bphs_waves=True)
            v20 = run_unified_predictive_pipeline(k, pred, matrix=mat)
            ap = v20["active_period"]
            ju_s, sa_s = _transit_signs_at(eph, cfg, mid)
            ju_h = whole_sign_house(ju_s, lagna_sign)
            sa_h = whole_sign_house(sa_s, lagna_sign)
            active_periods.append(
                {
                    "start_utc": iv_start.isoformat(),
                    "end_utc_exclusive": iv_end.isoformat(),
                    "start_local": iv_start.astimezone(tz).isoformat(),
                    "end_local_exclusive": iv_end.astimezone(tz).isoformat(),
                    "md": ap["md"],
                    "ad": ap["ad"],
                    "pd": ap["pd"],
                    "ju_sign": ju_s,
                    "ju_house": ju_h,
                    "sa_sign": sa_s,
                    "sa_house": sa_h,
                }
            )
            matched = [r for r in mat["rows"] if r["status"] == "MATCH"]
            for r in matched:
                rid = str(r["rule_id"])
                if r["direction"] == "SUPPORT" and rid not in sup_ev_all:
                    sup_ev_all.append(rid)
                elif r["direction"] == "CAUTION" and rid not in cau_ev_all:
                    cau_ev_all.append(rid)
                st = str(r.get("source_type") or "")
                if st and st not in src_refs:
                    src_refs.append(st)
            event_states = {}
            for ek, ev in v20["events"].items():
                transit_status = v20["synthesized_events"][ek]["transit_timing"]["status"]
                varga_status = ev["varga_confirmation"]["status"]
                timing_state = classify_timing_state(
                    has_natal=ev["natal_state"] != "NONE",
                    has_active_dasha=ev["activation_state"] == "ACTIVE_PERIOD_EVIDENCE",
                    has_transit=transit_status in ("DOUBLE_TRANSIT_ACTIVE", "JUPITER_SUPPORT_ONLY"),
                    conflicting=ev["conflict_state"] == "CONFLICTING",
                    birth_time_unstable=varga_status == "UNSTABLE",
                    missing_required=transit_status == "UNAVAILABLE"
                    or varga_status in ("UNAVAILABLE", "STABILITY_UNAVAILABLE", "D1_UNAVAILABLE"),
                )
                event_states[ek] = {"state": ev["final_event_state"], "timing_state": timing_state}

                if ek not in event_preds or ev["final_event_state"] != "INSUFFICIENT_EVIDENCE":
                    event_preds[ek] = {
                        "state": ev["final_event_state"],
                        "timing_state": timing_state,
                        "activation_state": ev["activation_state"],
                        "varga": ev["varga_confirmation"]["status"],
                        "supporting_evidence": ev["supporting_evidence"],
                        "opposing_evidence": ev["opposing_evidence"],
                        "synthesis_tier": v20["synthesized_events"][ek]["synthesis_tier"],
                    }
            sub_evals.append(
                {
                    "event_states": event_states,
                    "v20": v20,
                    "ju_h": ju_h,
                    "sa_h": sa_h,
                    "ju_s": ju_s,
                    "sa_s": sa_s,
                }
            )

        primary = sub_evals[-1]
        v20_last = primary["v20"]
        ap_last = v20_last["active_period"]
        md, ad, pd = ap_last["md"], ap_last["ad"], ap_last["pd"]

        # Identify domains dynamically weighted by active PD lord, natal house, and net evidence
        doms = v20_last["domains"]
        pd_planet = next((p for p in k.planets if p["id"] == pd), None)
        pd_house = whole_sign_house(int(pd_planet["sign"]), lagna_sign) if pd_planet else 1
        pd_dom_pref = _HOUSE_DOMAIN_MAP.get(pd_house, _PD_PRIMARY_DOM.get(pd, "career"))
        focus_key = (
            pd_dom_pref if pd_dom_pref in doms else _PD_PRIMARY_DOM.get(pd, next(iter(doms.keys())))
        )
        if focus_key not in doms:
            focus_key = next(iter(doms.keys()))

        sup_candidates = [
            (k_dom, d)
            for k_dom, d in doms.items()
            if d["evidence_balance"]["net_evidence_delta"] >= 2
        ]
        sup_candidates.sort(
            key=lambda kv: (
                0 if kv[0] in (focus_key, _PD_PRIMARY_DOM.get(pd)) else 1,
                -kv[1]["evidence_balance"]["net_evidence_delta"],
            )
        )
        cau_candidates = [
            (k_dom, d)
            for k_dom, d in doms.items()
            if "CAUTION" in d["confidence"] or d["evidence_balance"]["caution_count"] >= 3
        ]
        cau_candidates.sort(
            key=lambda kv: (
                0 if kv[0] in (focus_key, _HOUSE_DOMAIN_MAP.get(primary["sa_h"])) else 1,
                -kv[1]["evidence_balance"]["caution_count"],
            )
        )

        dom_sup_hi = [d["label"]["hi"] for _, d in sup_candidates[:3]]
        dom_cau_hi = [d["label"]["hi"] for _, d in cau_candidates[:3]]
        dom_sup_en = [d["label"]["en"] for _, d in sup_candidates[:3]]
        dom_cau_en = [d["label"]["en"] for _, d in cau_candidates[:3]]

        sup_themes_hi = (
            [f"इस माह {', '.join(dom_sup_hi)} से जुड़े विषयों में प्रगति के अवसर प्रबल हैं।"]
            if dom_sup_hi
            else []
        )
        sup_themes_en = (
            [f"Favourable momentum is indicated across {', '.join(dom_sup_en)}."]
            if dom_sup_en
            else []
        )
        cau_themes_hi = (
            [f"{', '.join(dom_cau_hi)} में धैर्य, बजट और सावधानी आवश्यक रहेगी।"] if dom_cau_hi else []
        )
        cau_themes_en = (
            [f"Measured caution and careful review are advised in {', '.join(dom_cau_en)}."]
            if dom_cau_en
            else []
        )

        # Track changes vs previous month
        cur_sig = (
            tuple(sorted(sup_ev_all)),
            tuple(sorted(cau_ev_all)),
            (md, ad, pd),
            (primary["ju_s"], primary["sa_s"]),
        )
        prior_changes: list[str] = []
        continuing_themes: list[str] = []
        changes_hi = ""
        changes_en = ""
        cont_hi = ""
        cont_en = ""
        if prev_sig is not None:
            if cur_sig[2] != prev_sig[2]:
                prior_changes.append(f"PD/AD period shifted to {md}/{ad}/{pd}")
            if cur_sig[3][0] != prev_sig[3][0]:
                prior_changes.append(
                    f"Jupiter moved to {_SIGN_EN[primary['ju_s']]} (H{primary['ju_h']})"
                )
            if cur_sig[3][1] != prev_sig[3][1]:
                prior_changes.append(
                    f"Saturn moved to {_SIGN_EN[primary['sa_s']]} (H{primary['sa_h']})"
                )
            if cur_sig[0] != prev_sig[0] or cur_sig[1] != prev_sig[1]:
                prior_changes.append("Matched rule evidence updated")
            if prior_changes:
                changes_en = "Key changes this month: " + "; ".join(prior_changes) + "."
                pd_names = ", ".join(
                    f"{GRAHA_NAMES_HI.get(pt['to']['pd'], pt['to']['pd'])} प्रत्यन्तर ({pt['at_utc'][:10]})"
                    for pt in period_trans
                )
                tr_names = ", ".join(
                    f"{GRAHA_NAMES_HI.get(tc['planet'], tc['planet'])} का {_SIGN_HI[tc['to_sign']]} राशि में प्रवेश ({tc['at_utc'][:10]})"
                    for tc in transit_trans
                )
                parts_hi = [x for x in (pd_names, tr_names) if x]
                changes_hi = (
                    f"इस माह विशेष परिवर्तन: {', '.join(parts_hi)}।"
                    if parts_hi
                    else f"पिछले माह की तुलना में अब {GRAHA_NAMES_HI.get(pd, pd)} प्रत्यन्तर और {_SIGN_HI[primary['ju_s']]} (भाव {primary['ju_h']}) में गुरु का प्रभाव प्रमुख है।"
                )
            else:
                continuing_themes.append(
                    f"Continuing {md}/{ad}/{pd} period and stable planetary transits from prior month"
                )
                cont_hi = "पिछले माह से चली आ रही दशा और गोचर की स्थिति इस माह भी निरंतर बनी हुई है।"
                cont_en = (
                    "The same period and transit trend continues steadily from the prior month."
                )
        prev_sig = cur_sig

        # Pull practical guidance & optional upaya from the active PD-focused domain + PD lord
        focus_dom_obj = doms[focus_key]
        prac_hi, prac_en = _PD_PRACTICAL_GUIDE.get(
            pd,
            (
                focus_dom_obj["remedy_advisory"]["practical"]["hi"],
                focus_dom_obj["remedy_advisory"]["practical"]["en"],
            ),
        )
        up_hi, up_en = _PD_UPAYA_HI.get(
            pd,
            (
                focus_dom_obj["remedy_advisory"]["traditional"]["hi"],
                focus_dom_obj["remedy_advisory"]["traditional"]["en"],
            ),
        )

        lords_ctx_hi = (
            f"प्रत्यन्तर स्वामी {GRAHA_NAMES_HI.get(pd, pd)} जन्मकुंडली के भाव {pd_house} में स्थित हैं; "
            f"गोचर में गुरु {_SIGN_HI[primary['ju_s']]} (भाव {primary['ju_h']}) तथा "
            f"शनि {_SIGN_HI[primary['sa_s']]} (भाव {primary['sa_h']}) में संचरण कर रहे हैं।"
        )
        lords_ctx_en = (
            f"Pratyantardasha lord {GRAHA_NAMES_EN.get(pd, pd)} occupies natal house {pd_house}; "
            f"in transit, Jupiter occupies {_SIGN_EN[primary['ju_s']]} (H{primary['ju_h']}) and "
            f"Saturn occupies {_SIGN_EN[primary['sa_s']]} (H{primary['sa_h']})."
        )

        bal_code = (
            "MIXED_EVIDENCE"
            if (sup_ev_all and cau_ev_all)
            else (
                "SUPPORTIVE_EVIDENCE"
                if sup_ev_all
                else ("CAUTIONARY_EVIDENCE" if cau_ev_all else "INSUFFICIENT_EVIDENCE")
            )
        )

        narr = compose_v26_narratives(
            md=md,
            ad=ad,
            pd=pd,
            supporting_themes_hi=sup_themes_hi,
            supporting_themes_en=sup_themes_en,
            caution_themes_hi=cau_themes_hi,
            caution_themes_en=cau_themes_en,
            continuing_hi=cont_hi,
            continuing_en=cont_en,
            changes_hi=changes_hi,
            changes_en=changes_en,
            period_lords_context_hi=lords_ctx_hi,
            period_lords_context_en=lords_ctx_en,
            practical_hi=prac_hi,
            practical_en=prac_en,
            upaya_hi=up_hi,
            upaya_en=up_en,
            evidence_ids=sup_ev_all + cau_ev_all,
            balance_code=bal_code,
        )

        results.append(
            {
                "month": f"{cur_yr:04d}-{cur_mo:02d}",
                "local_timezone": zone,
                "start_utc": m_start_utc.isoformat(),
                "end_utc_exclusive": m_end_utc.isoformat(),
                "md": md,
                "ad": ad,
                "pd": pd,
                "ju_house": primary["ju_h"],
                "sa_house": primary["sa_h"],
                "sa_from_moon": whole_sign_house(primary["sa_s"], moon_sign),
                "active_periods": active_periods,
                "intra_month_transitions": period_trans,
                "transit_changes": transit_trans,
                "natal_context": {"lagna_sign": lagna_sign, "moon_sign": moon_sign},
                "dominant_themes": {"en": dom_sup_en + dom_cau_en, "hi": dom_sup_hi + dom_cau_hi},
                "supporting_evidence": sup_ev_all,
                "opposing_evidence": cau_ev_all,
                "event_predictions": event_preds,
                "interval_events": [iv["event_states"] for iv in sub_evals],
                "varga_confirmation": v20_last["varga_concordance"],
                "confidence_basis": {
                    "balance": bal_code,
                    "sme_approved": 0,
                    "affects_score": False,
                },
                "prior_month_changes": prior_changes,
                "continuing_themes": continuing_themes,
                "unavailable_calculations": ["varga_stability"] if varga_stability is None else [],
                "source_references": src_refs,
                "title": {
                    "hi": f"{_HI_MONTHS[cur_mo]} {cur_yr} — मासिक फलादेश",
                    "en": f"{_EN_MONTHS[cur_mo]} {cur_yr} — Monthly Phaladesh",
                },
                "basis": {
                    "hi": f"{GRAHA_NAMES_HI.get(md, md)} महादशा · {GRAHA_NAMES_HI.get(ad, ad)} अंतर · {GRAHA_NAMES_HI.get(pd, pd)} प्रत्यंतर",
                    "en": f"{GRAHA_NAMES_EN.get(md, md)} MD · {GRAHA_NAMES_EN.get(ad, ad)} AD · {GRAHA_NAMES_EN.get(pd, pd)} PD",
                },
                "text": narr["professional"],
                "word_count": {
                    "hi": len(narr["plain"]["hi"].split()),
                    "en": len(narr["plain"]["en"].split()),
                },
                "plain_narrative": narr["plain"],
                "professional_narrative": narr["professional"],
                "narrative_provenance": narr["provenance"],
                "practical_guidance": {"hi": prac_hi, "en": prac_en},
                "traditional_upaya": {"hi": up_hi, "en": up_en},
                "limitations": {
                    "hi": "यह पारंपरिक शास्त्रीय विश्लेषण है; मानव विशेषज्ञ स्वीकृति व स्वतंत्र ऐतिहासिक प्रमाण लंबित हैं।",
                    "en": "Traditional classical interpretation; human SME approval and empirical validation pending.",
                },
            }
        )

    return results
