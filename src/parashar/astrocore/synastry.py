"""Wave 3 P2: Relationship Synastry (Ashta-Koota + D9/UL/DK) & Personalized Muhurta."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from parashar.astrocore.jaimini_facts import compute_chara_karakas
from parashar.astrocore.kundali import Kundali
from parashar.astrocore.matching import ashta_koota, dasha_koota
from parashar.astrocore.muhurta import full_muhurta
from parashar.astrocore.panchang import compute_panchang
from parashar.astrocore.yogas import jaimini_summary
from parashar.contracts.ports import EphemerisConfig, EphemerisPort
from parashar.timeephem.timeconv import julian_day_ut

_GOOD_CHOG = {"Amrit", "Shubh", "Labh", "Char"}
_ACTIVITY_CHOG: dict[str, set[str]] = {
    "career": {"Amrit", "Labh", "Shubh"},
    "marriage": {"Amrit", "Shubh"},
    "property": {"Amrit", "Shubh", "Labh"},
    "travel": {"Char", "Amrit", "Labh"},
    "general": _GOOD_CHOG,
}

_GOOD_TARA = {1, 2, 4, 6, 8, 9}


def _is_manglik(k: Kundali) -> bool:
    ma = next((p for p in k.planets if p["id"] == "MA"), None)
    if not ma:
        return False
    h = ((int(ma["sign"]) - int(k.lagna["sign"])) % 12) + 1
    return h in {1, 2, 4, 7, 8, 12}


def build_synastry_brief(person_a: Kundali, person_b: Kundali) -> dict[str, Any]:
    """Compute Ashta-Koota + D9/UL/DK synastry brief for two Kundalis."""
    mo_a = next(p for p in person_a.planets if p["id"] == "MO")
    mo_b = next(p for p in person_b.planets if p["id"] == "MO")
    mang_a = _is_manglik(person_a)
    mang_b = _is_manglik(person_b)

    ak = ashta_koota(float(mo_a["longitude"]), float(mo_b["longitude"]), mang_a, mang_b)
    dk_koota = dasha_koota(float(mo_a["longitude"]), float(mo_b["longitude"]))

    d9_lagna_a = int(person_a.charts["D9"].cells[0].rashi)
    d9_lagna_b = int(person_b.charts["D9"].cells[0].rashi)
    d9_dist = ((d9_lagna_b - d9_lagna_a) % 12) + 1
    d9_harmonic = d9_dist in {1, 3, 5, 7, 9, 11}

    ck_a = compute_chara_karakas(person_a.planets)
    ck_b = compute_chara_karakas(person_b.planets)
    js_a = jaimini_summary(person_a.planets, int(person_a.lagna["sign"]))
    js_b = jaimini_summary(person_b.planets, int(person_b.lagna["sign"]))

    dk_a = ck_a.get("DK", ck_a["PK"])["planet"]
    dk_b = ck_b.get("DK", ck_b["PK"])["planet"]
    ul_a = int(js_a["upapada_lagna_sign"])
    ul_b = int(js_b["upapada_lagna_sign"])

    score = float(ak["total_gunas"])
    tier_en = "STRONG" if score >= 24 else ("MODERATE" if score >= 18 else "CONSIDER_CAREFULLY")
    tier_hi = "उत्तम" if score >= 24 else ("मध्यम" if score >= 18 else "सावधानीपूर्ण विचार")

    summary_en = (
        f"Ashta-Koota score is {score:.1f}/36 ({tier_en}). "
        f"D9 Lagna relationship is {d9_dist}th ({'harmonic' if d9_harmonic else 'requires mutual adjustment'}). "
        f"Jaimini DK/UL: Person A DK={dk_a}, UL=Sign {ul_a}; Person B DK={dk_b}, UL=Sign {ul_b}."
    )
    summary_hi = (
        f"अष्टकूट मिलान स्कोर {score:.1f}/36 ({tier_hi}) है। "
        f"नवांश लग्न संबंध {d9_dist}वाँ भाव ({'सामंजस्यपूर्ण' if d9_harmonic else 'परस्पर समझ आवश्यक'}) है। "
        f"जैमिनी दारकारक व उपपद: व्यक्ति A (DK={dk_a}, UL=राशि {ul_a}), व्यक्ति B (DK={dk_b}, UL=राशि {ul_b})।"
    )

    return {
        "ashta_koota": ak,
        "dasha_koota": dk_koota,
        "manglik": {"person_a": mang_a, "person_b": mang_b},
        "d9_harmony": {
            "person_a_d9_lagna": d9_lagna_a,
            "person_b_d9_lagna": d9_lagna_b,
            "relative_house": d9_dist,
            "harmonic": d9_harmonic,
        },
        "jaimini_cross_check": {
            "person_a": {"dk": dk_a, "ul_sign": ul_a},
            "person_b": {"dk": dk_b, "ul_sign": ul_b},
        },
        "tier": tier_en,
        "summary": {"en": summary_en, "hi": summary_hi},
    }


def build_muhurta_decision(
    k: Kundali,
    eph: EphemerisPort,
    cfg: EphemerisConfig,
    *,
    latitude: float,
    longitude: float,
    target_date: str,
    activity: str = "general",
) -> dict[str, Any]:
    """Evaluate personalized Muhurta (Panchang + Tara/Chandra Bala + Choghadiya/Hora)."""
    act = activity.strip().lower() if activity else "general"
    if act not in _ACTIVITY_CHOG:
        act = "general"

    dt = datetime.fromisoformat(f"{target_date.strip()[:10]}T09:00:00+00:00").astimezone(UTC)
    jd = float(julian_day_ut(dt))
    pan = compute_panchang(eph, cfg, jd, latitude, longitude, 0)

    t_pos = {p.body: p for p in eph.positions(jd, cfg)}
    t_mo_lon = float(t_pos["MO"].longitude)
    t_mo_nak = int(t_mo_lon // (360.0 / 27.0)) + 1
    t_mo_sign = int(t_mo_lon // 30.0) + 1

    natal_mo = next(p for p in k.planets if p["id"] == "MO")
    n_mo_nak = int(natal_mo["nakshatra"])
    n_mo_sign = int(natal_mo["sign"])

    tara_num = ((t_mo_nak - n_mo_nak) % 9) + 1
    tara_good = tara_num in _GOOD_TARA
    chandra_house = ((t_mo_sign - n_mo_sign) % 12) + 1
    chandra_good = chandra_house not in {6, 8, 12}

    muh = full_muhurta(
        sunrise_utc=pan.get("sunrise_utc"),
        sunset_utc=pan.get("sunset_utc"),
        weekday_mon0=dt.weekday(),
        moon_nakshatra=t_mo_nak,
        moon_sign=t_mo_sign,
        tithi_num=int(pan["tithi"]["number"]),
    )

    preferred_chog = _ACTIVITY_CHOG[act]
    top_windows = [
        c
        for c in muh.get("choghadiya_day", [])
        if c["name"] in preferred_chog or c["nature"] == "Good"
    ][:4]

    panchaka_active = bool(muh["panchaka"]["active"])
    score = 0
    if tara_good:
        score += 35
    if chandra_good:
        score += 35
    if not panchaka_active:
        score += 15
    if top_windows:
        score += 15

    verdict_en = "FAVORABLE" if score >= 70 else ("MIXED" if score >= 45 else "AVOID_IF_POSSIBLE")
    verdict_hi = "अनुकूल" if score >= 70 else ("मिश्रित" if score >= 45 else "संभव हो तो टालें")

    summary_en = (
        f"For '{act}' on {target_date[:10]}: Tara Bala #{tara_num} ({'favorable' if tara_good else 'caution'}), "
        f"Chandra Bala in house {chandra_house} ({'supportive' if chandra_good else 'dusthana 6/8/12'}), "
        f"Panchaka={'Active' if panchaka_active else 'Clear'}. Overall: {verdict_en} ({score}/100)."
    )
    summary_hi = (
        f"{target_date[:10]} को '{act}' के लिए: तारा बल #{tara_num} ({'शुभ' if tara_good else 'सावधानी'}), "
        f"चंद्र बल भाव {chandra_house} ({'सहायक' if chandra_good else '६/८/१२ भाव'}), "
        f"पंचक={'सक्रिय' if panchaka_active else 'मुक्त'}। निष्कर्ष: {verdict_hi} ({score}/100)।"
    )

    return {
        "target_date": target_date[:10],
        "activity": act,
        "score": score,
        "verdict": verdict_en,
        "personal_bala": {
            "tara_number": tara_num,
            "tara_favorable": tara_good,
            "chandra_house_from_natal_moon": chandra_house,
            "chandra_favorable": chandra_good,
        },
        "panchang": {
            "tithi": pan["tithi"],
            "nakshatra": pan["nakshatra"],
            "yoga": pan["yoga"],
            "karana": pan["karana"],
        },
        "muhurta": {
            "disha_shoola": muh["disha_shoola"],
            "panchaka": muh["panchaka"],
            "bhadra_nivas": muh["bhadra_nivas"],
            "abhijit_utc": muh.get("abhijit_utc"),
            "rahu_kaal_utc": muh.get("rahu_kaal_utc"),
        },
        "top_windows": top_windows,
        "summary": {"en": summary_en, "hi": summary_hi},
    }
