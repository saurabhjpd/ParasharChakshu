"""Canonical 97-Chapter BPHS Coverage Tracker & Strict Tier-A CI Gate.

Tracks Calculation BPHS (algorithms verified vs PyJHora/SE) separately from
Interpretive BPHS (verse-cited, SME-approved EN/HI rules). Enforces the strict
CI rule that no rule may be promoted to Tier A without BOTH:
  1. A chapter:verse locator, AND
  2. An explicit SME review flag (sme_reviewed=True / review_status=SME_APPROVED).

Usage:
    python -m parashar.knowledge.bphs_gate            # print coverage + Tier-A audit
    python -m parashar.knowledge.bphs_gate --strict   # exit non-zero on Tier-A violations
    python -m parashar.knowledge.bphs_gate --write-md # regenerate docs/BPHS_97CH_CHECKLIST.md
"""

from __future__ import annotations

import argparse
from datetime import date
import json
import re
import sys
from pathlib import Path
from typing import Any

KB_DIR = Path(__file__).parent
DEFAULT_TOC_PATH = KB_DIR / "bphs_toc_97.json"
DEFAULT_MD_PATH = KB_DIR.parents[2] / "docs" / "BPHS_97CH_CHECKLIST.md"

_CH_VERSE_RE = re.compile(r"\b\d{1,2}\s*:\s*\d+(?:\s*-\s*\d+)?\b")
_VERIFIED_CALC = {"VERIFIED_ORACLE", "IMPLEMENTED", "IMPLEMENTED_PENDING_ORACLE"}


def load_bphs_toc(toc_path: Path = DEFAULT_TOC_PATH) -> dict[str, Any]:
    data: dict[str, Any] = json.loads(toc_path.read_text(encoding="utf-8"))
    return data


def has_chapter_verse_locator(rule: dict[str, Any]) -> bool:
    """Return True iff the rule carries an explicit chapter:verse citation."""
    prov = rule.get("provenance")
    if isinstance(prov, dict):
        verse = str(prov.get("verse") or prov.get("verses") or "").strip()
        chapter = str(prov.get("chapter") or "").strip()
        if chapter and verse and verse.lower() not in ("", "n/a", "none", "tbd"):
            return True
        if _CH_VERSE_RE.search(str(prov.get("locator") or "")):
            return True
        if _CH_VERSE_RE.search(str(prov.get("citation") or "")):
            return True
    loc = str(rule.get("locator") or "").strip()
    return bool(_CH_VERSE_RE.search(loc))


_PLACEHOLDER_REVIEWERS = frozenset({"", "n/a", "none", "tbd", "unknown", "test", "auto", "system"})


def is_sme_reviewed(rule: dict[str, Any]) -> bool:
    """Fail-closed SME approval check matching ``schema.is_rule_sme_approved``.

    Requires explicit ``sme_reviewed=True`` AND ``review_status == 'SME_APPROVED'`` AND
    explicit SME reviewer provenance (``sme_reviewer``, ``sme_qualification``, valid ISO
    ``sme_review_date``, ``sme_reviewed_version`` matching ``rule_version`` if present).
    ``curator``, ``APPROVED``, and ``REVIEWED`` are NOT accepted.
    """
    raw_prov = rule.get("provenance")
    prov: dict[str, Any] = raw_prov if isinstance(raw_prov, dict) else {}
    explicit_flag = rule.get("sme_reviewed") is True or prov.get("sme_reviewed") is True
    status = str(rule.get("review_status") or "").strip().upper()
    pstatus = str(prov.get("review_status") or "").strip().upper()
    explicit_status = status == "SME_APPROVED" or pstatus == "SME_APPROVED"
    if not (explicit_flag and explicit_status):
        return False

    reviewer = str(rule.get("sme_reviewer") or prov.get("sme_reviewer") or "").strip()
    qualification = str(
        rule.get("sme_qualification") or prov.get("sme_qualification") or ""
    ).strip()
    sme_date = str(rule.get("sme_review_date") or prov.get("sme_review_date") or "").strip()
    reviewed_ver = str(
        rule.get("sme_reviewed_version") or prov.get("sme_reviewed_version") or ""
    ).strip()
    rule_ver = str(rule.get("rule_version") or prov.get("rule_version") or "").strip()

    if reviewer.lower() in _PLACEHOLDER_REVIEWERS:
        return False
    if qualification.lower() in _PLACEHOLDER_REVIEWERS:
        return False
    if not sme_date:
        return False
    try:
        date.fromisoformat(sme_date)
    except ValueError:
        return False
    if not reviewed_ver:
        return False
    if rule_ver and reviewed_ver != rule_ver:
        return False
    return True


