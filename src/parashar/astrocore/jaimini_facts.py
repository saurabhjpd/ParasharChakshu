"""Parallel Jaimini fact extractor (7/8 Chara Karakas, Rashi Drishti, Argala, AL, UL, Karakamsha)."""

from __future__ import annotations

from typing import Any

from parashar.astrocore.evidence import NATURAL_BENEFICS
from parashar.astrocore.jaimini import argala_analysis, rashi_drishti
from parashar.astrocore.vargas import navamsa_sign, whole_sign_house
from parashar.astrocore.yogas import jaimini_summary
from parashar.contracts.panchang import SIGN_LORD

_KARAKA_8_NAMES = ("AK", "AMK", "BK", "MK", "PK", "GK", "DK", "MK2")


def compute_chara_karakas(
    planets: list[dict[str, Any]],
    scheme: str = "SEVEN",
) -> dict[str, dict[str, Any]]:
    """Compute Chara Karakas under 7-karaka (Parashari/Rath) or 8-karaka (incl. Rahu reversed) profile."""
    eligible = ("SU", "MO", "MA", "ME", "JU", "VE", "SA")
    rows: list[tuple[float, str]] = []
    for p in planets:
        pid = p["id"]
        if pid in eligible:
            rows.append((float(p["longitude"]) % 30.0, pid))
        elif scheme == "EIGHT" and pid == "RA":
            rows.append((30.0 - (float(p["longitude"]) % 30.0), pid))
    rows.sort(reverse=True)
    out: dict[str, dict[str, Any]] = {}
    for idx, (deg, pid) in enumerate(rows):
        if idx < len(_KARAKA_8_NAMES):
            kname = _KARAKA_8_NAMES[idx]
            out[kname] = {"karaka": kname, "planet": pid, "deg_in_sign": round(deg, 4)}
    return out


