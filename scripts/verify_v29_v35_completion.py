"""Master fail-closed V29-V35 completion guard."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs" / "v29_v35"


def main() -> int:
    guards = [
        "verify_v29_sources.py",
        "verify_v30_dashaphal.py",
        "verify_v31_bhavartha.py",
        "verify_v32_phaladeepika.py",
        "verify_v33_uttara_kalamrita.py",
        "verify_v34_sarvartha.py",
        "verify_v35_integration.py",
    ]
    for g in guards:
        r = subprocess.run([sys.executable, str(ROOT / "scripts" / g)], check=False)
        if r.returncode != 0:
            raise SystemExit(f"Guard failed: {g}")

    wbs = sorted((DOCS / "workbooks").glob("*.xlsx"))
    assert len(wbs) == 38, f"expected 38 workbooks, got {len(wbs)}"
    bundle = json.loads((ROOT / ".local-books" / "v29_v35" / "canonical_rules.json").read_text(encoding="utf-8"))
    assert bundle["validation"]["valid"] is True, "canonical_rules.json validation failed"
    assert bundle["sme_approved"] == 0
    assert bundle["scoring_eligibility"] is False
    seen: set[str] = set()
    for r_item in bundle["rules"]:
        rid = r_item["rule_id"]
        assert rid not in seen, f"duplicate rule_id: {rid}"
        seen.add(rid)
        assert r_item["expert_review_status"] == "NOT_REVIEWED"
        assert r_item["scoring_eligibility"] is False
    print(f"V29-V35 MASTER GUARD PASS: 7/7 guards, 38 workbooks, {len(seen)} unique validated rules")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
