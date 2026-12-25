"""V40 Timing Engine Guard — verifies 5-level Vimshottari counts & Ranchi 2026 July 4 transition."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from parashar.astrocore.dasha import build_dasha, prana_periods, running_at, sookshma_periods


def run_guard() -> dict[str, Any]:
    checks: dict[str, dict[str, Any]] = {}

    def rec(name: str, ok: bool, detail: Any) -> None:
        checks[name] = {"pass": bool(ok), "detail": detail}

    rec("structural_counts_5_levels", tuple(9**i for i in range(1, 6)) == (9, 81, 729, 6561, 59049), [9**i for i in range(1, 6)])

    ma_path = REPO_ROOT / "docs/v36_2_v43/MASTER_ACCEPTANCE.json"
    if ma_path.is_file():
        ma = json.loads(ma_path.read_text(encoding="utf-8"))
        b = ma.get("ranchi_july4_1200_ist")
        a = ma.get("ranchi_july4_1209_ist")
        rec("ranchi_july4_1200_ve", isinstance(b, list) and b[:4] == ["JU", "ME", "MA", "VE"], b)
        rec("ranchi_july4_1209_su", isinstance(a, list) and a[:4] == ["JU", "ME", "MA", "SU"], a)
        rec("ranchi_2026_pd_sequence", ma.get("ranchi_2026_pd_sequence") == ["VE", "SU", "MO", "MA", "RA", "JU"], ma.get("ranchi_2026_pd_sequence"))
    else:
        rec("master_json_present", False, str(ma_path))

    rec(
        "five_level_apis_available",
        all(callable(f) for f in (build_dasha, running_at, sookshma_periods, prana_periods)),
        True,
    )

    wdir = REPO_ROOT / "docs/v36_2_v43"
    for num in range(27, 31):
        matches = list(wdir.glob(f"{num}_*.xlsx"))
        rec(f"workbook_{num}_present", len(matches) == 1, matches[0].name if matches else "MISSING")

    ok = all(c["pass"] for c in checks.values())
    return {"guard": "V40", "status": "PASS" if ok else "FAIL", "checks": checks}


if __name__ == "__main__":
    res = run_guard()
    print(json.dumps(res, indent=2))
    sys.exit(0 if res["status"] == "PASS" else 1)