def extract_jaimini_facts(
    *,
    planets: list[dict[str, Any]],
    asc_sign: int,
    eff_scores: dict[str, float],
    active_chara_sign: int,
    karaka_scheme: str = "SEVEN",
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Compute Jaimini summary + 16 parallel Jaimini facts (decoupled from Parashari Graha Drishti)."""
    pmap = {p["id"]: p for p in planets}
    psigns = {p["id"]: int(p["sign"]) for p in planets}
    jsum = jaimini_summary(planets, asc_sign)
    ck = compute_chara_karakas(planets, scheme=karaka_scheme)

    ak_pid = ck["AK"]["planet"]
    amk_pid = ck["AMK"]["planet"]
    dk_pid = ck["DK"]["planet"] if "DK" in ck else ck["PK"]["planet"]

    ak_sign = psigns[ak_pid]
    amk_sign = psigns[amk_pid]
    dk_sign = psigns[dk_pid]

    karakamsha_sign = navamsa_sign(float(pmap[ak_pid]["longitude"]))
    km_lord = SIGN_LORD[karakamsha_sign - 1]
    km_occ = [p["id"] for p in planets if navamsa_sign(float(p["longitude"])) == karakamsha_sign]
    km_ben_asp = any(
        p["id"] in NATURAL_BENEFICS and karakamsha_sign in rashi_drishti(psigns[p["id"]])
        for p in planets
    )

    ak_amk_conn = ak_sign == amk_sign or amk_sign in rashi_drishti(ak_sign)
    h10_sign = (asc_sign + 8) % 12 + 1
    amk_h10_conn = amk_sign == h10_sign or h10_sign in rashi_drishti(amk_sign)

    al_sign = int(jsum["arudha_lagna_sign"])
    al_10_sign = (al_sign + 8) % 12 + 1
    al_11_sign = (al_sign + 9) % 12 + 1
    al_12_sign = (al_sign + 10) % 12 + 1
    amk_al10_conn = amk_sign == al_10_sign or al_10_sign in rashi_drishti(amk_sign)

    ul_sign = int(jsum["upapada_lagna_sign"])
    ul_lord = SIGN_LORD[ul_sign - 1]
    ul2_sign = ul_sign % 12 + 1
    ul2_lord = SIGN_LORD[ul2_sign - 1]
    dk_ul_conn = dk_sign == ul_sign or ul_sign in rashi_drishti(dk_sign)
    ul2_ben = any(
        p["id"] in NATURAL_BENEFICS
        and (psigns[p["id"]] == ul2_sign or ul2_sign in rashi_drishti(psigns[p["id"]]))
        for p in planets
    )

    al_ben_occ = any(p["id"] in NATURAL_BENEFICS and psigns[p["id"]] == al_sign for p in planets)
    al11_strong = eff_scores.get(SIGN_LORD[al_11_sign - 1], 50.0) >= 60.0 or any(
        p["id"] in NATURAL_BENEFICS and psigns[p["id"]] == al_11_sign for p in planets
    )
    al12_elevated = any(
        p["id"] in ("SA", "RA", "KE") and psigns[p["id"]] == al_12_sign for p in planets
    )

    arg_lagna = argala_analysis(psigns, asc_sign)
    net_argala_pos = len(arg_lagna.get("primary_argala", [])) > len(
        arg_lagna.get("obstructions", [])
    )

    h7_sign = (asc_sign + 5) % 12 + 1
    chara_aligned = active_chara_sign in (asc_sign, h7_sign, h10_sign, al_sign, ul_sign) or any(
        t in rashi_drishti(active_chara_sign) for t in (asc_sign, h7_sign, h10_sign, ul_sign)
    )

    facts: dict[str, Any] = {
        "jaimini.karaka_scheme": karaka_scheme,
        "karaka.ak.graha": ak_pid,
        "karaka.ak.strong": eff_scores.get(ak_pid, 55.0) >= 60.0,
        "karaka.ak.dignity": pmap[ak_pid]["dignity"] or "NEUTRAL",
        "jaimini.karakamsha.sign": karakamsha_sign,
        "jaimini.karakamsha.lord_strong": eff_scores.get(km_lord, 55.0) >= 60.0,
        "jaimini.karakamsha.has_occupants": len(km_occ) > 0,
        "jaimini.karakamsha.benefic_aspect": km_ben_asp,
        "relationship.ak.amk.rashi_connected": ak_amk_conn,
        "karaka.amk.graha": amk_pid,
        "karaka.amk.strong": eff_scores.get(amk_pid, 55.0) >= 60.0,
        "karaka.amk.house10_connection": amk_h10_conn,
        "karaka.amk.al10_connection": amk_al10_conn,
        "karaka.dk.graha": dk_pid,
        "karaka.dk.strong": eff_scores.get(dk_pid, 55.0) >= 60.0,
        "jaimini.dk_ul.connected": dk_ul_conn,
        "jaimini.ul.sign": ul_sign,
        "jaimini.ul.lord_strong": eff_scores.get(ul_lord, 55.0) >= 60.0,
        "jaimini.ul_second.benefic_support": ul2_ben,
        "jaimini.ul_second.lord_strong": eff_scores.get(ul2_lord, 55.0) >= 60.0,
        "jaimini.al.sign": al_sign,
        "jaimini.al.benefic_occupant": al_ben_occ,
        "jaimini.al_11.strong": al11_strong,
        "jaimini.al_12.elevated": al12_elevated,
        "argala.lagna.net_positive": net_argala_pos,
        "dasha.chara.domain_aligned": chara_aligned,
        "jaimini.dk_d9_house": whole_sign_house(
            navamsa_sign(float(pmap[dk_pid]["longitude"])),
            navamsa_sign(float(pmap["SU"]["longitude"])),
        ),
    }

    summary_out = {
        "scheme": karaka_scheme,
        "chara_karakas": list(ck.values()),
        "karakamsha_sign": karakamsha_sign,
        "arudha_lagna_sign": al_sign,
        "upapada_lagna_sign": ul_sign,
        "ak_amk_connected": ak_amk_conn,
        "dk_ul_connected": dk_ul_conn,
        "net_argala_positive": net_argala_pos,
    }
    return facts, summary_out
