"""15-Domain Predictive Judgement & Conflict-Preserving Synthesis.

Produces evidence-grounded, non-deterministic bilingual (EN/HI) judgement across
all 15 Jyotish life domains without inventing numerical scores or making
deterministic claims about death, disease, pregnancy, or guaranteed wealth.
"""

from __future__ import annotations

from typing import Any

from parashar.astrocore.kundali import Kundali
from parashar.decision_intelligence.dasha_phala import match_passages
from parashar.decision_intelligence.matrix import build_predictive_matrix

FIFTEEN_DOMAINS: tuple[tuple[str, str, str, tuple[int, ...]], ...] = (
    ("career", "Career & Profession", "करियर एवं आजीविका", (10, 6, 11)),
    ("finance", "Finance & Savings", "धन एवं संचय", (2, 11, 5, 9)),
    ("business", "Business & Enterprise", "व्यापार एवं उद्यम", (7, 10, 11)),
    ("marriage", "Marriage & Partnership", "विवाह एवं दांपत्य", (7, 2, 11)),
    ("relationships", "Relationships & Alliances", "संबंध एवं साझेदारी", (7, 3, 11)),
    ("children", "Children & Creativity", "संतान एवं रचनात्मकता", (5, 9)),
    ("education", "Education & Learning", "शिक्षा एवं ज्ञान", (4, 5, 9)),
    ("health", "Health & Vitality (Non-Diagnostic)", "स्वास्थ्य एवं ऊर्जा (गैर-चिकित्सीय)", (1, 6, 8)),
    ("family", "Family & Domestic Peace", "परिवार एवं कुटुम्ब", (2, 4)),
    ("property", "Property & Vehicles", "भूमि, भवन एवं वाहन", (4, 11)),
    ("foreign_travel", "Foreign Travel & Relocation", "विदेश यात्रा एवं प्रवास", (9, 12, 3)),
    ("spiritual_growth", "Spiritual Growth & Reflection", "आध्यात्मिक उन्नति एवं साधना", (9, 12, 5)),
    ("legal_disputes", "Legal & Competitive Matters", "विवाद एवं प्रतिस्पर्धा", (6, 8, 12)),
    (
        "longevity_risk",
        "Resilience & Caution (Non-Deterministic)",
        "संकट एवं सतर्कता (गैर-निश्चयात्मक)",
        (1, 8, 3),
    ),
    ("public_status", "Public Status & Leadership", "पद, प्रतिष्ठा एवं नेतृत्व", (10, 1, 9)),
)

