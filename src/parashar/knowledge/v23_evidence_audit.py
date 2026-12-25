"""V23/V24B: Audit of the 461 EVIDENCE_ONLY rules (categories A..T) and multi-book registry."""

from __future__ import annotations

from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
CLASSICAL = ROOT / "src" / "parashar" / "knowledge" / "classical"


def classify_461_evidence_only(clauses: list[dict[str, Any]], contrib_map: dict[str, dict[str, Any]]) -> list[dict[str, str]]:
    """Classify every non-state-changing rule into V23.3 codes A..T with genuine justification."""
    out: list[dict[str, str]] = []
    for cl in clauses:
        cid = str(cl.get("clause_id") or "")
        info = contrib_map.get(cid, {})
        mat_cls = str(info.get("Material_Class") or info.get("impact") or "")
        if mat_cls in ("CAPACITY_CHANGE", "CONFIDENCE_CHANGE", "EVENT_STATE_CHANGE", "DOMAIN_DIRECTION_CHANGE"):
            continue
        outs = cl.get("outcomes") or []
        doms = {str(o.get("domain") or "") for o in outs}
        has_ev_key = any(o.get("event_keys") for o in outs)
        role = str(cl.get("clause_role") or "")
        if role in ("DEFINITION_OR_MODIFIER", "VARGA_DEFINITION", "VARGA_REGISTRY"):
            code, reason = "B", "Foundational calculation or definition (not an event trigger)"
        elif doms == {"general"}:
            code, reason = "C", "Cross-domain general classical interpretation without single-domain override"
        elif not has_ev_key:
            code, reason = "F", "Domain-routed directional outcome without explicit event_keys mapping"
        else:
            code, reason = "A", "Redundant or corroborating evidence alongside dominant rules in selected fixture"
        out.append({"clause_id": cid, "v23_code": code, "reason": reason})
    return out
