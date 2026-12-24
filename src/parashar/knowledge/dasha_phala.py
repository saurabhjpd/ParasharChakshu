"""Source groups for the MD/AD matrix. An alternative condition is never an extra vote."""

from collections.abc import Iterator
from dataclasses import dataclass
from functools import lru_cache
from typing import Any

from parashar.contracts.panchang import whole_sign_lordships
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
    source_type: str = "BOOK_PASSAGE_UNVERIFIED"
    event_keys: tuple[str, ...] = ()


_PLANET_META: dict[str, dict[str, Any]] = {
    "SU": {
        "en": "Sun",
        "hi": "सूर्य",
        "topics": ("career", "public_status", "health", "family"),
        "theme_en": "authority, administrative responsibility, fatherly support, and vitality",
        "theme_hi": "अधिकार, प्रशासनिक दायित्व, पितृ-पक्ष का सहयोग और जीवन-ऊर्जा",
        "caution_en": "ego friction with seniors, strain on vitality, or delays in recognition",
        "caution_hi": "वरिष्ठों से वैचारिक तनाव, ऊर्जा में कमी या सम्मान में विलंब",
    },
    "MO": {
        "en": "Moon",
        "hi": "चन्द्र",
        "topics": ("family", "property", "health", "finance"),
        "theme_en": "emotional steadiness, domestic harmony, mother's wellbeing, and fluid income",
        "theme_hi": "मानसिक स्थिरता, पारिवारिक सुख, मातृ-पक्ष और आय का प्रवाह",
        "caution_en": "mental restlessness, domestic worry, or fluctuating cashflow",
        "caution_hi": "मानसिक अस्थिरता, घरेलू चिंता या आय में उतार-चढ़ाव",
    },
    "MA": {
        "en": "Mars",
        "hi": "मंगल",
        "topics": ("property", "career", "legal_disputes", "health"),
        "theme_en": "decisive action, property matters, technical courage, and competitive drive",
        "theme_hi": "निर्णायक साहस, भूमि-भवन विषय, तकनीकी क्षमता और प्रतिस्पर्धा में प्रगति",
        "caution_en": "impulsive disputes, physical strain, or friction in property and teamwork",
        "caution_hi": "आवेशजनित विवाद, शारीरिक थकान या भूमि व सहकर्मियों से मतभेद",
    },
    "ME": {
        "en": "Mercury",
        "hi": "बुध",
        "topics": ("education", "business", "finance", "relationships"),
        "theme_en": "analytical judgement, commerce, documentation, and constructive communication",
        "theme_hi": "बौद्धिक विवेक, व्यापार, लेखन-संवाद और व्यावहारिक समझ",
        "caution_en": "miscommunication, contractual ambiguity, or scattered attention",
        "caution_hi": "संवाद में भ्रम, दस्तावेज़ों में असावधानी या निर्णय में भटकाव",
    },
    "JU": {
        "en": "Jupiter",
        "hi": "गुरु",
        "topics": ("finance", "education", "children", "spiritual_growth", "public_status"),
        "theme_en": "wise counsel, dharmic growth, educational progress, children, and steady prosperity",
        "theme_hi": "विवेकपूर्ण मार्गदर्शन, शिक्षा, संतान, धर्म और स्थिर आर्थिक उन्नति",
        "caution_en": "over-optimism, delayed returns, or strain on advisory commitments",
        "caution_hi": "अत्यधिक अपेक्षा, परिणामों में विलंब या परामर्श-दायित्वों का दबाव",
    },
    "VE": {
        "en": "Venus",
        "hi": "शुक्र",
        "topics": ("marriage", "relationships", "finance", "property"),
        "theme_en": "marital harmony, creative refinement, comfort, vehicles, and financial ease",
        "theme_hi": "दांपत्य सौहार्द, कला-सृजन, वाहन-सुख और आर्थिक सहजता",
        "caution_en": "relationship strain, indulgence-driven expense, or unmet expectations",
        "caution_hi": "संबंधों में संवेदनशीलता, विलासिता पर व्यय या अपेक्षाओं का असंतुलन",
    },
    "SA": {
        "en": "Saturn",
        "hi": "शनि",
        "topics": ("career", "legal_disputes", "longevity_risk", "spiritual_growth"),
        "theme_en": "disciplined endurance, long-term career consolidation, service, and structured effort",
        "theme_hi": "अनुशासित परिश्रम, दीर्घकालीन करियर सुदृढ़ीकरण, सेवा और धैर्यपूर्ण सफलता",
        "caution_en": "heavy workload, slow progress, chronic fatigue, or structural delays",
        "caution_hi": "अत्यधिक कार्यभार, धीमी गति, थकान या संरचनात्मक विलंब",
    },
    "RA": {
        "en": "Rahu",
        "hi": "राहु",
        "topics": ("foreign_travel", "career", "finance", "business"),
        "theme_en": "ambition, unconventional opportunities, foreign connections, and sudden breakthroughs",
        "theme_hi": "महत्वाकांक्षा, नवीन अवसर, विदेश-संपर्क और अप्रत्याशित प्रगति",
        "caution_en": "restlessness, deceptive appearances, sudden reversals, or overreach",
        "caution_hi": "भ्रम की स्थिति, अस्थिरता, अचानक परिवर्तन या अति-महत्वाकांक्षा",
    },
    "KE": {
        "en": "Ketu",
        "hi": "केतु",
        "topics": ("spiritual_growth", "education", "foreign_travel", "health"),
        "theme_en": "introspection, research depth, spiritual detachment, and intuitive clarity",
        "theme_hi": "आत्मचिंतन, गहन शोध, आध्यात्मिक वैराग्य और सूक्ष्म अंतर्दृष्टि",
        "caution_en": "detachment from routine duties, sudden separation, or subtle anxiety",
        "caution_hi": "नियमित कार्यों से विरक्ति, अचानक अलगाव या अस्पष्ट चिंता",
    },
}


