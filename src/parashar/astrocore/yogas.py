"""Classical Parashari Yogas, Doshas, and Jaimini Karakas/Padas (FR-907, FR-908, FR-911)."""

from __future__ import annotations

from typing import Any

from parashar.astrocore.vargas import navamsa_sign, whole_sign_house
from parashar.contracts.panchang import SIGN_LORD

_MAHAPURUSHA = {
    "MA": ("Ruchaka Yoga", "रुचक योग"),
    "ME": ("Bhadra Yoga", "भद्र योग"),
    "JU": ("Hamsa Yoga", "हंस योग"),
    "VE": ("Malavya Yoga", "मालव्य योग"),
    "SA": ("Shasha Yoga", "शश योग"),
}
_EXALT_SIGN = {"SU": 1, "MO": 2, "MA": 10, "ME": 6, "JU": 4, "VE": 12, "SA": 7}
_WAR_BODIES = ("MA", "ME", "JU", "VE", "SA")
_KARAKA_NAMES = ("AK", "AmK", "BK", "MK", "PK", "GK", "DK")


def _exchange(pmap: dict[str, dict[str, Any]], a: str, b: str) -> bool:
    """Parivartana between two grahas: each occupies the other's sign."""
    return SIGN_LORD[int(pmap[a]["sign"]) - 1] == b and SIGN_LORD[int(pmap[b]["sign"]) - 1] == a


def _jupiter_supportive(pmap: dict[str, dict[str, Any]]) -> bool:
    """Jupiter is strong by dignity, or friendly to its sign lord (Maitri from the relation pass)."""
    return pmap["JU"]["dignity"] in ("EXALTED", "OWN", "MOOLATRIKONA") or pmap["JU"].get(
        "relation_to_sign_lord"
    ) in ("ADHI_MITRA", "MITRA")


def _kemadruma_cancelled(pmap: dict[str, dict[str, Any]]) -> bool:
    """Kemadruma is cancelled when a non-luminary is in a kendra from the Lagna or the Moon (AG-05)."""
    mo_s = int(pmap["MO"]["sign"])
    for p in ("MA", "ME", "JU", "VE", "SA"):
        if int(pmap[p]["house_whole"]) in (1, 4, 7, 10):
            return True
        if whole_sign_house(int(pmap[p]["sign"]), mo_s) in (1, 4, 7, 10):
            return True
    return False


