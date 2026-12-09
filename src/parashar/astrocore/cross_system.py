"""Cross-System Intelligence & Prediction Evidence Explorer (Workstreams 3 & 4)."""

from __future__ import annotations

from typing import Any


def build_evidence_explorer_tree(
    domain: str,
    domain_data: dict[str, Any],
    kp_data: dict[str, Any],
    jaimini_data: dict[str, Any],
    period_interaction: dict[str, Any],
    ranked_insights: list[dict[str, Any]],
) -> dict[str, Any]:
    """Build a structured, explorable Evidence Tree for a life domain."""
    promise = round(float(domain_data.get("natal_promise_score", 0.5)) * 100, 1)
    capacity = round(float(domain_data.get("delivery_capacity_score", 0.5)) * 100, 1)
    affliction = round(float(domain_data.get("affliction_load", 0.0)) * 100, 1)
    activation = round(float(domain_data.get("activation_score", 0.5)) * 100, 1)

    domain_houses = {
        "marriage": [7, 2, 11],
        "career": [10, 6, 11, 2],
        "wealth": [2, 11, 5, 9],
        "education": [4, 5, 9, 2],
        "family": [2, 4, 9],
    }.get(domain.lower(), [1, 10])

    kp_sigs = {
        f"H{h}": kp_data.get("significators", {}).get(h, [])
        for h in domain_houses
        if h in (kp_data.get("significators") or {})
    }

    md_raw = period_interaction.get("md", "-")
    ad_raw = period_interaction.get("ad", "-")
    pd_raw = period_interaction.get("pd", "-")
    md = md_raw.get("planet", "-") if isinstance(md_raw, dict) else md_raw
    ad = ad_raw.get("planet", "-") if isinstance(ad_raw, dict) else ad_raw
    pd = pd_raw.get("planet", "-") if isinstance(pd_raw, dict) else pd_raw

    refs = [
        {
            "rule_id": it.get("rule_id"),
            "source": it.get("provenance", {}).get("source_text", "BPHS"),
            "ref": it.get("provenance", {}).get("reference", ""),
            "tier": it.get("tier", "B"),
        }
        for it in ranked_insights[:6]
        if it.get("rule_id")
    ]

    return {
        "domain": domain,
        "tree": {
            "natal_promise": {
                "score_pct": promise,
                "delivery_capacity_pct": capacity,
                "houses": domain_houses,
            },
            "activation": {
                "score_pct": activation,
                "md": md,
                "ad": ad,
                "pd": pd,
            },
            "contradictions_and_affliction": {
                "affliction_load_pct": affliction,
                "notes": domain_data.get("opposing", [])[:4],
            },
            "cross_system_corroboration": {
                "jaimini_karakas": [
                    f"{c['karaka']}:{c['planet']}"
                    for c in (jaimini_data.get("chara_karakas") or [])[:4]
                ],
                "kp_house_significators": kp_sigs,
            },
            "classical_references": refs,
            "final_assessment": {
                "composite_score": domain_data.get("score", 50),
                "outlook": domain_data.get("outlook", {}),
            },
        },
    }


