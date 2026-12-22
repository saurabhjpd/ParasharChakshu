"""Automated UI design-system, localization parity, and PDF theme regression tests."""

from __future__ import annotations

import re

from parashar.api.pdf_theme import build_css
from parashar.api.ui import UI_HTML


def test_ui_i18n_en_hi_key_parity_and_non_empty() -> None:
    m = re.search(r"const I18N = (\{.*?\n\});", UI_HTML, re.S)
    assert m is not None
    raw_js = m.group(1)
    en_part, hi_part = raw_js.split("\n  },\n  hi: {")
    en_keys = set(re.findall(r"(?:^|,|\{)\s*([a-zA-Z0-9_]+)\s*:", en_part)) - {"en"}
    hi_keys = set(re.findall(r"(?:^|,|\{)\s*([a-zA-Z0-9_]+)\s*:", hi_part))
    assert en_keys == hi_keys
    assert len(en_keys) >= 75


def test_ui_design_system_dark_theme_persistence_and_no_legacy_headings() -> None:
    for required_token in (
        '[data-theme="dark"]',
        "prefers-reduced-motion: reduce",
        'localStorage.getItem("parashar_lang")',
        'localStorage.getItem("parashar_theme")',
        'id="active-ctx-pill"',
        'id="theme-btn"',
        'id="lbl-sec-personal"',
        'id="lbl-sec-birth"',
        "exploratoryBadge",
    ):
        assert required_token in UI_HTML, f"Missing {required_token}"

    for legacy_hardcoded in (
        "<h3>Shadbala Strength (Rupas)</h3>",
        "<h3>Yogas</h3>",
        "<h3>Sarvashtakavarga (SAV)</h3>",
        "<h3>Chara Karakas</h3>",
        "<h3>Yogini Dasha</h3>",
        "<h3>Jaimini Chara Dasha</h3>",
        "<h3>Ashtottari Dasha</h3>",
        "<h3>Evidence Trace Registry</h3>",
    ):
        assert legacy_hardcoded not in UI_HTML, f"Hardcoded heading remains: {legacy_hardcoded}"


def test_pdf_theme_prioritizes_noto_devanagari_in_hindi_mode() -> None:
    css_hi = build_css(
        header_left="H",
        header_right="R",
        footer_left="F",
        page_word="पृष्ठ ",
        hi=True,
    )
    css_en = build_css(
        header_left="H",
        header_right="R",
        footer_left="F",
        page_word="Page ",
        hi=False,
    )
    assert 'font-family: "NotoDev", "NotoLatin", sans-serif;' in css_hi
    assert 'font-family: "NotoLatin", "NotoDev", sans-serif;' in css_en
