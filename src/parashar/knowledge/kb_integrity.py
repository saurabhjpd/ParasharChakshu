"""Knowledge Bank integrity checks: repeated phrases, impossible conditions, duplicates, honesty.

Run ``python -m parashar.knowledge.kb_integrity --fix --report <path>`` to apply the
mechanical fixes to the generated connective batches (4 and 5) and write an audit report.
``tests/test_kb_integrity.py`` runs the same detectors over every rule file so regressions fail CI.
"""

from __future__ import annotations

import argparse
import itertools
import json
import re
from collections import Counter, defaultdict
from collections.abc import Iterator
from pathlib import Path
from typing import Any

KB_DIR = Path(__file__).parent

CONNECTIVE_FILES: tuple[str, ...] = (
    "connective_rules_33.json",
    "connective_rules_batch2.json",
    "connective_rules_batch3.json",
    "connective_rules_batch4_matrices.json",
    "connective_rules_batch5_rich.json",
)
# Generated (template-filled) batches: their prose is original ParasharChakshu text, not a
# confirmed quotation, so "TEXT_CONFIRMED_*" is never an honest label for them.
GENERATED_FILES: tuple[str, ...] = (
    "connective_rules_batch4_matrices.json",
    "connective_rules_batch5_rich.json",
)
GENERATED_STATUS = "GENERATED_UNCITED"

PLANET_NAMES = ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu")
PLANET_CODE = dict(zip(PLANET_NAMES, ("SU", "MO", "MA", "ME", "JU", "VE", "SA", "RA", "KE")))
# Max elongation from the Sun (deg): Mercury ~28, Venus ~47. Mercury-Venus max ~76.
INNER_PAIRS = {frozenset(("SU", "ME")), frozenset(("SU", "VE")), frozenset(("ME", "VE"))}
KENDRAS = (1, 4, 7, 10)
MAHAPURUSHA_PLANETS = ("MA", "ME", "JU", "VE", "SA")

_SIGNS = [
    "aries",
    "taurus",
    "gemini",
    "cancer",
    "leo",
    "virgo",
    "libra",
    "scorpio",
    "sagittarius",
    "capricorn",
    "aquarius",
    "pisces",
    "मेष",
    "वृषभ",
    "मिथुन",
    "कर्क",
    "सिंह",
    "कन्या",
    "तुला",
    "वृश्चिक",
    "धनु",
    "मकर",
    "कुंभ",
    "मीन",
]
_PLANETS_HI = ["सूर्य", "चंद्र", "चंद्रमा", "मंगल", "बुध", "गुरु", "बृहस्पति", "शुक्र", "शनि", "राहु", "केतु"]
_IGNORED_ITEM_WORDS = set(
    [p.lower() for p in PLANET_NAMES]
    + _SIGNS
    + _PLANETS_HI
    + [
        "house",
        "houses",
        "lord",
        "lords",
        "mahadasha",
        "antardasha",
        "dasha",
        "yoga",
        "भाव",
        "स्वामी",
        "महादशा",
        "अंतरदशा",
        "अंतर्दशा",
        "दशा",
        "योग",
        "राशि",
        "नक्षत्र",
        "पद",
        "band",
        "स्तर",
    ]
)
_STOP_LEAD = {
    "the",
    "a",
    "an",
    "your",
    "its",
    "this",
    "that",
    "and",
    "or",
    "for",
    "to",
    "of",
    "in",
    "on",
    "with",
    "into",
    "by",
    "asks",
    "brings",
    "activates",
    "supports",
    "alongside",
    "और",
    "तथा",
    "व",
    "या",
    "एवं",
}

