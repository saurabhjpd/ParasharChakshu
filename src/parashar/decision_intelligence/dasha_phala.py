"""Period-first, bilingual evidence. This interpretation layer never changes domain scores."""

from datetime import datetime, timedelta
from math import ceil
from typing import Any

from parashar.astrocore.annual_timing import offset
from parashar.astrocore.dasha import SECONDS_PER_DAY, running_at
from parashar.astrocore.evidence import (
    NATURAL_BENEFICS,
    NATURAL_MALEFICS,
    parashari_aspect_strength,
)
from parashar.astrocore.kundali import Kundali
from parashar.astrocore.markers import DEBILITATED, EXALTED
from parashar.astrocore.strength import REQUIRED_SHADBALA_RUPAS, functional_nature
from parashar.astrocore.vargas import navamsa_sign
from parashar.contracts.dignity import NATURAL_ENEMIES, OWN_SIGNS
from parashar.contracts.panchang import SIGN_LORD, whole_sign_lordships
from parashar.contracts.zodiac import PLANETS, SIGNS
from parashar.knowledge.corpus import DEFAULT_REGISTRY, SCHOOL_PRECEDENCE, load_timing_corpus
from parashar.knowledge.dasha_phala import (
    PASSAGES,
    SOURCE,
    dasha_lagna_scenario,
    pair_index,
    pratyantar_passages,
)
from parashar.knowledge.engine import Fact, evaluate

Check = tuple[str, str, bool | None, Any]


def _sign_distance(from_sign: int, to_sign: int) -> int:
    return ((to_sign - from_sign) % 12) + 1


