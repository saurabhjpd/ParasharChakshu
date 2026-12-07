"""AC-701: SVG polygons equal CR-3; labels anchored per CR-4."""

import re

from parashar.api.render import number_anchor, render_svg
from parashar.astrocore.charts import build_d1
from parashar.contracts.geometry import HOUSE_POLYGONS


def test_ac701_polygons_and_labels():
    svg = render_svg(build_d1(45.0, {"JU": 100.0}), "hi", devanagari_digits=True)
    for house, poly in HOUSE_POLYGONS.items():
        pts = " ".join(f"{x},{y}" for x, y in poly)
        assert f'data-house="{house}" points="{pts}"' in svg
    assert "<title" in svg and 'role="img"' in svg and "गु" in svg and "२" in svg
    x, y = number_anchor(HOUSE_POLYGONS[1])
    assert abs(x - 200) < 1e-9 and abs(y - 192.0) < 1e-9  # (200,200) toward centroid (200,100)
    assert re.search(r'data-rashi="1" x="200.00"', svg)


def test_h1_is_top_centre_and_ccw():
    from parashar.api.render import centroid

    c = {h: centroid(p) for h, p in HOUSE_POLYGONS.items()}
    assert c[1][1] < c[4][1] < c[7][1] and c[4][0] < c[1][0] < c[10][0]
    assert c[2][0] < 200 and c[12][0] > 200  # H2 top-left, H12 top-right