_SENT_SPLIT = re.compile(r"(?<=[.।;])\s+")
_ITEM_SPLIT = re.compile(
    r"\s*[,;:&()।/]\s*|\s+(?:और|तथा|व|एवं|या|में|से|का|की|के|को|पर|and|or|with|alongside|"
    r"into|of|in|on|for|to|by|from|brings|activates|supports|highlights|reflects|asks|links|"
    r"adds|adding|is|are|when)\s+",
)
_X_AND_X = re.compile(
    r"(?<![\w\u0900-\u097f-])([\w\u0900-\u097f][\w\u0900-\u097f' -]{1,40}?) "
    r"(?:and|or|तथा|और|या|व|एवं) \1(?![\w\u0900-\u097f-])"
)
_PLACEHOLDER = re.compile(
    r"\{[^}]*\}|\bTODO\b|\bTBD\b|\bXXX\b|<[A-Za-z_]+>|\$\{|%s|\bNone\b|\bnan\b|\[[A-Z_ ]+\]"
)
_EN_ORDINAL_BAD = re.compile(r"(?<!\d)([123])th\b")
_HI_ORDINAL_BAD = re.compile(r"(?<!\d)(?:([123])(?:वें|थे)|(4)वें)(?=[\s,।)])")
_HI_ORDINAL_OK = {"1": "1ले", "2": "2रे", "3": "3रे", "4": "4थे"}
_EN_ORDINAL_OK = {"1": "1st", "2": "2nd", "3": "3rd"}

_PAIR_RE = re.compile(
    r"^(" + "|".join(PLANET_NAMES) + r") and (" + "|".join(PLANET_NAMES) + r") in (.+?)\.$"
)
_LORD_PAIR_RE = re.compile(
    r"^Lord of (\d+)(?:st|nd|rd|th) house in (conjunction|aspect) with lord of (\d+)"
    r"(?:st|nd|rd|th) house\.$"
)
_YOGA_RE = re.compile(
    r"^(.+?) involving (" + "|".join(PLANET_NAMES) + r") centered on the (\d+)(?:st|nd|rd|th) house"
)
_FROM_SUN_RE = re.compile(
    r"\b(Mercury|Venus) (?:in|placed in|transiting) (?:the )?(\d+)(?:st|nd|rd|th) "
    r"(?:house )?from (?:the )?Sun\b"
)
_NODE_COMBUST_RE = re.compile(r"\b(Rahu|Ketu)\b[^.]{0,30}\bcombust", re.IGNORECASE)


# --------------------------------------------------------------------------- text helpers


def _norm_item(item: str) -> str:
    words = item.strip().lower().strip("'\".!").split()
    while words and words[0] in _STOP_LEAD:
        words = words[1:]
    return " ".join(words)


def _strip_parens(sentence: str) -> str:
    return re.sub(r"\([^)]*\)", " ", sentence)


def repeated_list_items(text: str) -> list[str]:
    """Items that occur twice inside one sentence (e.g. 'X, Y and Z tatha X, A and B')."""
    out: list[str] = []
    for sent in _SENT_SPLIT.split(text):
        items = [_norm_item(i) for i in _ITEM_SPLIT.split(_strip_parens(sent))]
        items = [
            i
            for i in items
            if len(i) >= 3
            and not re.search(r"\d", i)
            and not any(w in _IGNORED_ITEM_WORDS for w in i.split())
        ]
        out.extend(sorted(i for i, n in Counter(items).items() if n > 1))
    return out


def immediate_duplicate_words(text: str) -> list[str]:
    toks = [t.strip(",.;:()।'\"") for t in text.split()]
    return [a for a, b in itertools.pairwise(toks) if a and a == b and not re.search(r"\d", a)]


def x_and_x(text: str) -> list[str]:
    return [m.group(0) for m in _X_AND_X.finditer(text) if not m.group(1).strip().isdigit()]


def placeholders(text: str, allowed_slots: tuple[str, ...] = ()) -> list[str]:
    hits = []
    for m in _PLACEHOLDER.finditer(text):
        tok = m.group(0)
        if tok.startswith("{") and tok[1:-1] in allowed_slots:
            continue
        hits.append(tok)
    return hits


def ordinal_defects(text: str) -> list[str]:
    """Template-fill defects such as '1th', '2th', Hindi '1वें', '3थे'."""
    hits = [m.group(0) for m in _EN_ORDINAL_BAD.finditer(text)]
    return hits + [m.group(0) for m in _HI_ORDINAL_BAD.finditer(text)]


