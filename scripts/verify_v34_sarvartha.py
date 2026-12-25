"""Verify V34: Sarvartha Chintamani rule presence and low-confidence tracking."""

from __future__ import annotations

import json
from pathlib import Path


def main() -> int:
    bundle = json.loads((Path(__file__).resolve().parents[1] / ".local-books" / "v29_v35" / "canonical_rules.json").read_text(encoding="utf-8"))
    sc = [r for r in bundle["rules"] if r["source"]["book_id"] == "SARVARTHA_CHINTAMANI"]
    assert len(sc) >= 40, f"expected >=40 SC rules, got {len(sc)}"
    assert all(r["scoring_eligibility"] is False for r in sc)
    print(f"V34 SARVARTHA PASS: {len(sc)} rules verified")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
