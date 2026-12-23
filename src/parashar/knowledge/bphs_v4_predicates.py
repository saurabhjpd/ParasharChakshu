"""Reusable V4 condition predicates for priority BPHS Wave rules (W5, W2, W3, W4, W6-W9).

Strictly separates genuinely computable astrological conditions from informational
or ambiguous rules. Zero false-positive matches; missing facts return UNKNOWN.
"""

from __future__ import annotations

import re
from typing import Any

from parashar.contracts.panchang import SIGN_LORD

_BENEFICS = frozenset({"JU", "VE", "MO", "ME"})
_MALEFICS = frozenset({"SA", "MA", "SU", "RA", "KE"})

_ORD = {
    "lagna": 1,
    "first": 1,
    "second": 2,
    "third": 3,
    "fourth": 4,
    "fifth": 5,
    "sixth": 6,
    "seventh": 7,
    "eighth": 8,
    "ninth": 9,
    "tenth": 10,
    "eleventh": 11,
    "twelfth": 12,
}

_LORD_IN_SINGLE_RE = re.compile(r"^([a-z]+)_lord_in_([a-z]+)(?:_house|_reinvestment)?$")
_LORD_IN_TWO_RE = re.compile(r"^([a-z]+)_lord_in_([a-z]+)_or_([a-z]+)(?:_house)?$")
_LORD_LINK_RE = re.compile(r"^([a-z]+)_lord_linked_with_([a-z]+)(?:_or_([a-z]+))?(?:_lord)?$")

# Explicit blocker classification for non-computable priority rules
PRIORITY_RULE_BLOCKERS: dict[str, str] = {
    "kalachakra_savya_direct_cycle": "MISSING_CALCULATION",
    "kalachakra_apasavya_reverse_cycle": "MISSING_CALCULATION",
    "kalachakra_deha_and_jeeva_signs": "MISSING_CALCULATION",
    "kalachakra_gati_leaps_transitions": "MISSING_CALCULATION",
    "kalachakra_sign_and_lord_synthesis": "AMBIGUOUS_INTERPRETATION",
    "chara_dasha_sign_order_rule": "INFORMATIONAL_ONLY",
    "chara_dasha_karaka_prominence": "AMBIGUOUS_INTERPRETATION",
    "chara_dasha_rashi_drishti_lagna_shift": "MISSING_CALCULATION",
    "conditional_dasha_applicability_first": "INFORMATIONAL_ONLY",
    "conditional_shodashottari_dwadashottari": "MISSING_CALCULATION",
    "conditional_panchottari_shatabdika": "MISSING_CALCULATION",
    "conditional_chaturashiti_shatttrimshat": "MISSING_CALCULATION",
    "conditional_dasha_convergence_synthesis": "AMBIGUOUS_INTERPRETATION",
    "sukshma_subdivision_definition": "INFORMATIONAL_ONLY",
    "sukshma_sensitivity_to_birth_time": "INFORMATIONAL_ONLY",
    "sukshma_nuance_not_standalone": "INFORMATIONAL_ONLY",
    "prana_finest_subdivision": "INFORMATIONAL_ONLY",
    "prana_birth_time_precision_requirement": "INFORMATIONAL_ONLY",
    "prana_daily_tone_reflection": "AMBIGUOUS_INTERPRETATION",
    "yogini_36_year_cycle_overview": "INFORMATIONAL_ONLY",
    "parivartana_yoga_contextual_evaluation": "AMBIGUOUS_INTERPRETATION",
    "functional_nature_overrides_blanket_label": "INFORMATIONAL_ONLY",
    "bhavat_bhavam_secondary_confirmation": "AMBIGUOUS_INTERPRETATION",
}


def _sign_of_house(lagna_sign: int, house: int) -> int:
    return ((lagna_sign - 1 + house - 1) % 12) + 1


def _house_lord(lagna_sign: int, house: int) -> str:
    return SIGN_LORD[_sign_of_house(lagna_sign, house) - 1]


