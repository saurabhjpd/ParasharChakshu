"""Sprint 3.1: Complete Connected Graha Judgement Engine."""

from __future__ import annotations

from typing import Any

from parashar.astrocore.strength import (
    GRAHAS_7,
    compute_dispositor_graph,
    compute_graha_yuddha,
    moon_paksha,
)
from parashar.astrocore.vargas import varga_sign, whole_sign_house
from parashar.contracts.panchang import SIGN_LORD


def _dispositor_chain(pid: str, pmap: dict[str, dict[str, Any]], max_hops: int = 5) -> list[str]:
    chain = [pid]
    cur = pid
    seen = {pid}
    for _ in range(max_hops):
        if cur not in pmap:
            break
        sign = int(pmap[cur]["sign"])
        nxt = SIGN_LORD[sign - 1]
        chain.append(nxt)
        if nxt in seen:
            break
        seen.add(nxt)
        cur = nxt
    return chain


def judge_all_grahas(
    planets: list[dict[str, Any]],
    asc_lon: float,
    nf: dict[str, Any],
    sb: dict[str, dict[str, Any]],
    fn: dict[str, dict[str, Any]],
    stability: dict[str, Any] | None = None,
) -> dict[str, dict[str, Any]]:
    """Produce structured connected judgement for all 9 Grahas (SU..KE)."""
    pmap = {p["id"]: p for p in planets}
    disp = compute_dispositor_graph(planets)
    yuddha = compute_graha_yuddha(planets)
    su_lon = float(pmap["SU"]["longitude"])
    mo_lon = float(pmap["MO"]["longitude"])
    paksha = moon_paksha(su_lon, mo_lon)
    stab = stability or {}
    d9_conf = float(stab.get("d9", 1.0))
    d10_conf = float(stab.get("d10", 1.0))

    out: dict[str, dict[str, Any]] = {}
    for p in planets:
        pid = str(p["id"])
        pk = pid.lower()
        is_seven = pid in GRAHAS_7
        dignity_val = str(p.get("dignity") or "NEUTRAL")
        role = str(fn.get(pid, {}).get("role", "NEUTRAL" if is_seven else "NODE"))
        houses_owned = list(fn.get(pid, {}).get("houses", []))

        afflictions: list[str] = []
        protective: list[str] = []
        trace: list[str] = [f"graha.{pk}.house_whole={p['house_whole']}"]

        if is_seven:
            comb_cls = str(nf.get(f"graha.{pk}.combust.severity_class", "NONE"))
            if comb_cls != "NONE":
                afflictions.append(f"Combust ({comb_cls})")
                trace.append(f"graha.{pk}.combust.severity_class={comb_cls}")
            if bool(p.get("retrograde")):
                trace.append(f"graha.{pk}.motion.state=RETROGRADE")
            if yuddha.get(pid, {}).get("in_war"):
                wres = str(yuddha[pid]["result"])
                (protective if wres == "WINNER" else afflictions).append(f"Graha Yuddha {wres}")
                trace.append(f"graha.{pk}.yuddha_result={wres}")
            if dignity_val in ("EXALTED", "OWN_SIGN", "FRIEND"):
                protective.append(f"Dignity={dignity_val}")
            elif dignity_val in ("DEBILITATED", "ENEMY"):
                if bool(nf.get(f"neecha_bhanga.{pk}.formed")):
                    protective.append("Neecha Bhanga active")
                else:
                    afflictions.append(f"Dignity={dignity_val}")
            if pid == "MO":
                (protective if "SHUKLA" in paksha else afflictions).append(f"Paksha={paksha}")
            sb_ratio = float(nf.get(f"graha.{pk}.shadbala.ratio", 1.0))
            if sb_ratio >= 1.0:
                protective.append(f"Shadbala strong ({sb_ratio:.2f})")
            else:
                afflictions.append(f"Shadbala below par ({sb_ratio:.2f})")
        else:
            ds = float(nf.get(f"graha.{pk}.dispositor_strength", 0.5))
            (protective if ds >= 0.65 else afflictions).append(f"Node dispositor strength={ds:.2f}")

        d9_s = varga_sign(float(p["longitude"]), 9)
        d10_s = varga_sign(float(p["longitude"]), 10)
        d9_h = whole_sign_house(d9_s, varga_sign(asc_lon, 9))
        d10_h = whole_sign_house(d10_s, varga_sign(asc_lon, 10))

        out[pid] = {
            "graha": pid,
            "functional_profile": {
                "role": role,
                "houses_owned": houses_owned,
                "natural_nature": ("BENEFIC" if pid in ("JU", "VE", "ME", "MO") else "MALEFIC"),
            },
            "dignity": {
                "sign": int(p["sign"]),
                "house_whole": int(p["house_whole"]),
                "house_chalit": int(p["house_chalit"]),
                "rashi_dignity": dignity_val,
                "vargottama": bool(p.get("vargottama", False)),
                "retrograde": bool(p.get("retrograde", False)),
                "avastha": {
                    "baladi": nf.get(f"graha.{pk}.baladi", "YUVA"),
                    "jagradadi": nf.get(f"graha.{pk}.jagradadi", "JAGRATA"),
                    "deeptadi": nf.get(f"graha.{pk}.deeptadi", "SHANTA"),
                },
            },
            "strength": (
                {
                    "rupas": float(sb[pid]["rupas"]),
                    "required_rupas": float(sb[pid]["required_rupas"]),
                    "ratio": float(nf.get(f"graha.{pk}.shadbala.ratio", 1.0)),
                }
                if is_seven and pid in sb
                else {"dispositor_strength": float(nf.get(f"graha.{pk}.dispositor_strength", 0.5))}
            ),
            "afflictions": afflictions,
            "protective_factors": protective,
            "dispositor_chain": _dispositor_chain(pid, pmap),
            "nakshatra_relationship": {
                "nakshatra": int(p.get("nakshatra", 1)),
                "pada": int(p.get("pada", 1)),
                "nakshatra_lord": disp[pid]["nakshatra_lord"],
                "nakshatra_lord_house": disp[pid]["nakshatra_lord_house"],
            },
            "yoga_participation": [
                y for y in ("gajakesari", "sunapha", "anapha", "durudhara") if nf.get(f"yoga.{y}")
            ],
            "varga_confirmation": {
                "d9_house": d9_h if d9_conf >= 0.85 else None,
                "d10_house": d10_h if d10_conf >= 0.85 else None,
                "d9_stable": d9_conf >= 0.85,
                "d10_stable": d10_conf >= 0.85,
            },
            "domain_implications": {
                "houses_owned": houses_owned,
                "occupied_house": int(p["house_whole"]),
            },
            "confidence": {"lagna": float(stab.get("lagna", 1.0)), "d9": d9_conf, "d10": d10_conf},
            "evidence_trace": trace,
        }
    return out
