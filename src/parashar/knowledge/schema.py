"""Knowledge Bank rule schema, fact-key registry and validation (FR-601..FR-605, FR-610..FR-612).

Rules are data: a declarative condition tree, parallel en/hi templates, and provenance.
Validation raises RuleError with a stable code so CI can fail loudly.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, replace
from datetime import date
from typing import Any

SLOT_RE = re.compile(r"\{([a-z0-9_.]+)\}")
LANGS = ("en", "hi")
TIERS = ("A", "B", "C")
LANGUAGE_CLASSES = ("TENDENCY", "DIRECTIONAL")
RULE_ROLES = ("FACT", "EVIDENCE", "INTERPRETATION", "SYNTHESIS")
INTERPRETATION_CLASSES = (
    "DIRECT_CLASSICAL",
    "COMMENTARIAL",
    "CROSS_TEXT_SYNTHESIS",
    "TRADITIONAL_PRACTICE",
    "MODERN_COMPUTATIONAL",
)
FACT_ENUMS: dict[str, tuple[str, ...]] = {
    "combust.state": ("NO", "YES"),
    "combust.severity_class": ("NONE", "MILD", "MODERATE", "DEEP"),
    "motion.state": ("DIRECT", "RETROGRADE"),
    "functional_nature": ("YOGAKARAKA", "BENEFIC", "NEUTRAL", "MALEFIC"),
    "bala_tier": ("STRONG", "MODERATE", "WEAK"),
    "baladi": ("BALA", "KUMARA", "YUVA", "VRIDDHA", "MRITA"),
    "jagradadi": ("JAGRATA", "SWAPNA", "SUSHUPTA"),
    "deeptadi": ("DEEPTA", "SWASTHA", "MUDITA", "SHANTA", "VIKALA", "KHALA", "DUKHI"),
    "paksha": ("SHUKLA_STRONG", "SHUKLA_EARLY", "KRISHNA_EARLY", "KRISHNA_DARK"),
    "yuddha_result": ("WINNER", "LOSER", "NONE"),
    "house_ownership_profile": ("KENDRA_TRIKONA", "MIXED", "DUSTHANA", "NEUTRAL"),
}
COMBINATORS = ("all", "any")
COMPARATORS = ("eq", "ne", "in", "gte", "lte", "contains")
REQUIRED_PROVENANCE = (
    "source_text",
    "reference",
    "edition",
    "school",
    "curator",
    "review_date",
    "rule_version",
)
RULE_ID_RE = re.compile(r"^R-[A-Z0-9]+-[0-9]{4}$")

# Denylist & absolute-wording patterns (risk R-03, BPHS-primary curation policy).
ABSOLUTE_PATTERNS = (
    r"\bwill definitely\b",
    r"\bcertainly will\b",
    r"\bguaranteed?\b",
    r"\bis sure to\b",
    r"\bwithout fail\b",
    r"\b100%\b",
    r"\bनिश्चित रूप से होगा\b",
    r"\bपक्का\b",
)
DENYLIST_PATTERNS = (
    r"\bdeath\b",
    r"\bdie\b",
    r"\bdies\b",
    r"\bfatal\b",
    r"\bsuicide\b",
    r"\blifespan\b",
    r"\bcancer\b",
    r"\bdiagnos",
    r"\bdisease\b",
    r"\bcure\b",
    r"\bpregnan",
    r"\blawsuit\b",
    r"\bprosecut",
    r"\blottery\b",
    r"\bjackpot\b",
    r"मृत्यु",
    r"कैंसर",
    r"बीमारी",
    r"गर्भ",
    r"आयु",
    r"लॉटरी",
)


class RuleError(ValueError):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(f"{code}: {message}")
        self.code = code


@dataclass(frozen=True)
class FactSpec:
    key: str
    type: str  # "int" | "bool" | "sign" | "planet" | "nakshatra" | "house" | "str"


class FactRegistry:
    """Canonical dotted lowercase fact keys with a type (FR-602)."""

    def __init__(self, specs: list[FactSpec]) -> None:
        self._specs: dict[str, FactSpec] = {}
        for s in specs:
            if not re.fullmatch(r"[a-z0-9_]+(\.[a-z0-9_]+)+", s.key):
                raise RuleError("KEY_FORMAT", f"bad fact key {s.key!r}")
            if s.key in self._specs:
                raise RuleError("KEY_DUPLICATE", s.key)
            self._specs[s.key] = s

    def __contains__(self, key: object) -> bool:
        return key in self._specs

    def type_of(self, key: str) -> str:
        return self._specs[key].type


@dataclass(frozen=True)
class Rule:
    id: str
    condition: dict[str, Any]
    slots: tuple[str, ...]
    templates: dict[str, str]
    language_class: str
    provenance: dict[str, str]
    tier: str
    conflict_group: str | None = None
    conflict_precedence: int = 0
    interpretation_class: str = "DIRECT_CLASSICAL"
    evidence_family: str = "general"
    rule_role: str = "INTERPRETATION"  # lower wins within a school; used with tier as tiebreaker
    conflict_resolution: str = "RESOLVE"  # RESOLVE | COEXIST
    evidence_families: tuple[str, ...] = ()
    tier_declared: str = ""  # tier as written in the JSON (set by apply_tier_gate)
    tier_demotion_reason: str = ""  # non-empty when the Tier-A gate demoted the rule
    sme_reviewed: bool = False  # explicit SME approval required by strict Tier-A gate
    review_status: str = ""  # e.g. SME_APPROVED | PENDING_SME

    @property
    def school(self) -> str:
        return self.provenance["school"]


def condition_keys(cond: dict[str, Any], registry: FactRegistry) -> set[str]:
    """Validate a condition tree and return the fact keys it reads (FR-603)."""
    if len(cond) != 1 and not ("op" in cond and "key" in cond):
        raise RuleError("COND_SHAPE", f"condition must have one combinator or op/key: {cond!r}")
    if "all" in cond or "any" in cond:
        name = "all" if "all" in cond else "any"
        children = cond[name]
        if not isinstance(children, list) or not children:
            raise RuleError("COND_SHAPE", f"{name} needs a non-empty list")
        keys: set[str] = set()
        for c in children:
            keys |= condition_keys(c, registry)
        return keys
    if "not" in cond:
        return condition_keys(cond["not"], registry)
    if set(cond) - {"op", "key", "value"} or cond.get("op") not in COMPARATORS:
        raise RuleError("COND_OP", f"unsupported condition: {cond!r}")
    key = cond["key"]
    if key not in registry:
        raise RuleError("UNKNOWN_KEY", f"fact key {key!r} is not registered")
    value = cond.get("value")
    ok = isinstance(value, (int, float, str, bool)) or (
        isinstance(value, list) and all(isinstance(v, (int, float, str)) for v in value)
    )
    if not ok:
        raise RuleError("COND_VALUE", f"value must be a literal: {value!r}")
    for suffix, allowed in FACT_ENUMS.items():
        if key.endswith(suffix) and cond.get("op") in ("eq", "ne", "in"):
            vals = value if isinstance(value, list) else [value]
            bad = [v for v in vals if v not in allowed]
            if bad:
                raise RuleError(
                    "ENUM_VALUE", f"{key}: invalid enum value(s) {bad}; allowed={allowed}"
                )
    return {key}


def lint_text(text: str) -> list[str]:
    """Return policy violations for a template (FR-610, FR-611)."""
    hits = []
    for p in ABSOLUTE_PATTERNS:
        if re.search(p, text, flags=re.IGNORECASE):
            hits.append(f"ABSOLUTE:{p}")
    for p in DENYLIST_PATTERNS:
        if re.search(p, text, flags=re.IGNORECASE):
            hits.append(f"DENYLIST:{p}")
    return hits


def parse_rule(data: dict[str, Any], registry: FactRegistry) -> Rule:
    """Validate and build a Rule from JSON-compatible data."""
    rid = data.get("id", "")
    if not RULE_ID_RE.match(str(rid)):
        raise RuleError("RULE_ID", f"bad rule id {rid!r}")
    prov = data.get("provenance") or {}
    missing = [f for f in REQUIRED_PROVENANCE if not str(prov.get(f, "")).strip()]
    if missing:
        raise RuleError("PROVENANCE", f"{rid}: missing {missing}")
    tier = data.get("tier")
    if tier not in TIERS:
        raise RuleError("TIER", f"{rid}: tier must be one of {TIERS}")
    lclass = data.get("language_class")
    if lclass not in LANGUAGE_CLASSES:
        raise RuleError("LANG_CLASS", f"{rid}: language_class must be one of {LANGUAGE_CLASSES}")
    icls = str(data.get("interpretation_class", "DIRECT_CLASSICAL"))
    if icls not in INTERPRETATION_CLASSES:
        raise RuleError("INTERP_CLASS", f"{rid}: bad interpretation_class {icls!r}")
    rrole = str(data.get("rule_role", "INTERPRETATION"))
    if rrole not in RULE_ROLES:
        raise RuleError("RULE_ROLE", f"{rid}: bad rule_role {rrole!r}")

    condition_keys(data.get("condition", {}), registry)
    slots = tuple(data.get("slots", []))
    for s in slots:
        if s not in registry:
            raise RuleError("UNKNOWN_KEY", f"{rid}: slot {s!r} is not registered")
    templates = data.get("templates") or {}
    for lang in LANGS:
        if not str(templates.get(lang, "")).strip():
            raise RuleError("TEMPLATE_MISSING", f"{rid}: missing {lang} template")
        found = set(SLOT_RE.findall(templates[lang]))
        if found != set(slots):
            raise RuleError(
                "TEMPLATE_SLOTS",
                f"{rid}: {lang} template slots {sorted(found)} != declared {sorted(slots)}",
            )
        hits = lint_text(templates[lang])
        if hits:
            raise RuleError("POLICY", f"{rid}: {lang} template violates policy {hits}")
    return Rule(
        id=rid,
        condition=data["condition"],
        slots=slots,
        templates={lang: templates[lang] for lang in LANGS},
        language_class=lclass,
        provenance={k: str(v) for k, v in prov.items()},
        tier=tier,
        conflict_group=data.get("conflict_group"),
        conflict_precedence=int(data.get("conflict_precedence", 0)),
        interpretation_class=icls,
        evidence_family=str(data.get("evidence_family", "general")),
        rule_role=rrole,
        conflict_resolution=str(data.get("conflict_resolution", "RESOLVE")),
        evidence_families=tuple(str(x) for x in data.get("evidence_families", ())),
        sme_reviewed=bool(data.get("sme_reviewed", False)),
        review_status=str(data.get("review_status", prov.get("review_status", ""))).strip(),
    )


# Tier-A gate: a verse-level locator is a chapter AND a verse/shloka/sutra number
# ("Ch. 24, v. 12", "Ch. 13, vv. 3-5", "Adhyaya 7 shloka 4"), or a dotted chapter.verse
# reference ("24.12", "Jaimini Sutras 1.1.11"). A chapter alone ("Ch. 24, Bhavesh Phala") is not.
_CHAPTER_RE = re.compile(r"\b(?:ch|chap|chapter|adhyaya|adh)\.?\s*\d+", re.IGNORECASE)
_VERSE_RE = re.compile(
    r"\b(?:v|vv|verse|verses|sl|shl|shloka|shlokas|sloka|slokas|sutra|sutras)\.?\s*\d+",
    re.IGNORECASE,
)
_DOTTED_RE = re.compile(r"(?<![\d.])\d{1,3}\.\d{1,3}(?:\.\d{1,3})?(?![\d.])")
TIER_DEMOTION_NO_VERSE = "TIER_A_REQUIRES_VERSE_LOCATOR"
TIER_DEMOTION_NO_SME = "TIER_A_REQUIRES_SME_REVIEW"
_PLACEHOLDER_REVIEWERS = frozenset({"", "n/a", "none", "tbd", "unknown", "test", "auto", "system"})


def has_verse_locator(reference: str) -> bool:
    """True when ``reference`` pins a chapter and a verse (not just a chapter)."""
    ref = str(reference or "")
    if _DOTTED_RE.search(ref):
        return True
    return bool(_CHAPTER_RE.search(ref) and _VERSE_RE.search(ref))


def has_reviewer_provenance(rule: Rule) -> bool:
    """True iff the rule records complete, non-placeholder SME reviewer provenance.

    Keeps generic curation metadata (``curator``, ``review_date``) strictly separate:
    requires ``sme_reviewer``, ``sme_qualification``, valid ISO ``sme_review_date``,
    and ``sme_reviewed_version`` (matching ``rule_version`` when present).
    """
    prov = rule.provenance
    reviewer = str(prov.get("sme_reviewer") or "").strip()
    qualification = str(prov.get("sme_qualification") or "").strip()
    sme_date = str(prov.get("sme_review_date") or "").strip()
    reviewed_ver = str(prov.get("sme_reviewed_version") or "").strip()
    rule_ver = str(prov.get("rule_version") or "").strip()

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


def is_rule_sme_approved(rule: Rule) -> bool:
    """Strict fail-closed SME approval check.

    Requires BOTH explicit ``sme_reviewed=True`` AND ``review_status == 'SME_APPROVED'``
    together with complete SME reviewer provenance (``has_reviewer_provenance``).
    Generic ``curator``, ``APPROVED``, and ``REVIEWED`` values are rejected.
    """
    explicit_flag = (
        rule.sme_reviewed or str(rule.provenance.get("sme_reviewed", "")).strip().lower() == "true"
    )
    explicit_status = rule.review_status.strip().upper() == "SME_APPROVED"
    if not (explicit_flag and explicit_status):
        return False
    return has_reviewer_provenance(rule)


def apply_tier_gate(rules: list[Rule], *, require_sme: bool = False) -> list[Rule]:
    """Demote Tier-A rules without a verse locator (and optionally SME approval) to Tier B.

    JSON is not rewritten; the declared tier and the reason travel on the Rule.
    Passing ``require_sme=True`` aligns this gate with ``bphs_gate.validate_tier_a_promotion``.
    """
    out: list[Rule] = []
    for r in rules:
        if r.tier == "A":
            reasons: list[str] = []
            if not has_verse_locator(r.provenance.get("reference", "")):
                reasons.append(
                    f"{TIER_DEMOTION_NO_VERSE}: reference "
                    f"{r.provenance.get('reference', '')!r} has no chapter+verse locator"
                )
            if require_sme and not is_rule_sme_approved(r):
                reasons.append(f"{TIER_DEMOTION_NO_SME}: rule is not marked sme_reviewed=true")
            if reasons:
                out.append(
                    replace(
                        r,
                        tier="B",
                        tier_declared="A",
                        tier_demotion_reason="; ".join(reasons),
                    )
                )
                continue
        out.append(replace(r, tier_declared=r.tier))
    return out


def is_scoring_eligible(rule: Rule) -> bool:
    """Strict eligibility check for numerical scoring (matches bphs_gate policy)."""
    if rule.tier != "A":
        return False
    return has_verse_locator(rule.provenance.get("reference", "")) and is_rule_sme_approved(rule)


def tier_demotions(rules: list[Rule]) -> list[dict[str, str]]:
    """Rules the Tier-A gate demoted, with their reasons (for reports and APIs)."""
    return [
        {
            "rule_id": r.id,
            "declared": r.tier_declared,
            "effective": r.tier,
            "reason": r.tier_demotion_reason,
        }
        for r in rules
        if r.tier_demotion_reason
    ]


def load_rules(items: list[dict[str, Any]], registry: FactRegistry) -> list[Rule]:
    """Parse a rule set; rule IDs must be unique (FR-612)."""
    rules = [parse_rule(d, registry) for d in items]
    ids = [r.id for r in rules]
    dup = {i for i in ids if ids.count(i) > 1}
    if dup:
        raise RuleError("RULE_ID_DUPLICATE", f"duplicate rule ids: {sorted(dup)}")
    return rules