def _checks(
    ad: str,
    planets: list[dict[str, Any]],
    *,
    md: str | None = None,
) -> dict[str, Check]:
    p = next((x for x in planets if x["id"] == ad), None)
    if p is None:
        return {}
    sign = int(p["sign"]) if p.get("sign") is not None else None
    house = int(p["house_whole"]) if p.get("house_whole") is not None else None
    lon = float(p["longitude"]) if p.get("longitude") is not None else None
    d9 = navamsa_sign(lon) if lon is not None else None
    lord = SIGN_LORD[sign - 1] if sign is not None else None
    dignity = p.get("dignity")
    lordships = [int(h) for h in (p.get("lordships") or ())]
    has_lordships = "lordships" in p and p.get("lordships") is not None

    exalted_sign = EXALTED.get(ad)
    debilitated_sign = DEBILITATED.get(ad)
    own_signs = OWN_SIGNS.get(ad, ())

    checks: dict[str, Check] = {
        "own": (
            "Own sign",
            "स्वराशि",
            (sign in own_signs) if (sign is not None and own_signs) else None,
            sign,
        ),
        "exalted": (
            "Exalted",
            "उच्च राशि",
            (sign == exalted_sign) if (sign is not None and exalted_sign is not None) else None,
            sign,
        ),
        "debilitated": (
            "Debilitated",
            "नीच राशि",
            (sign == debilitated_sign)
            if (sign is not None and debilitated_sign is not None)
            else None,
            sign,
        ),
        "kendra": (
            "Angular house",
            "केन्द्र",
            (house in (1, 4, 7, 10)) if house is not None else None,
            house,
        ),
        "trikona": (
            "Trine",
            "त्रिकोण",
            (house in (1, 5, 9)) if house is not None else None,
            house,
        ),
        "upachaya": (
            "Growth house (3/6/10/11)",
            "उपचय भाव (३/६/१०/११)",
            (house in (3, 6, 10, 11)) if house is not None else None,
            house,
        ),
        "dusthana": (
            "Difficult house (6/8/12)",
            "त्रिक भाव (६/८/१२)",
            (house in (6, 8, 12)) if house is not None else None,
            house,
        ),
        "own_d9": (
            "Own sign in D9",
            "स्वांश (नवांश)",
            (d9 in own_signs) if (d9 is not None and own_signs) else None,
            d9,
        ),
        "exalted_d9": (
            "Exalted in D9",
            "उच्चांश (नवांश)",
            (d9 == exalted_sign) if (d9 is not None and exalted_sign is not None) else None,
            d9,
        ),
        "vargottama": (
            "Vargottama (D1=D9)",
            "वर्गोत्तम (D1=D9)",
            (sign == d9) if (sign is not None and d9 is not None) else None,
            (sign, d9),
        ),
        "moolatrikona": (
            "Moolatrikona",
            "मूलत्रिकोण",
            (dignity == "MOOLATRIKONA") if dignity is not None else None,
            dignity,
        ),
        "combust": (
            "Combust",
            "अस्त",
            bool(p["combust"]) if p.get("combust") is not None else None,
            p.get("combust"),
        ),
        "retrograde": (
            "Retrograde",
            "वक्री",
            bool(p["retrograde"]) if p.get("retrograde") is not None else None,
            p.get("retrograde"),
        ),
        "enemy_sign": (
            "Natural enemy’s sign",
            "नैसर्गिक शत्रु की राशि",
            (lord in NATURAL_ENEMIES.get(ad, ()))
            if (lord is not None and ad in NATURAL_ENEMIES)
            else None,
            lord,
        ),
        "kendra_lord": (
            "Kendra lord",
            "केन्द्रेश",
            any(h in (1, 4, 7, 10) for h in lordships) if has_lordships else None,
            lordships or None,
        ),
        "trikona_lord": (
            "Trikona lord",
            "त्रिकोणेश",
            any(h in (1, 5, 9) for h in lordships) if has_lordships else None,
            lordships or None,
        ),
        "dusthana_lord": (
            "Dusthana lord (6/8/12)",
            "त्रिक भावेश (६/८/१२)",
            any(h in (6, 8, 12) for h in lordships) if has_lordships else None,
            lordships or None,
        ),
        "maraka_lord": (
            "Maraka lord (2/7)",
            "मारक भावेश (२/७)",
            any(h in (2, 7) for h in lordships) if has_lordships else None,
            lordships or None,
        ),
        "yogakaraka": (
            "Yogakaraka lordship",
            "योगकारक भाव स्वामित्व",
            (
                bool(p["yogakaraka"])
                if p.get("yogakaraka") is not None
                else (
                    (
                        any(h in (4, 7, 10) for h in lordships)
                        and any(h in (5, 9) for h in lordships)
                    )
                    if (has_lordships and ad not in ("RA", "KE"))
                    else None
                )
            ),
            p.get("yogakaraka") if p.get("yogakaraka") is not None else (lordships or None),
        ),
        "shadbala_strong": (
            "Shadbala above required strength",
            "षड्बल पर्याप्त",
            float(p["shadbala_rupas"]) >= REQUIRED_SHADBALA_RUPAS[ad]
            if p.get("shadbala_rupas") is not None and ad in REQUIRED_SHADBALA_RUPAS
            else None,
            p.get("shadbala_rupas"),
        ),
        "ashtakavarga_strong": (
            "Ashtakavarga BAV >= 4",
            "अष्टकवर्ग बिंदु >= ४",
            (int(p["bav"]) >= 4) if p.get("bav") is not None else None,
            p.get("bav"),
        ),
        "parivartana": (
            "Sign exchange (Parivartana)",
            "राशि परिवर्तन योग",
            bool(p["parivartana"]) if p.get("parivartana") is not None else None,
            p.get("parivartana"),
        ),
        "neecha_bhanga": (
            "Neecha Bhanga cancellation",
            "नीचभंग योग",
            bool(p["neecha_bhanga"]) if p.get("neecha_bhanga") is not None else None,
            p.get("neecha_bhanga"),
        ),
    }

    # Rahu book-specific condition keys (preserved exactly for JDF-RA-RA-01..06)
    checks.update(
        {
            "listed_sign": (
                "Cancer, Taurus, Virgo, Scorpio or Sagittarius",
                "कर्क, वृष, कन्या, वृश्चिक या धनु",
                (sign in (4, 2, 6, 8, 9)) if sign is not None else None,
                sign,
            ),
            "growth_house": (
                "House 3, 6, 10 or 11",
                "भाव ३, ६, १० या ११",
                (house in (3, 6, 10, 11)) if house is not None else None,
                house,
            ),
            "node_exalted": ("Rahu exalted", "उच्च राहु", None, None),
            "difficult_house": (
                "House 6, 8 or 12",
                "भाव ६, ८ या १२",
                (house in (6, 8, 12)) if house is not None else None,
                house,
            ),
            "node_debilitated": ("Rahu debilitated", "नीच राहु", None, None),
            "second_house": (
                "Second house",
                "द्वितीय भाव",
                (house == 2) if house is not None else None,
                house,
            ),
        }
    )

    for kind, ids, en, hi in (
        ("benefic", NATURAL_BENEFICS, "Benefic", "शुभ"),
        ("malefic", NATURAL_MALEFICS, "Malefic", "पाप"),
    ):
        bodies = [x for x in planets if x["id"] in ids and x["id"] not in ("RA", "KE")]
        if sign is not None and any(x.get("sign") is not None for x in bodies):
            joined = sorted(x["id"] for x in bodies if x.get("sign") == sign and x["id"] != ad)
            aspect = sorted(
                x["id"]
                for x in bodies
                if x.get("sign") is not None
                and x["id"] != ad
                and parashari_aspect_strength(x["id"], int(x["sign"]), sign) == 1
            )
            checks[kind + "_join"] = (
                en + " conjunction",
                hi + " ग्रह की युति",
                bool(joined),
                joined,
            )
            checks[kind + "_aspect"] = (
                en + " full aspect",
                hi + " ग्रह की पूर्ण दृष्टि",
                bool(aspect),
                aspect,
            )
        else:
            checks[kind + "_join"] = (en + " conjunction", hi + " ग्रह की युति", None, None)
            checks[kind + "_aspect"] = (en + " full aspect", hi + " ग्रह की पूर्ण दृष्टि", None, None)

    # Dashanath Sambandha (MD-AD axis distance)
    md_p = next((x for x in planets if x["id"] == md), None) if md else None
    if md_p is not None and md_p.get("sign") is not None and sign is not None:
        dist = _sign_distance(int(md_p["sign"]), sign)
        checks["dashanath_friendly"] = (
            "Supportive MD-AD axis (1/1, 3/11, 4/10, 5/9, 7/7)",
            "दशानाथ-अन्तर्दशानाथ शुभ स्थिति (१/१, ३/११, ४/१०, ५/९, ७/७)",
            dist in (1, 3, 4, 5, 7, 9, 10, 11),
            dist,
        )
        checks["dashanath_6_8"] = (
            "Shadashtaka MD-AD axis (6/8)",
            "षडाष्टक दशानाथ संबंध (६/८)",
            dist in (6, 8),
            dist,
        )
        checks["dashanath_2_12"] = (
            "Dwirdwadasha MD-AD axis (2/12)",
            "द्विर्द्वादश दशानाथ संबंध (२/१२)",
            dist in (2, 12),
            dist,
        )
    else:
        checks["dashanath_friendly"] = (
            "Supportive MD-AD axis (1/1, 3/11, 4/10, 5/9, 7/7)",
            "दशानाथ-अन्तर्दशानाथ शुभ स्थिति",
            None,
            None,
        )
        checks["dashanath_6_8"] = ("Shadashtaka MD-AD axis (6/8)", "षडाष्टक संबंध (६/८)", None, None)
        checks["dashanath_2_12"] = (
            "Dwirdwadasha MD-AD axis (2/12)",
            "द्विर्द्वादश संबंध (२/१२)",
            None,
            None,
        )
    return checks


