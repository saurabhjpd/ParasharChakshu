"""Human-Astrologer Judgement Modules & Question-to-Evidence Maps (KB 3.0 Phase 4)."""

from __future__ import annotations

from typing import Any

# Reusable 6-pillar human-astrologer judgement framework per life domain
JUDGEMENT_FRAMEWORKS: dict[str, dict[str, Any]] = {
    "career": {
        "bhavas": [10, 6, 11, 2],
        "karakas": ["SU", "SA", "ME", "AmK"],
        "vargas": ["D10", "D9"],
        "checks": [
            "10th lord functional nature, Shadbala, and Avastha (Baladi/Deeptadi)",
            "6th house of service vs 7th/10th house of independent enterprise",
            "2nd–6th–10th–11th lordship linkages and D10 confirmation",
            "Combustion, retrogression, or Papakartari qualification on 10th lord",
            "Jaimini Amatyakaraka (AmK) & A10, plus MD-AD-PD and Jupiter/Saturn Gochara",
        ],
    },
    "relationships": {
        "bhavas": [7, 2, 11, 5],
        "karakas": ["VE", "JU", "DK"],
        "vargas": ["D9"],
        "checks": [
            "7th house Bhava Bala, occupants, and 7th lord dignity",
            "Venus/Jupiter natural Karaka strength and combustion/retrogression",
            "Jaimini Darakaraka (DK), Upapada Lagna (UL), and 2nd from UL",
            "Navamsha (D9) 1st/7th confirmation and Ashtakoota/Manglik balance",
            "Active Vimshottari & Chara Dasha activation with Double Transit",
        ],
    },
    "wealth": {
        "bhavas": [2, 11, 5, 9, 10],
        "karakas": ["JU", "VE", "ME"],
        "vargas": ["D2", "D9"],
        "checks": [
            "Dhana Yoga formation (lords of 2/11 with 1/5/9) vs delivery capacity",
            "2nd and 11th SAV scores and Bhava Bala (income vs accumulation)",
            "Jupiter dignity, Deeptadi Avastha, and 12th-house expenditure pressure",
            "D2 Hora confirmation and Dasha lordship activation",
        ],
    },
    "education": {
        "bhavas": [4, 5, 9, 2],
        "karakas": ["ME", "JU"],
        "vargas": ["D24", "D9"],
        "checks": [
            "4th (foundational), 5th (intellect), and 9th (higher study) Bhava Bala",
            "Mercury & Jupiter dignity, combustion, and Baladi Avastha",
            "Chaturvimshamsha (D24) confirmation and Nakshatra dispositor support",
            "Active Dasha/Antardasha alignment with 4th/5th/9th houses",
        ],
    },
    "property": {
        "bhavas": [4, 11, 2],
        "karakas": ["MA", "VE", "MO"],
        "vargas": ["D4", "D9"],
        "checks": [
            "4th house Bhava Bala, Shubhakartari/Papakartari, and 4th lord dignity",
            "Mars (land/structure) and Venus (comforts/vehicles) Shadbala",
            "Chaturthamsha (D4) confirmation and personalized Muhurta timing",
        ],
    },
    "family": {
        "bhavas": [2, 4, 3, 9],
        "karakas": ["MO", "JU", "MA"],
        "vargas": ["D12", "D9"],
        "checks": [
            "2nd (kutumba), 4th (mother/home), 3rd (siblings), 9th (father/mentors)",
            "Moon & Sun dignity and Dwadashamsha (D12) support",
            "Arudha & Upapada linkages with family Bhava lords",
        ],
    },
}


def resolve_contradictions(statements: list[dict[str, Any]]) -> dict[str, Any]:
    """Summarize supporting vs qualifying/opposing indications across domains."""
    supporting = [
        s
        for s in statements
        if not s.get("context_kind") and s.get("presentation_category") == "MAIN_INDICATION"
    ]
    qualifying = [s for s in statements if s.get("presentation_category") == "QUALIFICATION"]
    return {
        "supporting_count": len(supporting),
        "qualifying_count": len(qualifying),
        "balance": (
            "INSUFFICIENT"
            if not supporting and not qualifying
            else "SUPPORTIVE"
            if len(supporting) > len(qualifying) * 2
            else ("BALANCED" if supporting and qualifying else "CAUTIONARY")
        ),
    }
