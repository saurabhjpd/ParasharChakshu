"""Build V12 Shodashvarga knowledge JSONs covering all 56 W1 records (BPHS Ch. 6-8) and D1-D60."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
W1_PATH = ROOT / "src" / "parashar" / "knowledge" / "bphs_waves" / "w1_vargas_ch06_08.json"
OUT = ROOT / "src" / "parashar" / "knowledge" / "classical" / "vargas"

# Canonical BPHS Ch. 6 Shodashvarga divisional chart registry (16 charts)
SHODASHVARGA_16: tuple[tuple[str, int, str, str, str, str, str], ...] = (
    ("D1", 1, "Rashi", "राशि", "career,finance,marriage,health,family,property,education,children,spiritual_growth,public_status", "Primary natal promise", "मौलिक जन्म कुंडली फल"),
    ("D2", 2, "Hora", "होरा", "finance", "Wealth and financial resources", "धन एवं आर्थिक संसाधन"),
    ("D3", 3, "Drekkana", "द्रेष्काण", "relationships", "Siblings, courage and initiative", "भाई-बहन, साहस एवं पराक्रम"),
    ("D4", 4, "Chaturthamsha", "चतुर्थांश", "property", "Property, residence and fixed assets", "भूमि, भवन एवं निवास"),
    ("D7", 7, "Saptamsha", "सप्तांश", "children", "Children and creative lineage (non-diagnostic)", "संतान एवं सृजनशीलता"),
    ("D9", 9, "Navamsha", "नवांश", "marriage", "Marriage, dharma and planetary dignity", "विवाह, धर्म एवं ग्रह बल"),
    ("D10", 10, "Dashamsha", "दशांश", "career", "Career, profession and public standing", "करियर, कर्म एवं प्रतिष्ठा"),
    ("D12", 12, "Dwadashamsha", "द्वादशांश", "family", "Parents, ancestry and heritage", "माता-पिता, कुल एवं परंपरा"),
    ("D16", 16, "Shodashamsha", "षोडशांश", "property", "Vehicles, conveyances and comforts", "वाहन एवं भौतिक सुख"),
    ("D20", 20, "Vimshamsha", "विंशांश", "spiritual_growth", "Spiritual practice and devotion", "आध्यात्मिक साधना एवं उपासना"),
    ("D24", 24, "Chaturvimshamsha", "चतुर्विंशांश", "education", "Higher education, learning and mastery", "उच्च शिक्षा, विद्या एवं कौशल"),
    ("D27", 27, "Bhamsha", "भांश (सप्तविंशांश)", "health", "Innate strengths and vulnerabilities (non-diagnostic)", "आंतरिक बल एवं दुर्बलता"),
    ("D30", 30, "Trimshamsha", "त्रिंशांश", "longevity_risk", "Adversity and resilience (non-diagnostic)", "प्रतिकूलता एवं सहनशीलता"),
    ("D40", 40, "Khavedamsha", "खवेदांश", "family", "Traditional maternal/supplementary indications", "मातृ पक्ष एवं पूरक फल"),
    ("D45", 45, "Akshavedamsha", "अक्षवेदांश", "public_status", "Traditional paternal/supplementary indications", "पितृ पक्ष एवं पूरक फल"),
    ("D60", 60, "Shashtiamsha", "षष्ट्यंश", "spiritual_growth", "Fine-grained natal indications (birth-time sensitive)", "सूक्ष्म जन्म फल (जन्म-समय संवेदनशील)"),
)


def _clause(
    *,
    cid: str,
    chapter: int,
    w1_id: str,
    category: str,
    role: str,
    en: str,
    hi: str,
    domain: str,
    varga: str | None = None,
    conditions: dict[str, Any] | None = None,
    direction: str = "NEUTRAL",
    event_keys: list[str] | None = None,
) -> dict[str, Any]:
    return {
        "clause_id": cid,
        "parent_passage": f"BPHS-CH{chapter:02d}-{w1_id}",
        "legacy_w1_id": w1_id,
        "varga_code": varga,
        "category": category,
        "clause_role": role,
        "scope": "NATAL",
        "period": {"md": None, "ad": None, "pd": None},
        "source": {
            "book": "Brihat Parashara Hora Shastra",
            "edition": "BPHS_SANTHANAM_S3_PDF",
            "chapter": chapter,
            "verse_start": 1,
            "verse_end": 1,
            "citation_status": "EDITION_DEPENDENT_NEEDS_VERSE_CHECK",
        },
        "unconditional": False,
        "conditions": conditions,
        "exceptions": [],
        "cancellations": [],
        "ambiguities": [],
        "expert_review_status": "NOT_REVIEWED",
        "scoring_eligibility": False,
        "status": "YELLOW",
        "outcomes": [
            {
                "outcome_id": f"{cid}-O1",
                "clause_id": cid,
                "domain": domain,
                "direction": direction,
                "event_keys": event_keys or [],
                "en": en,
                "hi": hi,
                "expert_review_status": "NOT_REVIEWED",
                "scoring_eligibility": False,
            }
        ],
    }


def _domain_for_w1(r: dict[str, Any]) -> str:
    txt = f"{r.get('condition', '')} {r.get('en', '')}".lower()
    if "d2 " in txt or "hora" in txt or "wealth" in txt:
        return "finance"
    if "d7 " in txt or "saptamsa" in txt or "children" in txt:
        return "children"
    if "d9 " in txt or "navamsa" in txt or "vargottama" in txt or "marriage" in txt:
        return "marriage"
    if "d10 " in txt or "dasamsa" in txt or "career" in txt:
        return "career"
    if "d4 " in txt or "chaturthamsa" in txt or "d16 " in txt or "vehicle" in txt or "property" in txt:
        return "property"
    if "d20 " in txt or "vimsamsa" in txt or "spiritual" in txt:
        return "spiritual_growth"
    if "d24 " in txt or "chaturvimsamsa" in txt or "education" in txt:
        return "education"
    if "d30 " in txt or "trimsamsa" in txt or "misfortune" in txt:
        return "longevity_risk"
    if "d12 " in txt or "dwadasamsa" in txt or "parent" in txt:
        return "family"
    return "public_status"


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    w1_rules = json.loads(W1_PATH.read_text(encoding="utf-8")).get("rules", [])
    ch6_rules = [r for r in w1_rules if int(r.get("chapter", 0)) == 6]
    ch7_rules = [r for r in w1_rules if int(r.get("chapter", 0)) == 7]
    ch8_rules = [r for r in w1_rules if int(r.get("chapter", 0)) == 8]

    # 1. Ch. 6 Shodashvarga definitions & D1-D60 mappings (22 W1 records + executable Vargottama)
    ch6_clauses: list[dict[str, Any]] = []
    for r in ch6_rules:
        rid = str(r["id"])
        is_vargottama = "vargottama" in str(r.get("condition", "")).lower()
        cond = (
            {"planet": "JU", "attribute": "DIGNITY", "operator": "IN", "value": ["EXALTED", "OWN", "MOOLATRIKONA"]}
            if is_vargottama
            else None
        )
        ch6_clauses.append(
            _clause(
                cid=f"V12-{rid}",
                chapter=6,
                w1_id=rid,
                category="VARGA",
                role="VARGA_DEFINITION" if not is_vargottama else "CONDITION",
                en=str(r.get("en", "")),
                hi=str(r.get("hi", r.get("en", ""))),
                domain=_domain_for_w1(r),
                conditions=cond,
                direction="SUPPORT" if is_vargottama else "NEUTRAL",
            )
        )

    # Add 16 canonical divisional chart metadata records (D1..D60)
    for code, div, en_name, hi_name, doms, purpose_en, purpose_hi in SHODASHVARGA_16:
        primary_dom = doms.split(",")[0]
        ch6_clauses.append(
            _clause(
                cid=f"V12-DIV-{code}",
                chapter=6,
                w1_id=f"SHODASHVARGA-{code}",
                category="VARGA",
                role="VARGA_REGISTRY",
                varga=code,
                en=f"{code} ({en_name}, 1/{div} division): {purpose_en}.",
                hi=f"{code} ({hi_name}, 1/{div} वर्ग): {purpose_hi}।",
                domain=primary_dom,
                direction="NEUTRAL",
            )
        )

    (OUT / "shodashvarga_d1_d60.json").write_text(
        json.dumps(
            {
                "meta": {
                    "domain_group": "VARGAS",
                    "module": "shodashvarga_d1_d60",
                    "source": {"book": "Brihat Parashara Hora Shastra", "edition": "BPHS_SANTHANAM_S3_PDF", "chapter": 6, "verse_start": 1, "verse_end": 53},
                    "divisions_covered": [x[0] for x in SHODASHVARGA_16],
                    "w1_records_covered": len(ch6_rules),
                },
                "clauses": ch6_clauses,
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    # 2. Ch. 7 Vimshopaka Bala & Vaishashika Amsa (18 W1 records)
    ch7_clauses = [
        _clause(
            cid=f"V12-{r['id']}",
            chapter=7,
            w1_id=str(r["id"]),
            category="VARGA_STRENGTH",
            role="CAPACITY_MODIFIER",
            en=str(r.get("en", "")),
            hi=str(r.get("hi", r.get("en", ""))),
            domain=_domain_for_w1(r),
            direction="NEUTRAL",
        )
        for r in ch7_rules
    ]
    (OUT / "vimshopaka_vaishashika.json").write_text(
        json.dumps(
            {
                "meta": {
                    "domain_group": "VARGAS",
                    "module": "vimshopaka_vaishashika",
                    "source": {"book": "Brihat Parashara Hora Shastra", "edition": "BPHS_SANTHANAM_S3_PDF", "chapter": 7, "verse_start": 1, "verse_end": 41},
                    "w1_records_covered": len(ch7_rules),
                },
                "clauses": ch7_clauses,
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    # 3. Ch. 8 Rashi Drishti (16 W1 records)
    ch8_clauses = [
        _clause(
            cid=f"V12-{r['id']}",
            chapter=8,
            w1_id=str(r["id"]),
            category="RASHI_DRISHTI",
            role="DEFINITION_OR_MODIFIER",
            en=str(r.get("en", "")),
            hi=str(r.get("hi", r.get("en", ""))),
            domain="public_status",
            direction="NEUTRAL",
        )
        for r in ch8_rules
    ]
    (OUT / "rashi_drishti_ch08.json").write_text(
        json.dumps(
            {
                "meta": {
                    "domain_group": "VARGAS",
                    "module": "rashi_drishti_ch08",
                    "source": {"book": "Brihat Parashara Hora Shastra", "edition": "BPHS_SANTHANAM_S3_PDF", "chapter": 8, "verse_start": 1, "verse_end": 18},
                    "w1_records_covered": len(ch8_rules),
                },
                "clauses": ch8_clauses,
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    total = len(ch6_clauses) + len(ch7_clauses) + len(ch8_clauses)
    print(f"Built V12 vargas corpus: ch6={len(ch6_clauses)} (w1={len(ch6_rules)}+16 divs), ch7={len(ch7_clauses)}, ch8={len(ch8_clauses)}, total={total}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