def validate_tier_a_promotion(rule: dict[str, Any]) -> list[str]:
    """Return list of gate violations preventing Tier-A status (empty if valid)."""
    tier = str(rule.get("tier") or "").strip().upper()
    if tier not in ("A", "TIER_A"):
        return []
    violations: list[str] = []
    if not has_chapter_verse_locator(rule):
        violations.append("MISSING_CHAPTER_VERSE_LOCATOR")
    if not is_sme_reviewed(rule):
        violations.append("MISSING_SME_REVIEW_FLAG")
    return violations


def audit_tier_a_rules(kb_dir: Path = KB_DIR) -> dict[str, Any]:
    """Scan all classical rule files and audit every Tier-A rule against the strict gate."""
    checked = 0
    passed = 0
    violations: list[dict[str, Any]] = []
    for path in sorted(kb_dir.glob("rules_*.json")):
        payload = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(payload, list):
            continue
        for r in payload:
            if not isinstance(r, dict):
                continue
            tier = str(r.get("tier") or "").strip().upper()
            if tier not in ("A", "TIER_A"):
                continue
            checked += 1
            errs = validate_tier_a_promotion(r)
            if errs:
                violations.append({"file": path.name, "id": r.get("id", ""), "violations": errs})
            else:
                passed += 1
    return {
        "tier_a_total": checked,
        "tier_a_compliant": passed,
        "tier_a_violations": len(violations),
        "violations": violations,
    }


def compute_bphs_coverage(toc_path: Path = DEFAULT_TOC_PATH) -> dict[str, Any]:
    """Compute separate Calculation BPHS and Interpretive BPHS progress metrics."""
    toc = load_bphs_toc(toc_path)
    chapters: list[dict[str, Any]] = toc["chapters"]

    applicable_calc = [c for c in chapters if c["calc_status"] != "N/A"]
    calc_oracle = [c for c in applicable_calc if c["calc_status"] == "VERIFIED_ORACLE"]
    calc_impl = [c for c in applicable_calc if c["calc_status"] in _VERIFIED_CALC]

    applicable_interp = [c for c in chapters if c["interpretive_status"] != "POLICY_EXCLUDED"]
    interp_complete = [c for c in applicable_interp if c["interpretive_status"] == "COMPLETE"]
    interp_authored = [
        c for c in applicable_interp if c["interpretive_status"] == "AUTHORED_PENDING_SME"
    ]
    interp_partial = [c for c in applicable_interp if c["interpretive_status"] == "PARTIAL"]
    sme_done = [c for c in applicable_interp if c.get("sme_reviewed") is True]

    waves: dict[str, dict[str, Any]] = {}
    for wave_name, ch_list in toc["meta"]["priority_waves"].items():
        ch_set = set(ch_list)
        sub = [c for c in chapters if c["ch"] in ch_set]
        sub_calc_done = sum(1 for c in sub if c["calc_status"] in _VERIFIED_CALC)
        sub_calc_oracle = sum(1 for c in sub if c["calc_status"] == "VERIFIED_ORACLE")
        sub_interp_partial = sum(
            1
            for c in sub
            if c["interpretive_status"] in ("PARTIAL", "AUTHORED_PENDING_SME", "COMPLETE")
        )
        sub_interp_done = sum(
            1 for c in sub if c["interpretive_status"] in ("AUTHORED_PENDING_SME", "COMPLETE")
        )
        waves[wave_name] = {
            "chapters": len(sub),
            "calc_implemented": sub_calc_done,
            "calc_oracle_verified": sub_calc_oracle,
            "interp_partial_or_complete": sub_interp_partial,
            "interp_complete": sub_interp_done,
        }

    return {
        "edition_id": toc["meta"]["edition_id"],
        "total_chapters": len(chapters),
        "calculation_bphs": {
            "applicable_chapters": len(applicable_calc),
            "oracle_verified": len(calc_oracle),
            "implemented_or_verified": len(calc_impl),
            "implemented_pct": round(100.0 * len(calc_impl) / len(applicable_calc), 1)
            if applicable_calc
            else 0.0,
            "oracle_verified_pct": round(100.0 * len(calc_oracle) / len(applicable_calc), 1)
            if applicable_calc
            else 0.0,
        },
        "interpretive_bphs": {
            "applicable_chapters": len(applicable_interp),
            "complete": len(interp_complete),
            "authored_pending_sme": len(interp_authored),
            "partial": len(interp_partial),
            "sme_reviewed": len(sme_done),
            "complete_pct": round(100.0 * len(interp_complete) / len(applicable_interp), 1)
            if applicable_interp
            else 0.0,
            "touched_pct": round(
                100.0
                * (len(interp_complete) + len(interp_authored) + len(interp_partial))
                / len(applicable_interp),
                1,
            )
            if applicable_interp
            else 0.0,
        },
        "priority_waves": waves,
    }