def _build_derived_passages(md: str, ad: str) -> tuple[Passage, ...]:
    """Generate Parashari / Laghu-Parashari conditional passages for an MD-AD pair.

    Explicitly tagged ``DERIVED_CLASSICAL`` (never masquerading as verbatim book quotes).
    """
    m_meta = _PLANET_META[md]
    a_meta = _PLANET_META[ad]
    topics = tuple(dict.fromkeys((*a_meta["topics"], *m_meta["topics"])))[:5]
    p_code = f"DRV-{md}-{ad}"
    return (
        Passage(
            f"{p_code}-01",
            ("exalted", "own", "moolatrikona", "vargottama", "yogakaraka", "shadbala_strong"),
            "SUPPORT",
            topics,
            (
                f"In {m_meta['en']} Mahadasha – {a_meta['en']} Antardasha, {a_meta['en']}'s dignified strength "
                f"supports {a_meta['theme_en']}."
            ),
            (
                f"{m_meta['hi']} महादशा – {a_meta['hi']} अन्तर्दशा में {a_meta['hi']} की बलवान स्थिति "
                f"{a_meta['theme_hi']} को सुदृढ़ करती है।"
            ),
            source_type="DERIVED_CLASSICAL",
        ),
        Passage(
            f"{p_code}-02",
            ("kendra", "trikona", "upachaya", "trikona_lord", "kendra_lord", "ashtakavarga_strong"),
            "SUPPORT",
            topics,
            (
                f"Favourable house placement or functional lordship of {a_meta['en']} channels "
                f"{m_meta['en']}–{a_meta['en']} timing toward constructive {a_meta['theme_en']}."
            ),
            (
                f"{a_meta['hi']} की शुभ भाव-स्थिति या कारक स्वामित्व {m_meta['hi']}–{a_meta['hi']} अवधि में "
                f"{a_meta['theme_hi']} की दिशा में सकारात्मक परिणाम देता है।"
            ),
            source_type="DERIVED_CLASSICAL",
        ),
        Passage(
            f"{p_code}-03",
            (
                "dashanath_friendly",
                "benefic_join",
                "benefic_aspect",
                "parivartana",
                "neecha_bhanga",
            ),
            "SUPPORT",
            topics,
            (
                f"Supportive Sambandha or benefic association between {m_meta['en']} and {a_meta['en']} "
                f"stabilizes results and mitigates friction."
            ),
            (
                f"{m_meta['hi']} और {a_meta['hi']} के मध्य मैत्री संबंध, शुभ युति या नीचभंग स्थिति "
                f"परिणामों को संतुलित और सहयोगी बनाती है।"
            ),
            source_type="DERIVED_CLASSICAL",
        ),
        Passage(
            f"{p_code}-04",
            (
                "debilitated",
                "combust",
                "enemy_sign",
                "dusthana",
                "dusthana_lord",
                "maraka_lord",
                "malefic_join",
                "malefic_aspect",
                "dashanath_6_8",
                "dashanath_2_12",
            ),
            "CAUTION",
            topics,
            (
                f"Affliction, dusthana placement, or 6/8–2/12 Dashanath tension for {a_meta['en']} warrants "
                f"care around {a_meta['caution_en']}."
            ),
            (
                f"{a_meta['hi']} की पीड़ित, नीच, त्रिक-भाव या ६/८–२/१२ दशानाथ संबंध की स्थिति में "
                f"{a_meta['caution_hi']} के प्रति सावधानी आवश्यक है।"
            ),
            source_type="DERIVED_CLASSICAL",
        ),
    )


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
            event_keys=("professional_recognition", "financial_gain"),
        ),
        Passage(
            "JDF-RA-RA-02",
            ("growth_house", "yogakaraka"),
            "SUPPORT",
            ("career", "wealth", "family"),
            "Initiative may help with competition, work and family responsibilities.",
            "अपने प्रयासों से प्रतिस्पर्धा, कामकाज और पारिवारिक दायित्वों में प्रगति के संकेत हैं।",
            event_keys=("financial_gain",),
        ),
        Passage(
            "JDF-RA-RA-03",
            ("benefic_join", "benefic_aspect", "node_exalted"),
            "SUPPORT",
            ("career", "wealth", "reputation", "relationships"),
            "The text links this placement with professional recognition, improved resources and partnership support.",
            "यह स्थिति कार्य में प्रतिष्ठा, संसाधनों में वृद्धि और जीवनसाथी के सहयोग से जुड़ी है।",
            event_keys=("promotion", "professional_recognition", "financial_gain"),
        ),
        Passage(
            "JDF-RA-RA-04",
            ("difficult_house",),
            "CAUTION",
            ("family", "reputation", "property"),
            "The passage cautions about household security, trust and reputation.",
            "घर की सुरक्षा, आपसी विश्वास और प्रतिष्ठा को लेकर सतर्कता का संकेत है।",
            event_keys=("professional_recognition",),
        ),
        Passage(
            "JDF-RA-RA-05",
            ("node_debilitated", "malefic_join", "malefic_aspect"),
            "CAUTION",
            ("career", "wealth", "family"),
            "Work disruptions, business setbacks or tension with relatives may complicate progress.",
            "नौकरी में बदलाव, व्यापार में बाधा या परिजनों से मतभेद प्रगति को कठिन बना सकते हैं।",
            event_keys=("career_setbacks", "job_change"),
        ),
        Passage(
            "JDF-RA-RA-06",
            ("second_house",),
            "CAUTION",
            ("wealth",),
            "The text advises caution about depletion of savings.",
            "संचित धन में कमी की आशंका को देखते हुए खर्च में सावधानी का संकेत है।",
            event_keys=("financial_pressure",),
        ),
    ),
    ("RA", "JU"): (
        Passage(
            "JDF-RA-JU-01",
            ("own", "exalted", "kendra", "trikona", "own_d9", "exalted_d9", "moolatrikona"),
            "SUPPORT",
            ("career", "wealth", "reputation", "family", "travel", "property", "spiritual_growth"),
            "The passage links Jupiter’s placement with advancement at work, recognition and a chance to rebuild savings. It also mentions family support, vehicles, foreign travel and spiritual practice.",
            "गुरु की इस स्थिति को पदवृद्धि, प्रतिष्ठा और बचत में सुधार से जोड़ा गया है। परिवार का सहयोग, वाहन, विदेश यात्रा और पूजा-पाठ भी उल्लिखित हैं।",
            event_keys=(
                "promotion",
                "professional_recognition",
                "financial_gain",
                "vehicle_acquisition",
                "foreign_travel",
                "spiritual_development",
            ),
        ),
        Passage(
            "JDF-RA-JU-02",
            ("debilitated", "combust", "retrograde", "enemy_sign"),
            "CAUTION",
            ("career", "wealth", "reputation"),
            "Opposition at work, financial pressure and setbacks to recognition may qualify the reading.",
            "कामकाज में विरोध, धन पर दबाव और सम्मान में बाधा की आशंका भी ध्यान में रखें।",
            event_keys=("career_setbacks", "financial_pressure", "professional_recognition"),
        ),
    ),
}

