"""Exploratory, non-probabilistic event evidence at a specified UTC instant."""

from datetime import datetime
from typing import Any

from parashar.astrocore.evidence import parashari_aspect_strength
from parashar.astrocore.forecast import Event
from parashar.decision_intelligence.evidence_planner import plan_evidence
from parashar.knowledge.specialist_engine import event_reference_ids

# The first house of each existing plan is its focal house. Other houses
# qualify the reading and cannot independently trigger a timing window.
EVENT_DOMAINS = {
    "career_change": "career",
    "employment": "career",
    "business": "career",
    "promotion": "career",
    "marriage_timing": "relationships",
    "relationships": "relationships",
    "wealth": "wealth",
    "property": "wealth",
    "education": "education",
    "family": "family",
    "travel": "family",
}


# Broad topics remain available as context, but a specific event requires
# a corresponding event clause in the active passage.
_EVENT_KEYS = {
    "promotion": "promotion",
    "employment": "employment",
    "career_change": "job_change",
    "marriage_timing": "marriage_opportunity",
    "property": "property_acquisition",
    "travel": "foreign_travel",
}

_TOPICS = {
    "career_change": ("a career change", "करियर परिवर्तन"),
    "employment": ("employment", "नौकरी"),
    "business": ("a business", "व्यवसाय"),
    "promotion": ("a promotion", "पदोन्नति"),
    "marriage_timing": ("relationships", "रिश्तों"),
    "relationships": ("relationships", "रिश्तों"),
    "wealth": ("wealth", "धन"),
    "property": ("property", "संपत्ति"),
    "education": ("education", "शिक्षा"),
    "family": ("family matters", "परिवार"),
    "travel": ("travel", "यात्रा"),
}


def _event_summary(intent: str, house: int, natal: str, conflicts: list[str]) -> dict[str, str]:
    en, hi = _TOPICS[intent]
    direction, tone = {
        "MIXED": ("mixed", "मिश्रित हैं"),
        "SUPPORTIVE": ("supportive", "सहायक हैं"),
        "CAUTIOUS": ("cautionary", "सावधानी का संकेत देते हैं"),
        "INSUFFICIENT": ("insufficient", "अपर्याप्त हैं"),
    }[natal]
    reading = {
        "en": f"For {en}, the natal indications in house {house} are {direction}.",
        "hi": f"{hi} के लिए भाव {house} के जन्मकुंडली संकेत {tone}।",
    }
    caveats = {
        "PERIOD_VS_NATAL": (
            "The current period points in a different direction.",
            "वर्तमान दशा के संकेत अलग हैं।",
        ),
        "VARGA_VS_NATAL": (
            "The divisional chart disagrees with the birth chart.",
            "वर्ग कुंडली के संकेत जन्मकुंडली से अलग हैं।",
        ),
        "UNSTABLE_VARGA": (
            "The divisional reading changes with birth time.",
            "जन्म समय बदलने पर वर्ग कुंडली का संकेत बदलता है।",
        ),
        "VARGA_UNAVAILABLE": (
            "Divisional confirmation is unavailable.",
            "वर्ग कुंडली की पुष्टि उपलब्ध नहीं है।",
        ),
        "MIXED_KARAKA_EVIDENCE": (
            "A relevant planet shows both strengths and challenges.",
            "संबंधित कारक ग्रह में बल और बाधा दोनों हैं।",
        ),
    }
    for flag in conflicts:
        if flag in caveats:
            reading["en"] += " " + caveats[flag][0]
            reading["hi"] += " " + caveats[flag][1]
    return reading


def _marriage_timing(assessment: dict[str, Any]) -> None:
    """Annual domain activations cannot identify a wedding year. See first_marriage/PROTOCOL.md."""
    assessment["timing_assessment"] = {
        "status": "WITHHELD",
        "reason": "NO_VALIDATED_MARRIAGE_YEAR_FORECAST",
        "calibrated": False,
    }
    messages = {
        "en": "I can’t reliably predict a wedding year from this chart.",
        "hi": "इस कुंडली से विवाह का वर्ष भरोसे से नहीं बताया जा सकता।",
    }
    if assessment["status"] == "LAGNA_UNSTABLE":
        messages["en"] += " The rising sign also changes within the stated birth-time range."
        messages["hi"] += " बताए गए जन्म समय की सीमा में लग्न भी बदलता है।"
    else:
        for lang in messages:
            messages[lang] += " " + assessment["summary"][lang]
    assessment["summary"] = messages


