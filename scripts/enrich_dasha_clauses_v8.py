"""V8 semantic enrichment for dasha_clauses.json (Section 8 + Section 10).

- Adds explicit source-supported `event_keys` to every outcome (never blanket domain matching).
- Adds explicit classical exception predicate to RA/JU reference clause BPHS-055-008-012-C01.
- Normalizes `source`, `period`, `exceptions`, `modifiers`, `interpretation_status`.
- Never fabricates expert approval (`expert_review_status` stays NOT_REVIEWED,
  `scoring_eligibility` stays False).
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLAUSES_PATH = ROOT / "src" / "parashar" / "knowledge" / "dasha_clauses.json"

# Section 10: explicit source-supported event mappings ONLY.
EXPLICIT_EVENT_KEYS: dict[str, list[str]] = {
    "wealth_gain": ["financial_gain"],
    "wealth_loss": ["financial_pressure"],
    "wealth_loss_and_obstacles": ["financial_pressure"],
    "property_conveyance": ["property_acquisition", "vehicle_acquisition"],
    "property_increase": ["property_acquisition"],
    "land_acquisition": ["property_acquisition"],
    "marriage_auspicious": ["marriage_opportunity"],
    "journey_travel": ["foreign_travel"],
    "business_gain": ["business_expansion"],
    "learning_wisdom": ["higher_education"],
    "several_kinds_of_learning": ["higher_education"],
    "family_welfare": ["family_responsibilities"],
    "religious_charitable": ["spiritual_development"],
    "pilgrimage_and_devotion": ["spiritual_development"],
    "position_and_recognition": ["professional_recognition"],
    "authority_honors": ["professional_recognition"],
    "authority_and_enthusiasm": ["professional_recognition"],
    "domestic_and_official_caution": ["career_setbacks"],
    # Intentionally NOT mapped to unrelated events in TWENTY_EVENTS:
    "physical_distress": [],
    "birth_of_children": [],
    "opposition_enemies": [],
    "physical_and_wealth_caution": [],
}


def enrich() -> dict[str, int]:
    doc = json.loads(CLAUSES_PATH.read_text(encoding="utf-8"))
    clauses = doc.get("clauses", [])
    mapped_outcomes = 0
    unmapped_outcomes = 0
    exceptions_added = 0

    for cl in clauses:
        cid = cl["clause_id"]
        cl["source"] = {
            "book": "Brihat Parashara Hora Shastra",
            "edition": "BPHS_SANTHANAM_S3_PDF",
            "chapter": cl.get("chapter"),
            "verse_start": cl.get("verse_start"),
            "verse_end": cl.get("verse_end"),
        }
        cl["period"] = {
            "md": cl.get("md"),
            "ad": cl.get("ad"),
            "pd": cl.get("pd"),
        }
        cl.setdefault("exceptions", [])
        cl.setdefault("modifiers", [])
        if cl.get("clause_type") == "CANONICAL_VERIFIED_STRUCTURE":
            cl["interpretation_status"] = "SEMANTIC_STRUCTURE_VERIFIED"
        elif cl.get("clause_type") == "SPLIT_DIRECTION_PURE":
            cl["interpretation_status"] = "DIRECTION_PURE_AWAITING_VERSE_SME"
        else:
            cl["interpretation_status"] = "STAGING_UNREVIEWED"

        cl["expert_review_status"] = "NOT_REVIEWED"
        cl["scoring_eligibility"] = False

        # Reference implementation (Section 8): RA/JU Ch. 55 v.8-12 exception when combust
        # or debilitated without Neecha Bhanga.
        if cid == "BPHS-055-008-012-C01":
            cl["exceptions"] = [
                {
                    "exception_id": "BPHS-055-008-012-C01-EXC-01",
                    "reason": "Jupiter combust or debilitated without cancellation weakens/suppresses favourable RA/JU promise.",
                    "condition": {
                        "any": [
                            {
                                "planet": "JU",
                                "reference": "LAGNA",
                                "attribute": "COMBUST",
                                "operator": "IS",
                                "value": True,
                            },
                            {
                                "all": [
                                    {
                                        "planet": "JU",
                                        "reference": "LAGNA",
                                        "attribute": "DIGNITY",
                                        "operator": "EQ",
                                        "value": "DEBILITATED",
                                    },
                                    {
                                        "planet": "JU",
                                        "reference": "LAGNA",
                                        "attribute": "NEECHA_BHANGA",
                                        "operator": "IS",
                                        "value": False,
                                    },
                                ]
                            },
                        ]
                    },
                }
            ]
            exceptions_added += 1

        for o in cl.get("outcomes", []):
            ev_keys = list(EXPLICIT_EVENT_KEYS.get(str(o.get("event") or ""), []))
            o["event_keys"] = ev_keys
            o["expert_review_status"] = "NOT_REVIEWED"
            o["scoring_eligibility"] = False
            if ev_keys:
                mapped_outcomes += 1
            else:
                unmapped_outcomes += 1

    doc.setdefault("meta", {})
    doc["meta"]["version"] = "V8.0"
    doc["meta"]["enriched_at_utc"] = datetime.now(timezone.utc).isoformat()
    doc["meta"]["explicit_event_mapped_outcomes"] = mapped_outcomes
    doc["meta"]["intentionally_unmapped_outcomes"] = unmapped_outcomes
    doc["meta"]["exception_gated_clauses"] = exceptions_added
    CLAUSES_PATH.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return {
        "total_clauses": len(clauses),
        "mapped_outcomes": mapped_outcomes,
        "unmapped_outcomes": unmapped_outcomes,
        "exceptions_added": exceptions_added,
    }


if __name__ == "__main__":
    print(json.dumps(enrich(), indent=2))
