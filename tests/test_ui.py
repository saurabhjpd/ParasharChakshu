"""View-layer tests for UI_HTML and SVG chart rendering (FR-701..FR-710)."""

from __future__ import annotations

from parashar.api.render import render_svg
from parashar.api.ui import UI_HTML
from parashar.astrocore.charts import build_d1


def test_ui_html_has_bilingual_and_accessibility_controls():
    assert "Parashar Chakshu" in UI_HTML
    assert "पराशर चक्षु" in UI_HTML
    assert 'id="lang-btn"' in UI_HTML
    assert 'id="digit-btn"' in UI_HTML
    assert 'role="tablist"' in UI_HTML
    assert 'id="chart-legend"' in UI_HTML
    assert 'id="chart-table"' in UI_HTML
    assert 'id="tab-uncertainty"' in UI_HTML
    assert "@media print" in UI_HTML
    assert "130mm" in UI_HTML  # FR-706: >= 120 mm print chart width


def test_ui_html_has_dasha_drilldown_and_safe_escaping():
    assert "Antardasha" in UI_HTML
    assert "Pratyantardasha" in UI_HTML
    assert "function esc(" in UI_HTML
    assert "toggleDigits" in UI_HTML
    assert "toggleLang" in UI_HTML


def test_render_svg_western_and_devanagari_digits():
    chart = build_d1(45.0, {"SU": 15.0, "MO": 100.0})
    svg_west = render_svg(chart, "hi", devanagari_digits=False)
    svg_dev = render_svg(chart, "hi", devanagari_digits=True)
    assert 'role="img"' in svg_west
    assert ">2<" in svg_west
    assert ">२<" in svg_dev
