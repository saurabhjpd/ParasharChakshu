"""'Why this prediction': structured, chart-grounded explanation for each domain prediction.

Every factor is read from values the predictor already computed (running dasha lords,
transit contacts with Ashtakavarga bindus, detected yogas, Shadbala, divisional placement,
SAV and house-lord placement). Nothing here is a fixed template verdict.

Each factor carries a ``rule_id`` and ``source``. Where a Knowledge Bank rule describes the
same fact, its id is given in ``kb_rule_id`` (connective MDAD-/GOCH- rules, BPHS Bhavesh
R-BHAV- rules). ``citation_status`` is honest: computed factors are ``COMPUTED_UNCITED``;
generated KB prose is ``GENERATED_UNCITED``; chapter-only references are
``CHAPTER_LOCATOR_ONLY``. No factor here claims a verified verse.
"""

from __future__ import annotations

from typing import Any

from parashar.contracts.panchang import SIGN_LORD
from parashar.contracts.zodiac import PLANETS

FAMILIES = ("dasha", "transit", "yoga", "strength", "varga", "bhava")
DIRECTIONS = ("supports", "opposes", "neutral")
VERIFIED_STATUSES = ("VERSE_LOCATOR_VERIFIED",)

_ORDER_9 = ("SU", "MO", "MA", "ME", "JU", "VE", "SA", "RA", "KE")
_GOOD_HOUSES = (1, 4, 5, 7, 9, 10, 11)
_DUSTHANAS = (6, 8, 12)
_NEGATIVE_YOGAS = ("KEMADRUMA",)

# Registry of computed-factor rules. Sources name the method; none has a verified verse.
FACTOR_RULES: dict[str, dict[str, str]] = {
    "PC-DASHA-MD": {
        "source": "Vimshottari Mahadasha lord vs domain houses/karakas (Parashari method)",
        "locator": "",
        "citation_status": "COMPUTED_UNCITED",
    },
    "PC-DASHA-AD": {
        "source": "Vimshottari Antardasha lord vs domain houses/karakas (Parashari method)",
        "locator": "",
        "citation_status": "COMPUTED_UNCITED",
    },
    "PC-DASHA-CHARA": {
        "source": "Jaimini Chara Dasha sign vs domain house (rashi drishti)",
        "locator": "",
        "citation_status": "COMPUTED_UNCITED",
    },
    "PC-TRANSIT-JU": {
        "source": "Jupiter gochara contact with domain houses, gated by BAV/SAV and Vedha",
        "locator": "",
        "citation_status": "COMPUTED_UNCITED",
    },
    "PC-TRANSIT-SA": {
        "source": "Saturn gochara contact with domain houses, gated by BAV/SAV and Vedha",
        "locator": "",
        "citation_status": "COMPUTED_UNCITED",
    },
    "PC-YOGA": {
        "source": "Yoga detected in this chart (ParasharChakshu yoga detector)",
        "locator": "",
        "citation_status": "COMPUTED_UNCITED",
    },
    "PC-SHADBALA": {
        "source": "Shadbala of the domain lord (six-fold strength vs required rupas)",
        "locator": "",
        "citation_status": "COMPUTED_UNCITED",
    },
    "PC-AFFLICTION": {
        "source": "Affliction found by the domain vector (combustion, debility, papakartari, "
        "gandanta)",
        "locator": "",
        "citation_status": "COMPUTED_UNCITED",
    },
    "PC-VARGA": {
        "source": "Domain lord's house in the domain divisional chart",
        "locator": "",
        "citation_status": "COMPUTED_UNCITED",
    },
    "PC-SAV": {
        "source": "Sarvashtakavarga bindus of the domain houses",
        "locator": "",
        "citation_status": "COMPUTED_UNCITED",
    },
}

_SIGNIFICATIONS_HI = {
    "career": "कार्यक्षेत्र",
    "wealth": "धन",
    "relationships": "संबंध",
    "education": "विद्या",
    "health": "जीवनशक्ति",
}


