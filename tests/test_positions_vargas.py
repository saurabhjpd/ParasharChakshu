"""AC-309, AC-353, AC-351, AC-306 (Vargottama), AC-501 (house formulas), AC-509."""

from parashar.astrocore.charts import build_chandra, build_d1
from parashar.astrocore.gochara import gochara_house, saturn_phase
from parashar.astrocore.positions import classify, format_dms
from parashar.astrocore.vargas import is_vargottama, navamsa_sign


def test_ac309_boundaries_and_truncation():
    p = classify(29 + 59 / 60 + 59.9 / 3600)
    assert p.sign == 1 and format_dms(p.deg_in_sign) == "29\u00b059'59\""
    assert classify(120.0).sign == 5 and classify(119.9999999999).sign == 4
    r = classify(40.0)
    assert (r.nakshatra, r.pada) == (4, 1)
    k = classify(39.9999999999)
    assert (k.nakshatra, k.pada) == (3, 4)


def test_ac353_navamsa_table():
    cases = [
        (0.0, 1),
        (3 + 20 / 60, 2),
        (29 + 59 / 60, 9),  # Aries
        (30.0, 10),
        (60.0, 7),
        (90.0, 4),
        (120.0, 1),  # Taurus, Gemini, Cancer, Leo
        (240.0, 1),
        (359 + 59 / 60, 12),  # Sagittarius, Pisces
    ]
    for lon, expected in cases:
        assert navamsa_sign(lon) == expected, lon


def test_vargottama():
    assert is_vargottama(1.0) and not is_vargottama(5.0)


def test_ac351_d1_and_chandra():
    d1 = build_d1(45.0, {"SU": 10.0})  # Lagna Taurus (sign 2)
    assert [c.rashi for c in d1.cells] == [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 1]
    assert [c.house for c in d1.cells if "SU" in c.planets] == [12]  # Aries is 12th from Taurus
    ch = build_chandra({"MO": 130.0})  # Moon in Leo (5)
    assert [c.rashi for c in ch.cells] == [5, 6, 7, 8, 9, 10, 11, 12, 1, 2, 3, 4]
    assert "MO" in ch.cells[0].planets


def test_ac501_gochara_houses():
    assert gochara_house(12, 5) == 8  # Saturn Pisces from Lagna Leo
    assert gochara_house(3, 1) == 3  # Jupiter Gemini from Moon Aries


def test_ac509_saturn_phase():
    assert saturn_phase(11, 12) == "SADE_SATI_1"
    assert saturn_phase(12, 12) == "SADE_SATI_2"
    assert saturn_phase(1, 12) == "SADE_SATI_3"
    assert saturn_phase(3, 12) == "DHAIYA_4" and saturn_phase(7, 12) == "DHAIYA_8"