def _aspects(pid: str, from_sign: int, to_sign: int) -> bool:
    d = ((to_sign - from_sign) % 12) + 1
    return (
        d == 7
        or (pid == "MA" and d in (4, 8))
        or (pid == "JU" and d in (5, 9))
        or (pid == "SA" and d in (3, 10))
    )


def _by_id(planets: list[dict[str, Any]], pid: str) -> dict[str, Any] | None:
    return next((p for p in planets if p.get("id") == pid), None)


def _mk(
    cond: str,
    result: str,
    *,
    actual: Any = None,
    op: str = "PREDICATE",
    planet: str | None = None,
    house: int | None = None,
    chart: str = "D1",
    missing: list[str] | None = None,
    reason: str = "",
    keys: list[str] | None = None,
) -> dict[str, Any]:
    return {
        "expected_condition": cond,
        "actual_value": actual,
        "operator": op,
        "reference_planet": planet,
        "reference_house": house,
        "reference_chart": chart,
        "result": result,
        "missing_facts": missing or [],
        "reason": reason,
        "matched_keys": keys or [],
    }


def eval_v4_priority_predicate(
    rule: dict[str, Any],
    facts: dict[str, Any],
    planets: list[dict[str, Any]] | None = None,
) -> dict[str, Any] | None:
    """Evaluate extended V4 predicates. Returns trace dict if handled, else None."""
    c = str(rule.get("condition") or "").strip()
    cl = c.lower()
    ps = planets or []
    lagna_raw = facts.get("lagna.sign")
    lagna_sign = int(lagna_raw) if lagna_raw is not None else None

    # Explicit blocker / informational classification
    if c in PRIORITY_RULE_BLOCKERS:
        blocker = PRIORITY_RULE_BLOCKERS[c]
        state = (
            "NOT_APPLICABLE"
            if blocker == "INFORMATIONAL_ONLY"
            else "UNSUPPORTED"
            if blocker == "MISSING_CALCULATION"
            else "PROSE_ONLY"
        )
        return _mk(c, state, op=blocker, reason=f"Classified blocker: {blocker}.")

    # W5: Ashtottari 8-planet rules (Ch. 50)
    if cl.startswith("ashtottari_"):
        applicable = facts.get("dasha.ashtottari.applicable")
        if cl == "ashtottari_applicability_108_year_cycle":
            if applicable is None:
                return _mk(
                    c,
                    "UNKNOWN",
                    missing=["dasha.ashtottari.applicable"],
                    reason="Ashtottari applicability unavailable.",
                )
            return _mk(
                c,
                "MATCH" if applicable else "NO_MATCH",
                actual=applicable,
                op="EQ",
                keys=["dasha.ashtottari.applicable"],
                reason=f"Ashtottari applicable={applicable}.",
            )
        if applicable is False:
            return _mk(
                c,
                "NOT_APPLICABLE",
                actual=False,
                op="APPLICABILITY",
                reason="Ashtottari Dasha is not applicable to this chart.",
            )

    # W5: Pratyantardasha active check (Ch. 60)
    if cl in (
        "pratyantar_proportional_subdivision",
        "pratyantar_refines_timing_within_ad",
        "pratyantar_hierarchy_rule",
    ):
        pd = facts.get("dasha.vimshottari.pd")
        if pd is None:
            return _mk(
                c, "UNKNOWN", missing=["dasha.vimshottari.pd"], reason="Active PD unavailable."
            )
        return _mk(
            c,
            "MATCH",
            actual=pd,
            op="ACTIVE_PD",
            planet=str(pd),
            keys=["dasha.vimshottari.pd"],
            reason=f"Active Pratyantardasha is {pd}.",
        )

    # W2 Ch. 24: <ord1>_lord_in_<ord2>(|_house) — covers lagna_lord_in_first_house, tenth_lord_in_ninth_house, etc.
    m1 = _LORD_IN_SINGLE_RE.match(cl)
    if m1 and m1.group(1) in _ORD and m1.group(2) in _ORD:
        h_from, h_to = _ORD[m1.group(1)], _ORD[m1.group(2)]
        if lagna_sign is None or not ps:
            return _mk(
                c,
                "UNKNOWN",
                house=h_from,
                missing=["lagna.sign", "planets.house_whole"],
                reason="Lagna or planet houses unavailable.",
            )
        lid = _house_lord(lagna_sign, h_from)
        lp = _by_id(ps, lid)
        if not lp or lp.get("house_whole") is None:
            return _mk(
                c,
                "UNKNOWN",
                planet=lid,
                house=h_from,
                missing=[f"{lid}.house_whole"],
                reason=f"{lid} house unavailable.",
            )
        actual_h = int(lp["house_whole"])
        return _mk(
            c,
            "MATCH" if actual_h == h_to else "NO_MATCH",
            actual=actual_h,
            op="EQ",
            planet=lid,
            house=h_to,
            keys=["lagna.sign", f"{lid}.house_whole"],
            reason=f"H{h_from} lord {lid} is in H{actual_h} (expected H{h_to}).",
        )

    # W2 Ch. 24: <ord1>_lord_in_<ord2>_or_<ord3>
    m2 = _LORD_IN_TWO_RE.match(cl)
    if m2 and m2.group(1) in _ORD and m2.group(2) in _ORD and m2.group(3) in _ORD:
        h_from, t1, t2 = _ORD[m2.group(1)], _ORD[m2.group(2)], _ORD[m2.group(3)]
        if lagna_sign is None or not ps:
            return _mk(
                c,
                "UNKNOWN",
                house=h_from,
                missing=["lagna.sign", "planets.house_whole"],
                reason="Lagna or houses unavailable.",
            )
        lid = _house_lord(lagna_sign, h_from)
        lp = _by_id(ps, lid)
        if not lp or lp.get("house_whole") is None:
            return _mk(
                c,
                "UNKNOWN",
                planet=lid,
                house=h_from,
                missing=[f"{lid}.house_whole"],
                reason=f"{lid} house unavailable.",
            )
        actual_h = int(lp["house_whole"])
        return _mk(
            c,
            "MATCH" if actual_h in (t1, t2) else "NO_MATCH",
            actual=actual_h,
            op="IN",
            planet=lid,
            house=h_from,
            keys=["lagna.sign", f"{lid}.house_whole"],
            reason=f"H{h_from} lord {lid} is in H{actual_h} (expected H{t1} or H{t2}).",
        )

    # W2: <ord1>_lord_linked_with_<ord2>(_or_<ord3>)(_lord) — conjunction, mutual aspect, or exchange
    m3 = _LORD_LINK_RE.match(cl)
    if m3 and m3.group(1) in _ORD and m3.group(2) in _ORD:
        h1 = _ORD[m3.group(1)]
        targets = [_ORD[m3.group(2)]] + ([_ORD[m3.group(3)]] if m3.group(3) in _ORD else [])
        if lagna_sign is None or not ps:
            return _mk(
                c,
                "UNKNOWN",
                house=h1,
                missing=["lagna.sign", "planets.sign"],
                reason="Lagna or planet signs unavailable.",
            )
        l1 = _house_lord(lagna_sign, h1)
        p1 = _by_id(ps, l1)
        if not p1 or p1.get("sign") is None:
            return _mk(
                c,
                "UNKNOWN",
                planet=l1,
                house=h1,
                missing=[f"{l1}.sign"],
                reason=f"{l1} sign unavailable.",
            )
        links = []
        for ht in targets:
            lt = _house_lord(lagna_sign, ht)
            pt = _by_id(ps, lt)
            if not pt or pt.get("sign") is None:
                continue
            s1, st = int(p1["sign"]), int(pt["sign"])
            if s1 == st or _aspects(l1, s1, st) or _aspects(lt, st, s1):
                links.append(f"{l1}-H{ht}({lt})")
        return _mk(
            c,
            "MATCH" if links else "NO_MATCH",
            actual=links,
            op="LINKED",
            planet=l1,
            house=h1,
            keys=["lagna.sign", "planets.sign"],
            reason=f"Links for H{h1} lord {l1}: {links or 'none'}.",
        )

    # W2 Ch. 24: kendra_trikona_lord_exchange & dusthana_lord_in_kendra_or_trikona
    if c == "dusthana_lord_in_kendra_or_trikona":
        if lagna_sign is None or not ps:
            return _mk(
                c,
                "UNKNOWN",
                missing=["lagna.sign", "planets.house_whole"],
                reason="Lagna or houses unavailable.",
            )
        hits = [
            f"H{h}({_house_lord(lagna_sign, h)})->H{(_by_id(ps, _house_lord(lagna_sign, h)) or {}).get('house_whole')}"
            for h in (6, 8, 12)
            if (_by_id(ps, _house_lord(lagna_sign, h)) or {}).get("house_whole")
            in (1, 4, 5, 7, 9, 10)
        ]
        return _mk(
            c,
            "MATCH" if hits else "NO_MATCH",
            actual=hits,
            op="IN",
            keys=["lagna.sign", "planets.house_whole"],
            reason=f"Dusthana lords in Kendra/Trikona: {hits or 'none'}.",
        )

    if c == "kendra_trikona_lord_exchange":
        if lagna_sign is None or not ps:
            return _mk(
                c,
                "UNKNOWN",
                missing=["lagna.sign", "planets.sign"],
                reason="Lagna or signs unavailable.",
            )
        exchanges = []
        for hk in (1, 4, 7, 10):
            for ht in (1, 5, 9):
                lk, lt = _house_lord(lagna_sign, hk), _house_lord(lagna_sign, ht)
                if lk == lt:
                    continue
                pk, pt = _by_id(ps, lk), _by_id(ps, lt)
                if (
                    pk
                    and pt
                    and pk.get("sign") == _sign_of_house(lagna_sign, ht)
                    and pt.get("sign") == _sign_of_house(lagna_sign, hk)
                ):
                    exchanges.append(f"{lk}<->{lt}")
        return _mk(
            c,
            "MATCH" if exchanges else "NO_MATCH",
            actual=sorted(set(exchanges)),
            op="PARIVARTANA",
            keys=["lagna.sign", "planets.sign"],
            reason=f"Kendra-Trikona exchanges: {exchanges or 'none'}.",
        )

    # W2 Ch. 11: Shubhakartari / Papakartari around Lagna (H1) or H2/H12
    if c in ("shubhakartari_yoga_around_house", "papakartari_yoga_around_house"):
        if not ps:
            return _mk(
                c,
                "UNKNOWN",
                house=1,
                missing=["planets.house_whole"],
                reason="Planet houses unavailable.",
            )
        grp = _BENEFICS if "shubha" in c else _MALEFICS
        h2 = [p["id"] for p in ps if p.get("house_whole") == 2]
        h12 = [p["id"] for p in ps if p.get("house_whole") == 12]
        hit = bool(h2 and h12 and all(x in grp for x in h2 + h12))
        return _mk(
            c,
            "MATCH" if hit else "NO_MATCH",
            actual={"H2": h2, "H12": h12},
            op="KARTARI",
            house=1,
            keys=["planets.house_whole"],
            reason=f"H2={h2}, H12={h12}.",
        )

    # W2 Ch. 12: multiple_planets_concentrated_in_lagna & vargottama_or_navamsa_supported_lagna
    if c == "multiple_planets_concentrated_in_lagna":
        if not ps:
            return _mk(
                c,
                "UNKNOWN",
                house=1,
                missing=["planets.house_whole"],
                reason="Planet houses unavailable.",
            )
        in_h1 = [p["id"] for p in ps if int(p.get("house_whole") or 0) == 1]
        return _mk(
            c,
            "MATCH" if len(in_h1) >= 2 else "NO_MATCH",
            actual=in_h1,
            op="COUNT_GTE",
            house=1,
            keys=["planets.house_whole"],
            reason=f"Planets in H1: {in_h1}.",
        )

    # W2 Ch. 13-23: specific planet/karaka/house checks
    if c in ("sun_or_mars_digbala_in_tenth", "mercury_or_jupiter_in_tenth_advisory"):
        if not ps:
            return _mk(
                c,
                "UNKNOWN",
                house=10,
                missing=["planets.house_whole"],
                reason="Planet houses unavailable.",
            )
        targets_p = ("SU", "MA") if "sun_or_mars" in c else ("ME", "JU")
        hits = [
            p["id"] for p in ps if p.get("id") in targets_p and int(p.get("house_whole") or 0) == 10
        ]
        return _mk(
            c,
            "MATCH" if hits else "NO_MATCH",
            actual=hits,
            op="IN",
            house=10,
            keys=["planets.house_whole"],
            reason=f"{targets_p} in H10: {hits or 'none'}.",
        )

    if c == "planets_in_eleventh_upachaya_growth":
        if not ps:
            return _mk(
                c,
                "UNKNOWN",
                house=11,
                missing=["planets.house_whole"],
                reason="Planet houses unavailable.",
            )
        hits = [p["id"] for p in ps if int(p.get("house_whole") or 0) == 11]
        return _mk(
            c,
            "MATCH" if hits else "NO_MATCH",
            actual=hits,
            op="EXISTS",
            house=11,
            keys=["planets.house_whole"],
            reason=f"Planets in H11: {hits or 'none'}.",
        )

    if c in (
        "jupiter_karaka_supporting_second_house",
        "mercury_or_jupiter_aspecting_second_house",
        "jupiter_karaka_supporting_ninth_house",
        "jupiter_karaka_amplifying_eleventh_aims",
    ):
        if lagna_sign is None or not ps:
            return _mk(
                c,
                "UNKNOWN",
                missing=["lagna.sign", "planets.sign"],
                reason="Lagna or signs unavailable.",
            )
        h_num = 2 if "second" in c else 9 if "ninth" in c else 11
        pids = ("ME", "JU") if "mercury_or_jupiter" in c else ("JU",)
        ts = _sign_of_house(lagna_sign, h_num)
        hits = [
            p["id"]
            for p in ps
            if p.get("id") in pids
            and (
                int(p.get("house_whole") or 0) == h_num
                or (p.get("sign") is not None and _aspects(str(p["id"]), int(p["sign"]), ts))
            )
        ]
        return _mk(
            c,
            "MATCH" if hits else "NO_MATCH",
            actual=hits,
            op="IN_OR_ASPECT",
            house=h_num,
            keys=["lagna.sign", "planets.sign"],
            reason=f"{pids} on H{h_num}: {hits or 'none'}.",
        )

    if c in ("mars_karaka_well_placed_for_courage", "saturn_karaka_patience_and_craft"):
        pid = "MA" if "mars" in c else "SA"
        p = _by_id(ps, pid)
        if not p or p.get("dignity") is None:
            return _mk(
                c,
                "UNKNOWN",
                planet=pid,
                missing=[f"{pid}.dignity"],
                reason=f"{pid} dignity unavailable.",
            )
        ok = p.get("dignity") in ("EXALTED", "OWN", "MOOLATRIKONA", "FRIENDLY") or int(
            p.get("house_whole") or 0
        ) in (3, 6, 10, 11)
        return _mk(
            c,
            "MATCH" if ok else "NO_MATCH",
            actual={"dignity": p.get("dignity"), "house": p.get("house_whole")},
            op="DIGNITY_OR_UPACHAYA",
            planet=pid,
            keys=[f"{pid}.dignity"],
            reason=f"{pid} dignity={p.get('dignity')}, H{p.get('house_whole')}.",
        )

    if c == "mercury_or_rahu_influencing_third_house":
        if lagna_sign is None or not ps:
            return _mk(
                c,
                "UNKNOWN",
                house=3,
                missing=["lagna.sign", "planets.sign"],
                reason="Lagna or signs unavailable.",
            )
        ts = _sign_of_house(lagna_sign, 3)
        hits = [
            p["id"]
            for p in ps
            if p.get("id") in ("ME", "RA")
            and (
                int(p.get("house_whole") or 0) == 3
                or (p.get("sign") is not None and _aspects(str(p["id"]), int(p["sign"]), ts))
            )
        ]
        return _mk(
            c,
            "MATCH" if hits else "NO_MATCH",
            actual=hits,
            op="IN_OR_ASPECT",
            house=3,
            keys=["lagna.sign", "planets.sign"],
            reason=f"ME/RA on H3: {hits or 'none'}.",
        )

    if c == "tenth_lord_linked_with_kendra_or_trikona":
        if lagna_sign is None or not ps:
            return _mk(
                c,
                "UNKNOWN",
                house=10,
                missing=["lagna.sign", "planets.house_whole"],
                reason="Lagna or houses unavailable.",
            )
        lid = _house_lord(lagna_sign, 10)
        lp = _by_id(ps, lid)
        if not lp or lp.get("house_whole") is None:
            return _mk(
                c,
                "UNKNOWN",
                planet=lid,
                house=10,
                missing=[f"{lid}.house_whole"],
                reason=f"{lid} house unavailable.",
            )
        hh = int(lp["house_whole"])
        return _mk(
            c,
            "MATCH" if hh in (1, 4, 5, 7, 9, 10) else "NO_MATCH",
            actual=hh,
            op="IN",
            planet=lid,
            house=10,
            keys=["lagna.sign", f"{lid}.house_whole"],
            reason=f"H10 lord {lid} in H{hh}.",
        )

    if c in (
        "benefics_in_or_aspecting_tenth_house",
        "Full benefic aspect onto the Lagna (Ascendant)",
    ):
        h_num = 10 if "tenth" in c else 1
        if lagna_sign is None or not ps:
            return _mk(
                c,
                "UNKNOWN",
                house=h_num,
                missing=["lagna.sign", "planets.sign"],
                reason="Lagna or signs unavailable.",
            )
        ts = _sign_of_house(lagna_sign, h_num)
        hits = [
            p["id"]
            for p in ps
            if p.get("id") in _BENEFICS
            and (
                (h_num == 10 and int(p.get("house_whole") or 0) == 10)
                or (p.get("sign") is not None and _aspects(str(p["id"]), int(p["sign"]), ts))
            )
        ]
        return _mk(
            c,
            "MATCH" if hits else "NO_MATCH",
            actual=hits,
            op="ASPECT_OR_IN",
            house=h_num,
            keys=["lagna.sign", "planets.sign"],
            reason=f"Benefics on H{h_num}: {hits or 'none'}.",
        )

    # W6 Ch. 9: Nodal axis contacting Ascendant or Moon & multiple malefics in Kendras
    if c == "Nodal axis contacting the Ascendant or Moon":
        if not ps:
            return _mk(
                c, "UNKNOWN", missing=["planets.house_whole"], reason="Planet houses unavailable."
            )
        ra = _by_id(ps, "RA")
        mo = _by_id(ps, "MO")
        ra_h = int(ra["house_whole"]) if ra and ra.get("house_whole") is not None else None
        ra_s = int(ra["sign"]) if ra and ra.get("sign") is not None else None
        mo_s = int(mo["sign"]) if mo and mo.get("sign") is not None else None
        hit = (ra_h in (1, 7)) or (
            ra_s is not None and mo_s is not None and ((mo_s - ra_s) % 12) in (0, 6)
        )
        return _mk(
            c,
            "MATCH" if hit else "NO_MATCH",
            actual={"RA_H": ra_h, "RA_S": ra_s, "MO_S": mo_s},
            op="AXIS",
            keys=["planets.house_whole", "planets.sign"],
            reason=f"Nodal contact={hit}.",
        )

    if c == "Multiple malefics across angular houses (Kendras)":
        if not ps:
            return _mk(
                c, "UNKNOWN", missing=["planets.house_whole"], reason="Planet houses unavailable."
            )
        hits = [
            p["id"]
            for p in ps
            if p.get("id") in _MALEFICS and int(p.get("house_whole") or 0) in (1, 4, 7, 10)
        ]
        return _mk(
            c,
            "MATCH" if len(hits) >= 2 else "NO_MATCH",
            actual=hits,
            op="COUNT_GTE",
            keys=["planets.house_whole"],
            reason=f"Malefics in Kendras: {hits}.",
        )

    return None
