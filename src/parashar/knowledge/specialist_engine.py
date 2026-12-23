"""Decoupled Specialist (Prasna, Muhurta, Tajika, Samhita) & Experimental (KP, Nadi) loaders."""

from __future__ import annotations

import gzip
import json
from functools import lru_cache
from pathlib import Path
from typing import Any, Literal

from parashar.contracts.zodiac import NAKSHATRAS

_SPECIALIST_FILES: dict[str, str] = {
    "PRASNA": "rules_prasna.json",
    "MUHURTA": "rules_muhurta.json",
    "TAJIKA": "rules_tajika.json",
    "SAMHITA": "rules_samhita.json",
}


def load_specialist_bank(
    system: Literal["PRASNA", "MUHURTA", "TAJIKA", "SAMHITA"],
) -> list[dict[str, Any]]:
    """Load a decoupled specialist knowledge bank without mixing into Parashari natal rules."""
    fname = _SPECIALIST_FILES.get(system.upper())
    if not fname:
        raise ValueError(f"Unknown specialist system: {system}")
    path = Path(__file__).parent / "specialist" / fname
    data: list[dict[str, Any]] = json.loads(path.read_text(encoding="utf-8"))
    return data


def load_experimental_bank(
    tradition: Literal["KP", "NADI"],
    *,
    opt_in: bool = False,
) -> list[dict[str, Any]]:
    """Load experimental KP/Nadi rules ONLY when explicitly opted-in."""
    if not opt_in:
        return []
    path = Path(__file__).parent / "experimental" / "rules_kp_nadi.json"
    data: list[dict[str, Any]] = json.loads(path.read_text(encoding="utf-8"))
    target_sys = f"EXPERIMENTAL_{tradition.upper()}"
    return [r for r in data if r.get("system") == target_sys]


DEFAULT_CONNECTIVE_CONFIG: dict[str, Any] = {
    "rahu_kala_weekday_order": [8, 2, 7, 5, 6, 4, 3],
    "abhijit_avoid_wednesday": True,
    "tajika_deeptamsha_orbs": {
        "SU": 15.0,
        "MO": 12.0,
        "MA": 8.0,
        "ME": 7.0,
        "JU": 9.0,
        "VE": 7.0,
        "SA": 9.0,
    },
    "mudda_dasha_year_days": 365.25,
    "chara_dasha_school": "KN_RAO",
    "karaka_scheme": 7,
}

_EXCLUDED_DOMAIN_TERMS: tuple[str, ...] = (
    "health",
    "medical",
    "disease",
    "illness",
    "lifespan",
    "longevity",
    "death",
    "pregnancy",
    "fertility",
    "gender",
    "putra saham",
    "roga saham",
    "mrityu saham",
    "naidhana",
)


def _infer_aspect_system(rule: dict[str, Any]) -> str:
    explicit = str(rule.get("aspect_system", "")).strip().lower()
    if explicit in ("parashari", "tajika", "jaimini"):
        return explicit
    bank = str(rule.get("bank", "")).strip().lower()
    if bank == "tajika":
        return "tajika"
    if bank == "jaimini":
        return "jaimini"
    return "parashari"


def check_excluded_domain(topic: str) -> dict[str, Any]:
    """R-03 guard: decline mapping for excluded domains (health, lifespan, pregnancy, gender)."""
    low = topic.strip().lower()
    matched = [t for t in _EXCLUDED_DOMAIN_TERMS if t in low]
    if matched:
        return {
            "allowed": False,
            "reason": "R03_EXCLUDED_DOMAIN",
            "matched_terms": matched,
            "message": "Excluded domain per R-03 safety policy; consult a qualified professional.",
        }
    return {"allowed": True, "matched_terms": []}


def load_connective_rules(
    bank: str | None = None,
    *,
    include_drafts: bool = False,
) -> dict[str, Any]:
    """Load the connective corpora (97 rules across batches 1-3) with strict draft gating."""
    base = Path(__file__).parent
    rules: list[dict[str, Any]] = []
    meta_list: list[dict[str, Any]] = []
    for fname in (
        "connective_rules_33.json",
        "connective_rules_batch2.json",
        "connective_rules_batch3.json",
        "connective_rules_batch4_matrices.json",
        "connective_rules_batch5_rich.json",
    ):
        payload: dict[str, Any] = json.loads((base / fname).read_text(encoding="utf-8"))
        meta_list.append(payload.get("meta", {}))
        for raw in payload.get("rules", []):
            r = dict(raw)
            r["aspect_system"] = _infer_aspect_system(r)
            rules.append(r)
    if bank:
        target = bank.strip().lower()
        rules = [r for r in rules if str(r.get("bank", "")).lower() == target]
    if not include_drafts:
        rules = [r for r in rules if not bool(r.get("draft", False))]
    return {
        "meta": meta_list[0] if meta_list else {},
        "batches": meta_list,
        "config": dict(DEFAULT_CONNECTIVE_CONFIG),
        "include_drafts": include_drafts,
        "count": len(rules),
        "rules": rules,
    }


