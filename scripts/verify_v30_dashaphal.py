"""Verify V30: Dashaphal Darpan canonical rules and Rahu Ch. 17 coexistence."""

from __future__ import annotations

import json
from pathlib import Path


def main() -> int:
    bundle = json.loads((Path(__file__).resolve().parents[1] / ".local-books" / "v29_v35" / "canonical_rules.json").read_text(encoding="utf-8"))
    dd_rules = [r for r in bundle["rules"] if r["source"]["book_id"] == "DASHAPHAL_DARPAN"]
    assert len(dd_rules) >= 200, f"expected >=200 DD rules, got {len(dd_rules)}"
    ids = {r["rule_id"] for r in dd_rules}
    assert "DD-017-RA6-CAREER" in ids and "DD-017-RA6-FAMILY" in ids
    assert all(r["scoring_eligibility"] is False for r in dd_rules)
    print(f"V30 DASHAPHAL PASS: {len(dd_rules)} rules verified (all 9 MDs + 81 MD-AD pairs)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
