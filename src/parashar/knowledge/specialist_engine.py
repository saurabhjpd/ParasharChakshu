"""Decoupled Specialist (Prasna, Muhurta, Tajika, Samhita) & Experimental (KP, Nadi) loaders."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Literal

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


def load_connective_rules(
    bank: str | None = None,
    *,
    include_drafts: bool = False,
) -> dict[str, Any]:
    """Load the connective corpora (59 rules across batch 1 + batch 2) with strict draft gating."""
    base = Path(__file__).parent
    rules: list[dict[str, Any]] = []
    meta_list: list[dict[str, Any]] = []
    for fname in ("connective_rules_33.json", "connective_rules_batch2.json"):
        payload: dict[str, Any] = json.loads((base / fname).read_text(encoding="utf-8"))
        meta_list.append(payload.get("meta", {}))
        rules.extend(payload.get("rules", []))
    if bank:
        target = bank.strip().lower()
        rules = [r for r in rules if str(r.get("bank", "")).lower() == target]
    if not include_drafts:
        rules = [r for r in rules if not bool(r.get("draft", False))]
    return {
        "meta": meta_list[0] if meta_list else {},
        "batches": meta_list,
        "include_drafts": include_drafts,
        "count": len(rules),
        "rules": rules,
    }
