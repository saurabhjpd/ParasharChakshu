"""V43 Empirical Validation Guard — enforces honest NOT_MEASURED status without fabricated subjects."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]


def run_guard() -> dict[str, Any]:
    checks: dict[str, dict[str, Any]] = {}

    def rec(name: str, ok: bool, detail: Any) -> None:
        checks[name] = {"pass": bool(ok), "detail": detail}

    wdir = REPO_ROOT / "docs/v36_2_v43"
    ma_path = wdir / "MASTER_ACCEPTANCE.json"
    rec("master_json_present", ma_path.is_file(), str(ma_path))
    if ma_path.is_file():
        ma = json.loads(ma_path.read_text(encoding="utf-8"))
        emp = ma.get("empirical_accuracy") or ma.get("empirical_status") or "NOT_MEASURED"
        rec("empirical_accuracy_honest", emp == "NOT_MEASURED", emp)
        sme = ma.get("expert_approved_rules", 0)
        rec("sme_approvals_zero_not_fabricated", sme == 0, sme)

    for num in (39, 40, 41, 42, 43):
        matches = list(wdir.glob(f"{num}_*.xlsx"))
        rec(f"workbook_{num}_present", len(matches) == 1, matches[0].name if matches else "MISSING")

    ok = all(c["pass"] for c in checks.values())
    return {"guard": "V43", "status": "PASS" if ok else "FAIL", "checks": checks}


if __name__ == "__main__":
    res = run_guard()
    print(json.dumps(res, indent=2))
    sys.exit(0 if res["status"] == "PASS" else 1)
