"""Verify V33: Uttara Kalamrita significations never bind event triggers."""

from __future__ import annotations

import json
from pathlib import Path


def main() -> int:
    bundle = json.loads((Path(__file__).resolve().parents[1] / ".local-books" / "v29_v35" / "canonical_rules.json").read_text(encoding="utf-8"))
    uk = [r for r in bundle["rules"] if r["source"]["book_id"] == "UTTARA_KALAMRITA"]
    assert len(uk) >= 2
    for r in uk:
        for o in r["outcomes"]:
            assert o["is_signification_only"] is True
            assert not o["event_keys"], f"signification spillover in {r['rule_id']}"
    print(f"V33 UTTARA KALAMRITA PASS: {len(uk)} signification-only entries verified")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
