"""Varga and Ashta-koota / Dashakoota checks against PyJHora 5.0.8.5.

PyJHora (AGPL) is a dev-only oracle and is never imported by the product. Tests that need it
skip cleanly when it is missing. The hard-coded tables below were generated from PyJHora's
default divisional-chart functions (D2 with chart_method=2, "Parasara, Leo/Cancer only"), so
the regression part runs in CI without PyJHora.

Known, documented differences from PyJHora (matching):
- Varna: PyJHora puts earth signs in Shudra and air signs in Vaishya; we follow the common
  table (earth Vaishya, air Shudra).
- Vashya: PyJHora splits Dhanu/Makara by pada number; we split at 15 deg of the sign.
- Gana: bride Deva + groom Rakshasa scores 1 here, 0 in PyJHora.
- Tara: PyJHora 5.0.8.5 scores 1.5 when the count mod 9 is 3, 5 or 7 (the malefic taras);
  we score those 0, so ours == 3 - PyJHora on every pair.
- Bhakoot: PyJHora's raasi_array[Kumbha][Karka] is 7 although Karka/Kumbha is 6/8.
"""

from __future__ import annotations

import pytest

from parashar.astrocore.matching import ashta_koota, dasha_koota
from parashar.astrocore.vargas import varga_sign

DIVS = (2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 16, 20, 24, 27, 30, 40, 45, 60)
GRID = [k * 2.9 + 0.137 for k in range(124)]
_SIGN_CHARS = "123456789ABC"
# PyJHora signs (1..12 as 1-9,A,B,C) for each longitude in GRID.
PYJHORA_GRID = {
    2: "5555554444444444555555555544444444444555555555544444444445555555555544444444445555555555444444444445555555555444444444455555",
    3: "111155599992226666AAA3333777BBB4444888CCCC55599991116666AAA2222777BBB3333888CCCC44499991115555AAA2226666BBB3333777CCCC444888",
    4: "11144477AAA22555888BB33366999CC444777AA11155888BBB2266699CCC33377AAA1144488BBB22255999CC333666AA11144777BB22255588CCC3366699",
    5: "111BB9933772266CCAA8811BB99337722266CCAA8811BB9933772266CCAA88811BB9933772266CCAA8811BB99337772266CCAA8811BB9933772266CCAAA8",
    6: "1122334556677899AABCC1122344556778899ABBCC112334456677889AABBCC122334556677899AABCC1122344556678899ABBCC112334455677889AABBC",
    7: "11233455677899ABBC1123345567789AABCC1223445667889AABCC1223445667899ABBC11233455677899ABBC1123345567889AABCC1223445667889AABC",
    8: "112344567789ABBC122345667899ABC112344567789ABBC122345667899ABCC12344567789ABBC122345567899ABCC12344567789ABBC122345567899ABC",
    9: "11234567889ABC12234567899ABC1234456789AABC1234556789ABCC1234566789ABC11234567889ABC12234567899ABC1234456789ABBC1234556789ABC",
    10: "1223456789AABC12345673456789ABCCC12345678956789ABC1223456789ABB789ABC1234456789ABC19ABC12345566789ABC123BC1234567889ABC12334",
    11: "123456789ABC12356789ABC12345678ABC123456789ABC13456789ABC12345689ABC123456789AB123456789ABC12356789ABC12345678ABC123456789AB",
    12: "12345689ABC2356789AC1345689ABC1456789AC1235689ABC1346789BC1234589ABC1345689BC1234679ABC1345678BC12346789BC2345678AC12346789A",
    16: "124578AB124679AC134689BC235689B124578AB124679AC134679BC235689BC24578AB124579AC134679AC235689BC24578AB124579AC134679AC235689B",
    20: "13468AC2468AC24689B13579B13579B12468AC2468AC24679B13579B13579BC2468AC2468AC24579B13579B13579AC2468AC2468AC23579B13579B13578A",
    24: "579C2479B1457AC2579C258AC357AC2468A1358AC368B1368A13479B2468B1379B2469B1457AC2579C257AC2579C2468A1358AC368B1358AC3469B1468B1",
    27: "1368B247AC358B1469C257A1368B247AC358B1469C257A1369B247AC358B1469C257A1369B247AC358B1469C258A1369B247AC358B1479C258A1369B247A",
    30: "11BB99933772266CCCA8811BB99333722666CCAA8811B99933772266CCCAA881BB99933772266CCCA8811BB99333772666CCAA8811B99933372266CCCAA8",
    40: "158C48C48B39159158C4826A15915917A26A26A15937B37A26A28C37B37B37A48C48C37B39159C48C48259159159C4A26A25915937B26A26A27B37B37B26",
    45: "15926A37C488C4915A26BA27B38C59115926A37B487C4815A26BA27B38C49155916A37B487C4815926AA26B38C49155916A27B387B4815926AA26B37C481",
    60: "17C6C6C5B5B6B5B5B4A4A5A4A4A393949393928282828281717171717C6C6C5C6C6B5B5B4B5B5A4A4A3A4A49393928393828281728271717C61716C6C6B5",
}