_EN_NAMES = dict(
    zip(
        _ORDER_9,
        ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"),
        strict=True,
    )
)


def planet_name_en(pid: str) -> str:
    """Plain English planet name (Sun, Moon, ...) for user-facing explanation text."""
    return _EN_NAMES.get(pid, pid)


def _en(pid: str) -> str:
    return planet_name_en(pid)


def _hi(pid: str) -> str:
    return PLANETS[pid][1]


def mdad_rule_id(md: str, ad: str) -> str | None:
    """Id of the connective MD x AD rule (batch 5), same formula as the connective matcher."""
    if md in _ORDER_9 and ad in _ORDER_9:
        return f"MDAD-{_ORDER_9.index(md) * 9 + _ORDER_9.index(ad) + 1:03d}"
    return None


def gochara_rule_id(pid: str, house_from_moon: int) -> str | None:
    """Id of the connective gochara rule (batch 4) for a planet's house from natal Moon."""
    if pid in _ORDER_9 and 1 <= house_from_moon <= 12:
        return f"GOCH-{_ORDER_9.index(pid) * 12 + house_from_moon:03d}"
    return None


def bhavesh_rule_id(house: int, lord_house: int) -> str:
    """Id of the BPHS Bhavesh Phala rule (rules_bhavesh.json) for 'H{house} lord in H{lord_house}'."""
    return f"R-BHAV-{(house - 1) * 12 + lord_house:04d}"


def _factor(
    family: str,
    fact: str,
    fact_hi: str,
    direction: str,
    weight: float,
    rule_id: str,
    *,
    kb_rule_id: str | None = None,
    source: str | None = None,
    locator: str | None = None,
    citation_status: str | None = None,
) -> dict[str, Any]:
    reg = FACTOR_RULES.get(rule_id, {})
    return {
        "family": family,
        "fact": fact,
        "fact_hi": fact_hi,
        "direction": direction,
        "weight": round(float(weight), 3),
        "rule_id": rule_id,
        "kb_rule_id": kb_rule_id,
        "source": source if source is not None else reg.get("source", ""),
        "locator": locator if locator is not None else reg.get("locator", ""),
        "citation_status": (
            citation_status if citation_status is not None else reg.get("citation_status", "")
        ),
    }


def _owned_houses(pid: str, asc_sign: int) -> list[int]:
    return [h for h in range(1, 13) if SIGN_LORD[(asc_sign + h - 2) % 12] == pid]


def _dasha_factor(
    level: str,
    pid: str,
    *,
    weight: float,
    domain_lord: str,
    relevant: list[str],
    houses: tuple[int, ...],
    asc_sign: int,
    fn: dict[str, dict[str, Any]],
    kb_rule_id: str | None,
) -> dict[str, Any]:
    role = str(fn.get(pid, {}).get("role", "NEUTRAL"))
    owned = [h for h in _owned_houses(pid, asc_sign) if h in houses]
    if pid == domain_lord:
        link_en, link_hi = f"is the house-{houses[0]} lord", f"भाव {houses[0]} के स्वामी हैं"
    elif owned:
        link_en = f"rules domain house {', '.join(map(str, owned))}"
        link_hi = f"भाव {', '.join(map(str, owned))} के स्वामी हैं"
    elif pid in relevant:
        link_en, link_hi = "is a karaka for this area", "इस विषय के कारक हैं"
    else:
        link_en, link_hi = "has no direct link to this area", "इस विषय से सीधे जुड़े नहीं हैं"
    linked = pid == domain_lord or bool(owned) or pid in relevant
    if linked and role != "MALEFIC":
        direction = "supports"
    elif not linked and role == "MALEFIC":
        direction = "opposes"
    else:
        direction = "neutral"
    lvl_hi = "महादशा" if level == "MD" else "अंतर्दशा"
    lvl_en = "Mahadasha" if level == "MD" else "Antardasha"
    return _factor(
        "dasha",
        f"Running {_en(pid)} {lvl_en}: {_en(pid)} {link_en}; functional role {role}.",
        f"चल रही {_hi(pid)} {lvl_hi}: {_hi(pid)} {link_hi}; कार्यात्मक स्वभाव {role}।",
        direction,
        weight,
        f"PC-DASHA-{level}",
        kb_rule_id=kb_rule_id,
    )