def detect_yogas(planets: list[dict[str, Any]], asc_sign: int) -> list[dict[str, Any]]:
    """Detect classical Parashari Yogas (FR-907)."""
    pmap = {p["id"]: p for p in planets}
    yogas: list[dict[str, Any]] = []

    # 1. Pancha Mahapurusha Yoga
    for pid, (en, hi) in _MAHAPURUSHA.items():
        p = pmap[pid]
        if p["house_whole"] in (1, 4, 7, 10) and p["dignity"] in ("EXALTED", "OWN", "MOOLATRIKONA"):
            yogas.append(
                {"id": f"MAHAPURUSHA_{pid}", "name": {"en": en, "hi": hi}, "planets": [pid]}
            )

    # 2. Gajakesari Yoga
    ju_from_mo = whole_sign_house(pmap["JU"]["sign"], pmap["MO"]["sign"])
    if ju_from_mo in (1, 4, 7, 10):
        yogas.append(
            {
                "id": "GAJAKESARI",
                "qualified": not any(
                    pmap[x]["dignity"] == "DEBILITATED" or pmap[x].get("combust", False)
                    for x in ("JU", "MO")
                ),
                "name": {"en": "Gajakesari Yoga", "hi": "गजकेसरी योग"},
                "planets": ["JU", "MO"],
            }
        )

    # 3. Budhaditya Yoga
    if pmap["SU"]["sign"] == pmap["ME"]["sign"]:
        yogas.append(
            {
                "id": "BUDHADITYA",
                "qualified": not pmap["ME"].get("combust", False),
                "name": {"en": "Budhaditya Yoga", "hi": "बुधादित्य योग"},
                "planets": ["SU", "ME"],
            }
        )

    # House lordships
    lords = {h: SIGN_LORD[(asc_sign + h - 2) % 12] for h in range(1, 13)}
    kendra_lords = {lords[h] for h in (1, 4, 7, 10)}
    trikona_lords = {lords[h] for h in (1, 5, 9)}
    dhana_lords = {lords[h] for h in (2, 5, 9, 11)}
    dusthana_lords = {lords[h] for h in (6, 8, 12)}

    # 4. Raja Yoga (Kendra + Trikona lord conjunction)
    for k in sorted(kendra_lords):
        for t in sorted(trikona_lords):
            if k != t and (pmap[k]["sign"] == pmap[t]["sign"] or _exchange(pmap, k, t)):
                yogas.append(
                    {
                        "id": f"RAJA_{k}_{t}",
                        "formation": "CONJUNCTION"
                        if pmap[k]["sign"] == pmap[t]["sign"]
                        else "EXCHANGE",
                        "yogakaraka": k in trikona_lords or t in kendra_lords,
                        "name": {"en": "Raja Yoga", "hi": "राज योग"},
                        "planets": [k, t],
                    }
                )
                break

    # 5. Dhana Yoga (2/5/9/11 lord conjunction)
    d_list = sorted(dhana_lords)
    for i, a in enumerate(d_list):
        for b in d_list[i + 1 :]:
            if pmap[a]["sign"] == pmap[b]["sign"]:
                yogas.append(
                    {
                        "id": f"DHANA_{a}_{b}",
                        "name": {"en": "Dhana Yoga", "hi": "धन योग"},
                        "planets": [a, b],
                    }
                )
                break

    # 6. Viparita Raja Yoga (6/8/12 lord in 6/8/12)
    for pid in sorted(dusthana_lords):
        if pmap[pid]["house_whole"] in (6, 8, 12):
            yogas.append(
                {
                    "id": f"VIPARITA_{pid}",
                    "name": {"en": "Viparita Raja Yoga", "hi": "विपरीत राज योग"},
                    "planets": [pid],
                }
            )

    # 7. Neecha Bhanga Raja Yoga (classical BPHS cancellation conditions)
    for pid in ("SU", "MO", "MA", "ME", "JU", "VE", "SA"):
        p = pmap[pid]
        if p["dignity"] == "DEBILITATED":
            disp = SIGN_LORD[p["sign"] - 1]
            ex_lord = SIGN_LORD[_EXALT_SIGN[pid] - 1]
            reasons: list[str] = []
            helpers: list[str] = []
            p_kendra = p["house_whole"] in (1, 4, 7, 10) or whole_sign_house(
                p["sign"], pmap["MO"]["sign"]
            ) in (1, 4, 7, 10)
            for label, helper in (("DISPOSITOR", disp), ("EXALTATION_LORD", ex_lord)):
                if helper == pid:
                    continue
                h_asc = pmap[helper]["house_whole"]
                h_mo = whole_sign_house(pmap[helper]["sign"], pmap["MO"]["sign"])
                if h_asc in (1, 4, 7, 10) or h_mo in (1, 4, 7, 10):
                    reasons.append(f"{label}_IN_KENDRA")
                    helpers.append(helper)
            # Mutual exchange with dispositor
            if disp != pid and _exchange(pmap, pid, disp):
                reasons.append("DISPOSITOR_EXCHANGE")
                helpers.append(disp)
            # Dispositor aspects debilitated planet (7th aspect)
            if disp != pid and whole_sign_house(int(p["sign"]), int(pmap[disp]["sign"])) == 7:
                reasons.append("DISPOSITOR_ASPECT")
                helpers.append(disp)
            # Exalted in Navamsa (D9)
            if navamsa_sign(float(p["longitude"])) == _EXALT_SIGN[pid]:
                reasons.append("EXALTED_IN_D9")
            # Planet itself in kendra from Lagna/Moon when a non-self helper is present
            if p_kendra and disp != pid and not reasons:
                reasons.append("DEBILITATED_IN_KENDRA")
            if reasons:
                unique_helpers = list(dict.fromkeys([pid, *helpers]))
                yogas.append(
                    {
                        "id": f"NEECHA_BHANGA_{pid}",
                        "name": {"en": "Neecha Bhanga Raja Yoga", "hi": "नीचभंग राज योग"},
                        "planets": unique_helpers,
                        "cancellation_reasons": list(dict.fromkeys(reasons)),
                    }
                )

    # 8. Parivartana Yoga (mutual sign exchange)
    g7 = ("SU", "MO", "MA", "ME", "JU", "VE", "SA")
    for i, p1 in enumerate(g7):
        for p2 in g7[i + 1 :]:
            if SIGN_LORD[pmap[p1]["sign"] - 1] == p2 and SIGN_LORD[pmap[p2]["sign"] - 1] == p1:
                yogas.append(
                    {
                        "id": f"PARIVARTANA_{p1}_{p2}",
                        "name": {"en": "Parivartana Yoga", "hi": "परिवर्तन योग"},
                        "planets": [p1, p2],
                    }
                )

    # 9. Lunar Yogas (Sunapha, Anapha, Durudhara, Kemadruma)
    non_lum = ("MA", "ME", "JU", "VE", "SA")
    mo_s = int(pmap["MO"]["sign"])
    h2_mo = [p for p in non_lum if whole_sign_house(int(pmap[p]["sign"]), mo_s) == 2]
    h12_mo = [p for p in non_lum if whole_sign_house(int(pmap[p]["sign"]), mo_s) == 12]
    if h2_mo and h12_mo:
        yogas.append(
            {
                "id": "DURUDHARA",
                "name": {"en": "Durudhara Yoga", "hi": "दुरुधरा योग"},
                "planets": h2_mo + h12_mo,
            }
        )
    elif h2_mo:
        yogas.append(
            {"id": "SUNAPHA", "name": {"en": "Sunapha Yoga", "hi": "सुनफा योग"}, "planets": h2_mo}
        )
    elif h12_mo:
        yogas.append(
            {"id": "ANAPHA", "name": {"en": "Anapha Yoga", "hi": "अनफा योग"}, "planets": h12_mo}
        )
    elif not _kemadruma_cancelled(pmap):
        yogas.append(
            {
                "id": "KEMADRUMA",
                "name": {"en": "Kemadruma Yoga", "hi": "केमद्रुम योग"},
                "planets": ["MO"],
            }
        )

    # 10. Solar Yogas (Vesi, Vasi, Ubhayachari)
    su_s = int(pmap["SU"]["sign"])
    h2_su = [p for p in non_lum if whole_sign_house(int(pmap[p]["sign"]), su_s) == 2]
    h12_su = [p for p in non_lum if whole_sign_house(int(pmap[p]["sign"]), su_s) == 12]
    if h2_su and h12_su:
        yogas.append(
            {
                "id": "UBHAYACHARI",
                "name": {"en": "Ubhayachari Yoga", "hi": "उभयचारी योग"},
                "planets": h2_su + h12_su,
            }
        )
    elif h2_su:
        yogas.append({"id": "VESI", "name": {"en": "Vesi Yoga", "hi": "वेशि योग"}, "planets": h2_su})
    elif h12_su:
        yogas.append(
            {"id": "VASI", "name": {"en": "Vasi Yoga", "hi": "वाशि योग"}, "planets": h12_su}
        )

    # 11. Amala, Vasumati, Saraswati, Lakshmi, Adhi, Chatussagara, Chandra-Mangala, Guru-Mangala
    benefics = ("JU", "VE", "ME")
    if any(int(pmap[p]["house_whole"]) == 10 for p in benefics):
        yogas.append(
            {
                "id": "AMALA",
                "name": {"en": "Amala Yoga", "hi": "अमला योग"},
                "planets": [p for p in benefics if int(pmap[p]["house_whole"]) == 10],
            }
        )
    if all(int(pmap[p]["house_whole"]) in (3, 6, 10, 11) for p in benefics):
        yogas.append(
            {
                "id": "VASUMATI",
                "name": {"en": "Vasumati Yoga", "hi": "वसुमती योग"},
                "planets": list(benefics),
            }
        )
    if all(
        int(pmap[p]["house_whole"]) in (1, 2, 4, 5, 7, 9, 10) for p in benefics
    ) and _jupiter_supportive(pmap):
        yogas.append(
            {
                "id": "SARASWATI",
                "name": {"en": "Saraswati Yoga", "hi": "सरस्वती योग"},
                "planets": list(benefics),
            }
        )
    if pmap[lords[9]]["dignity"] in ("EXALTED", "OWN", "MOOLATRIKONA") and pmap[lords[9]][
        "house_whole"
    ] in (1, 4, 5, 7, 9, 10):
        yogas.append(
            {
                "id": "LAKSHMI",
                "qualified": pmap[lords[1]]["dignity"] in ("EXALTED", "OWN", "MOOLATRIKONA")
                or pmap[lords[1]]["house_whole"] in (1, 4, 5, 7, 9, 10),
                "name": {"en": "Lakshmi Yoga", "hi": "लक्ष्मी योग"},
                "planets": [lords[9]],
            }
        )
    if any(whole_sign_house(int(pmap[p]["sign"]), mo_s) in (6, 7, 8) for p in benefics):
        adhi_p = [p for p in benefics if whole_sign_house(int(pmap[p]["sign"]), mo_s) in (6, 7, 8)]
        if len(adhi_p) >= 2:
            yogas.append(
                {"id": "ADHI", "name": {"en": "Adhi Yoga", "hi": "अधि योग"}, "planets": adhi_p}
            )
    if all(any(int(pmap[p]["house_whole"]) == h for p in g7) for h in (1, 4, 7, 10)):
        yogas.append(
            {
                "id": "CHATUSSAGARA",
                "name": {"en": "Chatussagara Yoga", "hi": "चतुःसागर योग"},
                "planets": list(g7),
            }
        )
    if pmap["MO"]["sign"] == pmap["MA"]["sign"]:
        yogas.append(
            {
                "id": "CHANDRA_MANGALA",
                "name": {"en": "Chandra-Mangala Yoga", "hi": "चंद्र-मंगल योग"},
                "planets": ["MO", "MA"],
            }
        )
    if pmap["JU"]["sign"] == pmap["MA"]["sign"]:
        yogas.append(
            {
                "id": "GURU_MANGALA",
                "name": {"en": "Guru-Mangala Yoga", "hi": "गुरु-मंगल योग"},
                "planets": ["JU", "MA"],
            }
        )
    for y in yogas:
        y.setdefault("formed", True)
    return yogas