def render_checklist_markdown(toc_path: Path = DEFAULT_TOC_PATH, kb_dir: Path = KB_DIR) -> str:
    toc = load_bphs_toc(toc_path)
    cov = compute_bphs_coverage(toc_path)
    audit = audit_tier_a_rules(kb_dir)
    lines = [
        "# BPHS 97-Chapter Master Checklist (Canonical Frozen Edition)",
        "",
        f"- **Edition ID:** `{cov['edition_id']}`",
        f"- **Total chapters:** `{cov['total_chapters']}`",
        f"- **Calculation BPHS:** `{cov['calculation_bphs']['implemented_or_verified']}/{cov['calculation_bphs']['applicable_chapters']}` implemented (**{cov['calculation_bphs']['implemented_pct']}%**), `{cov['calculation_bphs']['oracle_verified']}` oracle-verified (**{cov['calculation_bphs']['oracle_verified_pct']}%**)",
        f"- **Interpretive BPHS:** `{cov['interpretive_bphs']['complete']}/{cov['interpretive_bphs']['applicable_chapters']}` complete (**{cov['interpretive_bphs']['complete_pct']}%**), `{cov['interpretive_bphs']['partial']}` partial (**{cov['interpretive_bphs']['touched_pct']}%** touched), `{cov['interpretive_bphs']['sme_reviewed']}` SME-approved",
        f"- **Strict Tier-A CI Gate:** `{audit['tier_a_compliant']}/{audit['tier_a_total']}` compliant (`{audit['tier_a_violations']}` blocked pending `chapter:verse` + `sme_reviewed=true`)",
        "",
        "## Priority Waves",
        "",
        "| Wave | Chapters | Calc Implemented | Calc Oracle Verified | Interp Touched | Interp Complete |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for wname, w in cov["priority_waves"].items():
        lines.append(
            f"| `{wname}` | {w['chapters']} | {w['calc_implemented']} | "
            f"{w['calc_oracle_verified']} | {w['interp_partial_or_complete']} | {w['interp_complete']} |"
        )
    lines += [
        "",
        "## Full 97-Chapter Checklist",
        "",
        "| Ch | Wave | Sanskrit | English | Calc Status | Interpretive | SME |",
        "|---:|---|---|---|---|---|---|",
    ]
    for c in toc["chapters"]:
        sme = "YES" if c.get("sme_reviewed") else "NO"
        lines.append(
            f"| {c['ch']} | `{c['wave']}` | {c['sanskrit']} | {c['en']} | "
            f"`{c['calc_status']}` | `{c['interpretive_status']}` | {sme} |"
        )
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="BPHS 97-chapter coverage & Tier-A CI gate")
    parser.add_argument("--strict", action="store_true", help="Exit 1 if any Tier-A violation")
    parser.add_argument("--write-md", action="store_true", help="Write docs/BPHS_97CH_CHECKLIST.md")
    args = parser.parse_args()

    cov = compute_bphs_coverage()
    audit = audit_tier_a_rules()
    print(
        json.dumps(
            {"coverage": cov, "tier_a_gate": {k: v for k, v in audit.items() if k != "violations"}},
            indent=2,
        )
    )
    if args.write_md:
        DEFAULT_MD_PATH.parent.mkdir(parents=True, exist_ok=True)
        DEFAULT_MD_PATH.write_text(render_checklist_markdown(), encoding="utf-8")
        print(f"Wrote {DEFAULT_MD_PATH}")
    if args.strict and audit["tier_a_violations"] > 0:
        print(
            f"STRICT GATE FAILED: {audit['tier_a_violations']} Tier-A rules violate chapter:verse + SME policy",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