def _contact(body: str, source: int, house: int) -> bool:
    return source == house or parashari_aspect_strength(body, source, house) == 1.0


def timing_contacts(
    house: int, facts: dict[str, Any], lords: list[str], transit: dict[str, int]
) -> dict[str, Any]:
    """Require full aspects/occupation and period links to the *same* house."""
    owner = facts.get(f"house.{house}.lord")
    occupants = facts.get(f"house.{house}.rashi_occupants")
    if (
        not owner
        or occupants is None
        or len(lords) != 3
        or not all(lords)
        or any(transit.get(p) not in range(1, 13) for p in ("JU", "SA"))
    ):
        return {"status": "MISSING_FACTS", "coincident": None}
    links = {
        level: pid
        for level, pid in zip(("md", "ad", "pd"), lords, strict=True)
        if pid == owner or pid in occupants
    }
    hits = [p for p in ("JU", "SA") if _contact(p, transit[p], house)]
    return {
        "status": "ASSESSED",
        "house": house,
        "lord": owner,
        "occupants": occupants,
        "period_links": links,
        "transit_contacts": hits,
        "coincident": bool(links) and len(hits) == 2,
    }


def assess_events(
    pred: dict[str, Any],
    graph: dict[str, Any],
    stability: dict[str, Any],
    context: list[dict[str, Any]],
) -> dict[str, Any]:
    """Keep direction, contact and source references separate from legacy scores."""
    facts = pred["normalized_facts"]
    lords = pred["dasha_convergence"]["vimshottari"]
    transits = pred["transit_gate"]["planets"]
    domains = {row["domain"]: row for row in pred["domains"]}
    result: dict[str, Any] = {}
    for intent, domain in EVENT_DOMAINS.items():
        plan = plan_evidence(intent, domain)
        houses = plan["houses"]
        varga = plan["varga"]
        if stability.get("lagna") != 1.0:
            result[intent] = {"status": "LAGNA_UNSTABLE", "domain": domain, "intent": intent}
            continue
        groups = graph["bhavas"][houses[0]]["evidence_groups"]
        support = bool(groups["supporting"] or groups["protective"])
        opposition = bool(groups["opposing"])
        natal = (
            ("MIXED" if opposition else "SUPPORTIVE")
            if support
            else ("CAUTIOUS" if opposition else "INSUFFICIENT")
        )
        concordance = graph["varga_concordance"].get(varga, {"status": "UNAVAILABLE"})
        # The existing D9 reference checks the seventh lord. It cannot confirm travel.
        if intent == "travel":
            concordance = {"status": "UNAVAILABLE"}
        phase = domains.get(domain, {}).get("timing_polarity")
        conflicts = []
        if support and opposition:
            conflicts.append("MIXED_NATAL_EVIDENCE")
        if (phase == "CAUTIOUS" and support) or (phase == "SUPPORTIVE" and opposition):
            conflicts.append("PERIOD_VS_NATAL")
        if concordance["status"] == "CONTRADICTS":
            conflicts.append("VARGA_VS_NATAL")
        if concordance["status"] == "UNSTABLE":
            conflicts.append("UNSTABLE_VARGA")
        actors: dict[str, dict[str, Any]] = {}
        for code in plan["karakas"]:
            pid = facts.get(f"karaka.{code.lower()}.graha") if code in ("AmK", "DK") else code
            graha = graph["grahas"].get(pid)
            if graha is None:
                continue
            actors.setdefault(
                pid,
                {
                    "roles": [],
                    "house": graha["dignity"]["house_whole"],
                    "afflictions": graha["afflictions"],
                    "protective_factors": graha["protective_factors"],
                    "period_levels": [
                        level for level, lord in zip(("md", "ad", "pd"), lords) if lord == pid
                    ],
                },
            )["roles"].append(code)
        if any(a["afflictions"] and a["protective_factors"] for a in actors.values()):
            conflicts.append("MIXED_KARAKA_EVIDENCE")
        if concordance["status"] == "UNAVAILABLE":
            conflicts.append("VARGA_UNAVAILABLE")
        # A matched interpretation explains a fact. It is never an additional vote.
        references = [
            r["rule_id"]
            for r in context
            if r.get("context_house") in houses
            or (r.get("context_kind") == "yoga" and r["domain"] == domain)
        ]
        period = pred.get("dasha_reading", {})
        topic = intent if intent in ("property", "travel") else domain
        passages = [
            g
            for g in period.get("groups", ())
            if g["status"] == "MATCH"
            and (
                _EVENT_KEYS[intent] in g.get("event_keys", ())
                if intent in _EVENT_KEYS
                else topic in g["topics"]
            )
        ]
        links = (
            {d: [g["id"] for g in passages if g["direction"] == d] for d in ("SUPPORT", "CAUTION")}
            if passages
            else {}
        )
        summary = _event_summary(intent, houses[0], natal, conflicts)
        if links:
            if links["SUPPORT"] and links["CAUTION"]:
                conflicts.append("MIXED_DASHA_PASSAGES")
            elif (links["CAUTION"] and support) or (links["SUPPORT"] and opposition):
                conflicts.append("DASHA_VS_NATAL")
            for lang in ("en", "hi"):
                readings = [g["reading"][lang] for g in passages]
                intro = "Traditional period reading." if lang == "en" else "पारम्परिक दशा विचार।"
                summary[lang] = " ".join([intro, *readings, summary[lang]])
        result[intent] = {
            "dasha_evidence": links,
            "domain": domain,
            "intent": intent,
            "status": "ASSESSED",
            "grade": "EXPLORATORY_NON_SME",
            "houses": houses,
            "focal_house_evidence": groups,
            "natal_balance": natal,
            "focal_lord": graph["bhavas"][houses[0]]["lord"],
            "summary": summary,
            "karakas": actors,
            "domain_polarity": phase,
            "related_house_evidence": {
                h: graph["bhavas"][h]["evidence_groups"] for h in houses[1:]
            },
            "varga": varga,
            "concordance": concordance,
            "qualifications": conflicts,
            "context_rule_ids": sorted(set(references)),
            "connective_reference_ids": event_reference_ids(
                intent,
                {h: graph["bhavas"][h]["sign"] for h in houses},
                {p: transits.get(p, {}).get("house_from_moon") for p in actors},
                facts.get("graha.mo.nakshatra"),
            ),
        }
    _marriage_timing(result["marriage_timing"])
    return result


