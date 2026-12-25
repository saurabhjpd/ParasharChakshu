"""V17: Multi-Book Classical Conflict Reconciler.

Preserves disagreeing citations across classical texts instead of silently overwriting
or averaging them into a misleading single conclusion.
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

_REGISTRY_PATH = Path(__file__).resolve().parent.parent / "knowledge" / "classical_sources_v17.json"
_TIER_RANK = {"PRIMARY": 3, "CLASSICAL_COMPANION": 2, "SECONDARY_COMMENTARY": 1}


@lru_cache(maxsize=1)
def load_classical_source_registry() -> dict[str, dict[str, Any]]:
    from parashar.knowledge.pg_backend_bridge import active_backend_mode, pg_load_corpus_file
    if active_backend_mode() == "postgres":
        data = pg_load_corpus_file(_REGISTRY_PATH.name)[0]
    else:
        data = json.loads(_REGISTRY_PATH.read_text(encoding="utf-8"))
    return {str(s["source_id"]): s for s in data.get("sources", [])}


def reconcile_classical_claims(claims: list[dict[str, Any]]) -> dict[str, Any]:
    """Reconcile directional claims from one or more classical sources without discarding dissent."""
    registry = load_classical_source_registry()
    sup = [c for c in claims if str(c.get("direction")).upper() == "SUPPORT"]
    cau = [c for c in claims if str(c.get("direction")).upper() == "CAUTION"]
    neu = [c for c in claims if str(c.get("direction")).upper() not in ("SUPPORT", "CAUTION")]

    sources_seen = sorted({str(c.get("source_id") or "UNKNOWN") for c in claims})
    max_tier = max(
        (_TIER_RANK.get(str(registry.get(s, {}).get("authority_tier", "")), 0) for s in sources_seen),
        default=0,
    )

    if sup and cau:
        status = "CONFLICT_PRESERVED"
        summary = (
            f"Conflicting classical indications ({len(sup)} supporting, {len(cau)} cautionary) "
            f"across {', '.join(sources_seen)}; both views preserved for judgement."
        )
    elif sup:
        status = "CONSENSUS_SUPPORT"
        summary = f"{len(sup)} supporting claim(s) across {', '.join(sources_seen)} with no opposing claim."
    elif cau:
        status = "CONSENSUS_CAUTION"
        summary = f"{len(cau)} cautionary claim(s) across {', '.join(sources_seen)} with no supporting claim."
    elif neu:
        status = "NEUTRAL_REFERENCE_ONLY"
        summary = f"{len(neu)} neutral/reference record(s); no directional consensus."
    else:
        status = "NO_CLAIMS"
        summary = "No classical claims supplied."

    return {
        "reconciliation_status": status,
        "summary": summary,
        "sources": sources_seen,
        "highest_authority_rank": max_tier,
        "supporting_claims": sup,
        "cautionary_claims": cau,
        "neutral_claims": neu,
        "affects_score": False,
    }