def _evaluate_passage_list(
    groups: tuple[Any, ...], checks: dict[str, Check]
) -> tuple[list[dict[str, Any]], dict[str, dict[str, list[str]]], list[str], str]:
    evidence: list[dict[str, Any]] = []
    topics: dict[str, dict[str, list[str]]] = {}
    for rule in groups:
        conditions = []
        for key in rule.any_of:
            if key in checks:
                en, hi, matched, value = checks[key]
            else:
                en, hi, matched, value = (key, key, None, None)
            conditions.append({"key": key, "en": en, "hi": hi, "matched": matched, "value": value})
        hit = any(c["matched"] is True for c in conditions)
        pending = any(c["matched"] is None for c in conditions)
        evidence.append(
            {
                "id": rule.id,
                "event_keys": list(rule.event_keys),
                "logic": "ANY",
                "source_type": getattr(rule, "source_type", "BOOK_PASSAGE_UNVERIFIED"),
                "conditions": conditions,
                "status": "MATCH" if hit else "UNKNOWN" if pending else "NO_MATCH",
                "direction": rule.direction,
                "topics": rule.topics,
                "reading": {"en": rule.en, "hi": rule.hi} if hit else None,
            }
        )
        if hit:
            for topic in rule.topics:
                topics.setdefault(topic, {"SUPPORT": [], "CAUTION": []})[rule.direction].append(
                    rule.id
                )
    conflicts = sorted(t for t, d in topics.items() if d["SUPPORT"] and d["CAUTION"])
    signs = {r["direction"] for r in evidence if r["status"] == "MATCH"}
    balance = "MIXED" if len(signs) > 1 else next(iter(signs), "INSUFFICIENT")
    return evidence, topics, conflicts, balance