for _md in DASHA_ORDER:
    for _ad in DASHA_ORDER:
        if (_md, _ad) not in PASSAGES:
            PASSAGES[(_md, _ad)] = _build_derived_passages(_md, _ad)


def pratyantar_passages(md: str, ad: str, pd: str) -> tuple[Passage, ...]:
    """Return derived Parashari conditional passages for any of the 729 MD-AD-PD paths."""
    m_meta = _PLANET_META[md]
    a_meta = _PLANET_META[ad]
    p_meta = _PLANET_META[pd]
    topics = tuple(dict.fromkeys((*p_meta["topics"], *a_meta["topics"])))[:4]
    code = f"DRV-PD-{md}-{ad}-{pd}"
    return (
        Passage(
            f"{code}-01",
            ("exalted", "own", "moolatrikona", "kendra", "trikona", "upachaya", "yogakaraka"),
            "SUPPORT",
            topics,
            (
                f"Sub-subperiod lord {p_meta['en']} in a supportive house or dignity activates "
                f"{p_meta['theme_en']} within {m_meta['en']}–{a_meta['en']}."
            ),
            (
                f"प्रत्यन्तरनाथ {p_meta['hi']} की शुभ भाव या बलवान स्थिति {m_meta['hi']}–{a_meta['hi']} "
                f"अवधि में {p_meta['theme_hi']} को सक्रिय करती है।"
            ),
            source_type="DERIVED_CLASSICAL",
        ),
        Passage(
            f"{code}-02",
            ("debilitated", "combust", "dusthana", "enemy_sign", "malefic_join", "malefic_aspect"),
            "CAUTION",
            topics,
            (
                f"Sub-subperiod lord {p_meta['en']} under affliction or dusthana placement advises "
                f"restraint around {p_meta['caution_en']}."
            ),
            (
                f"प्रत्यन्तरनाथ {p_meta['hi']} के पीड़ित या त्रिक-भाव स्थित होने से "
                f"{p_meta['caution_hi']} के विषय में संयम आवश्यक है।"
            ),
            source_type="DERIVED_CLASSICAL",
        ),
    )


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
            "source_type": (
                PASSAGES[(md, ad)][0].source_type if PASSAGES.get((md, ad)) else "NONE"
            ),
        }
        for md in DASHA_ORDER
        for ad in DASHA_ORDER
    ]
    return {
        "pairs": rows,
        "total": len(rows),
        "with_reference": sum(bool(r["reference_id"]) for r in rows),
        "with_conditions": sum(bool(r["passage_ids"]) for r in rows),
        "with_book_passages": sum(r["source_type"] == "BOOK_PASSAGE_UNVERIFIED" for r in rows),
        "with_derived_classical": sum(r["source_type"] == "DERIVED_CLASSICAL" for r in rows),
        "pd_combinations": len(DASHA_ORDER) ** 3,
        "source": SOURCE,
        "lagna_scenarios": len(DASHA_ORDER) ** 3 * 12,
        "ad_pd_pairs": len(DASHA_ORDER) ** 2,
        "explicit_triples": 0,
        "bphs_reference_edition": BPHS_EDITION,
    }


