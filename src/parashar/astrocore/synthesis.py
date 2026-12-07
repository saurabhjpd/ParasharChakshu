"""Karma-Weighting Synthesis, BTR, Spiritual Upaya, and Synastry (FR-1015, FR-1019, FR-1024, FR-1025)."""

from __future__ import annotations

from dataclasses import replace
from datetime import datetime, timedelta
from fractions import Fraction
from typing import Any

from parashar.astrocore.dasha import running_at
from parashar.astrocore.kundali import BirthInput, Kundali, compute_kundali
from parashar.astrocore.strength import GRAHAS_7
from parashar.astrocore.vargas import whole_sign_house
from parashar.contracts.ports import EphemerisConfig, EphemerisPort

_UPAYA_TABLE = {
    "SU": {
        "mantra": "Om Suryaya Namah (Aditya Hridayam)",
        "daan": "Wheat / Copper on Sunday",
        "seva": "Respect & care for elders",
    },
    "MO": {
        "mantra": "Om Somaya Namah",
        "daan": "Rice / Milk / Silver on Monday",
        "seva": "Care for mother & water conservation",
    },
    "MA": {
        "mantra": "Hanuman Chalisa / Om Angarakaya Namah",
        "daan": "Red lentils on Tuesday",
        "seva": "Protect the vulnerable",
    },
    "ME": {
        "mantra": "Vishnu Sahasranama / Om Budhaya Namah",
        "daan": "Green gram on Wednesday",
        "seva": "Support education & books",
    },
    "JU": {
        "mantra": "Om Brihaspataye Namah",
        "daan": "Turmeric / Yellow gram on Thursday",
        "seva": "Serve teachers & dharmic causes",
    },
    "VE": {
        "mantra": "Sri Suktam / Om Shukraya Namah",
        "daan": "White rice / Ghee on Friday",
        "seva": "Harmony & arts patronage",
    },
    "SA": {
        "mantra": "Om Sham Shanicharaya Namah",
        "daan": "Black sesame / Mustard oil on Saturday",
        "seva": "Serve laborers & the elderly",
    },
}


def karma_synthesis(
    shadbala: dict[str, dict[str, Any]],
    sav: list[int],
    asc_sign: int,
    yogas: list[dict[str, Any]],
    doshas: dict[str, Any],
    birth_dasha_lord: str,
) -> dict[str, Any]:
    """Weigh Shadbala, SAV, Yogas, and Dasha into Dridha / Dridha-Adridha / Adridha (FR-1015)."""
    lagna_bindus = sav[asc_sign - 1]
    strong_count = sum(1 for pid in GRAHAS_7 if shadbala[pid]["strong"])
    score = min(
        100, 35 + strong_count * 6 + min(len(yogas), 5) * 5 + (10 if lagna_bindus >= 28 else 0)
    )

    if strong_count >= 5 and lagna_bindus >= 30:
        karma_class = "DRIDHA"
    elif strong_count >= 3 or len(yogas) >= 2:
        karma_class = "DRIDHA_ADRIDHA"
    else:
        karma_class = "ADRIDHA"

    return {
        "karma_class": karma_class,
        "confidence_score": score,
        "lagna_sav_bindus": lagna_bindus,
        "strong_grahas": strong_count,
        "yoga_count": len(yogas),
        "manglik_active": doshas["manglik"]["present"],
        "active_dasha_lord": birth_dasha_lord,
    }


def spiritual_upaya(
    ishta_devata: dict[str, Any],
    func_nature: dict[str, dict[str, Any]],
    shadbala: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    """Non-commercial scripture-grounded Mantra, Daan, Vrat, Seva guidance (FR-1024)."""
    ishta_lord = str(ishta_devata["lord"])
    weak_benefics = [
        pid
        for pid in GRAHAS_7
        if func_nature[pid]["role"] in ("YOGAKARAKA", "BENEFIC") and not shadbala[pid]["strong"]
    ]
    suggestions = [
        {"planet": pid, "reason": "Weak functional benefic", **_UPAYA_TABLE[pid]}
        for pid in weak_benefics
    ]
    return {
        "ishta_devata": ishta_devata,
        "ishta_practice": _UPAYA_TABLE.get(ishta_lord, _UPAYA_TABLE["JU"]),
        "benefic_strengthening": suggestions,
    }


def rectify_birth_time(
    inp: BirthInput,
    eph: EphemerisPort,
    cfg: EphemerisConfig,
    window_minutes: int,
    events: list[dict[str, str]],
) -> list[dict[str, Any]]:
    """Score candidate birth times across [-window_minutes, +window_minutes] using life events (FR-1019)."""
    domain_house = {"career": 10, "marriage": 7, "education": 4, "progeny": 5}
    candidates: list[dict[str, Any]] = []
    step = max(1, window_minutes // 5)
    for offset in range(-window_minutes, window_minutes + 1, step):
        cand_inp = replace(inp, local=inp.local + timedelta(minutes=offset))
        k = compute_kundali(cand_inp, eph, cfg, include_panchang=False)
        score = 0
        for ev in events:
            ev_dt = datetime.fromisoformat(ev["date"])
            if ev_dt.tzinfo is None:
                ev_dt = ev_dt.replace(tzinfo=k.birth_utc.tzinfo)
            sec = Fraction(int((ev_dt - k.birth_utc).total_seconds()))
            if sec < 0:
                continue
            running = running_at(k.dasha, sec)
            if not running:
                continue
            maha_lord = running[0].lords[0]
            target_h = domain_house.get(ev.get("domain", ""), 1)
            pmap = {p["id"]: p for p in k.planets}
            if maha_lord in pmap and pmap[maha_lord]["house_whole"] in (target_h, 1, 5, 9, 10):
                score += 10
        candidates.append(
            {
                "offset_minutes": offset,
                "local": cand_inp.local.isoformat(),
                "lagna_sign": k.lagna["sign"],
                "d9_lagna": k.charts["D9"].cells[0].rashi,
                "score": score,
            }
        )
    candidates.sort(key=lambda c: (-int(c["score"]), abs(int(c["offset_minutes"]))))
    return candidates[:5]


def synastry_overlay(ka: Kundali, kb: Kundali) -> dict[str, Any]:
    """Multi-chart Dasha, Moon-to-Moon, and Lagna harmony overlay without PII (FR-1025)."""
    mo_a = next(p for p in ka.planets if p["id"] == "MO")
    mo_b = next(p for p in kb.planets if p["id"] == "MO")
    moon_dist = whole_sign_house(int(mo_b["sign"]), int(mo_a["sign"]))
    lagna_dist = whole_sign_house(int(kb.lagna["sign"]), int(ka.lagna["sign"]))
    return {
        "lagna_house_offset": lagna_dist,
        "moon_house_offset": moon_dist,
        "same_birth_dasha_lord": ka.dasha.birth_lord == kb.dasha.birth_lord,
        "dasha_lords": [ka.dasha.birth_lord, kb.dasha.birth_lord],
        "harmonious_moon_axis": moon_dist in (1, 3, 4, 5, 7, 9, 10, 11),
    }
