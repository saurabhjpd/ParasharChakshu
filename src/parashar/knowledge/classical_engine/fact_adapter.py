"""V29-V35 canonical fact adapter with strict UNKNOWN preservation.

Never invents 0 deg longitudes, MODERATE strengths, favourable Vargas, or
classical Shadbala thresholds for Rahu/Ketu.
"""

from __future__ import annotations

from typing import Any

_SIGN_LORDS: dict[int, str] = {
    1: "MA", 2: "VE", 3: "ME", 4: "MO", 5: "SU", 6: "ME",
    7: "VE", 8: "MA", 9: "JU", 10: "SA", 11: "SA", 12: "JU",
}
_NATURAL_BENEFICS = frozenset({"JU", "VE", "ME", "MO"})
_NATURAL_MALEFICS = frozenset({"SU", "MA", "SA", "RA", "KE"})
_NATURAL_FRIENDS: dict[str, frozenset[str]] = {
    "SU": frozenset({"MO", "MA", "JU"}),
    "MO": frozenset({"SU", "ME"}),
    "MA": frozenset({"SU", "MO", "JU"}),
    "ME": frozenset({"SU", "VE"}),
    "JU": frozenset({"SU", "MO", "MA"}),
    "VE": frozenset({"ME", "SA"}),
    "SA": frozenset({"ME", "VE"}),
}
_NATURAL_ENEMIES: dict[str, frozenset[str]] = {
    "SU": frozenset({"VE", "SA"}),
    "MO": frozenset(),
    "MA": frozenset({"ME"}),
    "ME": frozenset({"MO"}),
    "JU": frozenset({"ME", "VE"}),
    "VE": frozenset({"SU", "MO"}),
    "SA": frozenset({"SU", "MO", "MA"}),
}
_SPECIAL_ASPECTS: dict[str, tuple[int, ...]] = {
    "MA": (4, 7, 8),
    "JU": (5, 7, 9),
    "SA": (3, 7, 10),
    "RA": (5, 7, 9),
    "KE": (5, 7, 9),
}


_TARA_GRAHAS = frozenset({"MA", "ME", "JU", "VE", "SA"})
_MOVABLE_SIGNS = frozenset({1, 4, 7, 10})
_FIXED_SIGNS = frozenset({2, 5, 8, 11})
_DUAL_SIGNS = frozenset({3, 6, 9, 12})


def _rashi_drishti_signs(sign: int) -> frozenset[int]:
    """Jaimini Rashi Drishti: movable->fixed (not adj), fixed->movable (not adj), dual->other dual."""
    if sign in _MOVABLE_SIGNS:
        adj = ((sign) % 12) + 1
        return frozenset(s for s in _FIXED_SIGNS if s != adj)
    if sign in _FIXED_SIGNS:
        adj = ((sign - 2) % 12) + 1
        return frozenset(s for s in _MOVABLE_SIGNS if s != adj)
    return frozenset(s for s in _DUAL_SIGNS if s != sign)


def _compound_relation(nat: str | None, temp: str | None) -> str | None:
    if nat is None or temp is None:
        return None
    if nat == "OWN":
        return "OWN"
    if nat == "FRIEND" and temp == "FRIEND":
        return "GREAT_FRIEND"
    if (nat == "FRIEND" and temp == "ENEMY") or (nat == "ENEMY" and temp == "FRIEND"):
        return "NEUTRAL"
    if nat == "NEUTRAL" and temp == "FRIEND":
        return "FRIEND"
    if nat == "NEUTRAL" and temp == "ENEMY":
        return "ENEMY"
    if nat == "ENEMY" and temp == "ENEMY":
        return "GREAT_ENEMY"
    return None


def _angular_sep(a: float, b: float) -> float:
    d = abs(a - b) % 360.0
    return min(d, 360.0 - d)


def whole_sign_house(target_sign: int | None, ref_sign: int | None) -> int | None:
    if not target_sign or not ref_sign:
        return None
    return ((int(target_sign) - int(ref_sign)) % 12) + 1


def _aspect_offsets(pid: str) -> tuple[int, ...]:
    return _SPECIAL_ASPECTS.get(pid, (7,))


def _sign_relation(pid: str, sign_lord: str | None) -> str | None:
    if not sign_lord or pid not in _NATURAL_FRIENDS:
        return None
    if pid == sign_lord:
        return "OWN"
    if sign_lord in _NATURAL_FRIENDS[pid]:
        return "FRIEND"
    if sign_lord in _NATURAL_ENEMIES[pid]:
        return "ENEMY"
    return "NEUTRAL"