_REMEDIES_BY_GRAHA: dict[str, dict[str, tuple[str, str]]] = {
    "SU": {
        "practical": (
            "Maintain a consistent morning schedule and keep communication clear with elders or superiors.",
            "नियमित प्रातःकालीन दिनचर्या रखें और वरिष्ठों व पिता तुल्य व्यक्तियों से स्पष्ट संवाद बनाए रखें।",
        ),
        "traditional": (
            "Optional traditional upaya: offer morning water (Arghya) to the rising Sun on Sundays.",
            "ऐच्छिक पारंपरिक उपाय: रविवार को प्रातः सूर्य को अर्घ्य दें।",
        ),
    },
    "MO": {
        "practical": (
            "Prioritise restorative sleep, hydration, and calm family dialogue before major decisions.",
            "पर्याप्त विश्राम लें और बड़े निर्णय शांत मन से व पारिवारिक संवाद के साथ लें।",
        ),
        "traditional": (
            "Optional traditional upaya: practice quiet meditation or offer milk/water on Mondays.",
            "ऐच्छिक पारंपरिक उपाय: सोमवार को ध्यान या शिव उपासना करें।",
        ),
    },
    "MA": {
        "practical": (
            "Channel energy into structured physical exercise and avoid impulsive reactions in disputes.",
            "ऊर्जा को नियमित व्यायाम में लगाएँ और विवादों में आवेशपूर्ण प्रतिक्रिया से बचें।",
        ),
        "traditional": (
            "Optional traditional upaya: recite Hanuman Chalisa or donate red lentils on Tuesdays.",
            "ऐच्छिक पारंपरिक उपाय: मंगलवार को हनुमान चालीसा पाठ या मसूर दान करें।",
        ),
    },
    "ME": {
        "practical": (
            "Verify written contracts, numbers, and schedules carefully before committing.",
            "किसी भी अनुबंध, दस्तावेज़ और हिसाब-किताब को भली-भाँति जाँचकर ही सहमति दें।",
        ),
        "traditional": (
            "Optional traditional upaya: support students with books or donate green fodder on Wednesdays.",
            "ऐच्छिक पारंपरिक उपाय: बुधवार को विद्यार्थियों को पुस्तकें भेंट करें।",
        ),
    },
    "JU": {
        "practical": (
            "Consult experienced mentors before major financial or educational commitments.",
            "बड़े आर्थिक या शैक्षणिक निर्णयों से पूर्व अनुभवी गुरुजनों की सलाह लें।",
        ),
        "traditional": (
            "Optional traditional upaya: donate yellow gram/turmeric or respect teachers on Thursdays.",
            "ऐच्छिक पारंपरिक उपाय: गुरुवार को चना दाल दान करें और गुरुजनों का सम्मान करें।",
        ),
    },
    "VE": {
        "practical": (
            "Balance discretionary spending with savings and nurture mutual respect in relationships.",
            "अनावश्यक व्यय पर नियंत्रण रखें और संबंधों में आपसी सम्मान बनाए रखें।",
        ),
        "traditional": (
            "Optional traditional upaya: offer white sweets or support arts/charity on Fridays.",
            "ऐच्छिक पारंपरिक उपाय: शुक्रवार को श्वेत वस्तु का दान करें।",
        ),
    },
    "SA": {
        "practical": (
            "Commit to steady, patient execution and tackle overdue responsibilities step by step.",
            "धैर्यपूर्वक नियमित परिश्रम करें और लंबित दायित्वों को क्रमबद्ध रूप से पूरा करें।",
        ),
        "traditional": (
            "Optional traditional upaya: assist elderly or working people and donate sesame/oil on Saturdays.",
            "ऐच्छिक पारंपरिक उपाय: शनिवार को बुजुर्गों व श्रमजीवियों की सहायता करें।",
        ),
    },
    "RA": {
        "practical": (
            "Double-check unconventional offers, keep plans grounded, and avoid speculative shortcuts.",
            "अप्रत्याशित प्रस्तावों की पूर्ण जाँच करें और शॉर्टकट या भ्रम से बचें।",
        ),
        "traditional": (
            "Optional traditional upaya: feed stray dogs/birds or maintain cleanliness and charitable giving.",
            "ऐच्छिक पारंपरिक उपाय: पक्षियों को दाना डालें और स्वच्छता व सेवा का पालन करें।",
        ),
    },
    "KE": {
        "practical": (
            "Use focused solitude for research and reflection while keeping practical duties on track.",
            "शोध और आत्मचिंतन के साथ-साथ अपने नियमित व्यावहारिक दायित्व भी समय पर पूरे करें।",
        ),
        "traditional": (
            "Optional traditional upaya: practice quiet mantra/meditation and offer charity on Tuesdays.",
            "ऐच्छिक पारंपरिक उपाय: शांत ध्यान-साधना करें और जरूरतमंदों को कंबल या अन्न दान करें।",
        ),
    },
}


