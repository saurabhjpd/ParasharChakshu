"""V14 + V16: Unified Natal + Varga + MD-AD-PD + Gochara/Ashtakavarga Timing Synthesis.

Strictly qualitative and evidence-preserving (affects_score=False):
- Never manufactures a dated prediction without active Dasha evidence.
- Preserves opposing signals instead of cancelling them silently.
- Reports explicit missing inputs (UNAVAILABLE) rather than defaulting to optimistic values.
"""

from __future__ import annotations

from typing import Any

# Classical Parashari Graha Drishti offsets (inclusive whole-sign house count from planet house)
_ASPECT_OFFSETS: dict[str, tuple[int, ...]] = {
    "JU": (1, 5, 7, 9),
    "SA": (1, 3, 7, 10),
    "MA": (1, 4, 7, 8),
}


def _houses_influenced(planet_id: str, house: int | None) -> set[int]:
    if house is None or not (1 <= int(house) <= 12):
        return set()
    h = int(house)
    offsets = _ASPECT_OFFSETS.get(planet_id, (1, 7))
    return {((h - 1 + off - 1) % 12) + 1 for off in offsets}


def evaluate_gochara_ashtakavarga_timing(
    *,
    domain_houses: list[int] | tuple[int, ...],
    jupiter_house: int | None = None,
    saturn_house: int | None = None,
    sav_by_house: dict[int, int] | None = None,
    bav_jupiter: dict[int, int] | None = None,
    bav_saturn: dict[int, int] | None = None,
) -> dict[str, Any]:
    """Evaluate V16 Double Transit (Jupiter + Saturn) and Ashtakavarga support for target houses."""
    if jupiter_house is None and saturn_house is None:
        return {
            "status": "UNAVAILABLE",
            "double_transit_houses": [],
            "jupiter_houses": [],
            "saturn_houses": [],
            "sav_band": "UNAVAILABLE",
            "jupiter_bav": None,
            "saturn_bav": None,
            "reason": "Transit positions for Jupiter and Saturn were not supplied.",
            "affects_score": False,
        }
    targets = {int(h) for h in domain_houses if 1 <= int(h) <= 12}
    ju_inf = _houses_influenced("JU", jupiter_house)
    sa_inf = _houses_influenced("SA", saturn_house)
    ju_hits = sorted(targets & ju_inf)
    sa_hits = sorted(targets & sa_inf)
    double_hits = sorted(targets & ju_inf & sa_inf)

    # BPHS ch. 72 vv. 3–6 classifies individual houses. The mean is
    # descriptive engineering context only and requires complete coverage.
    sav_vals = [int(sav_by_house[h]) for h in targets if sav_by_house and h in sav_by_house]
    house_bands = {
        h: ("STRONG" if sav_by_house[h] > 30 else "AVERAGE" if sav_by_house[h] >= 25 else "BELOW_AVERAGE")
        for h in sorted(targets) if sav_by_house and h in sav_by_house
    }
    if sav_vals and len(sav_vals) == len(targets):
        sav_avg = sum(sav_vals) / len(sav_vals)
        sav_band = "STRONG" if sav_avg > 30 else ("AVERAGE" if sav_avg >= 25 else "BELOW_AVERAGE")
    else:
        sav_avg = None
        sav_band = "UNAVAILABLE"

    ju_bav = (
        int(bav_jupiter[jupiter_house])
        if (bav_jupiter and jupiter_house in bav_jupiter)
        else None
    )
    sa_bav = (
        int(bav_saturn[saturn_house])
        if (bav_saturn and saturn_house in bav_saturn)
        else None
    )

    if double_hits:
        status = "DOUBLE_TRANSIT_ACTIVE"
        reason = f"Jupiter and Saturn both aspect/occupy domain house(s) {double_hits}."
    elif ju_hits:
        status = "JUPITER_SUPPORT_ONLY"
        reason = f"Jupiter activates house(s) {ju_hits}; Saturn double-transit absent."
    elif sa_hits:
        status = "SATURN_PRESSURE_ONLY"
        reason = f"Saturn activates house(s) {sa_hits}; Jupiter double-transit absent."
    else:
        status = "NO_MAJOR_TRANSIT_TRIGGER"
        reason = "Neither Jupiter nor Saturn transits/aspects the primary domain houses."

    return {
        "status": status,
        "double_transit_houses": double_hits,
        "jupiter_houses": ju_hits,
        "saturn_houses": sa_hits,
        "sav_house_bands": house_bands,
        "sav_house_source": "BPHS_CH72_V3_6_UNREVIEWED",
        "sav_mean": round(sav_avg, 2) if sav_avg is not None else None,
        "sav_band": sav_band,
        "jupiter_bav": ju_bav,
        "saturn_bav": sa_bav,
        "reason": reason,
        "affects_score": False,
    }


