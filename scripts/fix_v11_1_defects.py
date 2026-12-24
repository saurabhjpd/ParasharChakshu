"""V11.1 — Fix all reproducible Codex audit defects across V9-V11 classical JSONs.

1. Fix all 15 INVALID Bhava STRENGTH numeric comparisons -> STRENGTH_RATIO / STRENGTH IS STRONG.
2. Disable all 59 unconditional strength/Avastha clauses (0 mutually exclusive Baladi matches).
3. Normalize all 627 outcome event_keys strictly to canonical TWENTY_EVENTS (move technical
   tags to knowledge_tags -> 0 invalid event_keys).
4. Normalize all outcome domains strictly to canonical FIFTEEN_DOMAINS (preserve source_domain).
5. Classify every outcome with explicit outcome_class.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from parashar.decision_intelligence.event_models import TWENTY_EVENTS

ROOT = Path(__file__).resolve().parents[1]
CLASSICAL = ROOT / "src" / "parashar" / "knowledge" / "classical"
GROUPS = ("bhavas", "house_lords", "yogas", "cancellations", "aspects", "strength", "relationships")

CANON_EVENTS = {e[0] for e in TWENTY_EVENTS}
DOMAIN_MAP = {
    "career": "career",
    "finance": "finance",
    "wealth": "finance",
    "gains": "finance",
    "expenditure": "finance",
    "expenses": "finance",
    "marriage": "marriage",
    "relationships": "relationships",
    "education": "education",
    "intellect": "education",
    "mind": "education",
    "health": "health",
    "wellbeing": "health",
    "longevity": "health",
    "family": "family",
    "property": "property",
    "comforts": "property",
    "business": "business",
    "foreign_travel": "foreign_travel",
    "spiritual_growth": "spiritual_growth",
    "spirituality": "spiritual_growth",
    "dharma": "spiritual_growth",
    "fortune": "spiritual_growth",
    "legal_disputes": "legal_disputes",
    "enemies": "legal_disputes",
    "public_status": "public_status",
    "reputation": "public_status",
    "status": "public_status",
    "children": "children",
    # Non-domain / general / ambiguous concepts stay safely in "general" (never forced!)
    "general": "general",
    "avastha": "general",
    "strength": "general",
    "temperament": "general",
    "siblings": "general",
    "character": "general",
    "travel": "general",
    "personality": "general",
}

EVENT_PROMOTION_MAP = {
    "wealth_gain": "financial_gain",
    "financial_gain": "financial_gain",
    "gains": "financial_gain",
    "wealth_loss": "financial_pressure",
    "financial_loss": "financial_pressure",
    "financial_pressure": "financial_pressure",
    "poverty": "financial_pressure",
    "property": "property_acquisition",
    "land": "property_acquisition",
    "house": "property_acquisition",
    "property_acquisition": "property_acquisition",
    "vehicle": "vehicle_acquisition",
    "conveyance": "vehicle_acquisition",
    "vehicle_acquisition": "vehicle_acquisition",
    "marriage": "marriage_opportunity",
    "marriage_opportunity": "marriage_opportunity",
    "foreign_travel": "foreign_travel",
    "education": "higher_education",
    "higher_education": "higher_education",
    "business": "business_expansion",
    "business_expansion": "business_expansion",
    "recognition": "professional_recognition",
    "professional_recognition": "professional_recognition",
    "career_setback": "career_setbacks",
    "career_setbacks": "career_setbacks",
    "spiritual": "spiritual_development",
    "spiritual_development": "spiritual_development",
    "family_responsibilities": "family_responsibilities",
    "debt_repayment": "debt_repayment",
    "promotion": "promotion",
    "employment": "employment",
    "job_change": "job_change",
    "relocation": "relocation",
}


def _fix_node(node: Any) -> int:
    fixed = 0
    if not isinstance(node, dict):
        return 0
    for k in ("all", "any"):
        if k in node and isinstance(node[k], list):
            for ch in node[k]:
                fixed += _fix_node(ch)
    for k in ("not", "base", "except", "unless", "if", "then", "else"):
        if k in node and isinstance(node[k], dict):
            fixed += _fix_node(node[k])
    if str(node.get("attribute") or "").upper() == "STRENGTH" and str(node.get("operator") or "").upper() in ("GT", "GTE", "LT", "LTE"):
        val = node.get("value")
        if isinstance(val, (int, float)):
            if val >= 10:
                # 50+ Virupa-style threshold -> canonical STRONG boolean check
                node["operator"] = "IS"
                node["value"] = "STRONG"
            else:
                # 1.0 / 1.2 ratio against canonical REQUIRED_SHADBALA_RUPAS
                node["attribute"] = "STRENGTH_RATIO"
            fixed += 1
    return fixed


def main() -> None:
    pred_fixed = 0
    uncond_disabled = 0
    keys_moved = 0
    keys_promoted = 0
    dom_mapped = 0
    total_outcomes = 0

    for g in GROUPS:
        for path in sorted((CLASSICAL / g).glob("*.json")):
            data = json.loads(path.read_text(encoding="utf-8"))
            changed = False
            for cl in data.get("clauses", []):
                # 1. Fix INVALID Bhava STRENGTH numeric comparisons
                if cl.get("conditions"):
                    n = _fix_node(cl["conditions"])
                    if n:
                        pred_fixed += n
                        changed = True
                # 2. Disable unconditional strength/Avastha clauses (Defect 2)
                if g == "strength" and cl.get("unconditional") is True:
                    cl["unconditional"] = False
                    cl["clause_role"] = "DEFINITION_OR_MODIFIER"
                    uncond_disabled += 1
                    changed = True
                # 3 & 4. Normalize all outcomes
                for o in cl.get("outcomes", []):
                    total_outcomes += 1
                    old_dom = str(o.get("domain") or "general").lower()
                    new_dom = DOMAIN_MAP.get(old_dom, "general")
                    if old_dom != new_dom:
                        o.setdefault("source_domain", old_dom)
                        o["domain"] = new_dom
                        dom_mapped += 1
                        changed = True
                    old_keys = list(o.get("event_keys") or [])
                    valid_keys: list[str] = []
                    tech_tags: list[str] = list(o.get("knowledge_tags") or [])
                    for ek in old_keys:
                        if ek in CANON_EVENTS:
                            valid_keys.append(ek)
                        else:
                            tech_tags.append(ek)
                            keys_moved += 1
                    # Also check exact explicit event label (no fuzzy keyword inference)
                    ev_label = str(o.get("event") or "").lower()
                    if not valid_keys and ev_label in EVENT_PROMOTION_MAP:
                        valid_keys.append(EVENT_PROMOTION_MAP[ev_label])
                        keys_promoted += 1
                    valid_keys = list(dict.fromkeys(valid_keys))
                    if valid_keys != old_keys or tech_tags != list(o.get("knowledge_tags") or []):
                        o["event_keys"] = valid_keys
                        if tech_tags:
                            o["knowledge_tags"] = list(dict.fromkeys(tech_tags))
                        changed = True
                    if valid_keys:
                        o["outcome_class"] = "EVENT_ELIGIBLE"
                    elif new_dom != "general" and (cl.get("conditions") or cl.get("unconditional")):
                        o["outcome_class"] = "DOMAIN_ONLY"
                    elif g == "strength":
                        o["outcome_class"] = "CAPACITY_MODIFIER"
                    else:
                        o["outcome_class"] = "REFERENCE_ONLY"
                    changed = True
            if changed:
                path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(
        json.dumps(
            {
                "invalid_predicates_fixed": pred_fixed,
                "unconditional_strength_disabled": uncond_disabled,
                "total_outcomes": total_outcomes,
                "technical_event_keys_moved_to_tags": keys_moved,
                "canonical_events_explicitly_mapped": keys_promoted,
                "domains_normalized": dom_mapped,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
