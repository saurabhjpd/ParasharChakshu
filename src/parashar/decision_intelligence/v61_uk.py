"""Rule-specific research bindings. Every overlay belongs to one target only."""

from typing import Any

from parashar.contracts.dignity import GRAHAS_7, NATURAL_ENEMIES, NATURAL_FRIENDS
from parashar.decision_intelligence import v61_ph_generic, v61_ph_special, v61_sc
from parashar.knowledge.planetary_nature_v44 import SIGN_LORDS
from parashar.knowledge.v45_chart_facts import DEBIL_SIGNS, EXALT_SIGNS

Facts = dict[str, Any]


def research_contexts(rid: str, facts: Facts) -> list[Facts] | None:
    if rid.startswith("PH-"):
        generic = v61_ph_generic.contexts(rid, facts)
        return generic if generic is not None else v61_ph_special.contexts(rid, facts)
    if rid.startswith("SC-"):
        return v61_sc.contexts(rid, facts)
    if rid.startswith("UK-"):
        return contexts(rid, facts)
    return None


def favorable(p: str, s: int) -> bool:
    return s == EXALT_SIGNS[p] or SIGN_LORDS[s] == p or SIGN_LORDS[s] in NATURAL_FRIENDS[p]


def hemmed(sign: int, f: Facts) -> bool | None:
    """Require a strong benefic on both sides of the same lord."""
    sides = set()
    for p in GRAHAS_7:
        pos = f.get(p + ".sign")
        nature = f.get(p + ".natural_nature")
        if pos not in SIGN_LORDS or not nature:
            return None
        if (pos - sign) % 12 in (1, 11) and nature.endswith("_BENEFIC"):
            strength = f.get(p + ".is_strong")
            if not isinstance(strength, bool):
                return None
            if strength:
                sides.add(pos)
    return len(sides) == 2


def contexts(rid: str, f: Facts) -> list[Facts] | None:
    if rid == "UK-K1C6-42-ANNUAL-LAGNA-DREKKANA":
        lon = f.get("_v61_annual_asc")
        if lon is None or not 0 <= lon < 360:
            return None
        index = int(lon % 30 // 10) + 1
        return [{"annual_lagna.drekkana_index": index, "_target": f"annual D3 {index}"}]
    if rid in ("UK-K1C1-11-INSIDE", "UK-K1C1-11-OUTSIDE"):
        start = f.get("lagna.longitude")
        natal = f.get("_v61_natal", {})
        if start is None or any(natal.get(p) is None for p in GRAHAS_7):
            return None
        arc = (natal["MO"] - start) % 360
        if not arc:
            return None
        return [
            {
                "planet.code": p,
                "planet.between_lagna_and_moon": (delta < arc if delta not in (0, arc) else None),
            }
            for p in GRAHAS_7
            if p != "MO"
            for delta in [(natal[p] - start) % 360]
        ]
    if rid == "UK-K1C6-15-MALEFIC-MARAKA-LORD":
        rows: list[Facts] = []
        for h in (2, 7):
            lord = f.get(f"L{h}.planet")
            if lord not in GRAHAS_7 or f.get(f"{lord}.sign") not in SIGN_LORDS:
                return None
            for p in (*GRAHAS_7, "RA", "KE"):
                if p == lord:
                    continue
                nature = f.get(p + ".natural_nature")
                if (
                    nature
                    not in (
                        "NATURAL_BENEFIC",
                        "NATURAL_MALEFIC",
                        "CONDITIONAL_BENEFIC",
                        "CONDITIONAL_MALEFIC",
                    )
                    or f.get(p + ".sign") not in SIGN_LORDS
                ):
                    return None
                rows.append(
                    {
                        "planet.code": p,
                        "_target": f"L{h}",
                        "planet.is_natural_malefic": nature.endswith("_MALEFIC"),
                        "planet.conjoined_with_house_lord": h
                        if f[p + ".sign"] == f[lord + ".sign"]
                        else 0,
                    }
                )
        return rows
    if rid == "UK-K1C4-13-DIGNITY-AUSP":
        return [
            {
                "planet.code": p,
                "planet.in_own_exalt_friend_trikona": favorable(p, s) if s in SIGN_LORDS else None,
                "planet.vargottama_in_rashi_navamsha": s == d
                if s in SIGN_LORDS and d in SIGN_LORDS
                else None,
            }
            for p in GRAHAS_7
            for s, d in [(f.get(p + ".sign"), f.get(p + ".d9_sign"))]
        ]
    if rid not in {"UK-K1C4-06-BHAVANASHA", "UK-K1C4-11-BHAVA-GROWTH", "UK-K1C4-14-DUSTHANA-MOD"}:
        return None
    rows = []
    for h in range(1, 13):
        p = f.get(f"L{h}.planet", "")
        if p not in GRAHAS_7:
            return None
        s = f.get(p + ".sign")
        house = f.get(p + ".house")
        if s not in SIGN_LORDS or house not in SIGN_LORDS:
            return None
        disp = SIGN_LORDS[s]
        enemy = s == DEBIL_SIGNS[p] or disp in NATURAL_ENEMIES[p]
        if rid.endswith("DUSTHANA-MOD"):
            if h not in (6, 8, 12):
                continue
            # A weakened dusthana lord applies only to occupants of that house.
            for occupant in GRAHAS_7:
                if (
                    f.get(occupant + ".sign") not in SIGN_LORDS
                    or f.get(occupant + ".house") not in SIGN_LORDS
                ):
                    return None
                if f[occupant + ".house"] != h:
                    continue
                rows.append(
                    {
                        "planet.code": occupant,
                        "planet.house": h,
                        "planet.dignity_exalt_own_friend": favorable(
                            occupant, f[occupant + ".sign"]
                        ),
                        "planet.has_benefic_aspect": f.get(occupant + ".aspected_by_benefic"),
                        "dusthana.lords_enemy_debilitated_combust_defeated": True
                        if enemy or f.get(p + ".combust") is True
                        else None,
                    }
                )
            continue
        d = f.get(p + ".d9_sign")
        b = f.get(p + ".conjunct_benefic")
        a = f.get(p + ".aspected_by_benefic")
        ds = f.get(disp + ".sign")
        rows.append(
            {
                "bhava.number": h,
                "planet.code": p,
                "bhava.lord_house": house,
                "bhava.lord_hemmed_by_strong_benefics": hemmed(s, f),
                "bhava.lord_in_H8": house == 8,
                "bhava.lord_combust": f.get(p + ".combust"),
                "bhava.lord_debilitated_or_enemy_sign": enemy,
                "bhava.lord_has_benefic_conj_or_aspect": True
                if a or b
                else False
                if a is False and b is False
                else None,
                "bhava.lord_dignity_exalt_own_friend_rashi_or_d9": favorable(p, s)
                or (favorable(p, d) if d in SIGN_LORDS else None),
                "bhava.lord_dispositor_exalted": ds == EXALT_SIGNS[disp]
                if ds in SIGN_LORDS
                else None,
            }
        )
    return rows or None
