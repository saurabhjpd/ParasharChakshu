"""Runtime loader for the permanent BPHS Dasha Passage Status Register (171 passages).

Provides fast indexed lookup for:
- 9 Mahadasha passages (BPHS Ch. 47)
- 81 MD-AD passages (BPHS Ch. 52-60)
- 81 AD-PD passages (BPHS Ch. 61)
- All 729 MD-AD-PD pathways and 8,748 MD-AD-PD-Lagna scenarios (composed transparently).
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

from parashar.contracts.panchang import whole_sign_lordships
from parashar.contracts.zodiac import DASHA_ORDER

_REGISTER_PATH = Path(__file__).parent / "dasha_passage_register.json"


@lru_cache(maxsize=1)
def load_dasha_register() -> dict[str, Any]:
    from parashar.knowledge.pg_backend_bridge import (
        active_backend_mode,
        active_release_code,
        pg_load_dasha_passages,
        record_shadow_diff,
    )

    mode = active_backend_mode()
    if mode == "postgres":
        return pg_load_dasha_passages(active_release_code())
    data: dict[str, Any] = json.loads(_REGISTER_PATH.read_text(encoding="utf-8"))
    if mode == "shadow":
        pg_data = pg_load_dasha_passages(active_release_code())
        record_shadow_diff("bphs_dasha_loader.load_dasha_register", len(data.get("passages", [])), len(pg_data.get("passages", [])))
    return data


@lru_cache(maxsize=1)
def _indexes() -> tuple[
    dict[str, dict[str, Any]],
    dict[tuple[str, str], dict[str, Any]],
    dict[tuple[str, str], dict[str, Any]],
]:
    md_idx: dict[str, dict[str, Any]] = {}
    md_ad_idx: dict[tuple[str, str], dict[str, Any]] = {}
    ad_pd_idx: dict[tuple[str, str], dict[str, Any]] = {}
    for p in load_dasha_register()["passages"]:
        scope = p["scope"]
        if scope == "MD_ONLY":
            md_idx[p["md"]] = p
        elif scope == "MD_AD":
            md_ad_idx[(p["md"], p["ad"])] = p
        elif scope == "AD_PD":
            ad_pd_idx[(p["ad"], p["pd"])] = p
    return md_idx, md_ad_idx, ad_pd_idx


def get_mahadasha_passage(md: str) -> dict[str, Any] | None:
    return _indexes()[0].get(md)


def get_md_ad_passage(md: str, ad: str) -> dict[str, Any] | None:
    return _indexes()[1].get((md, ad))


def get_ad_pd_passage(ad: str, pd: str) -> dict[str, Any] | None:
    return _indexes()[2].get((ad, pd))


def resolve_dasha_lagna_scenario(md: str, ad: str, pd: str, lagna_sign: int) -> dict[str, Any]:
    """Resolve one of the 8,748 MD x AD x PD x Lagna scenarios dynamically."""
    if not (1 <= lagna_sign <= 12):
        raise ValueError(f"lagna_sign must be 1..12, got {lagna_sign}")
    p_md = get_mahadasha_passage(md)
    p_md_ad = get_md_ad_passage(md, ad)
    p_ad_pd = get_ad_pd_passage(ad, pd)
    lordships = whole_sign_lordships(lagna_sign)
    applicable = [p for p in (p_md, p_md_ad, p_ad_pd) if p is not None]
    return {
        "md": md,
        "ad": ad,
        "pd": pd,
        "lagna_sign": lagna_sign,
        "composition": "MD_ONLY + MD_AD + AD_PD (no fabricated explicit triple)",
        "md_lordships": list(lordships.get(md, ())),
        "ad_lordships": list(lordships.get(ad, ())),
        "pd_lordships": list(lordships.get(pd, ())),
        "passage_ids": [p["passage_id"] for p in applicable],
        "condition_count": sum(p["condition_count"] for p in applicable),
        "outcome_count": sum(p["outcome_count"] for p in applicable),
        "scoring_eligibility": False,
        "expert_review_status": "NOT_REVIEWED",
    }


def register_summary() -> dict[str, Any]:
    meta: dict[str, Any] = dict(load_dasha_register()["meta"])
    meta["lagna_scenarios"] = len(DASHA_ORDER) ** 3 * 12
    meta["pathways_729"] = len(DASHA_ORDER) ** 3
    return meta
