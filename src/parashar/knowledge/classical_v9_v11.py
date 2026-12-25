"""Unified loader and runtime evaluator for V9-V11 classical BPHS knowledge.

Loads all 40 JSON files across:
- bhavas (12 files)
- house_lords (12 files, exact 144 placements)
- yogas (5 files)
- cancellations (3 files)
- aspects (2 files)
- strength (3 files)
- relationships (3 files)

Zero imports from parashar.astrocore (respects NFR-601/602 layered architecture).
All clauses keep expert_review_status="NOT_REVIEWED" and scoring_eligibility=False.
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

from parashar.knowledge.dasha_clause_evaluator import evaluate_clause

_CLASSICAL_ROOT = Path(__file__).parent / "classical"
V9_V11_GROUPS: tuple[str, ...] = (
    "bhavas",
    "house_lords",
    "yogas",
    "cancellations",
    "aspects",
    "strength",
    "relationships",
)


@lru_cache(maxsize=1)
def load_v9_v11_clauses() -> list[dict[str, Any]]:
    """Load all V9-V11 classical clauses with flattened source metadata."""
    from parashar.knowledge.pg_backend_bridge import (
        active_backend_mode,
        active_release_code,
        pg_load_v9_v11_clauses,
        record_shadow_diff,
    )

    mode = active_backend_mode()
    if mode == "postgres":
        return list(pg_load_v9_v11_clauses(active_release_code()))
    out: list[dict[str, Any]] = []
    for group in V9_V11_GROUPS:
        gdir = _CLASSICAL_ROOT / group
        if not gdir.exists():
            continue
        for path in sorted(gdir.glob("*.json")):
            data: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
            for cl in data.get("clauses", []):
                src = cl.get("source") or {}
                period = cl.get("period") or {}
                out.append(
                    {
                        **cl,
                        "group_dir": group,
                        "source_file": path.name,
                        "chapter": src.get("chapter"),
                        "verse_start": src.get("verse_start"),
                        "verse_end": src.get("verse_end"),
                        "md": period.get("md"),
                        "ad": period.get("ad"),
                        "pd": period.get("pd"),
                    }
                )
    if mode == "shadow":
        pg_out = pg_load_v9_v11_clauses(active_release_code())
        record_shadow_diff("classical_v9_v11.load_v9_v11_clauses", len(out), len(pg_out))
    return out


def evaluate_v9_v11_natal(
    planets: list[dict[str, Any]],
    *,
    lagna_sign: int | None = None,
    groups: tuple[str, ...] | None = None,
    disabled_clause_ids: frozenset[str] = frozenset(),
) -> dict[str, Any]:
    """Evaluate executable V9-V11 natal clauses against calculated chart facts."""
    allowed = set(groups) if groups else set(V9_V11_GROUPS)
    evaluated: list[dict[str, Any]] = []
    for cl in load_v9_v11_clauses():
        if cl["group_dir"] not in allowed or cl["clause_id"] in disabled_clause_ids:
            continue
        if not cl.get("conditions") and not cl.get("unconditional"):
            continue
        res = evaluate_clause(cl, planets, lagna_sign=lagna_sign)
        res["group_dir"] = cl["group_dir"]
        res["category"] = cl.get("category")
        res["source_file"] = cl["source_file"]
        res["cancellations"] = list(cl.get("cancellations") or ())
        evaluated.append(res)

    matched = [r for r in evaluated if r["status"] == "MATCH"]
    activated = [o for r in matched for o in r["activated_outcomes"]]
    return {
        "evaluated_count": len(evaluated),
        "matched_count": len(matched),
        "activated_outcome_count": len(activated),
        "clauses": evaluated,
        "matched_outcomes": activated,
        "scoring_eligibility": False,
    }
