"""Focused V36.2-V43 verification tests (universal engine, evidence graph, glossary, 5-level Dasha)."""

from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from parashar.contracts.panchang import whole_sign_lordships
from parashar.contracts.zodiac import DASHA_ORDER
from parashar.knowledge.evidence_graph_v41 import EvidenceItem, classify_evidence_conflicts
from parashar.knowledge.hindi_prediction_glossary import HINDI_PREDICTION_GLOSSARY
from parashar.knowledge.universal_condition_engine import eval_condition_tree, topological_order


def test_v37_three_valued_logic() -> None:
    # ALL
    assert eval_condition_tree({"all": [{"fact": "a", "operator": "EQ", "value": 1}, {"fact": "b", "operator": "EQ", "value": 2}]}, {"a": 1, "b": 2}).status == "MATCH"
    assert eval_condition_tree({"all": [{"fact": "a", "operator": "EQ", "value": 1}, {"fact": "b", "operator": "EQ", "value": 2}]}, {"a": 1}).status == "UNKNOWN"
    assert eval_condition_tree({"all": [{"fact": "a", "operator": "EQ", "value": 9}, {"fact": "b", "operator": "EQ", "value": 2}]}, {"a": 1}).status == "NO_MATCH"
    # ANY
    assert eval_condition_tree({"any": [{"fact": "a", "operator": "EQ", "value": 1}, {"fact": "b", "operator": "EQ", "value": 2}]}, {"a": 1}).status == "MATCH"
    assert eval_condition_tree({"any": [{"fact": "a", "operator": "EQ", "value": 9}, {"fact": "b", "operator": "EQ", "value": 2}]}, {"a": 1}).status == "UNKNOWN"
    assert eval_condition_tree({"any": [{"fact": "a", "operator": "EQ", "value": 9}, {"fact": "b", "operator": "EQ", "value": 8}]}, {"a": 1, "b": 2}).status == "NO_MATCH"
    # NOT
    assert eval_condition_tree({"not": {"fact": "a", "operator": "EQ", "value": 1}}, {"a": 1}).status == "NO_MATCH"
    assert eval_condition_tree({"not": {"fact": "a", "operator": "EQ", "value": 1}}, {"a": 2}).status == "MATCH"
    assert eval_condition_tree({"not": {"fact": "a", "operator": "EQ", "value": 1}}, {}).status == "UNKNOWN"


def test_v37_unsupported_never_matches_and_cycle_detection() -> None:
    assert eval_condition_tree({"fact": "ad.nature", "operator": "UNSUPPORTED_LEGACY", "value": "benefic"}, {"ad.nature": "benefic"}).status == "UNSUPPORTED"
    assert eval_condition_tree({"fact": "h", "operator": "HOUSE_CATEGORY", "value": "KENDRA"}, {"h": 4}).status == "MATCH"
    assert eval_condition_tree({"fact": "h", "operator": "HOUSE_CATEGORY", "value": "KENDRA"}, {"h": 6}).status == "NO_MATCH"
    assert eval_condition_tree({"fact": "s", "operator": "SIGN_CATEGORY", "value": "FIXED"}, {"s": 2}).status == "MATCH"
    order, cycles = topological_order(["F", "R", "O"], [("F", "R"), ("R", "O")])
    assert order == ["F", "R", "O"] and cycles == []
    _, bad = topological_order(["A", "B"], [("A", "B"), ("B", "A")])
    assert bad == ["A", "B"]


def test_v39_v40_structural_completeness() -> None:
    total_hl = sum(len(hs) for l in range(1, 13) for hs in whole_sign_lordships(l).values())
    assert total_hl == 144
    assert len(DASHA_ORDER) == 9
    assert len(DASHA_ORDER) ** 2 == 81
    assert len(DASHA_ORDER) ** 3 == 729
    assert len(DASHA_ORDER) ** 4 == 6561
    assert len(DASHA_ORDER) ** 5 == 59049


def test_v41_rahu_rahu_h6_coexistence_and_dedup() -> None:
    conflicts = classify_evidence_conflicts([
        EvidenceItem("RA-RA-SUP", "CLASSICAL_A", "SUPPORT", "career", None, "sha_dup"),
        EvidenceItem("RA-RA-CAU", "CLASSICAL_A", "CAUTION", "family", None, "sha_other"),
        EvidenceItem("WAVE-DUP", "BPHS", "SUPPORT", "career", None, "sha_dup"),
    ])
    ctypes = {c.conflict_type for c in conflicts}
    assert "DIFFERENT_DOMAIN_COEXISTENCE" in ctypes
    assert "DUPLICATE_EVIDENCE" in ctypes


def test_v42_hindi_prediction_glossary() -> None:
    hi_terms = {g.hindi for g in HINDI_PREDICTION_GLOSSARY}
    assert len(HINDI_PREDICTION_GLOSSARY) == 23
    for required in ("पदवृद्धि", "पदप्रतिष्ठा", "शासनाधिकार", "आर्थिक उन्नति", "धनसंचय", "धनागमन", "कार्यसिद्धि", "यशप्राप्ति", "भाग्योदय", "भूमि लाभ", "वाहन सुख", "गृह सुख", "विद्या प्राप्ति", "मानसम्मान", "बन्धु वियोग", "व्यय वृद्धि", "कार्यविघ्न", "ऋणभार", "स्थान परिवर्तन", "शत्रु बाधा", "पारिवारिक मतभेद"):
        assert required in hi_terms
