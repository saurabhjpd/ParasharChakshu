"""V42 User Experience Guard — verifies Hindi glossary completeness, Devanagari content & V42 workbooks."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from parashar.knowledge.hindi_prediction_glossary import HINDI_PREDICTION_GLOSSARY


def run_guard() -> dict[str, Any]:
    checks: dict[str, dict[str, Any]] = {}

    def rec(name: str, ok: bool, detail: Any) -> None:
        checks[name] = {"pass": bool(ok), "detail": detail}

    rec("glossary_23_terms", len(HINDI_PREDICTION_GLOSSARY) == 23, len(HINDI_PREDICTION_GLOSSARY))

    def _has_devanagari(s: str) -> bool:
        return any("\u0900" <= ch <= "\u097f" for ch in s)

    all_devanagari = all(
        _has_devanagari(entry.hindi) and _has_devanagari(entry.plain_hindi)
        for entry in HINDI_PREDICTION_GLOSSARY
    )
    rec("glossary_all_have_devanagari", all_devanagari, True)

    wdir = REPO_ROOT / "docs/v36_2_v43"
    for num in (36, 37, 38):
        matches = list(wdir.glob(f"{num}_*.xlsx"))
        rec(f"workbook_{num}_present", len(matches) == 1, matches[0].name if matches else "MISSING")

    ok = all(c["pass"] for c in checks.values())
    return {"guard": "V42", "status": "PASS" if ok else "FAIL", "checks": checks}


if __name__ == "__main__":
    res = run_guard()
    print(json.dumps(res, indent=2))
    sys.exit(0 if res["status"] == "PASS" else 1)