def build_domain_explanation(
    *,
    domain: str,
    title: dict[str, str],
    score: int,
    houses: tuple[int, ...],
    asc_sign: int,
    natal_moon_sign: int,
    vec: dict[str, Any],
    d_act: dict[str, Any],
    t_act: dict[str, Any],
    transit_quality: dict[str, Any],
    vim_lords: list[str],
    active_chara_sign: int,
    fn: dict[str, dict[str, Any]],
    sb: dict[str, dict[str, Any]],
    yogas: list[dict[str, Any]],
    pmap: dict[str, dict[str, Any]],
    varga_div: int,
    varga_house: int,
) -> dict[str, Any]:
    """Build the structured 'why' object for one domain from computed chart facts."""
    primary_h = houses[0]
    lord = str(vec["primary_lord"])
    relevant = [str(p) for p in vec["relevant_planets"]]
    factors: list[dict[str, Any]] = []

    # 1. Dasha (Vimshottari MD/AD + Chara)
    md = vim_lords[0] if vim_lords else ""
    ad = vim_lords[1] if len(vim_lords) > 1 else md
    kb_mdad = mdad_rule_id(md, ad)
    for level, pid, w in (("MD", md, 0.25), ("AD", ad, 0.15)):
        if not pid or (level == "AD" and pid == md):
            continue
        factors.append(
            _dasha_factor(
                level,
                pid,
                weight=w,
                domain_lord=lord,
                relevant=relevant,
                houses=houses,
                asc_sign=asc_sign,
                fn=fn,
                kb_rule_id=kb_mdad,
            )
        )
    chara = float(d_act.get("chara", 0.25))
    factors.append(
        _factor(
            "dasha",
            f"Chara Dasha sign {active_chara_sign} "
            + (
                f"is the house-{primary_h} sign."
                if chara >= 1.0
                else (
                    f"aspects the house-{primary_h} sign."
                    if chara >= 0.75
                    else f"does not touch house {primary_h}."
                )
            ),
            f"चर दशा राशि {active_chara_sign} "
            + (
                f"भाव {primary_h} की राशि है।"
                if chara >= 1.0
                else (
                    f"भाव {primary_h} की राशि को देखती है।"
                    if chara >= 0.75
                    else f"भाव {primary_h} को नहीं छूती।"
                )
            ),
            "supports" if chara >= 0.75 else "neutral",
            0.08,
            "PC-DASHA-CHARA",
        )
    )

    # 2. Transits (Jupiter, Saturn): contact with domain houses gated by bindus/Vedha
    for pid, contact_key in (("JU", "ju_contact"), ("SA", "sa_contact")):
        tq = transit_quality[pid]
        contact = float(t_act.get(contact_key, 0.0))
        fav = bool(tq["favorable"])
        if contact >= 0.5:
            direction = "supports" if fav else "opposes"
        else:
            direction = "neutral"
        bav, sav = int(tq["bav_bindus"]), int(tq["sav_bindus"])
        vedha = " Vedha blocks it." if tq.get("vedha_obstructed") else ""
        vedha_hi = " वेध बाधा है।" if tq.get("vedha_obstructed") else ""
        factors.append(
            _factor(
                "transit",
                f"Transit {_en(pid)} in house {tq['house_from_lagna']} from Lagna "
                f"({tq['house_from_moon']} from Moon), contact {contact:.2f} with houses "
                f"{list(houses)}; BAV {bav}, SAV {sav}.{vedha}",
                f"गोचर {_hi(pid)} लग्न से भाव {tq['house_from_lagna']} "
                f"(चंद्र से {tq['house_from_moon']}), विषय भावों से संपर्क {contact:.2f}; "
                f"BAV {bav}, SAV {sav}।{vedha_hi}",
                direction,
                0.12,
                f"PC-TRANSIT-{pid}",
                kb_rule_id=gochara_rule_id(pid, int(tq["house_from_moon"])),
            )
        )

    # 3. Yogas detected in the chart that involve the domain lord or karakas
    linked_yogas = [y for y in yogas if set(map(str, y.get("planets", []))) & set(relevant)]
    for y in linked_yogas[:3]:
        yid = str(y["id"])
        neg = yid in _NEGATIVE_YOGAS
        names = y.get("name", {})
        factors.append(
            _factor(
                "yoga",
                f"{names.get('en', yid)} is present and involves "
                f"{', '.join(_en(p) for p in y.get('planets', []) if p in PLANETS)}.",
                f"{names.get('hi', yid)} बन रहा है, इसमें "
                f"{', '.join(_hi(p) for p in y.get('planets', []) if p in PLANETS)} शामिल हैं।",
                "opposes" if neg else "supports",
                0.06,
                "PC-YOGA",
                kb_rule_id=None,
                source=f"Yoga detected in this chart: {yid} (ParasharChakshu yoga detector)",
            )
        )

    # 4. Strength: Shadbala of the domain lord + afflictions
    if lord in sb:
        ratio = float(sb[lord]["rupas"]) / float(sb[lord]["required_rupas"])
        factors.append(
            _factor(
                "strength",
                f"{_en(lord)} (house-{primary_h} lord) Shadbala {ratio:.2f}x of required.",
                f"{_hi(lord)} (भाव {primary_h} स्वामी) षड्बल आवश्यक का {ratio:.2f} गुना।",
                "supports" if ratio >= 1.0 else ("opposes" if ratio < 0.85 else "neutral"),
                0.12,
                "PC-SHADBALA",
            )
        )
    for aff in vec.get("afflictions", [])[:3]:
        fam = "bhava" if str(aff["family"]).startswith("KARTARI") else "strength"
        factors.append(
            _factor(
                fam,
                f"Affliction: {aff['reason']} (severity {float(aff['severity']):.2f}).",
                f"पीड़ा: {aff['reason']} (तीव्रता {float(aff['severity']):.2f})।",
                "opposes",
                round(0.2 * float(aff["severity"]), 3),
                "PC-AFFLICTION",
            )
        )

    # 5. Varga placement of the domain lord
    factors.append(
        _factor(
            "varga",
            f"In D{varga_div}, {_en(lord)} sits in house {varga_house}.",
            f"D{varga_div} में {_hi(lord)} भाव {varga_house} में हैं।",
            "supports"
            if varga_house in (1, 4, 5, 7, 9, 10)
            else ("opposes" if varga_house in _DUSTHANAS else "neutral"),
            0.10,
            "PC-VARGA",
        )
    )

    # 6. Bhava: SAV of domain houses + BPHS Bhavesh placement of the house lord
    sav_avg = float(vec["sav_avg"])
    factors.append(
        _factor(
            "bhava",
            f"Average SAV of houses {list(houses)} is {sav_avg:.1f} bindus.",
            f"भाव {list(houses)} का औसत SAV {sav_avg:.1f} बिंदु।",
            "supports" if sav_avg >= 28 else ("opposes" if sav_avg < 25 else "neutral"),
            0.10,
            "PC-SAV",
        )
    )
    lord_h = int(pmap[lord]["house_whole"])
    bhav_id = bhavesh_rule_id(primary_h, lord_h)
    factors.append(
        _factor(
            "bhava",
            f"House-{primary_h} lord {_en(lord)} is placed in house {lord_h}.",
            f"भाव {primary_h} के स्वामी {_hi(lord)} भाव {lord_h} में हैं।",
            "supports"
            if lord_h in _GOOD_HOUSES
            else ("opposes" if lord_h in _DUSTHANAS else "neutral"),
            0.12,
            bhav_id,
            kb_rule_id=bhav_id,
            source="Brihat Parashara Hora Shastra",
            locator=f"Ch. 24, Bhavesh Phala (H{primary_h} lord in H{lord_h})",
            citation_status="CHAPTER_LOCATOR_ONLY",
        )
    )

    return _assemble(domain, title, score, factors)


