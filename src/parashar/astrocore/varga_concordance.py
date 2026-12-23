"""Sprint 3.4: D1–Varga Concordance Engine (D9, D10, D24, D7, D30)."""

from __future__ import annotations

from typing import Any


def evaluate_varga_concordance(
    nf: dict[str, Any],
    stability: dict[str, Any] | None = None,
) -> dict[str, dict[str, Any]]:
    """Classify D1–Varga relationship as CONFIRMS, QUALIFIES, CONTRADICTS, UNSTABLE, or UNAVAILABLE."""
    stab = stability or {}
    d9_s = float(stab.get("d9", 1.0))
    d10_s = float(stab.get("d10", 1.0))
    d24_s = float(stab.get("d24", 0.0))
    d7_s = float(stab.get("d7", 0.0))
    d30_s = float(stab.get("d30", 0.0))

    def _classify(key: str, stable: bool, conf_val: float, d1_ok: bool) -> dict[str, Any]:
        if key not in nf:
            return {"status": "UNAVAILABLE", "confidence": round(conf_val, 3), "fact": key}
        if not stable:
            return {"status": "UNSTABLE", "confidence": round(conf_val, 3), "fact": key}
        v_ok = bool(nf[key])
        if d1_ok and v_ok:
            st = "CONFIRMS"
        elif d1_ok and not v_ok:
            st = "QUALIFIES"
        elif (not d1_ok) and v_ok:
            st = "CONTRADICTS"
        else:
            st = "QUALIFIES"
        return {"status": st, "confidence": round(conf_val, 3), "fact": key, "varga_support": v_ok}

    return {
        "D9": _classify(
            "varga.d9.h7_lord_strong",
            d9_s >= 0.85,
            d9_s,
            str(nf.get("bhava.7.bala_tier", "MODERATE")) != "WEAK",
        ),
        "D10": _classify(
            "varga.d10.h10_lord_strong",
            d10_s >= 0.85,
            d10_s,
            str(nf.get("bhava.10.bala_tier", "MODERATE")) != "WEAK",
        ),
        "D24": _classify(
            "varga.d24.study_houses_strong",
            d24_s >= 0.85,
            d24_s,
            str(nf.get("bhava.5.bala_tier", "MODERATE")) != "WEAK",
        ),
        "D7": _classify(
            "varga.d7.h5_lord_strong",
            d7_s >= 0.85,
            d7_s,
            str(nf.get("bhava.5.bala_tier", "MODERATE")) != "WEAK",
        ),
        "D30": _classify(
            "varga.d30.strength_vs_affliction",
            d30_s >= 0.85,
            d30_s,
            str(nf.get("bhava.1.bala_tier", "MODERATE")) != "WEAK",
        ),
    }