def evaluate_cross_system(
    *,
    domain: str,
    domain_data: dict[str, Any],
    kp_data: dict[str, Any],
    jaimini_data: dict[str, Any],
    varga_concordance: dict[str, Any] | None,
    period_interaction: dict[str, Any],
    varshaphal: dict[str, Any] | None = None,
    ranked_insights: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Compare Parashari, Varga, Jaimini, KP, Dasha, and Tajika without naive vote-counting."""
    dom = domain.lower()
    promise = float(domain_data.get("natal_promise_score", 0.5))
    activation = float(domain_data.get("activation_score", 0.5))
    affliction = float(domain_data.get("affliction_load", 0.0))

    parashari_stance = (
        "SUPPORTIVE" if promise >= 0.6 else ("MIXED" if promise >= 0.45 else "CAUTIOUS")
    )

    # Varga corroboration (D9 for marriage/general, D10 for career, D24 for education)
    varga_key = {"marriage": "D9", "career": "D10", "education": "D24"}.get(dom, "D9")
    v_status = (varga_concordance or {}).get(varga_key, {}).get("status", "UNAVAILABLE")
    varga_stance = (
        "SUPPORTIVE"
        if v_status == "CONFIRMS"
        else ("CAUTIOUS" if v_status == "CONTRADICTS" else "MIXED")
    )

    # Jaimini check (AK-AmK or DK-UL connectivity)
    j_prof = jaimini_data.get("jaimini_profile") or jaimini_data
    if dom == "marriage":
        j_conn = bool(j_prof.get("dk_ul_connected"))
        j_detail = (
            "Darakaraka & Upapada Lagna connected"
            if j_conn
            else "Darakaraka & Upapada Lagna independent"
        )
    else:
        j_conn = bool(j_prof.get("ak_amk_connected"))
        j_detail = (
            "Atmakaraka & Amatyakaraka connected"
            if j_conn
            else "Atmakaraka & Amatyakaraka independent"
        )
    jaimini_stance = "SUPPORTIVE" if j_conn else "MIXED"

    # KP significator coverage for domain houses
    target_h = {"marriage": (2, 7, 11), "career": (2, 6, 10, 11), "wealth": (2, 6, 11)}.get(
        dom, (1, 9, 10)
    )
    sig_map = kp_data.get("significators") or {}
    sig_counts = [len(sig_map.get(h, [])) for h in target_h]
    kp_stance = "SUPPORTIVE" if sum(sig_counts) >= len(target_h) * 2 else "MIXED"

    # Dasha activation
    dasha_stance = (
        "SUPPORTIVE" if activation >= 0.6 else ("MIXED" if activation >= 0.45 else "CAUTIOUS")
    )

    # Tajika annual check
    vp_tier = (varshaphal or {}).get("tier")
    tajika_stance = (
        "SUPPORTIVE"
        if vp_tier == "FAVORABLE"
        else ("CAUTIOUS" if vp_tier == "CAUTIONARY" else "MIXED")
    )

    md_raw = period_interaction.get("md", "-")
    ad_raw = period_interaction.get("ad", "-")
    md_lbl = md_raw.get("planet", "-") if isinstance(md_raw, dict) else md_raw
    ad_lbl = ad_raw.get("planet", "-") if isinstance(ad_raw, dict) else ad_raw
    methods = [
        {
            "method": "Parashari",
            "stance": parashari_stance,
            "detail": f"Promise={promise:.2f}, Affliction={affliction:.2f}",
        },
        {
            "method": f"Varga ({varga_key})",
            "stance": varga_stance,
            "detail": f"Concordance={v_status}",
        },
        {"method": "Jaimini", "stance": jaimini_stance, "detail": j_detail},
        {
            "method": "KP",
            "stance": kp_stance,
            "detail": f"Houses {target_h} significator counts={sig_counts}",
        },
        {
            "method": "Dasha Activation",
            "stance": dasha_stance,
            "detail": f"MD={md_lbl} / AD={ad_lbl}",
        },
        {
            "method": "Tajika Varshaphal",
            "stance": tajika_stance,
            "detail": f"Annual tier={vp_tier or 'N/A'}",
        },
    ]

    agreements = [m["method"] for m in methods if m["stance"] == "SUPPORTIVE"]
    disagreements = [m["method"] for m in methods if m["stance"] == "CAUTIOUS"]
    missing = [m["method"] for m in methods if "UNAVAILABLE" in m["detail"] or "N/A" in m["detail"]]

    explorer = build_evidence_explorer_tree(
        dom,
        domain_data,
        kp_data,
        jaimini_data,
        period_interaction,
        ranked_insights or [],
    )

    return {
        "domain": dom,
        "methods": methods,
        "agreements": agreements,
        "disagreements": disagreements,
        "missing_evidence": missing,
        "methodology_note": (
            "Methods operate under distinct assumptions (Whole-Sign Parashari, Divisional Varga, "
            "Jaimini Karaka/Arudha, Placidus KP Sub-Lord, Tajika Solar Return) and are not "
            "statistically independent; disagreements are surfaced explicitly rather than averaged."
        ),
        "evidence_explorer": explorer,
    }