NAK = 360.0 / 27.0
PADA = NAK / 4.0


def _pada_mid(nak: int, pada: int) -> float:
    return (nak - 1) * NAK + (pada - 0.5) * PADA


# -- regression (no oracle needed) -------------------------------------------------------------
@pytest.mark.parametrize("division", DIVS)
def test_varga_regression_table(division: int) -> None:
    got = "".join(_SIGN_CHARS[varga_sign(lon, division) - 1] for lon in GRID)
    assert got == PYJHORA_GRID[division]


def test_varga_alternative_methods() -> None:
    # D11 B.V. Raman (anti-zodiacal): Aries 0-2.7 deg -> Aquarius; default Rath -> Aries.
    assert varga_sign(1.0, 11) == 1 and varga_sign(1.0, 11, "raman") == 12
    # D5 legacy rule is still reachable; default is now the Trimsamsa-lord scheme.
    assert varga_sign(37.0, 5) == 6 and varga_sign(37.0, 5, "legacy") == 8
    # Parivritti: Taurus 0-15 deg is the 3rd hora in the cyclic count (Gemini).
    assert varga_sign(31.0, 2, "parivritti_cyclic") == 3
    assert varga_sign(31.0, 2, "parivritti_even_reverse") == 4
    with pytest.raises(ValueError):
        varga_sign(10.0, 9, "raman")


def test_ashta_koota_regressions() -> None:
    # Same nakshatra: Tara is Janma both ways -> 3 (remainder 1 is not malefic).
    assert ashta_koota(5.0, 6.0)["kootas"]["tara"] == 3.0
    # Leo bride (Vanachara) vs Aries groom (Chatushpada): saravali table -> 0.
    assert ashta_koota(125.0, 5.0)["kootas"]["vashya"] == 0.0
    # Ashwa-Mahisha (Ashwini vs Hasta) are sworn-enemy yonis -> 0.
    assert ashta_koota(5.0, 165.0)["kootas"]["yoni"] == 0.0
    # Karka (Pushya) vs Kumbha (Shatabhisha) is 6/8: raw Bhakoot 0.
    res = ashta_koota(_pada_mid(24, 1), _pada_mid(8, 1))
    assert res["parihara"]["bhakoot_dosha"] and res["kootas_raw"]["bhakoot"] == 0.0


def test_dasha_koota_regressions() -> None:
    # Ashwini-Jyeshtha are a vedha pair; Mrigashira-Chitra-Dhanishta obstruct one another.
    assert not dasha_koota(5.0, _pada_mid(18, 1))["poruthams"]["vedha"]
    assert not dasha_koota(_pada_mid(14, 1), _pada_mid(23, 4))["poruthams"]["vedha"]
    assert dasha_koota(5.0, 6.0)["poruthams"]["vedha"]
    # 22nd star from the bride is Vainashika: Dina fails.
    assert not dasha_koota(_pada_mid(1, 1), _pada_mid(22, 1))["poruthams"]["dina"]
    # Rakshasa bride (Krittika) with Deva groom (Ashwini): Gana fails.
    assert not dasha_koota(_pada_mid(3, 2), _pada_mid(1, 1))["poruthams"]["gana"]