def validate_connective_graph() -> dict[str, Any]:
    """Validate requires/modulates DAG (reject cycles) and aspect_system tagging."""
    data = load_connective_rules(include_drafts=True)
    rules: list[dict[str, Any]] = data["rules"]
    by_id = {r["id"]: r for r in rules}
    state: dict[str, int] = {}  # 0=unvisited, 1=visiting, 2=done

    def dfs(rid: str) -> None:
        st = state.get(rid, 0)
        if st == 1:
            raise ValueError(f"Cycle detected in connective rule graph at {rid}")
        if st == 2:
            return
        state[rid] = 1
        rule = by_id.get(rid)
        if rule:
            for dep in (*rule.get("requires", ()), *rule.get("modulates", ())):
                if dep in by_id:
                    dfs(dep)
        state[rid] = 2

    for rid in by_id:
        dfs(rid)

    aspect_counts: dict[str, int] = {"parashari": 0, "tajika": 0, "jaimini": 0}
    draft_count = 0
    for r in rules:
        aspect_counts[r["aspect_system"]] = aspect_counts.get(r["aspect_system"], 0) + 1
        if r.get("draft", False):
            draft_count += 1

    return {
        "total_rules": len(rules),
        "published_rules": len(rules) - draft_count,
        "draft_rules": draft_count,
        "acyclic": True,
        "aspect_system_counts": aspect_counts,
        "config": dict(DEFAULT_CONNECTIVE_CONFIG),
    }


@lru_cache(maxsize=1)
def _load_legacy_gz() -> dict[str, Any]:
    path = Path(__file__).parent / "legacy_imported_corpus.json.gz"
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        data: dict[str, Any] = json.load(fh)
        return data


def load_legacy_imported_corpus(
    source: str | None = None,
    table: str | None = None,
    q: str | None = None,
    limit: int = 50,
) -> dict[str, Any]:
    """Query the isolated 7,744-row legacy corpus (HorExPro + Kundli-Pro) without mixing into R-03 rules."""
    data = _load_legacy_gz()
    rows: list[dict[str, Any]] = data.get("rows", [])
    if source:
        src_u = source.strip().upper()
        rows = [r for r in rows if str(r.get("legacy_source", "")).upper() == src_u]
    if table:
        tbl_l = table.strip().lower()
        rows = [r for r in rows if str(r.get("table", "")).lower() == tbl_l]
    if q:
        ql = q.strip().casefold()
        rows = [
            r
            for r in rows
            if ql in str(r.get("head", "")).casefold()
            or ql in str(r.get("val", "")).casefold()
            or ql in str(r.get("category", "")).casefold()
        ]
    return {
        "meta": data.get("meta", {}),
        "matched": len(rows),
        "returned": min(len(rows), limit),
        "rows": rows[:limit],
    }


@lru_cache(maxsize=1)
def _published_connective_by_id() -> dict[str, dict[str, Any]]:
    data = load_connective_rules(include_drafts=False)
    return {r["id"]: r for r in data["rules"]}


