"""High-precision multi-pillar predictive engine (Shadbala + Ashtakavarga + Dasha + Gochara + Jaimini)."""

from __future__ import annotations

from datetime import UTC, datetime
from fractions import Fraction
from typing import Any

from parashar.astrocore.dasha import (
    YEAR_DAYS_365_25,
    build_yogini_dasha,
    running_at,
)
from parashar.astrocore.gochara import chandrabala, saturn_phase, tara_bala, vedha_check
from parashar.astrocore.jaimini import chara_dasha, devata_and_chhayagraha, rashi_drishti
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
from parashar.astrocore.vargas import varga_sign, whole_sign_house
from parashar.astrocore.varshaphal import compute_varshaphal
from parashar.astrocore.yogas import detect_doshas, detect_yogas
from parashar.contracts.panchang import SIGN_LORD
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
    if p["combust"]:
        base -= 8.0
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
    target_utc = as_of_utc or k.birth_utc
    if target_utc.tzinfo is None:
        target_utc = target_utc.replace(tzinfo=UTC)

    asc_lon = float(k.lagna["longitude"])
    asc_sign = int(k.lagna["sign"])
    plons = {p["id"]: float(p["longitude"]) for p in k.planets}
    psigns_all = {p["id"]: int(p["sign"]) for p in k.planets}
    psigns7 = {p["id"]: int(p["sign"]) for p in k.planets if p["id"] in GRAHAS_7}
    pmap = {p["id"]: p for p in k.planets}

    sb = shadbala_summary(k.planets, asc_sign)
    fn = functional_nature(asc_sign)
    ak = ashtakavarga(asc_sign, psigns7)
    sens = sensitive_points(k.planets, asc_lon)
    yogas = detect_yogas(k.planets, asc_sign)
    doshas = detect_doshas(k.planets, asc_sign)
    dev_ch = devata_and_chhayagraha(k.planets, asc_sign)

    # 1. Natal effective planet scores
    eff_scores = {p["id"]: _planet_effective_score(p["id"], p, sb, fn, sens) for p in k.planets}

    # 2. Multi-Dasha active lords as of target_utc
    sec = Fraction(max(0, int((target_utc - k.birth_utc).total_seconds())))
    vim_path = running_at(k.dasha, sec)
    vim_lords = [p.lords[0 if i == 0 else i] for i, p in enumerate(vim_path)]
    yogini = build_yogini_dasha(plons["MO"], k.birth_utc, YEAR_DAYS_365_25)
    active_yogini = next(
        (y for y in yogini if str(y["start"]) <= target_utc.isoformat() < str(y["end"])),
        yogini[0],
    )
    chara = chara_dasha(psigns_all, asc_sign, k.birth_utc)
    active_chara = next(
        (c for c in chara if c["start"] <= target_utc.isoformat() < c["end"]),
        chara[0],
    )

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

    # 4. Annual Varshaphal for target_utc.year
    birth_jd = float(julian_day_ut(k.birth_utc))
    vp = compute_varshaphal(
        eph,
        cfg,
        plons["SU"],
        asc_sign,
        birth_jd,
        lat,
        lon_east,
        target_utc.year,
        k.birth_utc.year,
    )

    # 5. Domain-by-domain calibrated predictions
    lords_by_house = {h: SIGN_LORD[(asc_sign + h - 2) % 12] for h in range(1, 13)}
    domains: list[dict[str, Any]] = []
    for key, en_name, hi_name, houses, varga_div in _DOMAINS:
        primary_h = houses[0]
        lord = lords_by_house[primary_h]
        lord_score = eff_scores[lord]
        if key == "marriage":
            spouse_karaka = "VE" if gender == "M" else ("JU" if gender == "F" else None)
            if spouse_karaka:
                lord_score = round(0.7 * lord_score + 0.3 * eff_scores[spouse_karaka], 1)
        sav_avg = sum(ak["sav"][(asc_sign + h - 2) % 12] for h in houses) / len(houses)
        varga_lagna = varga_sign(asc_lon, varga_div)
        varga_lord_sign = varga_sign(plons[lord], varga_div)
        varga_house = whole_sign_house(varga_lord_sign, varga_lagna)
        varga_bonus = 10.0 if varga_house in (1, 4, 5, 7, 9, 10, 11) else -5.0

        # Dasha convergence bonus
        dasha_boost = 0.0
        if vim_lords and vim_lords[0] == lord:
            dasha_boost += 12.0
        if len(vim_lords) > 1 and vim_lords[1] == lord:
            dasha_boost += 8.0
        if active_yogini["lord"] == lord:
            dasha_boost += 6.0
        if active_chara["sign"] == (asc_sign + primary_h - 2) % 12 + 1 or active_chara[
            "sign"
        ] in rashi_drishti((asc_sign + primary_h - 2) % 12 + 1):
            dasha_boost += 6.0

        # Transit support (Jupiter/Saturn in favorable Ashtakavarga houses)
        transit_boost = (
            8.0
            if transit_quality["JU"]["favorable"]
            and transit_quality["JU"]["house_from_lagna"] in houses
            else 0.0
        )
        score = max(
            10,
            min(
                98,
                round(
                    0.55 * lord_score
                    + (sav_avg - 25.0) * 1.5
                    + varga_bonus
                    + dasha_boost
                    + transit_boost
                ),
            ),
        )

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

        domains.append(
            {
                "domain": key,
                "title": {"en": en_name, "hi": hi_name},
                "score": score,
                "outlook": {"en": outlook_en, "hi": outlook_hi},
                "primary_lord": lord,
                "varga_division": f"D{varga_div}",
                "varga_lord_house": varga_house,
                "dasha_convergence": dasha_boost > 0,
                "summary": {
                    "en": (
                        f"House {primary_h} lord {lord_en} (effective strength {lord_score}/100, "
                        f"D{varga_div} in {varga_sign_en} H{varga_house}) with SAV avg {sav_avg:.1f} bindus."
                    ),
                    "hi": (
                        f"भाव {primary_h} स्वामी {lord_hi} (प्रभावी बल {lord_score}/100, "
                        f"D{varga_div} में {varga_sign_hi} भाव {varga_house}) तथा औसत SAV {sav_avg:.1f} बिंदु।"
                    ),
                },
            }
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
            "chandrabala": chandrabala(t_signs["MO"], natal_mo_sign),
            "saturn_phase": saturn_phase(t_signs["SA"], natal_mo_sign),
            "planets": transit_quality,
        },
        "varshaphal_summary": {
            "year": vp["year"],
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
    }