def synthesize_event_prediction(
    event_record: dict[str, Any],
    domain_judgements: dict[str, Any],
    *,
    transit: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """V14+V16 unified synthesis: Natal + Varga + MD-AD-PD + Gochara/Ashtakavarga."""
    src_domains = list(event_record.get("source_domains") or ())
    doms = domain_judgements.get("domains") or {}
    period = event_record.get("active_period") or domain_judgements.get("active_period") or {}

    natal_state = str(event_record.get("natal_state") or "NONE")
    activation_state = str(event_record.get("activation_state") or "TIMING_UNCONFIRMED")
    conflict_state = str(event_record.get("conflict_state") or "NONE")
    varga_conf = event_record.get("varga_confirmation") or {"status": "UNAVAILABLE"}
    varga_status = str(varga_conf.get("status") or "UNAVAILABLE")
    cap_tier = str(event_record.get("effective_capacity_tier") or "UNAVAILABLE")

    # Collect primary houses across source domains for Gochara/Ashtakavarga timing
    houses: list[int] = []
    for dk in src_domains:
        for h in (doms.get(dk) or {}).get("houses") or ():
            if int(h) not in houses:
                houses.append(int(h))

    t = transit or {}
    timing = evaluate_gochara_ashtakavarga_timing(
        domain_houses=houses,
        jupiter_house=t.get("jupiter_house"),
        saturn_house=t.get("saturn_house"),
        sav_by_house=t.get("sav_by_house"),
        bav_jupiter=t.get("bav_jupiter"),
        bav_saturn=t.get("bav_saturn"),
    )

    # Strict hierarchical synthesis tier (never fabricates timing without Dasha evidence)
    if conflict_state == "CONFLICTING":
        tier = "CONFLICTING_SIGNALS"
    elif activation_state == "ACTIVE_PERIOD_EVIDENCE":
        if timing["status"] == "DOUBLE_TRANSIT_ACTIVE" and varga_status == "CONFIRMS":
            tier = "FULL_CONFLUENCE_CONFIRMED"
        elif timing["status"] == "DOUBLE_TRANSIT_ACTIVE":
            tier = "DASHA_PLUS_DOUBLE_TRANSIT"
        elif varga_status == "CONFIRMS":
            tier = "DASHA_PLUS_VARGA_CONFIRMED"
        else:
            tier = "DASHA_ACTIVE"
    elif natal_state != "NONE":
        tier = "NATAL_PLUS_VARGA" if varga_status == "CONFIRMS" else "NATAL_ONLY"
    else:
        tier = "INSUFFICIENT_DATA"

    return {
        "event": event_record.get("event"),
        "label": event_record.get("label"),
        "active_period": period,
        "synthesis_tier": tier,
        "natal_state": natal_state,
        "varga_status": varga_status,
        "capacity_tier": cap_tier,
        "activation_state": activation_state,
        "conflict_state": conflict_state,
        "transit_timing": timing,
        "domain_evidence_summary": list(event_record.get("supporting_domain_evidence_summary") or ()),
        "source_domains": src_domains,
        "houses": houses,
        "affects_score": False,
        "scoring_eligibility": False,
        "expert_review_status": "NOT_REVIEWED",
    }