def evaluate_15_domains(
    k: Kundali,
    pred: dict[str, Any],
    *,
    matrix: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Compute conflict-preserving, evidence-backed judgement for all 15 domains."""
    mat = matrix or build_predictive_matrix(k, pred, include_bphs_waves=False)
    md, ad, pd = mat["active_period"]["md"], mat["active_period"]["ad"], mat["active_period"]["pd"]
    dasha_match = match_passages(md, ad, k.planets, pd=pd)
    matched_rows = [r for r in mat["rows"] if r["status"] == "MATCH"]
    unknown_rows = [r for r in mat["rows"] if r["status"] == "UNKNOWN"]
    cancellations = [p["id"] for p in k.planets if p.get("neecha_bhanga") or p.get("parivartana")]
    remedy = _REMEDIES_BY_GRAHA.get(ad, _REMEDIES_BY_GRAHA["SA"])

    domains: dict[str, dict[str, Any]] = {}
    for key, label_en, label_hi, houses in FIFTEEN_DOMAINS:
        aliases = {key}
        if key == "finance":
            aliases.add("wealth")
        elif key == "public_status":
            aliases.add("reputation")
        sup = [
            r["rule_id"]
            for r in matched_rows
            if r["direction"] == "SUPPORT" and any(d in aliases for d in r["domains"])
        ]
        cau = [
            r["rule_id"]
            for r in matched_rows
            if r["direction"] == "CAUTION" and any(d in aliases for d in r["domains"])
        ]
        unk = [r["rule_id"] for r in unknown_rows if any(d in aliases for d in r["domains"])][:10]

        if sup and cau:
            conf = "MIXED_EVIDENCE"
            en = (
                f"{label_en} ({md}/{ad}/{pd}): Mixed indications — {len(sup)} supporting and "
                f"{len(cau)} cautionary rule signals across houses {houses}. Balanced, deliberate action is advised."
            )
            hi = (
                f"{label_hi} ({md}/{ad}/{pd}): मिश्रित संकेत — भाव {houses} के संदर्भ में {len(sup)} सहयोगी "
                f"एवं {len(cau)} सतर्कता वाले सूत्र सक्रिय हैं। संतुलित निर्णय उचित रहेगा।"
            )
        elif sup:
            conf = "SUPPORTIVE_EVIDENCE"
            en = (
                f"{label_en} ({md}/{ad}/{pd}): {len(sup)} supporting rule signals align around houses {houses}, "
                f"indicating constructive momentum without guaranteeing outcomes."
            )
            hi = (
                f"{label_hi} ({md}/{ad}/{pd}): भाव {houses} के संदर्भ में {len(sup)} सहयोगी सूत्र सक्रिय हैं, "
                f"जो सकारात्मक प्रगति के संकेत देते हैं।"
            )
        elif cau:
            conf = "CAUTIONARY_EVIDENCE"
            en = (
                f"{label_en} ({md}/{ad}/{pd}): {len(cau)} cautionary rule signals around houses {houses} "
                f"suggest measured pacing and due diligence."
            )
            hi = (
                f"{label_hi} ({md}/{ad}/{pd}): भाव {houses} से जुड़े {len(cau)} सतर्कता संकेत सावधानी "
                f"और धैर्यपूर्ण योजना की सलाह देते हैं।"
            )
        else:
            conf = "INSUFFICIENT"
            en = (
                f"{label_en} ({md}/{ad}/{pd}): No specific Dasha/classical rule triggers matched; "
                f"general natal house {houses} baseline applies."
            )
            hi = (
                f"{label_hi} ({md}/{ad}/{pd}): इस विषय में विशेष दशा-सूत्र सक्रिय नहीं हैं; "
                f"सामान्य जन्मकुंडली भाव {houses} का आधार लागू रहेगा।"
            )

        domains[key] = {
            "domain": key,
            "label": {"en": label_en, "hi": label_hi},
            "houses": list(houses),
            "confidence": conf,
            "supporting_evidence": sup,
            "opposing_evidence": cau,
            "cancellations": cancellations,
            "unknown_factors": unk,
            "reading": {"en": en, "hi": hi},
            "remedy_advisory": {
                "practical": {"en": remedy["practical"][0], "hi": remedy["practical"][1]},
                "traditional": {"en": remedy["traditional"][0], "hi": remedy["traditional"][1]},
            },
        }

    return {
        "active_period": {"md": md, "ad": ad, "pd": pd},
        "dasha_balance": dasha_match["balance"],
        "domain_count": len(domains),
        "domains": domains,
    }