def text_issues(
    text: str, allowed_slots: tuple[str, ...] = (), *, prose: bool = True
) -> dict[str, list[str]]:
    """Text defects; ``prose`` enables the repeated-list-item check (user-facing en/hi text)."""
    res = {
        "repeated_list_item": repeated_list_items(text) if prose else [],
        "duplicated_word": immediate_duplicate_words(text),
        "x_and_x": x_and_x(text),
        "placeholder_unfilled": placeholders(text, allowed_slots),
        "ordinal_fill_defect": ordinal_defects(text),
    }
    return {k: v for k, v in res.items() if v}


# --------------------------------------------------------------------------- condition checks


def condition_issues(rule: dict[str, Any]) -> list[str]:
    """Astronomical / definitional impossibilities in a connective rule's condition."""
    cond = str(rule.get("condition", ""))
    out: list[str] = []
    m = _PAIR_RE.match(cond)
    if m:
        a, b = PLANET_CODE[m.group(1)], PLANET_CODE[m.group(2)]
        rel = m.group(3).lower()
        if a == b:
            out.append("SELF_CONJUNCTION")
        elif {a, b} == {"RA", "KE"}:
            out.append("RAHU_KETU_CONJUNCTION_OR_ASPECT")
        elif frozenset((a, b)) in INNER_PAIRS and re.search(
            r"mutual|drishti|aspect|opposition|7th", rel
        ):
            out.append("INNER_PLANET_MUTUAL_ASPECT_IMPOSSIBLE")
    m = _LORD_PAIR_RE.match(cond)
    if m and m.group(1) == m.group(3):
        out.append("SELF_CONJUNCTION")
    for fm in _FROM_SUN_RE.finditer(cond + " " + str(rule.get("en", ""))):
        h = int(fm.group(2))
        if h not in (1, 2, 12):
            out.append("INNER_PLANET_ELONGATION_IMPOSSIBLE")
    if _NODE_COMBUST_RE.search(cond + " " + str(rule.get("en", ""))):
        out.append("NODE_COMBUSTION_IMPOSSIBLE")
    m = _YOGA_RE.match(cond)
    if m and rule.get("bank") == "yogas":
        family, planet, house = m.group(1), PLANET_CODE[m.group(2)], int(m.group(3))
        if family == "Pancha Mahapurusha" and (
            planet not in MAHAPURUSHA_PLANETS or house not in KENDRAS
        ):
            out.append("MAHAPURUSHA_DEFINITION_INVALID")
        if family == "Chandra Yoga" and planet in ("SU", "RA", "KE"):
            out.append("CHANDRA_YOGA_EXCLUDES_SUN_AND_NODES")
        if family == "Surya Yoga" and planet in ("MO", "RA", "KE"):
            out.append("SURYA_YOGA_EXCLUDES_MOON_AND_NODES")
    return out


def _dedupe_key(rule: dict[str, Any]) -> tuple[str, ...] | None:
    """Order-independent key for mirror rules ('A and B' == 'B and A')."""
    cond = str(rule.get("condition", ""))
    m = _PAIR_RE.match(cond)
    if m:
        return ("pair", *sorted((m.group(1), m.group(2))), m.group(3))
    m = _LORD_PAIR_RE.match(cond)
    if m:
        return ("lords", m.group(2), *sorted((m.group(1), m.group(3)), key=int))
    return None


def _norm_text(t: str) -> str:
    return re.sub(r"[\W_]+", " ", t.lower()).strip()


def duplicate_groups(rules: list[dict[str, Any]]) -> dict[str, list[list[str]]]:
    """Exact (same en/hi/condition text) and near (mirror-pair) duplicate groups of rule ids."""
    exact: dict[tuple[str, str], list[str]] = defaultdict(list)
    near: dict[tuple[str, ...], list[str]] = defaultdict(list)
    for r in rules:
        for fld in ("en", "hi", "condition"):
            val = _norm_text(str(r.get(fld, "")))
            if val:
                exact[(fld, val)].append(str(r["id"]))
        k = _dedupe_key(r)
        if k:
            near[k].append(str(r["id"]))
    ex_groups = sorted({tuple(v) for v in exact.values() if len(v) > 1})
    return {
        "exact": [list(g) for g in ex_groups],
        "near_mirror": sorted(v for v in near.values() if len(v) > 1),
    }