def evaluate_connective_for_chart(
    *,
    asc_sign: int,
    moon_nakshatra_idx: int,
    moon_pada: int,
    moon_sign: int,
    md_lord: str,
    ad_lord: str,
    ju_moon_house: int | None = None,
    sa_moon_house: int | None = None,
    muntha_house: int | None = None,
    mudda_lord: str | None = None,
    limit: int = 24,
) -> list[dict[str, Any]]:
    """Deterministically match published (draft=false) connective/matrix rules for a chart."""
    by_id = _published_connective_by_id()
    matched: list[dict[str, Any]] = []

    def _pick(rid: str) -> None:
        r = by_id.get(rid)
        if r is not None:
            matched.append(
                {
                    "id": r["id"],
                    "bank": r["bank"],
                    "aspect_system": r["aspect_system"],
                    "source": r["source"],
                    "locator": r["locator"],
                    "citation_status": r["citation_status"],
                    "hi": r["hi"],
                    "en": r["en"],
                    "requires": r.get("requires", []),
                    "modulates": r.get("modulates", []),
                }
            )

    # 1. Moon Nakshatra & Pada + Top Nakshatra Attributes
    if 1 <= moon_nakshatra_idx <= 27:
        _pick(f"NK-{moon_nakshatra_idx:02d}")
        if 1 <= moon_pada <= 4:
            pada_num = (moon_nakshatra_idx - 1) * 4 + moon_pada
            _pick(f"PADA-{pada_num:03d}")
        for attr_offset in (0, 3, 5, 9):  # Deity, Work, Relationships, Growth
            nkat_num = (moon_nakshatra_idx - 1) * 10 + attr_offset + 1
            _pick(f"NKAT-{nkat_num:03d}")

    # 2. Active Vimshottari MD x AD
    order_9 = ("SU", "MO", "MA", "ME", "JU", "VE", "SA", "RA", "KE")
    if md_lord in order_9 and ad_lord in order_9:
        mdad_num = order_9.index(md_lord) * 9 + order_9.index(ad_lord) + 1
        _pick(f"MDAD-{mdad_num:03d}")

    # 3. Lagna Functional Role + Key Bhava-in-Sign (1H, 7H, 10H)
    if 1 <= asc_sign <= 12:
        _pick(f"L-{asc_sign:02d}")
        for h in (1, 7, 10):
            sign_in_h = ((asc_sign - 1 + h - 1) % 12) + 1
            bhavs_num = (h - 1) * 12 + sign_in_h
            _pick(f"BHAVS-{bhavs_num:03d}")

    # 4. Jupiter & Saturn Gochara from Natal Moon
    if ju_moon_house and 1 <= ju_moon_house <= 12:
        goch_ju = 4 * 12 + ju_moon_house
        _pick(f"GOCH-{goch_ju:03d}")
    if sa_moon_house and 1 <= sa_moon_house <= 12:
        goch_sa = 6 * 12 + sa_moon_house
        _pick(f"GOCH-{goch_sa:03d}")

    # 5. The annual period must be observed independently of the natal MD.
    if muntha_house and 1 <= muntha_house <= 12 and mudda_lord in order_9:
        vph_num = (muntha_house - 1) * 9 + order_9.index(mudda_lord) + 1
        rid = f"VPH-{vph_num:03d}"
        row = by_id.get(rid, {})
        if row.get("muntha_house") == muntha_house and row.get("mudda_lord") == mudda_lord:
            _pick(rid)

    # 6. Core Published Connective Rules (Parashari/Timing + Jaimini)
    for rid in ("D-01", "D-02", "D-05", "N-02", "J-01", "J-02", "J-04", "J-06", "J-07"):
        _pick(rid)

    return matched[:limit]


_SIGN_NAMES = (
    "Aries",
    "Taurus",
    "Gemini",
    "Cancer",
    "Leo",
    "Virgo",
    "Libra",
    "Scorpio",
    "Sagittarius",
    "Capricorn",
    "Aquarius",
    "Pisces",
)


@lru_cache(maxsize=1)
def _event_reference_index() -> dict[tuple[str, Any, Any], str]:
    """Use the published matrix fields, independent of rule ordering."""
    index = {}
    for rid, row in _published_connective_by_id().items():
        if rid.startswith("BHAVS-"):
            key = ("house", row["house"], row["sign"])
        elif rid.startswith("GOCH-"):
            key = ("transit", row["planet"], row["house_from_moon"])
        elif rid.startswith("NKAT-"):
            key = ("moon", row["nakshatra"], row["attribute"])
        else:
            continue
        if key in index:
            raise ValueError(f"Ambiguous published matrix entry {key}")
        index[key] = rid
    return index


def event_reference_ids(
    intent: str,
    house_signs: dict[int, int],
    transit_houses: dict[str, int | None],
    moon_nakshatra: int | None,
) -> list[str]:
    """Match only the event's actual houses, significators and topical lunar attribute."""
    index = _event_reference_index()
    keys: list[tuple[str, Any, Any]] = [
        ("house", h, _SIGN_NAMES[s - 1])
        for h, s in house_signs.items()
        if h in range(1, 13) and s in range(1, 13)
    ]
    keys.extend(("transit", p, h) for p, h in transit_houses.items() if h in range(1, 13))
    attr = {"wealth": "Financial Habits", "education": "Learning & Skill"}.get(intent)
    if attr and moon_nakshatra and 1 <= moon_nakshatra <= 27:
        name = NAKSHATRAS[moon_nakshatra - 1][0]
        keys.append(("moon", "Moola" if name == "Mula" else name, attr))
    return sorted({index[key] for key in keys if key in index})


def event_reference_sources(ids: set[str]) -> dict[str, dict[str, Any]]:
    """Preserve conditions and caveats without presenting generated prose as evidence."""
    rows = _published_connective_by_id()
    fields = (
        "source",
        "locator",
        "citation_status",
        "condition",
        "exception",
        "requires",
        "modulates",
    )
    return {rid: {k: rows[rid].get(k) for k in fields} for rid in sorted(ids) if rid in rows}
