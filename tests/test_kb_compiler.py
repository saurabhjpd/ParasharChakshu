"""Tests for the lossless knowledge bank compiler and legacy astro rule extractor."""

from __future__ import annotations

from parashar.knowledge.compiler import (
    DEFAULT_BUNDLE_PATH,
    build_compiled_bundle,
    load_compiled_kb,
)
from parashar.knowledge.legacy_extractor import extract_legacy_astro_rules


def test_legacy_extractor_filters_ui_labels_and_flags_krutidev() -> None:
    rules, stats = extract_legacy_astro_rules()
    assert stats["source_exists"] is True
    assert stats["source_rows"] == 7744
    assert stats["extracted"] == len(rules) == 4819
    assert stats["excluded"] == 2925
    assert stats["krutidev_hindi_rows"] == 471

    excluded_keys = set(stats["excluded_by_table"].keys())
    assert "HOREXPRO_LAG1:CNVT" in excluded_keys
    assert "KUNDLI_PRO_DEF:Dictionary" in excluded_keys
    assert "HOREXPRO_LAG1:YogName" in excluded_keys

    # Ensure no UI label table leaked in and KrutiDev rows are converted cleanly with raw backup
    assert all(r["table"] not in ("CNVT", "Dictionary", "YogName", "Muhu") for r in rules)
    kp_rows = [r for r in rules if r["legacy_source"] == "KUNDLI_PRO_DEF" and r["hi"]]
    assert kp_rows and all(r["hi_encoding"] == "UNICODE_CONVERTED_FROM_KRUTIDEV" for r in kp_rows)
    assert all(any("\u0900" <= ch <= "\u097f" for ch in r["hi"]) for r in kp_rows)
    assert all(r.get("hi_raw_krutidev") for r in kp_rows)


def test_compiled_bundle_is_lossless_and_has_zero_duplicate_ids() -> None:
    bundle = build_compiled_bundle(include_legacy_astro=True)
    meta = bundle["meta"]
    assert meta["duplicate_ids"] == []
    assert meta["total_rules"] == meta["unique_ids"] == len(bundle["rules"])
    assert meta["group_counts"]["classical"] == 513
    assert meta["group_counts"]["legacy_astro"] == 4819
    assert meta["group_counts"]["specialist"] == 6
    assert meta["group_counts"]["experimental"] == 2
    assert meta["source_count"] == 47


def test_compiled_bundle_file_loads_and_indexes_work() -> None:
    assert DEFAULT_BUNDLE_PATH.exists()
    kb = load_compiled_kb()
    assert kb.verify_integrity() is True
    assert kb.meta["total_rules"] >= 7000
    assert kb.lookup_by_legacy_key("Sun-Mer:CNJ")
    assert len(kb.lookup_by_bank("LEGACY_TRANSITS")) == 108
    assert kb.lookup_by_id("LEG-HOR-ASP-0001") is not None
