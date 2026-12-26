"""Rule-local Phaladeepika bindings, limited to research evaluation."""

from typing import Any

from parashar.astrocore.evidence import parashari_aspect_strength
from parashar.astrocore.markers import is_combust
from parashar.astrocore.strength import ashtakavarga, contributor_bindu, shodhana_and_pinda
from parashar.astrocore.vargas import navamsa_sign, varga_sign
from parashar.contracts.dignity import NATURAL_ENEMIES
from parashar.decision_intelligence.v54_v58_providers import unique_strongest
from parashar.knowledge.planetary_nature_v44 import SIGN_LORDS
from parashar.knowledge.v45_chart_facts import DEEP_EXALT_DEG, _dignity_for_sign

_G = ("SU", "MO", "MA", "ME", "JU", "VE", "SA")
_D = ("dhuma", "vyatipata", "parivesha", "indrachapa", "upaketu")


def contexts(rid: str, facts: dict[str, Any]) -> list[dict[str, Any]] | None:
    """Require complete inputs for each binding. Missing keys leave the tree untouched."""
    if not rid.startswith("PH-"):
        return None
    try:
        return _bind(rid, facts)
    except KeyError:
        return None


def _bind(r: str, f: dict[str, Any]) -> list[dict[str, Any]] | None:
    tr = f.get("_v61_transits", {})

    def ts(p: str) -> int:
        return int(tr[p] // 30) + 1

    def lord(h: int) -> str:
        return str(f[f"L{h}.planet"])

    def natal(p: str) -> float:
        if p in f.get("_v61_natal", {}):
            return float(f["_v61_natal"][p])
        return float((f[p + ".sign"] - 1) * 30 + f[p + ".degree_in_sign"])

    def house(p: str) -> int:
        return int(f[p + ".house"])

    def match(key: str, value: Any) -> list[dict[str, Any]]:
        return [{key: value}]

    if r in {"PH-23-14-R01", "PH-23-14-R02", "PH-23-15-R01"}:
        # Ch 23.12-15. Keep each karaka reference and transit sign distinct.
        # A mark for another planet or another reference cannot support this one.
        if any(
            tr.get(p) is None or not 0 <= tr[p] < 360 or f.get(p + ".sign") not in SIGN_LORDS
            for p in _G
        ):
            return None
        scoped: list[dict[str, Any]] = []
        for karaka in _G:
            origin = f[karaka + ".sign"]
            for sign in sorted({ts(p) for p in _G}):
                bodies = [p for p in _G if ts(p) == sign]
                marked = [p for p in bodies if contributor_bindu(p, karaka, origin, sign)]
                label = f"{karaka}:H{(sign - origin) % 12 + 1}:S{sign}"
                if r == "PH-23-15-R01":
                    scoped.append(
                        {
                            "_target": label + ":" + ",".join(marked),
                            "transit.house_planet_count": len(marked),
                            "transit.from_karaka_has_bindu": bool(marked),
                        }
                    )
                else:
                    scoped.extend(
                        {
                            "_target": label,
                            "planet.code": p,
                            "transit.from_karaka_has_bindu": p in marked,
                        }
                        for p in bodies
                    )
        return scoped
    if r == "PH-06-21-R02":
        houses = {house(p) for p in _G}
        seq = any(
            houses == {(start + i - 1) % 12 + 1 for i in range(len(houses))} for start in (6, 8, 12)
        )
        return [
            {
                "yoga.planets_consecutive_from_dusthana": seq,
                "yoga.dusthana_span_house_count": len(houses),
            }
        ]
    if r == "PH-10-14-R01":
        strongest = unique_strongest(
            ("VE", "MO", SIGN_LORDS[f["L7.sign"]], SIGN_LORDS[f["L7.d9_sign"]]),
            f.get("_v61_strengths", {}),
        )
        if strongest:
            return match(
                "dasha.is_strongest_marriage_significator", strongest == f["dasha.md_lord"]
            )
    if r == "PH-12-15-R01":
        arc = (5 * (natal("MO") - natal("SU"))) % 360
        return match("santan_tithi.paksha", "SHUKLA" if arc < 180 else "KRISHNA")
    if r == "PH-12-25-R01":
        sig = {lord(1), lord(5), lord(7), "JU"}
        fifth = (f["lagna.sign"] + 3) % 12 + 1
        sig.update(
            p
            for p in _G
            if house(p) == 5 or parashari_aspect_strength(p, f[p + ".sign"], fifth) == 1
        )
        out = {
            "dasha.is_progeny_significator": bool(
                sig.intersection((f["dasha.md_lord"], f["dasha.ad_lord"]))
            )
        }
        targets = {f["L5.sign"], f["L5.d9_sign"]}
        y = f.get("upagraha.yamakantaka.longitude")
        if y is not None:
            targets.update((int(y // 30) + 1, navamsa_sign(y)))
        if "JU" in tr and (ts("JU") in targets or y is not None):
            out["transit.jupiter.over_5th_lord_or_yamakantaka_sign"] = ts("JU") in targets
        return [out]
    if r == "PH-12-26-R01":
        a, b = lord(1), lord(5)
        return match(
            "transit.lagna_lord.joins_5th_lord_in_own_or_exalted",
            ts(a) == ts(b) and _dignity_for_sign(a, ts(a)) in ("OWN", "EXALTED"),
        )
    if r == "PH-16-14-R01":
        return [
            {
                "_target": name,
                "house_4.targeted": name == "house",
                "mars_sun.conjunct_target": house("SU") == house("MA") == h,
            }
            for name, h in (("lord", house(lord(4))), ("house", 4))
        ]
    if r == "PH-16-29-R01":
        return [
            {
                "_target": h,
                "eleventh_lord.conjunct_bhava_lord": lord(11) != lord(h)
                and house(lord(11)) == house(lord(h)),
                "eleventh_lord.in_target_bhava": house(lord(11)) == h,
                "house_11.occupied_by_bhava_lord": house(lord(h)) == 11,
            }
            for h in range(1, 13)
        ]
    if r == "PH-16-32-R01":
        return [
            {
                "_target": h,
                "transit_jupiter.in_bhava_lord_sign_navamsha_or_trine": any(
                    (ts("JU") - s) % 4 == 0 for s in (f[f"L{h}.sign"], f[f"L{h}.d9_sign"])
                ),
            }
            for h in range(1, 13)
        ]
    if r == "PH-17-12-R01":
        m = f["upagraha.mandi.longitude"]
        return [
            {
                "transit.jupiter_in_navamsha_of": "natal.mandi"
                if ts("JU") == navamsa_sign(m)
                else "",
                "transit.saturn_in_dvadashamsha_of": "natal.mandi"
                if ts("SA") == varga_sign(m, 12)
                else "",
                "transit.sun_in_trine_of": "natal.mandi_drekkana"
                if (ts("SU") - varga_sign(m, 3)) % 4 == 0
                else "",
            }
        ]
    if r == "PH-17-20-R01":
        return [
            {
                "transit.sun_in_sign_of": "natal.8th_lord" if ts("SU") == f["L8.sign"] else "",
                "transit.moon_in_sign_of": "natal.sun" if ts("MO") == f["SU.sign"] else "",
                "transit.moon_in_nakshatra_of": "natal.8th_lord"
                if int(tr["MO"] * 27 / 360) == int(natal(lord(8)) * 27 / 360)
                else "",
            }
        ]
    if r == "PH-17-21-R01":
        return match(
            "transit.house_from_target_sign",
            {
                "house": (ts("SA") - f["upagraha.gulika.sign"]) % 12 + 1,
                "target": "natal.gulika_sign",
            },
        )
    if r == "PH-20-56-R01":
        md = f["dasha.md_lord"]
        s, d = DEEP_EXALT_DEG[md]
        arc = (natal(md) - (s - 1) * 30 - d) % 360
        if arc not in (0, 180):
            return match("dasha_lord.motion_from_exaltation", "AVAROHI" if arc < 180 else "AROHI")
    if r == "PH-20-58-R01":
        md = f["dasha.md_lord"]
        return [
            {
                "_target": h,
                "dasha_lord.house_from_target_bhava": (house(md) - h) % 12 + 1,
                "dasha_lord.is_lord_of_12th_from_target_bhava": md == lord((h - 2) % 12 + 1),
            }
            for h in range(1, 13)
        ]
    if r in ("PH-24-02-R01", "PH-24-05-R01"):
        signs = {p: f[p + ".sign"] for p in _G}
        bav = ashtakavarga(f["lagna.sign"], signs)["bav"]
        pinda = shodhana_and_pinda(bav, signs)["SU"]["sodhya_pinda"]
        if r == "PH-24-02-R01":
            star = (pinda * bav["SU"][(signs["SU"] + 7) % 12] - 1) % 27
            dist = (int(tr["SA"] * 27 / 360) - star) % 27
            return [
                {
                    "transit.saturn.nakshatra_matches_sun_9th_shodhya_pinda_mod27": dist == 0,
                    "transit.saturn.in_trine_or_same_nakshatra": dist % 9 == 0,
                }
            ]
        target = (pinda * bav["SU"][(signs["SU"] + 6) % 12] - 1) % 12 + 1
        return [
            {
                "transit.sun.sign_matches_sun_8th_shodhya_pinda_mod12": ts("SU") == target,
                "transit.sun.in_trine_or_same_sign": (ts("SU") - target) % 4 == 0,
            }
        ]
    if r in ("PH-25-23-R01", "PH-25-25-R01"):

        def active(name: str) -> bool:
            return bool(lord(f[f"upagraha.{name}.house_from_lagna"]) == f["dasha.md_lord"])

        if r == "PH-25-23-R01":
            return [
                {
                    "upagraha.dhooma.active_affliction": active("dhuma"),
                    "upagraha.vyatipata.active_affliction": active("vyatipata"),
                }
            ]
        return match(
            "upagraha.dhooma_group.occupied_bhava_lord_dasha_active", any(active(n) for n in _D)
        )
    if r == "PH-26-03-R04":
        others = [p for p in _G if p not in ("SA", "SU") and (ts(p) - f["MO.sign"]) % 12 == 11]
        return match("transit.house_12.occupied_by", others)
    if r in ("PH-26-31-R01", "PH-26-32-R01"):
        result: list[dict[str, Any]] = []
        for p in _G:
            s1 = ts(p)
            dig = _dignity_for_sign(p, s1)
            if dig == "NEUTRAL" and SIGN_LORDS[s1] in NATURAL_ENEMIES.get(p, ()):
                dig = "ENEMY"
            row: dict[str, Any] = {"_target": p, "transit.dignity": dig}
            if p == "SU":
                row["transit.combust"] = False
            elif p in f.get("_v61_retro", {}):
                row["transit.combust"] = is_combust(p, tr[p], tr["SU"], f["_v61_retro"][p])
            result.append(row)
        return result
    if r == "PH-12-31-R01":
        return match(
            "transit.sun.house_from_nisheka_lagna", (ts("SU") - f["nisheka_lagna.sign"]) % 12 + 1
        )
    return None