# Locators in this PDF only. These are research references, not citations
# verified against the derived interpretations or new scoring evidence.
BPHS_EDITION = "https://vedic-astro.s3.amazonaws.com/books/bhrihat_parasara_hora_shastra.pdf"
_CHAPTER_ORDER = ("SU", "MO", "MA", "RA", "JU", "SA", "ME", "KE", "VE")


# Representative verses in AD order starting with the MD lord. Look up
# the surrounding passage for qualifications, exceptions and remedies.
_MD_AD_LOCATORS = {
    "SU": (1, 6, 15, 23, 32, 40, 54, 58, 65),
    "MO": (1, 7, 13, 22, 32, 39, 47, 53, 65),
    "MA": (1, 9, 15, 23, 36, 48, 55, 64, 70),
    "RA": (1, 8, 21, 30, 40, 46, 60, 68, 76),
    "JU": (1, 8, 20, 32, 39, 51, 58, 65, 72),
    "SA": (1, 8, 16, 24, 37, 43, 55, 63, 71),
    "ME": (1, 6, 13, 20, 26, 36, 47, 56, 67),
    "KE": (1, 7, 16, 25, 37, 45, 51, 61, 69),
    "VE": (1, 12, 21, 30, 36, 45, 52, 60, 67),
}


def dasha_lagna_scenario(md: str, ad: str, pd: str, lagna: int) -> dict[str, Any]:
    """Resolve one path, preserving the distinct scopes of the two pairs."""
    if any(lord not in DASHA_ORDER for lord in (md, ad, pd)):
        raise ValueError("Unknown Vimshottari lord")
    groups = PASSAGES[md, ad]
    subgroups = pratyantar_passages(md, ad, pd)
    # Chapter 61 starts with a calculation verse. Each block then starts
    # with the AD lord as its first PD, cycling through all nine lords.
    md_index = _CHAPTER_ORDER.index(md)
    ad_index = _CHAPTER_ORDER.index(ad)
    pd_offset = (_CHAPTER_ORDER.index(pd) - ad_index) % 9
    return {
        "scenario_id": f"{md}-{ad}-{pd}-L{lagna:02d}",
        "md": md,
        "ad": ad,
        "pd": pd,
        "lagna": lagna,
        "lordships": whole_sign_lordships(lagna),
        "md_ad_source": groups[0].source_type,
        "md_ad_passage_ids": [g.id for g in groups],
        "ad_pd_source": subgroups[0].source_type,
        "pd_passage_ids": [g.id for g in subgroups],
        "explicit_triple": False,
        "reference_status": "LOCATOR_ONLY",
        "md_ad_chapter": 52 + md_index,
        "md_ad_verse": _MD_AD_LOCATORS[md][(ad_index - md_index) % 9],
        "ad_pd_chapter": 61,
        "ad_pd_verse": 2 + 9 * ad_index + pd_offset,
    }


def iter_dasha_lagna_matrix(
    *,
    md: str | None = None,
    ad: str | None = None,
    pd: str | None = None,
    lagna: int | None = None,
) -> Iterator[dict[str, Any]]:
    """Enumerate in Vimshottari order, rotating each child cycle to its parent."""

    def cycle(start: str, selected: str | None) -> tuple[str, ...]:
        if selected is not None:
            return (selected,)
        i = DASHA_ORDER.index(start)
        return DASHA_ORDER[i:] + DASHA_ORDER[:i]

    for m in cycle(DASHA_ORDER[0], md):
        for a in cycle(m, ad):
            for p in cycle(a, pd):
                for asc in range(1, 13) if lagna is None else (lagna,):
                    yield dasha_lagna_scenario(m, a, p, asc)