def _assemble(
    domain: str, title: dict[str, str], score: int, factors: list[dict[str, Any]]
) -> dict[str, Any]:
    sup = [f for f in factors if f["direction"] == "supports"]
    opp = [f for f in factors if f["direction"] == "opposes"]
    neu = [f for f in factors if f["direction"] == "neutral"]
    sw = round(sum(float(f["weight"]) for f in sup), 3)
    ow = round(sum(float(f["weight"]) for f in opp), 3)
    net = round(sw - ow, 3)
    verdict = "favourable" if score >= 70 else ("mixed" if score >= 50 else "challenging")
    agreement_ratio = abs(net) / (sw + ow) if (sw + ow) > 0 else 0.0
    conf = 0.35 + 0.5 * agreement_ratio
    # Score and factor balance pointing different ways lowers confidence.
    if (verdict == "favourable" and net < 0) or (verdict == "challenging" and net > 0):
        conf *= 0.75
    confidence = round(min(0.9, conf), 2)
    disagree = bool(sup) and bool(opp)
    uncited = [f for f in factors if f["citation_status"] not in VERIFIED_STATUSES]

    def _top(items: list[dict[str, Any]]) -> dict[str, Any] | None:
        return max(items, key=lambda f: float(f["weight"])) if items else None

    ts, to = _top(sup), _top(opp)
    name_en = title.get("en", domain)
    name_hi = title.get("hi", _SIGNIFICATIONS_HI.get(domain, domain))
    verdict_hi = {"favourable": "अनुकूल", "mixed": "मिला-जुला", "challenging": "कठिन"}[verdict]
    en = [
        (
            f"{name_en}: {verdict} (score {score}). {len(sup)} factors support, "
            f"{len(opp)} oppose, {len(neu)} neutral."
        )
    ]
    hi = [
        (
            f"{name_hi}: {verdict_hi} (अंक {score})। {len(sup)} कारक पक्ष में, "
            f"{len(opp)} विरोध में, {len(neu)} तटस्थ।"
        )
    ]
    if ts:
        en.append(f"Main support: {ts['fact']}")
        hi.append(f"मुख्य सहारा: {ts['fact_hi']}")
    if to:
        en.append(f"Main concern: {to['fact']}")
        hi.append(f"मुख्य चिंता: {to['fact_hi']}")
    if disagree:
        en.append("The factors disagree, so treat this as a tendency, not a firm outcome.")
        hi.append("कारक आपस में सहमत नहीं हैं, इसलिए इसे पक्का फल नहीं, केवल झुकाव मानें।")
    if len(uncited) == len(factors):
        en.append(
            "No factor here has a verified verse citation; they come from chart calculation "
            "and uncited rules."
        )
        hi.append(
            "किसी भी कारक का श्लोक-स्तर का प्रमाणित संदर्भ नहीं है; ये गणना और बिना संदर्भ "
            "वाले नियमों पर आधारित हैं।"
        )
    elif uncited:
        en.append(f"{len(uncited)} of {len(factors)} factors have no verified verse citation.")
        hi.append(f"{len(factors)} में से {len(uncited)} कारकों का प्रमाणित श्लोक संदर्भ नहीं है।")
    return {
        "domain": domain,
        "verdict": verdict,
        "confidence": confidence,
        "factors": factors,
        "agreement": {
            "supporting": len(sup),
            "opposing": len(opp),
            "neutral": len(neu),
            "supporting_weight": sw,
            "opposing_weight": ow,
            "net": net,
            "disagree": disagree,
        },
        "uncited_factors": len(uncited),
        "summary_en": " ".join(en),
        "summary_hi": " ".join(hi),
    }
