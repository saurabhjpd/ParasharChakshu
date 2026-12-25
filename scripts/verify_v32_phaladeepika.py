"""Verify V32: Phaladeepika 5 Panchamahapurusha yoga formations."""

from __future__ import annotations

import json
from pathlib import Path


def main() -> int:
    bundle = json.loads((Path(__file__).resolve().parents[1] / ".local-books" / "v29_v35" / "canonical_rules.json").read_text(encoding="utf-8"))
    ph = {r["rule_id"] for r in bundle["rules"] if r["source"]["book_id"] == "PHALADEEPIKA"}
    for req in ("PH-MA", "PH-ME", "PH-JU", "PH-VE", "PH-SA"):
        assert req in ph, f"missing {req}"
    assert len(ph) >= 60, f"expected >=60 PH rules, got {len(ph)}"
    print(f"V32 PHALADEEPIKA PASS: {len(ph)} rules verified")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
