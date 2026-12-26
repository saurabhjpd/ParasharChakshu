"""Rule-local Sarvartha Chintamani research bindings, never scoring facts."""

from typing import Any

from parashar.astrocore.evidence import parashari_aspect_strength
from parashar.decision_intelligence.v54_v58_providers import _NATURAL_ENEMIES, _NATURAL_FRIENDS
from parashar.knowledge.planetary_nature_v44 import SIGN_LORDS

_PLANETS = ["SU", "MO", "MA", "ME", "JU", "VE", "SA", "RA", "KE"]
_HOUSES = range(1, 13)


def contexts(rid: str, facts: dict[str, Any]) -> list[dict[str, Any]] | None:
    if not rid.startswith("SC-"):
        return None
    f = facts
    lag: Any = f.get("lagna.sign")
    if lag not in _HOUSES:
        return None
    if rid.startswith(("SC-07-079-", "SC-07-080-", "SC-07-081-")):
        father: Any = f.get("father.janma_sign")
        if father not in _HOUSES:
            return None
        eighth = SIGN_LORDS[(father + 6) % 12 + 1]
        row: dict[str, Any] = {"synastry.father_janma_to_native_lagna": (lag - father) % 12 + 1}
        if f.get(eighth + ".sign") in _HOUSES:
            row["synastry.father_8th_lord_in_native_lagna"] = f[eighth + ".sign"] == lag
        return [row]
    if rid.startswith(("SC-02-38-", "SC-02-39-", "SC-02-41-", "SC-02-42-")):
        # Never borrow a natal placement or lunar phase from the native.
        lag = f.get("nisheka.lagna.sign")
        if lag not in _HOUSES:
            return None
        if rid.startswith("SC-02-38-"):
            sun = f.get("_v61_transits", {}).get("SU")
            if sun is None or not 0 <= sun < 360:
                return None
            return [{"transit.SU_house_from_nisheka_lagna": (int(sun // 30) + 1 - lag) % 12 + 1}]
        f = {k.removeprefix("nisheka."): v for k, v in f.items() if k.startswith("nisheka.")}
    signs: dict[str, Any] = {p: f.get(p + ".sign") for p in _PLANETS}
    if any(s not in _HOUSES for s in signs.values()):
        return None
    houses = {p: (s - lag) % 12 + 1 for p, s in signs.items()}
    lord = {h: SIGN_LORDS[(lag + h - 2) % 12 + 1] for h in _HOUSES}
    if rid.startswith("SC-02-42-"):
        return [
            {
                f"nisheka.lagna_and_3rd_lord_in_{label}": houses[lord[1]] == houses[lord[3]] == h
                for h, label in [(1, "lagna"), (3, "3rd")]
            }
        ]
    if rid.startswith(("SC-04-53-", "SC-04-54-", "SC-04-69-")):
        h = 4 if rid.startswith("SC-04-69-") else 3
        occ = [p for p in _PLANETS if houses[p] == h]
        result: list[dict[str, Any]] = []
        if rid.startswith("SC-04-53-"):
            mandi: Any = f.get("upagraha.mandi.sign")
            if mandi not in _HOUSES:
                result.append({"house_3.occupant": None})
            elif (mandi - lag) % 12 == 2:
                occ.append("MANDI")
        return result + [{"_target": p, f"house_{h}.occupant": p} for p in occ or ["NONE"]]
    if rid.startswith("SC-01-02-"):
        return [
            {"_target": p, "planet.in_cruel_d60": f.get(p + ".in_krura_shashtiamsha")}
            for p in _PLANETS
        ]
    ben = [
        p
        for p in _PLANETS
        if f.get(p + ".natural_nature") in ("NATURAL_BENEFIC", "CONDITIONAL_BENEFIC")
    ]
    mal = [
        p
        for p in _PLANETS
        if f.get(p + ".natural_nature") in ("NATURAL_MALEFIC", "CONDITIONAL_MALEFIC")
    ]
    if len(ben) + len(mal) != len(_PLANETS):
        return None

    def aspect(p: str, h: int) -> bool:
        return (
            p not in ("RA", "KE")
            and parashari_aspect_strength(p, signs[p], (lag + h - 2) % 12 + 1) == 1.0
        )

    def dignity(p: str) -> Any:
        d = f.get(p + ".dignity")
        if d == "NEUTRAL":
            owner = SIGN_LORDS[signs[p]]
            if owner in _NATURAL_ENEMIES.get(p, ()):
                return "ENEMY"
            if owner in _NATURAL_FRIENDS.get(p, ()):
                return "FRIEND"
        return d

    if rid.startswith("SC-02-39-"):
        return [
            {
                "nisheka_lagna.benefic_aspect_or_conjunction": any(
                    houses[p] == 1 or aspect(p, 1) for p in ben
                )
            }
        ]
    if rid.startswith("SC-02-41-"):
        return [
            {
                "_target": p,
                "nisheka_lagna.occupants": p,
                "nisheka_lagna.malefic_aspect": any(aspect(q, 1) for q in mal),
                "nisheka_lagna.benefic_aspect": any(aspect(q, 1) for q in ben),
            }
            for p in [q for q in _PLANETS if houses[q] == 1] or ["NONE"]
        ]
    if rid.startswith("SC-01-01-"):
        return [
            {
                "_target": f"sign:{s}",
                "kalapurusha_sign.has_malefic_conjunction": any(signs[p] == s for p in mal),
            }
            for s in _HOUSES
        ]
    if rid.startswith("SC-02-47-"):
        return [
            {
                "house_1.multi_malefic_aspect": sum(aspect(p, 1) for p in mal) >= 2,
                "house_1.RA_or_KE_occupied": 1 in (houses["RA"], houses["KE"]),
                "lagna.malefic_sign": lord[1] in mal,
                "house_1.malefic_occupied": any(houses[p] == 1 for p in mal),
            }
        ]
    if rid.startswith("SC-06-059-"):
        return [
            {
                f"house.{h}.has_nearby_benefic": any((houses[p] - h) % 12 in (1, 11) for p in ben)
                for h in (1, 7)
            }
        ]
    if rid.startswith("SC-17-04-"):
        return [
            {
                "_target": p,
                "malefic_planet.house": houses[p],
                "malefic_planet.dignity": dignity(p),
                "malefic_planet.retrograde": f.get(p + ".retrograde"),
                "malefic_planet.aspected_by_malefic": any(
                    aspect(q, houses[p]) for q in mal if p != q
                ),
            }
            for p in mal
        ]
    if rid.startswith("SC-11-10-"):
        candidates = [q for q in ben if aspect(q, houses[lord[1]])]
        if any(f.get(q + ".d9_sign") not in _HOUSES for q in candidates):
            return None
        return [
            {
                "house_lord_1.aspected_by_svamsha_benefic": any(
                    SIGN_LORDS[f[q + ".d9_sign"]] == q for q in candidates
                )
            }
        ]
    if rid.startswith("SC-05-013-"):
        associates = [p for p in _PLANETS if p != lord[7] and signs[p] == signs[lord[7]]]
        if any(f.get(q + ".d9_sign") not in _HOUSES for q in associates):
            return None
        return [
            {
                "_target": p,
                **{
                    f"house_lord.7.associate.d9_lord.aspected_by_house_lord_{h}": bool(p)
                    and aspect(lord[h], houses[SIGN_LORDS[f[p + ".d9_sign"]]])
                    for h in (1, 2, 9)
                },
            }
            for p in associates or [""]
        ]
    if rid.startswith(("SC-02-02-", "SC-02-03-", "SC-02-04-", "SC-02-05-", "SC-02-06-")):
        out = []
        for h, l in lord.items():
            b = any(aspect(q, h) for q in ben)
            m = any(aspect(q, h) for q in mal)
            mc = any(houses[q] == h for q in mal)
            out.append(
                {
                    "_target": f"H{h}",
                    "bhava.lord_associates_or_aspects": houses[l] == h or aspect(l, h),
                    "bhava.benefic_association_or_aspect": b or any(houses[q] == h for q in ben),
                    "bhava.malefic_association_or_aspect": m or mc,
                    "bhava_lord.is_malefic": l in mal,
                    "bhava_lord.combust": f.get(l + ".combust"),
                    "bhava_lord.dignity": dignity(l),
                    "bhava_lord.house_from_bhava": (houses[l] - h) % 12 + 1,
                    "bhava.malefic_in_6_8_12_from_bhava": any(
                        (houses[q] - h) % 12 + 1 in (6, 8, 12) for q in mal
                    ),
                    "bhava.benefic_aspect": b,
                    "bhava.occupied_by_dusthana_lord": any(
                        houses[lord[j]] == h for j in (6, 8, 12)
                    ),
                    "bhava_lord.house": houses[l],
                    "bhava.lord_associated": houses[l] == h,
                    "bhava.malefic_aspect": m,
                    "bhava.malefic_conjunct": mc,
                    "bhava.support_houses_benefic_occupied": any(
                        (houses[q] - h) % 12 + 1 in (1, 4, 5, 7, 9, 10) for q in ben
                    ),
                    "bhava_lord.benefic_association_or_aspect": any(
                        q != l and (houses[q] == houses[l] or aspect(q, houses[l])) for q in ben
                    ),
                }
            )
        return out
    return None
