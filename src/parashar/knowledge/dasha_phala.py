"""Source groups for the MD/AD matrix. An alternative condition is never an extra vote."""

from dataclasses import dataclass
from functools import lru_cache
from typing import Any

from parashar.contracts.zodiac import DASHA_ORDER
from parashar.knowledge.specialist_engine import load_connective_rules

SOURCE = {
    "title": "ज्योतिष दशा-फल",
    "origin": "USER_TRANSCRIPTION",
    "author": None,
    "edition": None,
    "pages": None,
    "review": "UNVERIFIED",
    "complete": False,
}


@dataclass(frozen=True)
class Passage:
    id: str
    any_of: tuple[str, ...]
    direction: str
    topics: tuple[str, ...]
    en: str
    hi: str


# Paragraph order in the supplied excerpt. Condensed, non-deterministic readings.
# Exclude mortality, clinical and reproductive claims and the cut-off sentence.
PASSAGES = {
    ("RA", "RA"): (
        Passage(
            "JDF-RA-RA-01",
            ("listed_sign",),
            "SUPPORT",
            ("career", "wealth", "reputation"),
            "The passage associates this sign with recognition, responsibility and possible business gains.",
            "इस राशि में राहु को मान-सम्मान, अधिकार और व्यापार में लाभ की संभावना से जोड़ा गया है।",
        ),
        Passage(
            "JDF-RA-RA-02",
            ("growth_house", "yogakaraka"),
            "SUPPORT",
            ("career", "wealth", "family"),
            "Initiative may help with competition, work and family responsibilities.",
            "अपने प्रयासों से प्रतिस्पर्धा, कामकाज और पारिवारिक दायित्वों में प्रगति के संकेत हैं।",
        ),
        Passage(
            "JDF-RA-RA-03",
            ("benefic_join", "benefic_aspect", "node_exalted"),
            "SUPPORT",
            ("career", "wealth", "reputation", "relationships"),
            "The text links this placement with professional recognition, improved resources and partnership support.",
            "यह स्थिति कार्य में प्रतिष्ठा, संसाधनों में वृद्धि और जीवनसाथी के सहयोग से जुड़ी है।",
        ),
        Passage(
            "JDF-RA-RA-04",
            ("difficult_house",),
            "CAUTION",
            ("family", "reputation", "property"),
            "The passage cautions about household security, trust and reputation.",
            "घर की सुरक्षा, आपसी विश्वास और प्रतिष्ठा को लेकर सतर्कता का संकेत है।",
        ),
        Passage(
            "JDF-RA-RA-05",
            ("node_debilitated", "malefic_join", "malefic_aspect"),
            "CAUTION",
            ("career", "wealth", "family"),
            "Work disruptions, business setbacks or tension with relatives may complicate progress.",
            "नौकरी में बदलाव, व्यापार में बाधा या परिजनों से मतभेद प्रगति को कठिन बना सकते हैं।",
        ),
        Passage(
            "JDF-RA-RA-06",
            ("second_house",),
            "CAUTION",
            ("wealth",),
            "The text advises caution about depletion of savings.",
            "संचित धन में कमी की आशंका को देखते हुए खर्च में सावधानी का संकेत है।",
        ),
    ),
    ("RA", "JU"): (
        Passage(
            "JDF-RA-JU-01",
            ("own", "exalted", "kendra", "trikona", "own_d9", "exalted_d9", "moolatrikona"),
            "SUPPORT",
            ("career", "wealth", "reputation", "family", "travel", "property"),
            "The passage links Jupiter’s placement with advancement at work, recognition and a chance to rebuild savings. It also mentions family support, vehicles and travel.",
            "गुरु की इस स्थिति को पदवृद्धि, प्रतिष्ठा और बचत में सुधार से जोड़ा गया है। परिवार का सहयोग, वाहन और यात्रा भी उल्लिखित हैं।",
        ),
        Passage(
            "JDF-RA-JU-02",
            ("debilitated", "combust", "retrograde", "enemy_sign"),
            "CAUTION",
            ("career", "wealth", "reputation"),
            "Opposition at work, financial pressure and setbacks to recognition may qualify the reading.",
            "कामकाज में विरोध, धन पर दबाव और सम्मान में बाधा की आशंका भी ध्यान में रखें।",
        ),
    ),
}


@lru_cache(maxsize=1)
def pair_index() -> dict[tuple[str, str], dict[str, Any]]:
    index = {}
    for row in load_connective_rules(include_drafts=False)["rules"]:
        if row["id"].startswith("MDAD-"):
            key = row["md"], row["ad"]
            if key in index:
                raise ValueError(f"Duplicate Vimshottari pair {key}")
            index[key] = row
    return index


def coverage() -> dict[str, Any]:
    index = pair_index()
    rows = [
        {
            "md": md,
            "ad": ad,
            "reference_id": index.get((md, ad), {}).get("id"),
            "passage_ids": [r.id for r in PASSAGES.get((md, ad), ())],
        }
        for md in DASHA_ORDER
        for ad in DASHA_ORDER
    ]
    return {
        "pairs": rows,
        "total": len(rows),
        "with_reference": sum(bool(r["reference_id"]) for r in rows),
        "with_conditions": sum(bool(r["passage_ids"]) for r in rows),
        "source": SOURCE,
    }
