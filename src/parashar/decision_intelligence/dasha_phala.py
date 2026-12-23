"""Period-first, bilingual evidence. This interpretation layer never changes domain scores."""

from datetime import datetime, timedelta
from math import ceil
from typing import Any

from parashar.astrocore.annual_timing import offset
from parashar.astrocore.dasha import running_at
from parashar.astrocore.evidence import (
    NATURAL_BENEFICS,
    NATURAL_MALEFICS,
    parashari_aspect_strength,
)
from parashar.astrocore.kundali import Kundali
from parashar.astrocore.markers import DEBILITATED, EXALTED
from parashar.astrocore.vargas import navamsa_sign
from parashar.contracts.dignity import NATURAL_ENEMIES, OWN_SIGNS
from parashar.contracts.panchang import SIGN_LORD
from parashar.contracts.zodiac import PLANETS, SIGNS
from parashar.knowledge.corpus import DEFAULT_REGISTRY, SCHOOL_PRECEDENCE, load_timing_corpus
from parashar.knowledge.dasha_phala import PASSAGES, SOURCE, pair_index
from parashar.knowledge.engine import Fact, evaluate

Check = tuple[str, str, bool | None, Any]


def _checks(ad: str, planets: list[dict[str, Any]]) -> dict[str, Check]:
    p = next(x for x in planets if x["id"] == ad)
    sign, house = int(p["sign"]), int(p["house_whole"])
    if ad == "JU":
        d9 = navamsa_sign(float(p["longitude"]))
        lord = SIGN_LORD[sign - 1]
        return {
            "own": ("Own sign", "स्वराशि", sign in OWN_SIGNS[ad], sign),
            "exalted": ("Exalted", "उच्च राशि", sign == EXALTED[ad], sign),
            "kendra": ("Angular house", "केन्द्र", house in (1, 4, 7, 10), house),
            "trikona": ("Trine", "त्रिकोण", house in (1, 5, 9), house),
            "own_d9": ("Own sign in D9", "स्वांश (नवांश)", d9 in OWN_SIGNS[ad], d9),
            "exalted_d9": ("Exalted in D9", "उच्चांश (नवांश)", d9 == EXALTED[ad], d9),
            "moolatrikona": (
                "Moolatrikona",
                "मूलत्रिकोण",
                p["dignity"] == "MOOLATRIKONA",
                p["dignity"],
            ),
            "debilitated": ("Debilitated", "नीच राशि", sign == DEBILITATED[ad], sign),
            "combust": ("Combust", "अस्त", p["combust"], p["combust"]),
            "retrograde": ("Retrograde", "वक्री", p["retrograde"], p["retrograde"]),
            "enemy_sign": (
                "Natural enemy’s sign",
                "नैसर्गिक शत्रु की राशि",
                lord in NATURAL_ENEMIES[ad],
                lord,
            ),
        }
    if ad != "RA":
        raise ValueError(f"No condition mapping for {ad}")
    checks: dict[str, Check] = {
        "listed_sign": (
            "Cancer, Taurus, Virgo, Scorpio or Sagittarius",
            "कर्क, वृष, कन्या, वृश्चिक या धनु",
            sign in (4, 2, 6, 8, 9),
            sign,
        ),
        "growth_house": (
            "House 3, 6, 10 or 11",
            "भाव ३, ६, १० या ११",
            house in (3, 6, 10, 11),
            house,
        ),
        "yogakaraka": ("Rahu as yogakaraka", "योगकारक राहु", None, None),
        "node_exalted": ("Rahu exalted", "उच्च राहु", None, None),
        "difficult_house": ("House 6, 8 or 12", "भाव ६, ८ या १२", house in (6, 8, 12), house),
        "node_debilitated": ("Rahu debilitated", "नीच राहु", None, None),
        "second_house": ("Second house", "द्वितीय भाव", house == 2, house),
    }
    for kind, ids, en, hi in (
        ("benefic", NATURAL_BENEFICS, "Benefic", "शुभ"),
        ("malefic", NATURAL_MALEFICS, "Malefic", "पाप"),
    ):
        bodies = [x for x in planets if x["id"] in ids and x["id"] not in ("RA", "KE")]
        joined = sorted(x["id"] for x in bodies if x["sign"] == sign)
        aspect = sorted(
            x["id"] for x in bodies if parashari_aspect_strength(x["id"], x["sign"], sign) == 1
        )
        checks[kind + "_join"] = (en + " conjunction", hi + " ग्रह की युति", bool(joined), joined)
        checks[kind + "_aspect"] = (
            en + " full aspect",
            hi + " ग्रह की पूर्ण दृष्टि",
            bool(aspect),
            aspect,
        )
    return checks


def match_passages(md: str, ad: str, planets: list[dict[str, Any]]) -> dict[str, Any]:
    groups = PASSAGES.get((md, ad), ())
    checks = _checks(ad, planets) if groups else {}
    evidence: list[dict[str, Any]] = []
    topics: dict[str, dict[str, list[str]]] = {}
    for rule in groups:
        conditions = []
        for key in rule.any_of:
            en, hi, matched, value = checks[key]
            conditions.append({"key": key, "en": en, "hi": hi, "matched": matched, "value": value})
        hit = any(c["matched"] is True for c in conditions)
        pending = any(c["matched"] is None for c in conditions)
        evidence.append(
            {
                "id": rule.id,
                "logic": "ANY",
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
    return {"groups": evidence, "by_topic": topics, "conflicts": conflicts, "balance": balance}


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
    covered = (md, ad) in PASSAGES
    result: dict[str, Any] = {
        "md": md,
        "ad": ad,
        "pd": pd,
        "periods": periods,
        "pd_stable": pd_ok,
        "source": SOURCE if covered else None,
        "scope": "MD_AD",
        "affects_score": False,
        "reference_id": ref["id"] if ref else None,
        "status": "UNSTABLE" if not enabled else "PARTIAL_SOURCE" if covered else "GENERAL_ONLY",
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
        result.update(match_passages(md, ad, k.planets))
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
