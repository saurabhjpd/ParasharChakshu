"""Canonical classification, domain mapping, and false-positive-free evaluator for BPHS Waves."""

from __future__ import annotations

import re
from typing import Any

from parashar.contracts.panchang import SIGN_LORD
from parashar.knowledge.bphs_outcomes import BPHS_EXPLICIT_OUTCOMES
from parashar.knowledge.bphs_v4_predicates import eval_v4_priority_predicate

_PLANET_NAME_TO_ID = {
    "sun": "SU",
    "moon": "MO",
    "mars": "MA",
    "mercury": "ME",
    "jupiter": "JU",
    "venus": "VE",
    "saturn": "SA",
    "rahu": "RA",
    "ketu": "KE",
}

_ORDINAL_TO_HOUSE = {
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

_BHAVA_CHAPTER_TO_DOMAINS: dict[int, tuple[str, ...]] = {
    12: ("health", "public_status"),
    13: ("finance", "family"),
    14: ("relationships",),
    15: ("property", "family", "education"),
    16: ("children", "education"),
    17: ("health", "legal_disputes"),
    18: ("marriage", "business", "relationships"),
    19: ("longevity_risk",),
    20: ("foreign_travel", "spiritual_growth"),
    21: ("career", "public_status"),
    22: ("finance",),
    23: ("foreign_travel", "spiritual_growth"),
}

_RAW_DOMAIN_TO_15: dict[str, tuple[str, ...]] = {
    "finance": ("finance",),
    "career": ("career", "public_status"),
    "education": ("education",),
    "relationships": ("relationships", "marriage"),
    "spiritual": ("spiritual_growth",),
    "pravrajya": ("spiritual_growth",),
    "upapada": ("marriage", "relationships"),
    "mahapurusha_yogas": ("career", "public_status"),
    "early_sensitivity": ("health",),
    "physical_characteristics": ("health",),
    "shapa": ("children", "family"),
}

_CALCULATION_DOMAINS = frozenset(
    {
        "varga",
        "shadbala",
        "bhava_bala",
        "ashtakavarga",
        "bav",
        "sav",
        "trikona_shodhana",
        "ekadhipatya_shodhana",
        "pinda_sadhana",
        "special_lagnas",
        "upagrahas",
        "rectification",
        "nashta_jataka",
        "sudarshana_chakra",
        "rashmi",
        "rashi_drishti",
    }
)

_DEFINITION_DOMAINS = frozenset({"foundations", "graha_nature", "rashi", "drekkana_descriptions"})
_MODIFIER_DOMAINS = frozenset({"avastha", "argala", "karakamsa", "arudha", "chara_karaka"})

_AD_RE = re.compile(r"^ad_([a-z]+)_([a-z]+)$")
_MD_RE = re.compile(r"^mahadasha_([a-z]+)_\d+_years$")

_NATURAL_BENEFICS = frozenset({"JU", "VE", "MO", "ME"})
_NATURAL_MALEFICS = frozenset({"SA", "MA", "SU", "RA", "KE"})

_NON_EVENT_PRINCIPLES = frozenset(
    {
        "vimshottari_nakshatra_120_year_cycle",
        "vimshottari_birth_balance_by_moon_degree",
        "vimshottari_activates_natal_promise",
        "vimshottari_dignity_and_functional_role",
        "vimshottari_lagna_moon_and_transit_context",
        "house_lord_strong_and_well_placed",
        "natural_benefics_occupying_or_aspecting_house",
        "natural_malefics_in_house_without_benefic_relief",
        "karaka_alignment_with_house_and_lord",
    }
)


def _aspects_sign(planet_id: str, from_sign: int, to_sign: int) -> bool:
    dist = ((to_sign - from_sign) % 12) + 1
    if dist == 7:
        return True
    if planet_id == "MA" and dist in (4, 8):
        return True
    if planet_id == "JU" and dist in (5, 9):
        return True
    return planet_id == "SA" and dist in (3, 10)


def _house_lord(lagna_sign: int, house: int) -> str:
    sign = ((lagna_sign - 1 + house - 1) % 12) + 1
    return SIGN_LORD[sign - 1]


def classify_bphs_rule(rule: dict[str, Any]) -> dict[str, Any]:
    """Classify a BPHS wave rule into canonical type, 15-domain mapping, and honest polarity."""
    raw_dom = str(rule.get("domain") or "").strip().lower()
    ch = int(rule.get("chapter") or 0)
    cond = str(rule.get("condition") or "").strip()
    cl = cond.lower()

    if raw_dom == "policy_excluded":
        rule_class = "EXCEPTION"
    elif raw_dom == "upaya":
        rule_class = "REMEDIAL"
    elif "cancellation" in cl or "tempered_by" in cl or raw_dom == "protective_factors":
        rule_class = "CANCELLATION"
    elif raw_dom in _CALCULATION_DOMAINS or "calculation" in cl or "formula" in cl:
        rule_class = "CALCULATION"
    elif (
        raw_dom in _DEFINITION_DOMAINS
        or cl.startswith("overview of ")
        or cond in _NON_EVENT_PRINCIPLES
    ):
        rule_class = "DEFINITION"
    elif raw_dom in ("dasha", "sudarshana_dasha", "ashtakavarga_phala"):
        rule_class = "TIMING"
    elif raw_dom in _MODIFIER_DOMAINS:
        rule_class = "MODIFIER"
    elif any(
        k in cl
        for k in (
            "_lord_",
            "benefic_occupying",
            "benefics_in_",
            "malefics_in_",
            "lagna",
            "mutual aspect",
            "owns both a kendra",
        )
    ):
        rule_class = "CONDITION"
    elif raw_dom in _RAW_DOMAIN_TO_15 or raw_dom in ("bhava", "bhavesh", "yoga", "stri_jataka"):
        rule_class = "PREDICTIVE_OUTCOME"
    else:
        rule_class = "REFERENCE_ONLY"

    rid = str(rule.get("id") or "").strip()
    explicit_outcomes = BPHS_EXPLICIT_OUTCOMES.get(rid, ())
    if explicit_outcomes:
        mapped_domains: tuple[str, ...] = tuple(
            dict.fromkeys(o["domain"] for o in explicit_outcomes)
        )
        dirs = {
            o["direction"] for o in explicit_outcomes if o["direction"] in ("SUPPORT", "CAUTION")
        }
        direction = "MIXED" if len(dirs) > 1 else next(iter(dirs), "NEUTRAL")
    else:
        if rule_class in ("CALCULATION", "DEFINITION", "REMEDIAL", "EXCEPTION", "REFERENCE_ONLY"):
            mapped_domains = ()
        elif raw_dom in _RAW_DOMAIN_TO_15:
            mapped_domains = _RAW_DOMAIN_TO_15[raw_dom]
        elif raw_dom in ("bhava", "bhavesh") and ch in _BHAVA_CHAPTER_TO_DOMAINS:
            mapped_domains = _BHAVA_CHAPTER_TO_DOMAINS[ch]
        else:
            mapped_domains = ()
        explicit_dir = str(rule.get("polarity") or rule.get("direction") or "").strip().upper()
        direction = explicit_dir if explicit_dir in ("SUPPORT", "CAUTION", "MIXED") else "NEUTRAL"

    return {
        "rule_class": rule_class,
        "mapped_domains": mapped_domains,
        "direction": direction,
        "outcomes": list(explicit_outcomes),
        "descriptive_eligible": bool(explicit_outcomes)
        and direction in ("SUPPORT", "CAUTION", "MIXED"),
        "scoring_eligible": False,  # 0/819 SME+verse verified
    }


def evaluate_bphs_wave_trace(
    rule: dict[str, Any],
    facts: dict[str, Any],
    planets: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Evaluate a BPHS wave rule and return full condition trace without false positives."""
    cond = rule.get("condition")
    if not isinstance(cond, str) or not cond.strip():
        return {
            "expected_condition": "",
            "actual_value": None,
            "operator": "NONE",
            "reference_planet": None,
            "reference_house": None,
            "reference_chart": "D1",
            "result": "INVALID",
            "missing_facts": [],
            "reason": "Missing or non-string condition.",
            "matched_keys": [],
        }

    c = cond.strip()
    cl = c.lower()
    lagna_sign = facts.get("lagna.sign")

    def _res(
        result: str,
        *,
        actual: Any = None,
        op: str = "EQ",
        planet: str | None = None,
        house: int | None = None,
        chart: str = "D1",
        missing: list[str] | None = None,
        reason: str = "",
        keys: list[str] | None = None,
    ) -> dict[str, Any]:
        return {
            "expected_condition": c,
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

    # Explicit non-event definitions/principles must NEVER return MATCH just because data exists
    if c in _NON_EVENT_PRINCIPLES or cl.startswith("overview of "):
        return _res(
            "NOT_APPLICABLE",
            op="PRINCIPLE",
            reason="General methodological principle or definition; does not independently trigger an event prediction.",
        )

    # 1. Wave 5 Ch. 47: 9 Mahadasha rules
    m_md = _MD_RE.match(cl)
    if m_md:
        pid = _PLANET_NAME_TO_ID.get(m_md.group(1))
        if pid:
            md = facts.get("dasha.vimshottari.md")
            if md is None:
                return _res(
                    "UNKNOWN",
                    planet=pid,
                    missing=["dasha.vimshottari.md"],
                    reason="Active Mahadasha unavailable.",
                    keys=["dasha.vimshottari.md"],
                )
            return _res(
                "MATCH" if md == pid else "NO_MATCH",
                actual=md,
                planet=pid,
                reason=f"Active MD is {md} (expected {pid}).",
                keys=["dasha.vimshottari.md"],
            )

    # 2. Wave 5 Ch. 51-59: 81 Antardasha rules
    m_ad = _AD_RE.match(cl)
    if m_ad:
        md_id = _PLANET_NAME_TO_ID.get(m_ad.group(1))
        ad_id = _PLANET_NAME_TO_ID.get(m_ad.group(2))
        if md_id and ad_id:
            md = facts.get("dasha.vimshottari.md")
            ad = facts.get("dasha.vimshottari.ad")
            if md is None or ad is None:
                return _res(
                    "UNKNOWN",
                    planet=ad_id,
                    missing=["dasha.vimshottari.md", "dasha.vimshottari.ad"],
                    reason="Active MD/AD unavailable.",
                    keys=["dasha.vimshottari.md", "dasha.vimshottari.ad"],
                )
            hit = md == md_id and ad == ad_id
            partial = (md == md_id) != (ad == ad_id)
            return _res(
                "MATCH" if hit else "PARTIAL" if partial else "NO_MATCH",
                actual=f"{md}/{ad}",
                planet=ad_id,
                reason=f"Active MD/AD is {md}/{ad} (expected {md_id}/{ad_id}).",
                keys=["dasha.vimshottari.md", "dasha.vimshottari.ad"],
            )

    # 3. Wave 4 Ch. 34: All 12 Lagna checks
    _lagna_names = (
        ("aries lagna", 1),
        ("taurus lagna", 2),
        ("gemini lagna", 3),
        ("cancer lagna", 4),
        ("leo lagna", 5),
        ("virgo lagna", 6),
        ("libra lagna", 7),
        ("scorpio lagna", 8),
        ("sagittarius lagna", 9),
        ("capricorn lagna", 10),
        ("aquarius lagna", 11),
        ("pisces lagna", 12),
    )
    for lname, lsign in _lagna_names:
        if lname in cl:
            if lagna_sign is None:
                return _res(
                    "UNKNOWN",
                    house=1,
                    missing=["lagna.sign"],
                    reason="Lagna sign unavailable.",
                    keys=["lagna.sign"],
                )
            return _res(
                "MATCH" if int(lagna_sign) == lsign else "NO_MATCH",
                actual=int(lagna_sign),
                house=1,
                reason=f"Lagna sign is {lagna_sign} (expected {lsign}).",
                keys=["lagna.sign"],
            )

    # Wave 3 Ch. 26: Mutual aspect & own-house aspect
    if "mutual aspect (paraspara drishti)" in cl:
        if not planets:
            return _res(
                "UNKNOWN",
                op="ASPECT",
                missing=["planets.sign"],
                reason="Planet signs unavailable.",
                keys=["planets.sign"],
            )
        bodies = [p for p in planets if p.get("id") not in ("RA", "KE") and p.get("sign")]
        pairs = [
            f"{a['id']}-{b['id']}"
            for i, a in enumerate(bodies)
            for b in bodies[i + 1 :]
            if _aspects_sign(str(a["id"]), int(a["sign"]), int(b["sign"]))
            and _aspects_sign(str(b["id"]), int(b["sign"]), int(a["sign"]))
        ]
        return _res(
            "MATCH" if pairs else "NO_MATCH",
            actual=pairs,
            op="MUTUAL_ASPECT",
            reason=f"Mutual aspects: {pairs or 'none'}.",
            keys=["planets.sign"],
        )

    if "house lord casting an aspect onto its own house" in cl:
        if lagna_sign is None or not planets:
            return _res(
                "UNKNOWN",
                op="ASPECT",
                missing=["lagna.sign", "planets.sign"],
                reason="Lagna or planet signs unavailable.",
                keys=["lagna.sign", "planets.sign"],
            )
        hits = [
            f"{p['id']}->H{h}"
            for p in planets
            for h in (p.get("lordships") or ())
            if p.get("id") not in ("RA", "KE")
            and p.get("sign") is not None
            and _aspects_sign(
                str(p["id"]), int(p["sign"]), ((int(lagna_sign) - 1 + h - 1) % 12) + 1
            )
        ]
        return _res(
            "MATCH" if hits else "NO_MATCH",
            actual=hits,
            op="ASPECT_OWN_HOUSE",
            reason=f"Lords aspecting own house: {hits or 'none'}.",
            keys=["lagna.sign", "planets.sign"],
        )

    if "owns both a kendra" in cl and "trikona" in cl:
        if not planets:
            return _res(
                "UNKNOWN",
                op="YOGAKARAKA",
                missing=["planets.lordships"],
                reason="Lordships unavailable.",
                keys=["planets.lordships"],
            )
        yks = [
            p["id"]
            for p in planets
            if p.get("id") not in ("RA", "KE")
            and any(h in (4, 7, 10) for h in (p.get("lordships") or ()))
            and any(h in (5, 9) for h in (p.get("lordships") or ()))
        ]
        return _res(
            "MATCH" if yks else "NO_MATCH",
            actual=yks,
            op="YOGAKARAKA",
            reason=f"Yogakaraka planets: {yks or 'none'}.",
            keys=["planets.lordships"],
        )

    # 5. Wave 2 Ch. 12-23: Specific house lord & occupancy/aspect checks
    for ord_name, h_num in _ORDINAL_TO_HOUSE.items():
        if f"{ord_name}_lord_strong" in cl or f"{ord_name}_lord_well_placed" in cl:
            if lagna_sign is None or not planets:
                return _res(
                    "UNKNOWN",
                    house=h_num,
                    missing=["lagna.sign", "planets.dignity"],
                    reason="Lagna or planet dignity unavailable.",
                    keys=["lagna.sign", "planets.dignity"],
                )
            lord_id = _house_lord(int(lagna_sign), h_num)
            lp = next((p for p in planets if p.get("id") == lord_id), None)
            if not lp or lp.get("dignity") is None:
                return _res(
                    "UNKNOWN",
                    planet=lord_id,
                    house=h_num,
                    missing=[f"{lord_id}.dignity"],
                    reason="Lord dignity unavailable.",
                    keys=["lagna.sign", f"{lord_id}.dignity"],
                )
            ok = lp.get("dignity") in ("EXALTED", "OWN", "MOOLATRIKONA") or int(
                lp.get("house_whole") or 0
            ) in (1, 4, 5, 7, 9, 10, 11)
            return _res(
                "MATCH" if ok else "NO_MATCH",
                actual={"dignity": lp.get("dignity"), "house": lp.get("house_whole")},
                planet=lord_id,
                house=h_num,
                reason=f"H{h_num} lord {lord_id} dignity={lp.get('dignity')}, house={lp.get('house_whole')}.",
                keys=["lagna.sign", f"{lord_id}.dignity"],
            )

        if f"{ord_name}_lord_in_dusthana" in cl:
            if lagna_sign is None or not planets:
                return _res(
                    "UNKNOWN",
                    house=h_num,
                    missing=["lagna.sign", "planets.house_whole"],
                    reason="Lagna or houses unavailable.",
                    keys=["lagna.sign", "planets.house_whole"],
                )
            lord_id = _house_lord(int(lagna_sign), h_num)
            lp = next((p for p in planets if p.get("id") == lord_id), None)
            if not lp or lp.get("house_whole") is None:
                return _res(
                    "UNKNOWN",
                    planet=lord_id,
                    house=h_num,
                    missing=[f"{lord_id}.house_whole"],
                    reason="Lord house unavailable.",
                    keys=["planets.house_whole"],
                )
            hh = int(lp["house_whole"])
            return _res(
                "MATCH" if hh in (6, 8, 12) else "NO_MATCH",
                actual=hh,
                op="IN",
                planet=lord_id,
                house=h_num,
                reason=f"H{h_num} lord {lord_id} in house {hh}.",
                keys=["lagna.sign", f"{lord_id}.house_whole"],
            )

        if f"{ord_name}_lord_in_twelfth_house" in cl:
            if lagna_sign is None or not planets:
                return _res(
                    "UNKNOWN",
                    house=h_num,
                    missing=["lagna.sign", "planets.house_whole"],
                    reason="Lagna or houses unavailable.",
                    keys=["lagna.sign", "planets.house_whole"],
                )
            lord_id = _house_lord(int(lagna_sign), h_num)
            lp = next((p for p in planets if p.get("id") == lord_id), None)
            if not lp or lp.get("house_whole") is None:
                return _res(
                    "UNKNOWN",
                    planet=lord_id,
                    house=h_num,
                    missing=[f"{lord_id}.house_whole"],
                    reason="Lord house unavailable.",
                    keys=["planets.house_whole"],
                )
            hh = int(lp["house_whole"])
            return _res(
                "MATCH" if hh == 12 else "NO_MATCH",
                actual=hh,
                planet=lord_id,
                house=h_num,
                reason=f"H{h_num} lord {lord_id} in house {hh}.",
                keys=["lagna.sign", f"{lord_id}.house_whole"],
            )

        if (
            f"benefic_occupying_or_aspecting_{ord_name}" in cl
            or f"benefics_in_{ord_name}_house" in cl
        ):
            if lagna_sign is None or not planets:
                return _res(
                    "UNKNOWN",
                    house=h_num,
                    missing=["lagna.sign", "planets.house_whole"],
                    reason="Lagna or houses unavailable.",
                    keys=["lagna.sign", "planets.house_whole"],
                )
            target_sign = ((int(lagna_sign) - 1 + h_num - 1) % 12) + 1
            hits = [
                p["id"]
                for p in planets
                if p.get("id") in _NATURAL_BENEFICS
                and (
                    int(p.get("house_whole") or 0) == h_num
                    or (
                        p.get("sign") is not None
                        and _aspects_sign(str(p["id"]), int(p["sign"]), target_sign)
                    )
                )
            ]
            return _res(
                "MATCH" if hits else "NO_MATCH",
                actual=hits,
                op="OCCUPY_OR_ASPECT",
                house=h_num,
                reason=f"Benefics on H{h_num}: {hits or 'none'}.",
                keys=["lagna.sign", "planets.house_whole"],
            )

        if f"malefics_in_{ord_name}_house" in cl:
            if not planets:
                return _res(
                    "UNKNOWN",
                    house=h_num,
                    missing=["planets.house_whole"],
                    reason="Planet houses unavailable.",
                    keys=["planets.house_whole"],
                )
            hits = [
                p["id"]
                for p in planets
                if p.get("id") in _NATURAL_MALEFICS and int(p.get("house_whole") or 0) == h_num
            ]
            return _res(
                "MATCH" if hits else "NO_MATCH",
                actual=hits,
                op="IN",
                house=h_num,
                reason=f"Malefics in H{h_num}: {hits or 'none'}.",
                keys=["planets.house_whole"],
            )

    if c == "jupiter_or_ketu_in_twelfth_house":
        if lagna_sign is None or not planets:
            return _res(
                "UNKNOWN",
                house=12,
                missing=["lagna.sign", "planets.house_whole"],
                reason="Lagna or planet positions unavailable.",
                keys=["lagna.sign", "planets.house_whole"],
            )
        h12_sign = ((int(lagna_sign) - 1 + 11) % 12) + 1
        hits = [
            p["id"]
            for p in planets
            if p.get("id") in ("JU", "KE")
            and (
                int(p.get("house_whole") or 0) == 12
                or (
                    p.get("id") == "JU"
                    and p.get("sign") is not None
                    and _aspects_sign("JU", int(p["sign"]), h12_sign)
                )
            )
        ]
        return _res(
            "MATCH" if hits else "NO_MATCH",
            actual=hits,
            op="IN_OR_ASPECT",
            house=12,
            reason=f"Jupiter/Ketu influencing H12: {hits or 'none'}.",
            keys=["lagna.sign", "planets.house_whole"],
        )

    if c == "lagna_lord_combust_or_debilitated_without_cancellation":
        if lagna_sign is None or not planets:
            return _res(
                "UNKNOWN",
                house=1,
                missing=["lagna.sign", "planets.dignity"],
                reason="Lagna or dignity unavailable.",
                keys=["lagna.sign", "planets.dignity"],
            )
        lord_id = _house_lord(int(lagna_sign), 1)
        lp = next((p for p in planets if p.get("id") == lord_id), None)
        if not lp:
            return _res(
                "UNKNOWN",
                planet=lord_id,
                house=1,
                missing=[f"{lord_id}.dignity"],
                reason="Lagna lord unavailable.",
                keys=["planets.dignity"],
            )
        hit = bool(
            lp.get("combust")
            or (lp.get("dignity") == "DEBILITATED" and not lp.get("neecha_bhanga"))
        )
        return _res(
            "MATCH" if hit else "NO_MATCH",
            actual={
                "combust": lp.get("combust"),
                "dignity": lp.get("dignity"),
                "neecha_bhanga": lp.get("neecha_bhanga"),
            },
            planet=lord_id,
            house=1,
            reason=f"Lagna lord {lord_id} uncancelled affliction={hit}.",
            keys=["lagna.sign", f"{lord_id}.dignity"],
        )

    if c == "sun_as_karaka_well_dignified":
        if not planets:
            return _res(
                "UNKNOWN",
                planet="SU",
                missing=["SU.dignity"],
                reason="Sun dignity unavailable.",
                keys=["SU.dignity"],
            )
        su = next((p for p in planets if p.get("id") == "SU"), None)
        if not su or su.get("dignity") is None:
            return _res(
                "UNKNOWN",
                planet="SU",
                missing=["SU.dignity"],
                reason="Sun dignity unavailable.",
                keys=["SU.dignity"],
            )
        ok = su.get("dignity") in ("EXALTED", "OWN", "MOOLATRIKONA", "FRIENDLY")
        return _res(
            "MATCH" if ok else "NO_MATCH",
            actual=su.get("dignity"),
            planet="SU",
            reason=f"Sun dignity={su.get('dignity')}.",
            keys=["SU.dignity"],
        )

    v4_hit = eval_v4_priority_predicate(rule, facts, planets)
    if v4_hit is not None:
        return v4_hit

    return _res(
        "PROSE_ONLY",
        op="PROSE",
        reason="Descriptive/unencoded classical text; requires structured condition encoding.",
    )


def eval_bphs_wave_condition(
    rule: dict[str, Any],
    facts: dict[str, Any],
    planets: list[dict[str, Any]] | None = None,
) -> tuple[str, list[str]]:
    """Backward-compatible wrapper returning ``(status, matched_keys)``."""
    tr = evaluate_bphs_wave_trace(rule, facts, planets)
    return str(tr["result"]), list(tr["matched_keys"])
