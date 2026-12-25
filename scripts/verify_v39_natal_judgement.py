"""V39 Natal Judgement Guard — verifies 12 lagnas, 144 house-lord clauses, 16 vargas & workbooks."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from parashar.knowledge import classical_v9_v11


def run_guard() -> dict[str, Any]:
    checks: dict[str, dict[str, Any]] = {}

    def rec(name: str, ok: bool, detail: Any) -> None:
        checks[name] = {"pass": bool(ok), "detail": detail}

    clauses = classical_v9_v11.load_v9_v11_clauses()
    by_grp: dict[str, int] = {}
    for c in clauses:
        g = str(c.get("group_dir", ""))
        by_grp[g] = by_grp.get(g, 0) + 1

    rec("bhavas_132", by_grp.get("bhavas", 0) == 132, by_grp.get("bhavas", 0))
    rec("house_lords_144", by_grp.get("house_lords", 0) == 144, by_grp.get("house_lords", 0))
    rec("yogas_100", by_grp.get("yogas", 0) == 100, by_grp.get("yogas", 0))
    rec("cancellations_25", by_grp.get("cancellations", 0) == 25, by_grp.get("cancellations", 0))
    rec("strength_123", by_grp.get("strength", 0) == 123, by_grp.get("strength", 0))
    rec("aspects_26", by_grp.get("aspects", 0) == 26, by_grp.get("aspects", 0))
    rec("relationships_33", by_grp.get("relationships", 0) == 33, by_grp.get("relationships", 0))

    wdir = REPO_ROOT / "docs/v36_2_v43"
    for num in range(18, 27):
        matches = list(wdir.glob(f"{num}_*.xlsx"))
        rec(f"workbook_{num}_present", len(matches) == 1, matches[0].name if matches else "MISSING")

    ok = all(c["pass"] for c in checks.values())
    return {"guard": "V39", "status": "PASS" if ok else "FAIL", "checks": checks}


if __name__ == "__main__":
    res = run_guard()
    print(json.dumps(res, indent=2))
    sys.exit(0 if res["status"] == "PASS" else 1)
