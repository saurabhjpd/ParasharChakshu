"""V12: D1–Varga Concordance Engine (all 16 Shodashvarga divisions, no silent defaults).

Fixes V11.2 audit findings:
- Absent D9/D10 stability no longer silently defaults to 1.0 (STABLE).
- Absent D7/D24/D30 stability no longer silently defaults to 0.0 (UNSTABLE).
- Absent D1 bhava bala_tier no longer silently defaults to "MODERATE".
- Both-negative (d1_ok=False, v_ok=False) now explicitly returns CONFIRMS_CAUTION.
"""

from __future__ import annotations

from typing import Any

# Canonical 16 Shodashvarga divisions (BPHS Ch. 6) mapped to (fact_key, d1_tier_key, stability_key).
VARGA_CONCORDANCE_MAP: dict[str, tuple[str, str | None, str]] = {
    "D1": ("bhava.1.bala_tier", None, "d1"),
    "D2": ("varga.d2.wealth_support", "bhava.2.bala_tier", "d2"),
    "D3": ("varga.d3.initiative_support", "bhava.3.bala_tier", "d3"),
    "D4": ("varga.d4.property_support", "bhava.4.bala_tier", "d4"),
    "D7": ("varga.d7.h5_lord_strong", "bhava.5.bala_tier", "d7"),
    "D9": ("varga.d9.h7_lord_strong", "bhava.7.bala_tier", "d9"),
    "D10": ("varga.d10.h10_lord_strong", "bhava.10.bala_tier", "d10"),
    "D12": ("varga.d12.parents_support", "bhava.9.bala_tier", "d12"),
    "D16": ("varga.d16.comfort_support", "bhava.4.bala_tier", "d16"),
    "D20": ("varga.d20.spiritual_support", "bhava.9.bala_tier", "d20"),
    "D24": ("varga.d24.study_houses_strong", "bhava.5.bala_tier", "d24"),
    "D27": ("varga.d27.strength_support", "bhava.1.bala_tier", "d27"),
    "D30": ("varga.d30.strength_vs_affliction", "bhava.1.bala_tier", "d30"),
    "D40": ("varga.d40.supplementary_support", "bhava.4.bala_tier", "d40"),
    "D45": ("varga.d45.supplementary_support", "bhava.9.bala_tier", "d45"),
    "D60": ("varga.d60.fine_grained_support", "bhava.1.bala_tier", "d60"),
}

_PRIMARY_FIVE = ("D9", "D10", "D24", "D7", "D30")


def _classify_varga(
    *,
    varga_code: str,
    fact_key: str,
    d1_tier_key: str | None,
    stab_key: str,
    nf: dict[str, Any],
    stability: dict[str, Any] | None,
    stability_threshold: float,
) -> dict[str, Any]:
    tiers = ("STRONG", "MODERATE", "WEAK")
    value = nf.get(fact_key)
    if (d1_tier_key is None and str(value).upper() not in tiers) or (
        d1_tier_key is not None and not isinstance(value, bool)
    ):
        return {
            "varga": varga_code,
            "status": "UNAVAILABLE",
            "confidence": None,
            "stability_known": False,
            "fact": fact_key,
            "reason": f"Missing divisional fact {fact_key}.",
        }
    support = str(nf[fact_key]).upper() != "WEAK" if d1_tier_key is None else bool(nf[fact_key])
    stab = stability or {}
    try:
        conf_val = float(stab.get(stab_key, -1))
    except (TypeError, ValueError):
        conf_val = -1.0
    if not 0 <= conf_val <= 1:
        return {
            "varga": varga_code,
            "status": "STABILITY_UNAVAILABLE",
            "confidence": None,
            "stability_known": False,
            "fact": fact_key,
            "varga_support": support,
            "reason": f"Birth-time stability for {varga_code} was not supplied; refusing to assume stable.",
        }
    if conf_val < stability_threshold:
        return {
            "varga": varga_code,
            "status": "UNSTABLE",
            "confidence": round(conf_val, 3),
            "stability_known": True,
            "fact": fact_key,
            "varga_support": support,
            "reason": f"{varga_code} stability {conf_val:.3f} below threshold {stability_threshold:.2f}.",
        }
    if d1_tier_key is None:
        return {
            "varga": varga_code,
            "status": "CONFIRMS" if support else "QUALIFIES",
            "confidence": round(conf_val, 3),
            "stability_known": True,
            "fact": fact_key,
            "varga_support": support,
            "reason": f"{varga_code} primary reference evaluated.",
        }
    if str(nf.get(d1_tier_key)).upper() not in tiers:
        return {
            "varga": varga_code,
            "status": "D1_UNAVAILABLE",
            "confidence": round(conf_val, 3),
            "stability_known": True,
            "fact": fact_key,
            "varga_support": support,
            "reason": f"D1 promise fact {d1_tier_key} missing; refusing to default to MODERATE.",
        }
    d1_ok = str(nf[d1_tier_key]).upper() != "WEAK"
    v_ok = support
    if d1_ok and v_ok:
        st = "CONFIRMS"
        reason = f"Both D1 ({d1_tier_key}) and {varga_code} ({fact_key}) support."
    elif d1_ok and not v_ok:
        st = "QUALIFIES"
        reason = f"D1 ({d1_tier_key}) supports, but {varga_code} ({fact_key}) qualifies/cautions."
    elif (not d1_ok) and v_ok:
        st = "CONTRADICTS"
        reason = f"D1 ({d1_tier_key}) is WEAK while {varga_code} ({fact_key}) supports."
    else:
        st = "CONFIRMS_CAUTION"
        reason = f"Both D1 ({d1_tier_key}) and {varga_code} ({fact_key}) indicate caution."
    return {
        "varga": varga_code,
        "status": st,
        "confidence": round(conf_val, 3),
        "stability_known": True,
        "fact": fact_key,
        "d1_tier_key": d1_tier_key,
        "d1_support": d1_ok,
        "varga_support": v_ok,
        "reason": reason,
    }


def evaluate_varga_concordance(
    nf: dict[str, Any],
    stability: dict[str, Any] | None = None,
    *,
    include_all_16: bool = False,
    stability_threshold: float = 0.85,
) -> dict[str, dict[str, Any]]:
    """Classify D1–Varga relationship with an explicit, zero-silent-default truth table.

    States: CONFIRMS, QUALIFIES, CONTRADICTS, CONFIRMS_CAUTION, UNSTABLE,
            STABILITY_UNAVAILABLE, D1_UNAVAILABLE, UNAVAILABLE.
    """
    codes = tuple(VARGA_CONCORDANCE_MAP.keys()) if include_all_16 else _PRIMARY_FIVE
    return {
        code: _classify_varga(
            varga_code=code,
            fact_key=VARGA_CONCORDANCE_MAP[code][0],
            d1_tier_key=VARGA_CONCORDANCE_MAP[code][1],
            stab_key=VARGA_CONCORDANCE_MAP[code][2],
            nf=nf,
            stability=stability,
            stability_threshold=stability_threshold,
        )
        for code in codes
    }
