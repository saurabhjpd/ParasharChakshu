"""Verify V31: Bhavartha Ratnakara rules and Leo Simha 5 qualification."""

from __future__ import annotations

import json
from pathlib import Path


def main() -> int:
    bundle = json.loads((Path(__file__).resolve().parents[1] / ".local-books" / "v29_v35" / "canonical_rules.json").read_text(encoding="utf-8"))
    br = [r for r in bundle["rules"] if r["source"]["book_id"] == "BHAVARTHA_RATNAKARA"]
    assert len(br) >= 60, f"expected >=60 BR rules, got {len(br)}"
    ids = {r["rule_id"] for r in br}
    assert "BR5a" in ids and "BR5b" in ids
    br5b = next(r for r in br if r["rule_id"] == "BR5b")
    assert "PH-VE" in (br5b.get("qualifies") or [])
    print(f"V31 BHAVARTHA PASS: {len(br)} rules verified")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
