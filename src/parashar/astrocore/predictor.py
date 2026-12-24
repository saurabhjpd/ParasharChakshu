"""High-precision multi-pillar predictive engine (Shadbala + Ashtakavarga + Dasha + Gochara + Jaimini)."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from parashar.astrocore.annual_timing import PredictionDateError, annual_periods, offset
from parashar.astrocore.dasha import (
    YEAR_DAYS_365_25,
    build_yogini_dasha,
    running_at,
)
from parashar.astrocore.evidence import (
    clip,
    combustion_metrics,
    compute_domain_vectors,
    compute_transit_activation,
    compute_tri_dasha_activation,
    extract_normalized_facts,
    gajakesari_status,
    kartari_by_house,
    neecha_bhanga_status,
    node_support,
)
from parashar.astrocore.explanation import build_domain_explanation
from parashar.astrocore.gochara import chandrabala, saturn_phase, tara_bala, vedha_check
from parashar.astrocore.jaimini import chara_dasha, devata_and_chhayagraha
from parashar.astrocore.jaimini_facts import extract_jaimini_facts
from parashar.astrocore.kundali import Kundali
from parashar.astrocore.patrika_profile import extract_patrika_facts
from parashar.astrocore.positions import classify
from parashar.astrocore.strength import (
    GRAHAS_7,
    ashtakavarga,
    avasthas,
    functional_nature,
    kakshya_for,
    shadbala_summary,
)
from parashar.astrocore.sukshma import sensitive_points
from parashar.astrocore.timing_lp import (
    extract_period_facts,
    functional_role_vectors,
    md_ad_interaction,
)
from parashar.astrocore.varga_facts import extract_varga_facts
from parashar.astrocore.vargas import varga_sign, whole_sign_house
from parashar.astrocore.varshaphal import active_mudda_lord, compute_varshaphal
from parashar.astrocore.yogas import detect_doshas, detect_yogas
from parashar.contracts.ports import EphemerisConfig, EphemerisPort
from parashar.contracts.zodiac import PLANETS, SIGNS
from parashar.timeephem.timeconv import julian_day_ut

_AVASTHA_WEIGHT = {"YUVA": 1.0, "KUMARA": 0.85, "VRIDDHA": 0.6, "BALA": 0.55, "MRITA": 0.3}

_DOMAINS: tuple[tuple[str, str, str, tuple[int, ...], int], ...] = (
    ("career", "Career & Authority", "कर्म एवं कार्यक्षेत्र", (10, 6, 11), 10),
    ("wealth", "Wealth & Assets", "धन एवं संपत्ति", (2, 11, 5, 9), 2),
    ("relationships", "Relationships & Harmony", "दांपत्य एवं संबंध", (7, 5, 11), 9),
    ("education", "Learning & Wisdom", "विद्या एवं विवेक", (4, 5, 9), 24),
    ("health", "Vitality & Resilience", "स्वास्थ्य एवं जीवनशक्ति", (1, 6, 8), 1),
)


def _planet_effective_score(
    pid: str,
    p: dict[str, Any],
    sb: dict[str, dict[str, Any]],
    fn: dict[str, dict[str, Any]],
    sens: dict[str, Any],
    combust_severity: float = 0.0,
) -> float:
    """Weighted natal strength [0..100] combining Shadbala, Avastha, Functional Role, and Sensitive Points."""
    if pid not in GRAHAS_7:
        return 55.0
    ratio = min(1.5, sb[pid]["rupas"] / sb[pid]["required_rupas"])
    av = avasthas(int(p["sign"]), float(p["longitude"]) % 30.0, p["dignity"])
    av_w = _AVASTHA_WEIGHT[av["baladi"]]
    role_bonus = {"YOGAKARAKA": 18.0, "BENEFIC": 12.0, "NEUTRAL": 4.0, "MALEFIC": -6.0}[
        fn[pid]["role"]
    ]
    base = ratio * 55.0 * av_w + role_bonus
    if pid in sens["pushkara_navamsa"] or pid in sens["pushkara_bhaga"]:
        base += 8.0
    if pid in sens["gandanta"] or pid in sens["mrityu_bhaga"]:
        base -= 10.0
    if p["vargottama"]:
        base += 7.0
    if combust_severity > 0.0:
        base -= 14.0 * combust_severity
    return float(max(5.0, min(100.0, round(base, 1))))


def predict_comprehensive(
    k: Kundali,
    eph: EphemerisPort,
    cfg: EphemerisConfig,
    lat: float,
    lon_east: float,
    as_of_utc: datetime | None = None,
    gender: str = "O",
) -> dict[str, Any]:
    """Synthesize multi-pillar high-precision predictions as of a target UTC instant."""
    target_utc = as_of_utc if as_of_utc is not None else datetime.now(UTC)
    if target_utc.tzinfo is None:
        target_utc = target_utc.replace(tzinfo=UTC)
    else:
        target_utc = target_utc.astimezone(UTC)

    if target_utc < k.birth_utc:
        raise PredictionDateError("The prediction instant precedes birth.")
    vim_path = running_at(k.dasha, offset(target_utc, k.birth_utc))
    if len(vim_path) < 3:
        raise PredictionDateError("No complete Vimshottari period covers the prediction instant.")

    asc_lon = float(k.lagna["longitude"])
    asc_sign = int(k.lagna["sign"])
    plons = {p["id"]: float(p["longitude"]) for p in k.planets}
    psigns_all = {p["id"]: int(p["sign"]) for p in k.planets}
    psigns7 = {p["id"]: int(p["sign"]) for p in k.planets if p["id"] in GRAHAS_7}
    pmap = {p["id"]: p for p in k.planets}

    sb = shadbala_summary(k.planets, asc_sign, kundali=k, eph=eph, config=cfg)
    fn = functional_nature(asc_sign)
    ak = ashtakavarga(asc_sign, psigns7)
    sens = sensitive_points(k.planets, asc_lon)
    yogas = detect_yogas(k.planets, asc_sign)
    doshas = detect_doshas(k.planets, asc_sign)
    dev_ch = devata_and_chhayagraha(k.planets, asc_sign)

    # 1. Normalized modifiers + natal effective planet scores
    sun_lon = plons["SU"]
    combust_map = {
        p["id"]: combustion_metrics(p["id"], float(p["longitude"]), sun_lon, bool(p["retrograde"]))
        for p in k.planets
    }
    kartari_map = kartari_by_house(k.planets, sb)
    nb_map = neecha_bhanga_status(k.planets, asc_sign, sb)
    gk_status = gajakesari_status(k.planets, sb, combust_map, nb_map)
    nodes = node_support(k.planets, sb, fn)
    eff_scores = {
        p["id"]: _planet_effective_score(
            p["id"], p, sb, fn, sens, float(combust_map[p["id"]]["severity"])
        )
        for p in k.planets
    }

    # 2. Multi-Dasha active lords as of target_utc (recurring cycles — no silent fallback to period 0)
    vim_lords = [p.lords[0 if i == 0 else i] for i, p in enumerate(vim_path)]
    yogini = build_yogini_dasha(plons["MO"], k.birth_utc, YEAR_DAYS_365_25, cycles=4)
    active_yogini: dict[str, Any] | None = next(
        (
            y
            for y in yogini
            if datetime.fromisoformat(str(y["start"]))
            <= target_utc
            < datetime.fromisoformat(str(y["end"]))
        ),
        None,
    )
    chara = chara_dasha(
        psigns_all,
        asc_sign,
        k.birth_utc,
        planet_longitudes={p["id"]: float(p["longitude"]) for p in k.planets},
        cycles=2,
    )
    active_chara: dict[str, Any] | None = next(
        (
            c
            for c in chara
            if datetime.fromisoformat(str(c["start"]))
            <= target_utc
            < datetime.fromisoformat(str(c["end"]))
        ),
        None,
    )
    active_yogini_lord = str(active_yogini["lord"]) if active_yogini else ""
    active_chara_sign = int(active_chara["sign"]) if active_chara else 0

    # 3. Transit snapshot + Ashtakavarga + Vedha + Kakshya gate as of target_utc
    jd_target = float(julian_day_ut(target_utc))
    t_pos = {p.body: p for p in eph.positions(jd_target, cfg)}
    t_signs = {b: int(t_pos[b].longitude // 30.0) + 1 for b in GRAHAS_7}
    natal_mo_sign = int(pmap["MO"]["sign"])
    natal_mo_nak = int(pmap["MO"]["nakshatra"])
    t_mo_nak = classify(t_pos["MO"].longitude).nakshatra
    vedha = vedha_check(t_signs, natal_mo_sign)

    transit_quality: dict[str, Any] = {}
    for b in ("JU", "SA", "SU", "MA", "ME", "VE"):
        s = t_signs[b]
        bav_pts = ak["bav"][b][s - 1]
        sav_pts = ak["sav"][s - 1]
        kak = kakshya_for(t_pos[b].longitude)
        v = vedha[b]
        favorable = (bav_pts >= 4 and sav_pts >= 28) or v["effective_benefic"]
        transit_quality[b] = {
            "sign": s,
            "house_from_lagna": whole_sign_house(s, asc_sign),
            "house_from_moon": v["house_from_moon"],
            "bav_bindus": bav_pts,
            "sav_bindus": sav_pts,
            "kakshya": kak,
            "vedha_obstructed": bool(v["obstructed_by"]),
            "favorable": favorable,
        }

    # 4. Use the latest solar return, even before this calendar year's anniversary.
    birth_jd = float(julian_day_ut(k.birth_utc))

    def annual(cycle: int) -> dict[str, Any]:
        return compute_varshaphal(
            eph,
            cfg,
            plons["SU"],
            asc_sign,
            birth_jd,
            lat,
            lon_east,
            k.birth_utc.year + cycle,
            k.birth_utc.year,
        )

    age = int((jd_target - birth_jd) / 365.25636)
    vp = annual(age)
    start = datetime.fromisoformat(vp["varsha_pravesh_utc"])
    if age > 0 and start > target_utc:
        vp = annual(age - 1)
    elif (target_utc - start).days >= 365:
        following = annual(age + 1)
        if datetime.fromisoformat(following["varsha_pravesh_utc"]) <= target_utc:
            vp = following

    # 5. Domain-by-domain separated promise/capacity/affliction + timing predictions
    cb_info = chandrabala(t_signs["MO"], natal_mo_sign)
    cb_good = bool(cb_info.get("favorable", True))
    domains: list[dict[str, Any]] = []
    for key, en_name, hi_name, houses, varga_div in _DOMAINS:
        primary_h = houses[0]
        vec = compute_domain_vectors(
            domain_key=key,
            houses=houses,
            varga_div=varga_div,
            k_planets=k.planets,
            asc_lon=asc_lon,
            asc_sign=asc_sign,
            sb=sb,
            fn=fn,
            ak=ak,
            sens=sens,
            combust_map=combust_map,
            kartari_map=kartari_map,
            nb_map=nb_map,
            yogas=yogas,
            gender=gender,
        )
        lord = str(vec["primary_lord"])
        lord_score = eff_scores[lord]
        varga_lagna = varga_sign(asc_lon, varga_div)
        varga_lord_sign = varga_sign(plons[lord], varga_div)
        varga_house = whole_sign_house(varga_lord_sign, varga_lagna)
        sav_avg = float(vec["sav_avg"])

        d_act = compute_tri_dasha_activation(
            lord=lord,
            primary_h=primary_h,
            asc_sign=asc_sign,
            vim_lords=list(vim_lords),
            active_yogini_lord=active_yogini_lord,
            active_chara_sign=active_chara_sign,
            relevant_planets=list(vec["relevant_planets"]),
            fn=fn,
            combust_map=combust_map,
            nb_map=nb_map,
        )
        t_act = compute_transit_activation(
            houses=houses,
            transit_quality=transit_quality,
            cb_good=cb_good,
        )
        activation_score = round(
            clip(
                0.60 * float(d_act["weighted_activation"])
                + 0.40 * (float(t_act["gd"]) * float(t_act["vedha_factor"]))
            ),
            3,
        )
        # Standalone timing score (0..100) — completely free of static natal compression.
        timing_activation_score = round(
            100.0
            * clip(0.65 * activation_score + 0.35 * ((float(d_act["net_polarity"]) + 1.0) / 2.0)),
            1,
        )
        natal_score = round(float(vec["natal_index"]))
        effective_index = round(float(vec["natal_index"]) * (0.75 + 0.25 * activation_score), 1)
        score = max(10, min(98, round(effective_index)))

        outlook_en = (
            "Strong & Supportive"
            if score >= 70
            else ("Balanced / Effort-Driven" if score >= 50 else "Cautious / Requires Discipline")
        )
        outlook_hi = (
            "प्रबल एवं सहायक"
            if score >= 70
            else ("संतुलित / पुरुषार्थ-साध्य" if score >= 50 else "सावधानी एवं धैर्य अपेक्षित")
        )
        lord_hi = PLANETS[lord][1]
        lord_en = PLANETS[lord][0]
        varga_sign_hi = SIGNS[varga_lord_sign - 1][1]
        varga_sign_en = SIGNS[varga_lord_sign - 1][0]

        explanation = build_domain_explanation(
            domain=key,
            title={"en": en_name, "hi": hi_name},
            score=score,
            houses=houses,
            asc_sign=asc_sign,
            natal_moon_sign=natal_mo_sign,
            vec=vec,
            d_act=d_act,
            t_act=t_act,
            transit_quality=transit_quality,
            vim_lords=list(vim_lords),
            active_chara_sign=active_chara_sign,
            fn=fn,
            sb=sb,
            yogas=yogas,
            pmap=pmap,
            varga_div=varga_div,
            varga_house=varga_house,
        )

        domains.append(
            {
                "domain": key,
                "title": {"en": en_name, "hi": hi_name},
                "score": score,
                "natal_score": natal_score,
                "timing_activation_score": timing_activation_score,
                "support_evidence": d_act["support_evidence"],
                "caution_evidence": d_act["caution_evidence"],
                "cancellation_evidence": d_act["cancellation_evidence"],
                "timing_polarity": d_act["polarity"],
                "polarity_breakdown": d_act["polarity_breakdown"],
                "matched_yoga_ids": vec["matched_yoga_ids"],
                "yoga_relevance_model": vec["yoga_relevance_model"],
                "natal_promise_score": vec["natal_promise_score"],
                "delivery_capacity_score": vec["delivery_capacity_score"],
                "affliction_load": vec["affliction_load"],
                "natal_index": vec["natal_index"],
                "activation_score": activation_score,
                "effective_index": effective_index,
                "afflictions": vec["afflictions"],
                "dasha_activation": d_act,
                "transit_support": t_act,
                "outlook": {"en": outlook_en, "hi": outlook_hi},
                "primary_lord": lord,
                "varga_division": f"D{varga_div}",
                "varga_lord_house": varga_house,
                "dasha_convergence": d_act["convergence"] in ("HIGH", "MODERATE"),
                "explanation": explanation,
                "summary": {
                    "en": (
                        f"House {primary_h} lord {lord_en} (effective {lord_score}/100, "
                        f"promise {vec['natal_promise_score']:.2f}, capacity {vec['delivery_capacity_score']:.2f}, "
                        f"affliction {vec['affliction_load']:.2f}; D{varga_div} {varga_sign_en} H{varga_house}) "
                        f"with SAV avg {sav_avg:.1f} bindus."
                    ),
                    "hi": (
                        f"भाव {primary_h} स्वामी {lord_hi} (प्रभावी {lord_score}/100, "
                        f"मूल योग {vec['natal_promise_score']:.2f}, वितरण क्षमता {vec['delivery_capacity_score']:.2f}, "
                        f"पीड़ा भार {vec['affliction_load']:.2f}; D{varga_div} {varga_sign_hi} भाव {varga_house}) "
                        f"तथा औसत SAV {sav_avg:.1f} बिंदु।"
                    ),
                },
            }
        )

    normalized_facts = extract_normalized_facts(
        k_planets=k.planets,
        asc_lon=asc_lon,
        asc_sign=asc_sign,
        sb=sb,
        fn=fn,
        ak=ak,
        combust_map=combust_map,
        kartari_map=kartari_map,
        nb_map=nb_map,
        gk_status=gk_status,
        nodes=nodes,
        dev_ch=dev_ch,
        gender=gender,
    )
    role_vectors = functional_role_vectors(asc_sign, k.planets)
    md_pid = vim_lords[0]
    ad_pid = vim_lords[1]
    normalized_facts["dasha.maha_lord"] = md_pid
    normalized_facts["dasha.maha_lord.functional_nature"] = (
        fn[md_pid]["role"] if md_pid in fn else "NEUTRAL"
    )
    domain_house_map = {key: houses for key, _, _, houses, _ in _DOMAINS}
    period_inter = md_ad_interaction(md_pid, ad_pid, k.planets, role_vectors, domain_house_map)
    normalized_facts.update(extract_period_facts(period_inter))
    j_facts, j_summary = extract_jaimini_facts(
        planets=k.planets,
        asc_sign=asc_sign,
        eff_scores=eff_scores,
        active_chara_sign=active_chara_sign,
    )
    normalized_facts.update(j_facts)
    normalized_facts.update(
        extract_varga_facts(
            planets=k.planets,
            asc_lon=asc_lon,
            asc_sign=asc_sign,
            eff_scores=eff_scores,
            yogas=yogas,
            amk_pid=str(j_facts["karaka.amk.graha"]),
            gender=gender,
        )
    )

    return {
        "as_of_utc": target_utc.isoformat(),
        "effective_planet_scores": eff_scores,
        "dasha_convergence": {
            "vimshottari": list(vim_lords),
            "yogini": active_yogini,
            "chara": active_chara,
        },
        "transit_gate": {
            "tara_bala": tara_bala(t_mo_nak, natal_mo_nak),
            "chandrabala": cb_info,
            "saturn_phase": saturn_phase(t_signs["SA"], natal_mo_sign),
            "planets": transit_quality,
            "sav_by_house": {
                whole_sign_house(sign, asc_sign): int(points)
                for sign, points in enumerate(ak["sav"], 1)
            },
        },
        "varshaphal_summary": {
            "year": vp["year"],
            "varsha_pravesh_utc": vp["varsha_pravesh_utc"],
            "muntha_house": whole_sign_house(vp["muntha_sign"], vp["varsha_lagna_sign"]),
            "active_mudda_lord": active_mudda_lord(vp["mudda_dasha"], target_utc),
            "muntha_sign": vp["muntha_sign"],
            "varshesh": vp["varshesh"],
            "varsha_lagna_sign": vp["varsha_lagna_sign"],
        },
        "yogas_count": len(yogas),
        "doshas": doshas,
        "ishta_devata": dev_ch["ishta_devata"],
        "domains": domains,
        "gender": gender,
        "patrika_facts": extract_patrika_facts(k, eff_scores, doshas, dev_ch, gender=gender),
        "normalized_facts": normalized_facts,
        "shadbala": sb,
        "kartari": kartari_map,
        "neecha_bhanga": nb_map,
        "natal_bav": {pid: ak["bav"][pid][sign - 1] for pid, sign in psigns7.items()},
        "gajakesari": gk_status,
        "nodes": nodes,
        "period_interaction": period_inter,
        "jaimini_profile": j_summary,
    }


def compute_10yr_outlook(
    k: Kundali,
    eph: EphemerisPort,
    cfg: EphemerisConfig,
    ak: dict[str, Any],
    asc_sign: int,
    start_year: int,
    years: int = 10,
) -> list[dict[str, Any]]:
    """Compute real Dasha + Jupiter/Saturn Gochara + AV outlook for the next N calendar years."""
    psigns_all = {p["id"]: int(p["sign"]) for p in k.planets}
    chara = chara_dasha(
        psigns_all,
        asc_sign,
        k.birth_utc,
        planet_longitudes={p["id"]: float(p["longitude"]) for p in k.planets},
        cycles=2,
    )
    domain_map = {
        1: "health",
        2: "wealth",
        3: "siblings",
        4: "education",
        5: "education",
        6: "career",
        7: "relationships",
        8: "health",
        9: "wealth",
        10: "career",
        11: "wealth",
        12: "general",
    }
    rows: list[dict[str, Any]] = []
    for yr in range(start_year, start_year + years):
        dt = datetime(yr, 7, 1, 12, 0, tzinfo=UTC)
        timing = {
            "snapshot_utc": dt.isoformat(),
            "vimshottari_periods": annual_periods(k.dasha, k.birth_utc, yr),
        }
        if dt < k.birth_utc:
            rows.append(
                {
                    **timing,
                    "year": yr,
                    "snapshot_status": "PREBIRTH",
                    "md": None,
                    "ad": None,
                    "pd": None,
                    "chara_sign": None,
                    "ju_sign": None,
                    "ju_house": None,
                    "ju_bav": None,
                    "ju_sav": None,
                    "sa_sign": None,
                    "sa_house": None,
                    "sa_bav": None,
                    "sa_sav": None,
                    "activated_domains": [],
                }
            )
            continue
        vpath = running_at(k.dasha, offset(dt, k.birth_utc))
        lords = vpath[-1].lords if vpath else ()
        md = lords[0] if lords else None
        ad = lords[1] if len(lords) > 1 else None
        pd = lords[2] if len(lords) > 2 else None

        jd = float(julian_day_ut(dt))
        t_pos = {p.body: p for p in eph.positions(jd, cfg)}
        ju_s = int(t_pos["JU"].longitude // 30.0) + 1
        sa_s = int(t_pos["SA"].longitude // 30.0) + 1
        ju_h = whole_sign_house(ju_s, asc_sign)
        sa_h = whole_sign_house(sa_s, asc_sign)
        ju_bav = int(ak["bav"]["JU"][ju_s - 1])
        sa_bav = int(ak["bav"]["SA"][sa_s - 1])
        ju_sav = int(ak["sav"][ju_s - 1])
        sa_sav = int(ak["sav"][sa_s - 1])

        ch_cur = next(
            (
                c
                for c in chara
                if datetime.fromisoformat(str(c["start"]))
                <= dt
                < datetime.fromisoformat(str(c["end"]))
            ),
            None,
        )
        act_doms = sorted({domain_map.get(ju_h, "general"), domain_map.get(sa_h, "general")})
        rows.append(
            {
                **timing,
                "snapshot_status": "AVAILABLE" if len(lords) == 3 else "INCOMPLETE_DASHA",
                "year": yr,
                "md": md,
                "ad": ad,
                "pd": pd,
                "chara_sign": int(ch_cur["sign"]) if ch_cur else None,
                "ju_sign": ju_s,
                "ju_house": ju_h,
                "ju_bav": ju_bav,
                "ju_sav": ju_sav,
                "sa_sign": sa_s,
                "sa_house": sa_h,
                "sa_bav": sa_bav,
                "sa_sav": sa_sav,
                "activated_domains": act_doms,
            }
        )
    return rows