# --------------------------------------------------------------------------- iteration


def iter_rule_files() -> Iterator[tuple[str, list[dict[str, Any]], str]]:
    """Yield (file_name, rules, kind) for every rule file; kind is 'connective' or 'schema'."""
    for f in CONNECTIVE_FILES:
        payload = json.loads((KB_DIR / f).read_text(encoding="utf-8"))
        yield f, list(payload.get("rules", [])), "connective"
    for p in sorted(KB_DIR.glob("rules_*.json")):
        yield p.name, json.loads(p.read_text(encoding="utf-8")), "schema"


def rule_texts(rule: dict[str, Any], kind: str) -> Iterator[tuple[str, str, tuple[str, ...]]]:
    if kind == "connective":
        for fld in ("en", "hi", "condition"):
            yield fld, str(rule.get(fld, "")), ()
    else:
        slots = tuple(rule.get("slots", []))
        for lang, t in (rule.get("templates") or {}).items():
            yield f"templates.{lang}", str(t), slots


def audit_rules(fname: str, rules: list[dict[str, Any]], kind: str) -> dict[str, Any]:
    by_issue: dict[str, list[str]] = defaultdict(list)
    for r in rules:
        rid = str(r.get("id"))
        for fld, text, slots in rule_texts(r, kind):
            for issue in text_issues(text, slots, prose=fld != "condition"):
                by_issue[f"{issue}"].append(f"{rid}:{fld}")
        if kind == "connective":
            for issue in condition_issues(r):
                by_issue[issue].append(rid)
            if fname in GENERATED_FILES and str(r.get("citation_status", "")).startswith(
                "TEXT_CONFIRMED"
            ):
                by_issue["citation_status_mislabelled"].append(rid)
    dups = duplicate_groups(rules) if kind == "connective" else {"exact": [], "near_mirror": []}
    return {
        "file": fname,
        "rule_count": len(rules),
        "issues": {k: {"count": len(v), "ids": v} for k, v in sorted(by_issue.items())},
        "duplicates": {
            "exact_groups": len(dups["exact"]),
            "exact": dups["exact"],
            "near_mirror_groups": len(dups["near_mirror"]),
            "near_mirror": dups["near_mirror"],
        },
    }


# --------------------------------------------------------------------------- mechanical fixes


def _remove_list_item(sentence: str, item: str, lang: str) -> str | None:
    """Drop one occurrence of a duplicated item from a 3-item list; None if no safe pattern."""
    i = re.escape(item)
    b = r"(?<![\w\u0900-\u097f-])"
    e = r"(?![\w\u0900-\u097f-])"
    seg = r"[^,;()।]+?"
    if lang == "en":
        conj = r",? and "
        pats = (
            (
                rf"(?P<a>{seg}), {b}{i}{e}{conj}(?P<c>{seg})(?=[,;.]| into| come| and|$)",
                "{a} and {c}",
            ),
            (rf"{b}{i}{e}, (?P<b>{seg}){conj}", "{b} and "),
            (rf"(?P<a>{seg}), (?P<b>{seg}){conj}{b}{i}{e}", "{a} and {b}"),
        )
    else:
        conj = r" और "
        pats = (
            (rf"(?P<a>{seg}), {b}{i}{e}{conj}", "{a} और "),
            (rf"{b}{i}{e}, (?P<b>{seg}){conj}", "{b} और "),
            (rf"(?P<a>{seg}), (?P<b>{seg}){conj}{b}{i}{e}", "{a} और {b}"),
        )
    low = sentence.lower()
    before = len(re.findall(b + i + e, low, flags=re.IGNORECASE))
    for pat, repl in pats:
        for m in re.finditer(pat, sentence, flags=re.IGNORECASE):
            new = sentence[: m.start()] + repl.format(**m.groupdict()) + sentence[m.end() :]
            after = len(re.findall(b + i + e, new.lower(), flags=re.IGNORECASE))
            if after == before - 1:
                return new
    return None