def intersection_windows(
    house: int,
    pred: dict[str, Any],
    yearly: list[dict[str, Any]],
    ingresses: list[Event],
    start: datetime,
    end: datetime,
) -> list[dict[str, Any]]:
    """Split actual MD/AD/PD intervals at direct and retrograde ingress instants."""
    transit = {p: t["house_from_lagna"] for p, t in pred["transit_gate"]["planets"].items()}
    changes = sorted(
        (
            e
            for e in ingresses
            if e.type == "INGRESS" and e.body in ("JU", "SA") and start <= e.utc < end
        ),
        key=lambda e: e.utc,
    )
    periods = [p for row in yearly for p in row.get("vimshottari_periods", [])]
    windows = []
    for period in periods:
        left = max(start, datetime.fromisoformat(period["start_utc"]))
        right = min(end, datetime.fromisoformat(period["end_utc_exclusive"]))
        if right <= left:
            continue
        cuts = sorted({left, right, *(e.utc for e in changes if left < e.utc < right)})
        positions = transit.copy()
        for a, b in zip(cuts, cuts[1:]):
            for e in changes:
                if e.utc <= a and e.house_from_lagna is not None:
                    positions[e.body] = e.house_from_lagna
            lords = [period[k] for k in ("md", "ad", "pd")]
            match = timing_contacts(house, pred["normalized_facts"], lords, positions)
            if match["coincident"]:
                windows.append(
                    {
                        "start_utc": a.isoformat(),
                        "end_utc_exclusive": b.isoformat(),
                        "house": house,
                        "period_links": match["period_links"],
                        "ju_house": positions["JU"],
                        "sa_house": positions["SA"],
                        "md": lords[0],
                        "ad": lords[1],
                        "pd": lords[2],
                    }
                )
    return windows
