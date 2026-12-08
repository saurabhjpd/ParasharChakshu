"""Sprint 3.3: Connected Dasha–Antardasha–Pratyantar Judgement Engine."""

from __future__ import annotations

from typing import Any


def judge_dasha_period(
    vim_lords: list[str],
    graha_judgements: dict[str, dict[str, Any]],
    varga_concordance: dict[str, dict[str, Any]],
    period_interaction: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Evaluate MD, AD, and PD lords without forcing binary favorable/unfavorable labels."""
    md = vim_lords[0] if len(vim_lords) > 0 else "SU"
    ad = vim_lords[1] if len(vim_lords) > 1 else md
    pd = vim_lords[2] if len(vim_lords) > 2 else ad
    sk = vim_lords[3] if len(vim_lords) > 3 else None

    def _lord_eval(pid: str) -> dict[str, Any]:
        gj = graha_judgements.get(pid, {})
        fp = gj.get("functional_profile", {})
        dg = gj.get("dignity", {})
        return {
            "planet": pid,
            "functional_role": fp.get("role", "NEUTRAL"),
            "houses_owned": fp.get("houses_owned", []),
            "occupied_house": dg.get("house_whole"),
            "rashi_dignity": dg.get("rashi_dignity", "NEUTRAL"),
            "dispositor_chain": gj.get("dispositor_chain", []),
            "nakshatra_lord": gj.get("nakshatra_relationship", {}).get("nakshatra_lord"),
            "afflictions": gj.get("afflictions", []),
            "protective_factors": gj.get("protective_factors", []),
        }

    md_e, ad_e, pd_e = _lord_eval(md), _lord_eval(ad), _lord_eval(pd)
    inter = (period_interaction or {}).get("interaction", {})
    sambandha = bool(inter.get("sambandha_present", False))

    roles = {md_e["functional_role"], ad_e["functional_role"]}
    if "YOGAKARAKA" in roles or "BENEFIC" in roles:
        if "MALEFIC" in roles or md_e["afflictions"] or ad_e["afflictions"]:
            tone = "MIXED_CONSTRUCTIVE"
        else:
            tone = "SUPPORTIVE"
    elif "MALEFIC" in roles:
        tone = "CHALLENGING_REQUIRES_DISCIPLINE"
    else:
        tone = "MIXED_CONTEXTUAL"

    return {
        "lords": {"md": md, "ad": ad, "pd": pd, "sookshma": sk},
        "evaluations": {"md": md_e, "ad": ad_e, "pd": pd_e},
        "sambandha_present": sambandha,
        "activated_houses": sorted(
            {
                *md_e["houses_owned"],
                *ad_e["houses_owned"],
                *pd_e["houses_owned"],
            }
        ),
        "varga_confirmation": varga_concordance,
        "overall_tone": tone,
    }