def build_fact_bundle(
    *,
    lagna_sign: int | None,
    planets: list[dict[str, Any]],
    period: dict[str, str | None] | None = None,
    vargas: dict[str, dict[str, int]] | None = None,
    shadbala: dict[str, float] | None = None,
    timing_info: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Normalize chart facts into an immutable dict preserving None for missing data."""
    p_map: dict[str, dict[str, Any]] = {}
    sign_occupants: dict[int, list[str]] = {}
    for raw in planets:
        pid = str(raw.get("id") or "").upper()
        if not pid:
            continue
        sign = int(raw["sign"]) if raw.get("sign") is not None else None
        lon = float(raw["longitude"]) if raw.get("longitude") is not None else None
        d9_sign = int(raw["d9_sign"]) if raw.get("d9_sign") is not None else None
        if d9_sign is None and vargas and "D9" in vargas and pid in vargas["D9"]:
            d9_sign = int(vargas["D9"][pid])
        s_lord = _SIGN_LORDS.get(sign) if sign else None
        sb_val = raw.get("shadbala_rupas")
        if sb_val is None and shadbala and pid in shadbala:
            sb_val = shadbala[pid]
        # Never assign classical Shadbala thresholds to Rahu/Ketu silently
        if pid in ("RA", "KE"):
            sb_val = None
        p_map[pid] = {
            "id": pid,
            "sign": sign,
            "longitude": lon,
            "d9_sign": d9_sign,
            "house_from_lagna": whole_sign_house(sign, lagna_sign),
            "sign_lord": s_lord,
            "sign_relationship": _sign_relation(pid, s_lord),
            "dignity": str(raw["dignity"]).upper() if raw.get("dignity") else None,
            "combust": bool(raw["combust"]) if raw.get("combust") is not None else None,
            "retrograde": bool(raw["retrograde"]) if raw.get("retrograde") is not None else None,
            "shadbala_rupas": float(sb_val) if sb_val is not None else None,
            "vargottama": (sign == d9_sign) if (sign is not None and d9_sign is not None) else None,
        }
        if sign is not None:
            sign_occupants.setdefault(sign, []).append(pid)

    # Compute whole-sign conjunctions & aspects
    for pid, pinfo in p_map.items():
        s = pinfo["sign"]
        if s is None:
            pinfo["conjunct_with"] = None
            pinfo["aspected_by"] = None
            continue
        conj = [o for o in sign_occupants.get(s, []) if o != pid]
        asp_by: list[str] = []
        for other_id, other_info in p_map.items():
            if other_id == pid or other_info["sign"] is None:
                continue
            dist = whole_sign_house(s, other_info["sign"])
            if dist in _aspect_offsets(other_id):
                asp_by.append(other_id)
        pinfo["conjunct_with"] = conj
        pinfo["aspected_by"] = asp_by
        pinfo["benefic_conjunction"] = any(o in _NATURAL_BENEFICS for o in conj)
        pinfo["malefic_conjunction"] = any(o in _NATURAL_MALEFICS for o in conj)
        pinfo["benefic_aspect"] = any(o in _NATURAL_BENEFICS for o in asp_by)
        pinfo["malefic_aspect"] = any(o in _NATURAL_MALEFICS for o in asp_by)

        # Temporal & Compound relationship to sign lord (Tatkalika / Panchadha Maitri)
        s_lord = pinfo.get("sign_lord")
        lord_info = p_map.get(str(s_lord)) if s_lord else None
        if s_lord == pid:
            pinfo["temporal_relationship"] = "OWN"
            pinfo["compound_relationship"] = "OWN"
        elif lord_info and lord_info.get("sign") is not None:
            dist_to_lord = whole_sign_house(lord_info["sign"], s)
            temp_rel = "FRIEND" if dist_to_lord in (2, 3, 4, 10, 11, 12) else "ENEMY"
            pinfo["temporal_relationship"] = temp_rel
            pinfo["compound_relationship"] = _compound_relation(pinfo.get("sign_relationship"), temp_rel)
        else:
            pinfo["temporal_relationship"] = None
            pinfo["compound_relationship"] = None

        # Planetary war (Graha Yuddha): Tara grahas within 1.0 deg longitude
        lon = pinfo.get("longitude")
        if pid in _TARA_GRAHAS and lon is not None:
            war_peers = [
                oid
                for oid, oinfo in p_map.items()
                if oid != pid
                and oid in _TARA_GRAHAS
                and oinfo.get("longitude") is not None
                and _angular_sep(float(lon), float(oinfo["longitude"])) <= 1.0
            ]
            pinfo["planetary_war"] = bool(war_peers)
        elif pid in _TARA_GRAHAS:
            pinfo["planetary_war"] = None
        else:
            pinfo["planetary_war"] = False

        # Jaimini Rashi Drishti & primary Argala (2, 4, 11 from target sign)
        rd_signs = _rashi_drishti_signs(s)
        pinfo["rashi_drishti_by"] = [
            oid for oid, oinfo in p_map.items() if oid != pid and oinfo.get("sign") in rd_signs
        ]
        argala_signs = {((s - 1 + off - 1) % 12) + 1 for off in (2, 4, 11)}
        pinfo["has_argala"] = any(
            oid != pid and oinfo.get("sign") in argala_signs for oid, oinfo in p_map.items()
        )

    # Relative houses from Moon, Sun, MD, AD
    per = period or {}
    moon_s = (p_map.get("MO") or {}).get("sign")
    sun_s = (p_map.get("SU") or {}).get("sign")
    md_s = (p_map.get(str(per.get("md") or "").upper()) or {}).get("sign")
    ad_s = (p_map.get(str(per.get("ad") or "").upper()) or {}).get("sign")
    for pinfo in p_map.values():
        s = pinfo["sign"]
        pinfo["house_from_moon"] = whole_sign_house(s, moon_s)
        pinfo["house_from_sun"] = whole_sign_house(s, sun_s)
        pinfo["house_from_md"] = whole_sign_house(s, md_s)
        pinfo["house_from_ad"] = whole_sign_house(s, ad_s)

    # House lords from Lagna
    house_lords: dict[int, str | None] = {}
    if lagna_sign:
        for h in range(1, 13):
            hs = ((lagna_sign - 1 + h - 1) % 12) + 1
            house_lords[h] = _SIGN_LORDS.get(hs)

    return {
        "lagna": lagna_sign,
        "planets": p_map,
        "house_lords": house_lords,
        "period": {
            "md": str(per.get("md")).upper() if per.get("md") else None,
            "ad": str(per.get("ad")).upper() if per.get("ad") else None,
            "pd": str(per.get("pd")).upper() if per.get("pd") else None,
            "phase": (timing_info or {}).get("phase"),
        },
        "vargas": vargas or {},
    }