def fix_text(text: str, lang: str) -> tuple[str, list[str]]:
    actions: list[str] = []
    new = text
    if lang == "en":
        new2 = _EN_ORDINAL_BAD.sub(lambda m: _EN_ORDINAL_OK[m.group(1)], new)
        new2 = re.sub(r"\bA aspect\b", "An aspect", new2)
        new2 = re.sub(
            r"\bauthority, leadership, and vitality blends\b",
            "authority, leadership, and vitality blend",
            new2,
        )
    else:
        new2 = _HI_ORDINAL_BAD.sub(lambda m: _HI_ORDINAL_OK[m.group(1) or m.group(2)], new)
    if new2 != new:
        actions.append("ordinal_or_grammar")
        new = new2
    # collapse "X and X" (e.g. "measured speech and speech, trade") to one X
    new2 = _X_AND_X.sub(lambda m: m.group(1) if len(m.group(1).strip()) >= 3 else m.group(0), new)
    if new2 != new:
        actions.append("x_and_x")
        new = new2
    # collapse immediately duplicated words ("विचार विचार")
    new2 = re.sub(r"(?<!\S)(\S+)( \1)+(?!\S)", r"\1", new)
    if new2 != new:
        actions.append("duplicated_word")
        new = new2
    sentences = _SENT_SPLIT.split(new)
    changed = False
    for idx, sent in enumerate(sentences):
        for _ in range(3):
            reps = repeated_list_items(sent)
            if not reps:
                break
            fixed = _remove_list_item(sent, reps[0], lang)
            if fixed is None:
                break
            sent = fixed
            changed = True
        sentences[idx] = sent
    if changed:
        actions.append("repeated_list_item")
        new = " ".join(sentences)
    return new, actions


def _fix_inner_pair(rule: dict[str, Any]) -> bool:
    """Sun/Mercury/Venus pairs can conjoin but never stand in mutual 7th aspect: keep conjunction."""
    if "INNER_PLANET_MUTUAL_ASPECT_IMPOSSIBLE" not in condition_issues(rule):
        return False
    rule["condition"] = re.sub(
        r" in conjunction or mutual Graha Drishti\.$", " in conjunction.", str(rule["condition"])
    )
    rule["exception"] = (
        str(rule.get("exception", "")).rstrip()
        + " Only conjunction applies: Mercury stays within about 28 deg and Venus within about"
        " 47 deg of the Sun, so these two can never be 180 deg apart."
    ).strip()
    rule["en"] = str(rule["en"]).replace(" conjoin or mutually aspect,", " conjoin,")
    rule["hi"] = str(rule["hi"]).replace("की युति या परस्पर दृष्टि से", "की युति से")
    return "INNER_PLANET_MUTUAL_ASPECT_IMPOSSIBLE" not in condition_issues(rule)