def detect_doshas(planets: list[dict[str, Any]], asc_sign: int) -> dict[str, Any]:
    """Detect Manglik (Kuja) Dosha, Kaal Sarpa, and Graha Yuddha (FR-908)."""
    pmap = {p["id"]: p for p in planets}

    # Manglik Dosha
    ma = pmap["MA"]
    ma_from_lagna = ma["house_whole"]
    ma_from_moon = whole_sign_house(ma["sign"], pmap["MO"]["sign"])
    manglik_lagna = ma_from_lagna in (1, 2, 4, 7, 8, 12)
    manglik_moon = ma_from_moon in (1, 2, 4, 7, 8, 12)
    cancelled = ma["dignity"] in ("OWN", "EXALTED", "MOOLATRIKONA") or (
        pmap["JU"]["sign"] == ma["sign"]
    )

    # Kaal Sarpa Yoga: all 7 planets on one arc between RA and KE
    ra_lon = float(pmap["RA"]["longitude"])
    ke_lon = float(pmap["KE"]["longitude"])
    span_rk = (ke_lon - ra_lon) % 360.0
    arcs = [
        ((float(pmap[pid]["longitude"]) - ra_lon) % 360.0) < span_rk
        for pid in ("SU", "MO", "MA", "ME", "JU", "VE", "SA")
    ]
    kaal_sarpa = all(arcs) or not any(arcs)

    # Graha Yuddha: two tara-grahas within 1.0 deg
    wars: list[dict[str, Any]] = []
    for i, a in enumerate(_WAR_BODIES):
        for b in _WAR_BODIES[i + 1 :]:
            diff = abs(
                ((float(pmap[a]["longitude"]) - float(pmap[b]["longitude"]) + 180.0) % 360.0)
                - 180.0
            )
            if diff <= 1.0:
                wars.append({"planets": [a, b], "orb_deg": round(diff, 4)})

    return {
        "manglik": {
            "present": (manglik_lagna or manglik_moon) and not cancelled,
            "from_lagna": manglik_lagna,
            "from_moon": manglik_moon,
            "cancelled": cancelled,
        },
        "kaal_sarpa": kaal_sarpa,
        "graha_yuddha": wars,
    }