# -- PyJHora oracle -------------------------------------------------------------------------------
def _jhora_sign(lon: float, division: int) -> int:
    charts = pytest.importorskip("jhora.horoscope.chart.charts")
    fn = getattr(charts, charts.divisional_chart_functions[division])
    pp = [[0, [int(lon // 30), lon % 30]]]
    out = fn(pp, chart_method=2) if division == 2 else fn(pp)
    return int(out[0][1][0]) + 1


@pytest.mark.parametrize("division", DIVS)
def test_varga_dense_grid_vs_pyjhora(division: int) -> None:
    pytest.importorskip("jhora")
    lons = [i * 0.1 + 0.01 for i in range(3600)]
    bad = [lon for lon in lons if varga_sign(lon, division) != _jhora_sign(lon, division)]
    assert not bad, f"D{division}: {len(bad)} mismatches, first {bad[:5]}"


def test_varga_alternatives_vs_pyjhora() -> None:
    pytest.importorskip("jhora")
    lons = [i * 0.37 + 0.013 for i in range(972)]  # avoid exact amsa edges
    charts = pytest.importorskip("jhora.horoscope.chart.charts")

    def ref(lon: float, d: int, m: int) -> int:
        fn = getattr(charts, charts.divisional_chart_functions[d])
        return int(fn([[0, [int(lon // 30), lon % 30]]], chart_method=m)[0][1][0]) + 1

    cyclic = {2: 4, 3: 2, 4: 2, 5: 2, 6: 2, 7: 4, 8: 2, 9: 5, 10: 4, 11: 3, 12: 3, 40: 2, 45: 2}
    rev = {2: 1, 4: 3, 5: 3, 6: 3, 7: 5, 10: 5, 11: 4, 12: 4, 16: 2, 20: 2, 40: 3, 45: 3}
    for d, m in cyclic.items():
        assert all(varga_sign(x, d, "parivritti_cyclic") == ref(x, d, m) for x in lons), d
    for d, m in rev.items():
        assert all(varga_sign(x, d, "parivritti_even_reverse") == ref(x, d, m) for x in lons), d
    assert all(varga_sign(x, 11, "raman") == ref(x, 11, 2) for x in lons)


def test_varga_50_charts_vs_pyjhora() -> None:
    pytest.importorskip("jhora")
    from parashar.astrocore.kundali import BirthInput, compute_kundali
    from parashar.timeephem.ephemeris import EphemerisRangeError, SkyfieldEphemeris
    from tests.oracle.charts50 import CHARTS50

    eph = SkyfieldEphemeris()  # set PARASHAR_EPHEMERIS_KERNEL=data/de440s.bsp for 1901-2099
    lons: list[float] = []
    for c in CHARTS50:
        try:
            k = compute_kundali(
                BirthInput(local=c.local, latitude=c.latitude, longitude=c.longitude, zone=c.zone),
                eph,
                include_panchang=False,
            )
        except EphemerisRangeError:
            continue  # default DE421 kernel ends in 2053
        lons.append(float(k.lagna["longitude"]))
        lons.extend(float(p["longitude"]) for p in k.planets)
    if not lons:
        pytest.skip("no oracle chart inside the kernel range")
    for d in DIVS:
        bad = [x for x in lons if varga_sign(x, d) != _jhora_sign(x, d)]
        assert not bad, f"D{d}: {len(bad)}/{len(lons)} mismatches"


def _pyjhora_north(boy: tuple[int, int], girl: tuple[int, int]) -> list[float]:
    comp = pytest.importorskip("jhora.horoscope.match.compatibility")
    const = pytest.importorskip("jhora.const")
    a = comp.Ashtakoota(*boy, *girl, method=const.CHART_STYLE.NORTH_INDIAN)
    return [float(x) for x in a.compatibility_score()[:9]]


def test_ashta_koota_all_padas_vs_pyjhora() -> None:
    pytest.importorskip("jhora")
    from parashar.astrocore.positions import classify

    padas = [(n, p) for n in range(1, 28) for p in range(1, 5)]
    bad: dict[str, int] = {}
    for boy in padas:
        for girl in padas:
            ref = _pyjhora_north(boy, girl)
            g_lon, b_lon = _pada_mid(*girl), _pada_mid(*boy)
            r = ashta_koota(g_lon, b_lon)
            k = r["kootas"]
            gs, bs = classify(g_lon).sign, classify(b_lon).sign
            checks = {
                "yoni": k["yoni"] == ref[4],
                "graha_maitri": k["graha_maitri"] == ref[5],
                "nadi": r["kootas_raw"]["nadi"] == ref[7],
                "tara": k["tara"] == 3.0 - ref[3],
            }
            if {gs, bs} != {4, 11}:  # PyJHora raasi_array typo at Kumbha/Karka
                checks["bhakoot"] = r["kootas_raw"]["bhakoot"] == ref[6]
            if gs not in (9, 10) and bs not in (9, 10):  # PyJHora pada-based Dhanu/Makara split
                checks["vashya"] = k["vashya"] == ref[1]
            if not ({gs, bs} & {2, 3, 6, 7, 10, 11}):  # Varna: earth/air swapped in PyJHora
                checks["varna"] = k["varna"] == ref[0]
            gana_variant = girl[0] in (1, 5, 7, 8, 13, 15, 17, 22, 27) and boy[0] in (
                3,
                9,
                10,
                14,
                16,
                18,
                19,
                23,
                24,
            )
            if not gana_variant:
                checks["gana"] = k["gana"] == ref[2]
            for name, ok in checks.items():
                if not ok:
                    bad[name] = bad.get(name, 0) + 1
    assert not bad, bad


def test_dasha_koota_agreeing_poruthams_vs_pyjhora() -> None:
    comp = pytest.importorskip("jhora.horoscope.match.compatibility")
    const = pytest.importorskip("jhora.const")
    bad: dict[str, int] = {}
    for bn in range(1, 28):
        for gn in range(1, 28):
            a = comp.Ashtakoota(bn, 1, gn, 1, method=const.CHART_STYLE.SOUTH_INDIAN_REGULAR)
            ref = a.compatibility_score()
            r = dasha_koota(_pada_mid(gn, 1), _pada_mid(bn, 1))["poruthams"]
            for name, idx in (("mahendra", 9), ("yoni", 4)):
                if bool(r[name]) != bool(ref[idx]):
                    bad[name] = bad.get(name, 0) + 1
    assert not bad, bad
