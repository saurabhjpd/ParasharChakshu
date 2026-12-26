"""Target-scoped Phaladeepika overlays. No cross-house joins."""

from typing import Any

from parashar.astrocore.evidence import parashari_aspect_strength
from parashar.astrocore.strength import REQUIRED_SHADBALA_RUPAS
from parashar.decision_intelligence.v54_v58_providers import _NATURAL_ENEMIES
from parashar.knowledge.planetary_nature_v44 import SIGN_LORDS

_CODES = {
    "15-01",
    "15-02",
    "15-03",
    "15-04",
    "15-05",
    "15-09",
    "16-19",
    "16-30",
    "16-35",
    "17-01",
    "17-05",
    "20-45",
    "20-47",
    "24-40",
    "25-22",
}
_CLASSICAL = ("SU", "MO", "MA", "ME", "JU", "VE", "SA")


def _offset(s: int, h: int) -> int:
    return (s + h - 2) % 12 + 1


def contexts(rid: str, facts: dict[str, Any]) -> list[dict[str, Any]] | None:
    code = rid[3:8]
    lag = facts.get("lagna.sign")
    if code not in _CODES or rid != f"PH-{code}-R01" or lag not in SIGN_LORDS:
        return None
    signs: dict[str, Any] = {p: facts.get(p + ".sign") for p in (*_CLASSICAL, "RA", "KE")}
    if any(s not in SIGN_LORDS for s in signs.values()):
        return None
    houses = range(1, 13)
    lords = {h: SIGN_LORDS[_offset(lag, h)] for h in houses}

    def asp(p: str, s: int) -> bool:
        return p in _CLASSICAL and parashari_aspect_strength(p, signs[p], s) == 1

    kendra = {lords[h] for h in (1, 4, 7, 10)}
    trikona = {lords[h] for h in (5, 9)}
    if code == "20-47":
        return [
            {
                "planet.code": p,
                "planet.is_kendra_lord": p in kendra,
                "planet.is_trikona_lord": p in trikona,
            }
            for p in _CLASSICAL
        ]
    if code == "20-45":
        return [
            {
                "_target": p + "-" + q,
                "pair.has_kendra_lord": True,
                "pair.has_trikona_lord": True,
                "pair.has_sambandha": signs[p] == signs[q]
                or (asp(p, signs[q]) and asp(q, signs[p]))
                or (SIGN_LORDS[signs[p]] == q and SIGN_LORDS[signs[q]] == p),
            }
            for p in sorted(kendra)
            for q in sorted(trikona)
            if p != q
        ]
    nature = {p: facts.get(p + ".natural_nature") for p in signs}
    if code in {"15-01", "15-02", "15-03", "15-04", "15-05"} and not all(nature.values()):
        return None
    benefics = {p for p, n in nature.items() if n and n.endswith("_BENEFIC")}
    malefics = {p for p, n in nature.items() if n and n.endswith("_MALEFIC")}
    result: list[dict[str, Any]] = []
    for h in houses:
        s = _offset(lag, h)
        lord = lords[h]
        ls = signs[lord]
        row: dict[str, Any] = {
            "bhava.number": h,
            "bhava_lord.house_from_lagna": (ls - lag) % 12 + 1,
        }
        if code == "15-01":
            row["bhava_lord.combust"] = facts.get(lord + ".combust")
            row["bhava_lord.dignity"] = (
                "ENEMY"
                if SIGN_LORDS[ls] in _NATURAL_ENEMIES[lord]
                else facts.get(lord + ".dignity")
            )
            row["bhava.benefic_association_or_aspect"] = any(
                signs[p] == s or asp(p, s) for p in benefics
            )
            row["bhava.lord_associates_or_aspects"] = ls == s or asp(lord, s)
            row["bhava.malefic_association_or_aspect"] = any(
                signs[p] == s or asp(p, s) for p in malefics
            )
        elif code == "15-02":
            row["bhava.support_houses_benefic_occupied"] = any(
                (signs[p] - s) % 12 + 1 in (1, 2, 4, 5, 7, 9, 10) for p in benefics
            )
            row["bhava.lord_associated"] = ls == s
            row["bhava.malefic_aspect"] = any(asp(p, s) for p in malefics)
            row["bhava.malefic_conjunct"] = any(signs[p] == s for p in malefics)
        elif code == "15-03":
            row["bhava_lord.combust"] = facts.get(lord + ".combust")
            row["bhava_lord.dignity"] = (
                "ENEMY"
                if SIGN_LORDS[ls] in _NATURAL_ENEMIES[lord]
                else facts.get(lord + ".dignity")
            )
            row["bhava_lord.benefic_association_or_aspect"] = any(
                p != lord and (signs[p] == ls or asp(p, ls)) for p in benefics
            )
        elif code == "15-04":
            for p in sorted(malefics):
                result.append(
                    {
                        **row,
                        "planet.code": p,
                        "planet.house_from_target_bhava": (signs[p] - s) % 12 + 1,
                        "planet.natural_nature": "NATURAL_MALEFIC",
                    }
                )
            continue
        elif code == "15-05":
            row["bhava.occupied_by_dusthana_lord"] = any(signs[lords[n]] == s for n in (6, 8, 12))
            row["bhava.benefic_aspect"] = any(asp(p, s) for p in benefics)
        elif code == "15-09":
            strength = facts.get("_v61_strengths", {}).get(lord)
            if strength is not None and 0 <= strength < float("inf"):
                row["bhava_lord.weak"] = strength < REQUIRED_SHADBALA_RUPAS[lord]
            row["lagna_lord.conjunct_with_bhava_lord"] = lord != lords[1] and signs[lords[1]] == ls
        elif code == "16-19":
            row["bhava_lord.conjunct_sixth_lord"] = lord != lords[6] and signs[lords[6]] == ls
            row["bhava.occupied_by_sixth_lord"] = signs[lords[6]] == s
        elif code == "16-30":
            row["twelfth_lord.in_target_bhava"] = signs[lords[12]] == s
        elif code == "16-35":
            current = facts.get("_v61_transits", {})
            for name, ref in (("LAGNA", lag), ("MOON", signs["MO"])):
                a, b = SIGN_LORDS[ref], SIGN_LORDS[_offset(ref, h)]
                if a == b:
                    continue
                hit = (
                    None
                    if current.get(a) is None or current.get(b) is None
                    else current[a] // 30 == current[b] // 30
                )
                result.append(
                    {
                        "bhava.number": h,
                        "reference.frame": name,
                        "lagna_lord_bhava_lord.yoga_active": hit,
                    }
                )
            continue
        elif code in {"17-01", "17-05"}:
            key = "transit.navamsha_or_trine_of"
            name = "SATURN" if code == "17-01" else "MOON"
            ctx = facts.get("transit.contexts", {}).get(name, {})
            distance = ctx.get("transit.house_from_moon")
            if distance not in houses:
                return None
            tr = _offset(signs["MO"], distance)
            if code == "17-01":
                targets = {f"bhava.{n}th_lord_navamsha": SIGN_LORDS[_offset(s, n)] for n in (8, 12)}
            else:
                if h > 2:
                    break
                ref = lag if h == 1 else signs["MO"]
                row = {"reference.frame": "LAGNA" if h == 1 else "MOON"}
                targets = {"natal.8th_lord": SIGN_LORDS[_offset(ref, 8)], "natal.sun": "SU"}
            known = {
                label: facts[p + ".d9_sign"]
                for label, p in targets.items()
                if facts.get(p + ".d9_sign") in houses
            }
            hits = [label for label, d9 in known.items() if (tr - d9) % 12 in (0, 4, 8)]
            row["transit.contexts"] = {
                name: {**ctx, key: hits, "_target_coverage": {key: list(known)}}
            }
        elif code == "24-40":
            sav = facts.get(f"sav.house_{h}_bindus")
            if sav is not None:
                row["sav.sign_is_high_bindu"] = sav > 30
        elif code == "25-22":
            points = facts.get("_aprakasha_longitudes", {})
            group = ("dhuma", "vyatipata", "parivesha", "indrachapa", "upaketu")
            if any(points.get(p) is None for p in group):
                return None
            row["bhava.or_lord_conjunct_dhooma_group"] = any(
                int(points[p] // 30) + 1 in (s, ls) for p in group
            )
        result.append(row)
    return result or None