def jaimini_summary(planets: list[dict[str, Any]], asc_sign: int) -> dict[str, Any]:
    """Compute Jaimini Chara Karakas (7-karaka), Karakamsa, AL, and UL (FR-911)."""
    ranked = sorted(
        (p for p in planets if p["id"] in ("SU", "MO", "MA", "ME", "JU", "VE", "SA")),
        key=lambda p: float(p["longitude"]) % 30.0,
        reverse=True,
    )
    karakas = [
        {
            "karaka": _KARAKA_NAMES[i],
            "planet": p["id"],
            "deg_in_sign": round(float(p["longitude"]) % 30.0, 4),
        }
        for i, p in enumerate(ranked)
    ]
    ak_lon = float(ranked[0]["longitude"])
    karakamsa_sign = navamsa_sign(ak_lon)

    pmap = {p["id"]: p for p in planets}

    def arudha_pada(house_num: int) -> int:
        house_sign = (asc_sign + house_num - 2) % 12 + 1
        lord = SIGN_LORD[house_sign - 1]
        lord_sign = int(pmap[lord]["sign"])
        dist = (lord_sign - house_sign) % 12
        pada = (lord_sign + dist - 1) % 12 + 1
        # Jaimini exception: if pada falls in 1st or 7th from house_sign, shift to the 10th sign
        if pada == house_sign or pada == (house_sign + 5) % 12 + 1:
            pada = (pada + 8) % 12 + 1
        return pada

    return {
        "chara_karakas": karakas,
        "karakamsa_sign": karakamsa_sign,
        "arudha_lagna_sign": arudha_pada(1),
        "upapada_lagna_sign": arudha_pada(12),
    }