def fix_generated_file(fname: str) -> dict[str, Any]:
    path = KB_DIR / fname
    payload = json.loads(path.read_text(encoding="utf-8"))
    rules: list[dict[str, Any]] = payload["rules"]
    before = audit_rules(fname, rules, "connective")
    removed: dict[str, list[str]] = defaultdict(list)
    fixed: dict[str, list[str]] = defaultdict(list)

    kept: list[dict[str, Any]] = []
    for r in rules:
        if _fix_inner_pair(r):
            fixed["inner_planet_aspect_rewritten_to_conjunction"].append(r["id"])
        bad = [i for i in condition_issues(r)]
        if bad:
            removed[bad[0]].append(r["id"])
            continue
        kept.append(r)

    seen: dict[tuple[str, ...], str] = {}
    deduped: list[dict[str, Any]] = []
    for r in kept:
        k = _dedupe_key(r)
        if k is not None and k in seen:
            removed["near_duplicate_mirror"].append(f"{r['id']}~{seen[k]}")
            continue
        if k is not None:
            seen[k] = r["id"]
        deduped.append(r)

    exact_seen: dict[str, str] = {}
    final: list[dict[str, Any]] = []
    for r in deduped:
        key = _norm_text(str(r.get("en", ""))) + "|" + _norm_text(str(r.get("hi", "")))
        if key in exact_seen:
            removed["exact_duplicate"].append(f"{r['id']}~{exact_seen[key]}")
            continue
        exact_seen[key] = r["id"]
        final.append(r)

    for r in final:
        for fld in ("en", "hi", "condition", "locator", "exception"):
            if fld not in r:
                continue
            lang = "hi" if fld == "hi" else "en"
            new, acts = fix_text(str(r[fld]), lang)
            if new != r[fld]:
                r[fld] = new
                for a in acts:
                    fixed[f"{a}"].append(f"{r['id']}:{fld}")
        if str(r.get("citation_status", "")).startswith("TEXT_CONFIRMED"):
            r["citation_status"] = GENERATED_STATUS
            fixed["citation_status_relabelled"].append(r["id"])

    payload["rules"] = final
    meta = payload.setdefault("meta", {})
    meta["rule_count"] = len(final)
    meta["citation_status_note"] = (
        "All rules relabelled GENERATED_UNCITED on 2026-12-20: prose is original template-"
        "generated text; no verse-level locator has been confirmed against a source text."
    )
    meta["integrity_audit"] = "docs/review/KB_AUDIT_2026-12-20.json"
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    after = audit_rules(fname, final, "connective")
    return {
        "file": fname,
        "rules_before": len(rules),
        "rules_after": len(final),
        "before": before,
        "removed": {k: {"count": len(v), "ids": v} for k, v in sorted(removed.items())},
        "fixed": {k: {"count": len(v), "ids": v} for k, v in sorted(fixed.items())},
        "remaining": after,
    }


def fix_schema_file(fname: str) -> dict[str, Any]:
    """Mechanical text fixes (ordinals, duplicated words) on schema-rule templates."""
    path = KB_DIR / fname
    rules: list[dict[str, Any]] = json.loads(path.read_text(encoding="utf-8"))
    fixed: dict[str, list[str]] = defaultdict(list)
    for r in rules:
        for lang, t in (r.get("templates") or {}).items():
            new, acts = fix_text(str(t), lang)
            if new != t:
                r["templates"][lang] = new
                for a in acts:
                    fixed[a].append(f"{r['id']}:templates.{lang}")
    if fixed:
        path.write_text(json.dumps(rules, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"file": fname, "fixed": {k: {"count": len(v), "ids": v} for k, v in fixed.items()}}


def _summary_counts(audit: dict[str, Any]) -> dict[str, int]:
    out = {k: int(v["count"]) for k, v in audit["issues"].items()}
    out["exact_duplicate_groups"] = int(audit["duplicates"]["exact_groups"])
    out["near_mirror_duplicate_groups"] = int(audit["duplicates"]["near_mirror_groups"])
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--fix", action="store_true", help="apply fixes to generated batches")
    ap.add_argument("--report", type=Path, default=None)
    args = ap.parse_args(argv)
    report: dict[str, Any] = {"audit_date": "2026-12-20", "tool": "parashar.knowledge.kb_integrity"}
    if args.fix:
        report["fixes"] = [fix_generated_file(f) for f in GENERATED_FILES]
        report["summary"] = {
            f["file"]: {
                "rules_before": f["rules_before"],
                "rules_after": f["rules_after"],
                "found_before_fix": _summary_counts(f["before"]),
                "removed": {k: v["count"] for k, v in f["removed"].items()},
                "fixed": {k: v["count"] for k, v in f["fixed"].items()},
                "remaining_after_fix": _summary_counts(f["remaining"]),
            }
            for f in report["fixes"]
        }
        report["schema_fixes"] = [
            fx
            for fname, rules, kind in list(iter_rule_files())
            if kind == "schema" and any(audit_rules(fname, rules, kind)["issues"])
            for fx in [fix_schema_file(fname)]
        ]
    from parashar.knowledge.corpus import tier_gate_report

    report["tier_a_gate"] = tier_gate_report()
    report["all_files_after"] = {
        fname: _summary_counts(audit_rules(fname, rules, kind))
        for fname, rules, kind in iter_rule_files()
    }
    text = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(text, encoding="utf-8")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