def judgement_planets(k: Kundali, pred: dict[str, Any]) -> list[dict[str, Any]]:
    """Join calculated natal facts without mutating the shared Kundali."""
    planets = []
    lagna_sign = int(k.lagna["sign"])
    owners = whole_sign_lordships(lagna_sign)
    roles = functional_nature(lagna_sign)
    active = pred.get("dasha_convergence", {}).get("vimshottari", ())
    timing: dict[str, Any] = {}
    if active and active[0] == "SU" and pred.get("as_of_utc") and hasattr(k, "dasha"):
        instant = offset(datetime.fromisoformat(pred["as_of_utc"]), k.birth_utc)
        path = running_at(k.dasha, instant)
        if len(path) >= 2 and path[1].lords == tuple(active[:2]):
            # Explicit conventions, not additional BPHS precision. Half-open
            # intervals use the chart's configured year and rational offsets.
            elapsed = instant - path[1].start
            timing["ad_phase"] = ("START", "MIDDLE", "END")[3 * elapsed // path[1].length]
            timing["ad_first_two_months"] = elapsed * 6 < k.dasha.year_days * SECONDS_PER_DAY
    for raw in k.planets:
        p = dict(raw)
        pid = p["id"]
        if timing and pid == active[1]:
            p.update(timing)
        if p.get("longitude") is not None:
            p["d9_sign"] = navamsa_sign(float(p["longitude"]))
        if pid in owners:
            p["lordships"] = owners[pid]
        if pid in roles:
            p["functional_nature"] = roles[pid].get("role")
        if pid in REQUIRED_SHADBALA_RUPAS:
            p["required_shadbala_rupas"] = REQUIRED_SHADBALA_RUPAS[pid]
        nb = pred.get("neecha_bhanga", {}).get(pid, {})
        if "has_neecha_bhanga" in nb:
            p["neecha_bhanga"] = nb["has_neecha_bhanga"]
        strength = pred.get("shadbala", {}).get(pid, {})
        if "rupas" in strength:
            p["shadbala_rupas"] = strength["rupas"]
        if pid in pred.get("natal_bav", {}):
            p["bav"] = pred["natal_bav"][pid]
        planets.append(p)
    return planets


def _house_dist(from_sign: int | None, to_sign: int | None) -> int | None:
    if from_sign is None or to_sign is None:
        return None
    return ((int(to_sign) - int(from_sign)) % 12) + 1


def _axis_label(dist: int | None) -> str:
    if dist is None:
        return "UNKNOWN"
    if dist in (1, 7):
        return "1/7"
    if dist in (2, 12):
        return "2/12"
    if dist in (3, 11):
        return "3/11"
    if dist in (4, 10):
        return "4/10"
    if dist in (5, 9):
        return "5/9"
    return "6/8"


def _lord_profile(
    pid: str,
    planets: list[dict[str, Any]],
    *,
    roles: dict[str, dict[str, Any]],
    moon_sign: int | None,
    md_sign: int | None,
    ad_sign: int | None,
) -> dict[str, Any]:
    p = next((x for x in planets if x.get("id") == pid), {})
    sign = int(p["sign"]) if p.get("sign") is not None else None
    lon = float(p["longitude"]) if p.get("longitude") is not None else None
    d9 = navamsa_sign(lon) if lon is not None else None
    return {
        "id": pid,
        "sign": sign,
        "house_from_lagna": p.get("house_whole"),
        "house_from_moon": _house_dist(moon_sign, sign),
        "house_from_md": _house_dist(md_sign, sign),
        "house_from_ad": _house_dist(ad_sign, sign),
        "lordships": list(p.get("lordships") or ()),
        "functional_role": roles.get(pid, {}).get("role"),
        "natal_bav": p.get("bav"),
        "shadbala_rupas": p.get("shadbala_rupas"),
        "dignity": p.get("dignity"),
        "combust": p.get("combust"),
        "retrograde": p.get("retrograde"),
        "d9_sign": d9,
        "vargottama": (sign == d9) if (sign is not None and d9 is not None) else None,
        "neecha_bhanga": p.get("neecha_bhanga"),
        "parivartana": p.get("parivartana"),
    }


def active_lord_profiles(
    md: str, ad: str, pd: str, planets: list[dict[str, Any]], lagna: int
) -> dict[str, Any]:
    roles = functional_nature(lagna)
    moon_p = next((x for x in planets if x.get("id") == "MO"), {})
    md_p = next((x for x in planets if x.get("id") == md), {})
    ad_p = next((x for x in planets if x.get("id") == ad), {})
    moon_sign = int(moon_p["sign"]) if moon_p.get("sign") is not None else None
    md_sign = int(md_p["sign"]) if md_p.get("sign") is not None else None
    ad_sign = int(ad_p["sign"]) if ad_p.get("sign") is not None else None
    pd_p = next((x for x in planets if x.get("id") == pd), {})
    pd_sign = int(pd_p["sign"]) if pd_p.get("sign") is not None else None

    return {
        "md": _lord_profile(
            md, planets, roles=roles, moon_sign=moon_sign, md_sign=md_sign, ad_sign=ad_sign
        ),
        "ad": _lord_profile(
            ad, planets, roles=roles, moon_sign=moon_sign, md_sign=md_sign, ad_sign=ad_sign
        ),
        "pd": _lord_profile(
            pd, planets, roles=roles, moon_sign=moon_sign, md_sign=md_sign, ad_sign=ad_sign
        ),
        "axes": {
            "md_ad": _axis_label(_house_dist(md_sign, ad_sign)),
            "md_pd": _axis_label(_house_dist(md_sign, pd_sign)),
            "ad_pd": _axis_label(_house_dist(ad_sign, pd_sign)),
        },
    }


def match_passages(
    md: str,
    ad: str,
    planets: list[dict[str, Any]],
    *,
    pd: str | None = None,
) -> dict[str, Any]:
    groups = PASSAGES.get((md, ad), ())
    checks = _checks(ad, planets, md=md) if groups else {}
    evidence, topics, conflicts, balance = _evaluate_passage_list(groups, checks)
    out: dict[str, Any] = {
        "groups": evidence,
        "by_topic": topics,
        "conflicts": conflicts,
        "balance": balance,
    }
    if pd is not None:
        pd_groups = pratyantar_passages(md, ad, pd)
        pd_checks = _checks(pd, planets, md=ad)
        pd_ev, pd_topics, pd_conflicts, pd_balance = _evaluate_passage_list(pd_groups, pd_checks)
        out["pratyantar"] = {
            "pd": pd,
            "groups": pd_ev,
            "by_topic": pd_topics,
            "conflicts": pd_conflicts,
            "balance": pd_balance,
        }
    return out


def dasha_reading(k: Kundali, pred: dict[str, Any], stability: dict[str, Any]) -> dict[str, Any]:
    md, ad, pd = pred["dasha_convergence"]["vimshottari"]
    instant = datetime.fromisoformat(pred["as_of_utc"])
    path = running_at(k.dasha, offset(instant, k.birth_utc))
    if len(path) != 3 or path[-1].lords != (md, ad, pd):
        raise ValueError("Inconsistent active Vimshottari path")
    periods = [
        {
            "lord": period.lords[-1],
            "start_utc": (
                k.birth_utc + timedelta(microseconds=ceil(period.start * 1_000_000))
            ).isoformat(),
            "end_utc_exclusive": (
                k.birth_utc + timedelta(microseconds=ceil(period.end * 1_000_000))
            ).isoformat(),
        }
        for period in path
    ]
    ref = pair_index().get((md, ad))
    precise = stability.get("birth_time_interval_minutes") == 0
    stable = stability.get("period_stability", {})
    pair_ok = precise or stable.get("ad") == 1
    pd_ok = precise or stable.get("pd") == 1
    enabled = pair_ok and stability.get("lagna") == 1
    groups = PASSAGES.get((md, ad), ())
    covered = bool(groups)
    direct = any(g.source_type == "BOOK_PASSAGE_UNVERIFIED" for g in groups)
    result: dict[str, Any] = {
        "md": md,
        "ad": ad,
        "pd": pd,
        "periods": periods,
        "pd_stable": pd_ok,
        "scenario": dasha_lagna_scenario(md, ad, pd, int(k.lagna["sign"]))
        if enabled and pd_ok
        else None,
        "source": SOURCE if direct else None,
        "scope": "MD_AD",
        "affects_score": False,
        "reference_id": ref["id"] if ref else None,
        "status": "UNSTABLE"
        if not enabled
        else "PARTIAL_SOURCE"
        if direct
        else "DERIVED_CLASSICAL"
        if covered
        else "GENERAL_ONLY",
        "general_rules": [],
        "groups": [],
        "balance": "INSUFFICIENT",
        "by_topic": {},
        "conflicts": [],
    }
    if enabled:
        rules, _ = load_timing_corpus()
        facts = {
            key: Fact(v) for key, v in pred["normalized_facts"].items() if key in DEFAULT_REGISTRY
        }
        ev = evaluate(rules, facts, DEFAULT_REGISTRY, school_precedence=SCHOOL_PRECEDENCE)
        result["general_rules"] = [
            {"id": s.rule_id, "text": s.text, "facts": s.facts} for s in ev.statements
        ]
        planets = judgement_planets(k, pred)
        result.update(match_passages(md, ad, planets, pd=pd if pd_ok else None))
        if pd_ok:
            result["dasha_lords"] = active_lord_profiles(md, ad, pd, planets, int(k.lagna["sign"]))
    actor = next(p for p in k.planets if p["id"] == ad)
    result["placement"] = {
        "sign": actor["sign"],
        "house": actor["house_whole"] if enabled else None,
    }
    result["title"] = {}
    result["summary"] = {}
    for i, lang in enumerate(("en", "hi")):
        result["title"][lang] = " / ".join(PLANETS[x][i] for x in (md, ad, pd))
        sign = SIGNS[int(actor["sign"]) - 1][i]
        house = actor["house_whole"]
        if not enabled:
            summary = (
                "The period pair or ascendant changes within the birth-time range. Conditional interpretation is withheld.",
                "जन्म समय की सीमा में दशा क्रम या लग्न बदलता है। सशर्त फलादेश रोक दिया गया है।",
            )[i]
        else:
            summary = (
                f"{PLANETS[ad][0]} is in {sign}, house {house}. ",
                f"{PLANETS[ad][1]} {sign} राशि में भाव {house} में है। ",
            )[i]
            if not covered:
                summary += (
                    "Only general period rules are available for this pair.",
                    "इस दशा क्रम के लिए अभी केवल सामान्य दशा नियम उपलब्ध हैं।",
                )[i]
            elif result["balance"] == "MIXED":
                summary += (
                    "The source gives both favourable indications and cautions.",
                    "ग्रन्थ में अनुकूल संकेत और सावधानियाँ दोनों मिलती हैं।",
                )[i]
            elif result["balance"] == "INSUFFICIENT":
                summary += (
                    "No passage could be confirmed from the available conditions.",
                    "उपलब्ध शर्तों से किसी फलादेश की पुष्टि नहीं हुई।",
                )[i]
            else:
                summary += (
                    (
                        "The matched passage suggests opportunities."
                        if result["balance"] == "SUPPORT"
                        else "The matched passage suggests caution."
                    )
                    if i == 0
                    else (
                        "मिलान से अनुकूल संकेत मिले हैं।"
                        if result["balance"] == "SUPPORT"
                        else "मिलान से सावधानी के संकेत मिले हैं।"
                    )
                )
        if not pd_ok:
            summary += (
                " The sub-subperiod varies with birth time.",
                " जन्म समय के साथ प्रत्यन्तरदशा बदलती है।",
            )[i]
        result["summary"][lang] = summary
    return result
