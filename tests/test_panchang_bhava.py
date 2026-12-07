"""AC-356 (identities, consistency, Vara), AC-354 (Sripati/Chalit), AC-355 (Avakhada)."""

from datetime import UTC, datetime, timedelta

import pytest

from parashar.astrocore.avakhada import avakhada, vashya
from parashar.astrocore.bhava import bhava_starts, chalit_house, sripati_madhyas
from parashar.astrocore.kundali import BirthInput, compute_kundali
from parashar.astrocore.panchang import (
    compute_panchang,
    karana_index,
    karana_name,
    nakshatra_number,
    tithi_name,
    tithi_number,
    yoga_number,
)
from parashar.contracts.ports import EphemerisConfig
from parashar.timeephem.ephemeris import SkyfieldEphemeris
from parashar.timeephem.timeconv import julian_day_ut

CFG = EphemerisConfig()


@pytest.fixture(scope="module")
def eph() -> SkyfieldEphemeris:
    return SkyfieldEphemeris()


def test_tithi_karana_yoga_identities():
    assert tithi_number(0, 0) == 1 and karana_name(karana_index(0, 0))[0] == "Kimstughna"
    assert karana_name(karana_index(6, 0))[0] == "Bava"
    assert tithi_number(12, 0) == 2 and tithi_number(180, 0) == 16
    assert tithi_name(15)[0] == "Purnima" and tithi_name(30)[0] == "Amavasya"
    assert tithi_name(16)[2] == "KRISHNA" and tithi_name(1)[2] == "SHUKLA"
    assert [karana_name(karana_index(d, 0))[0] for d in (342, 348, 354)] == [
        "Shakuni",
        "Chatushpada",
        "Naga",
    ]
    assert karana_name(karana_index(180, 0))[0] == "Balava"  # half-tithi index 30: (30 - 1) % 7 = 1
    assert yoga_number(0, 0) == 1 and yoga_number(40 / 3 + 1e-9, 0) == 2
    assert yoga_number(359.99, 0) == 27 and nakshatra_number(40.0) == 4


def test_panchang_segments_are_consistent(eph):
    jd = float(julian_day_ut(datetime(2026, 12, 6, 6, tzinfo=UTC)))
    pc = compute_panchang(eph, CFG, jd, 28.61, 77.21, 19800)
    for key, number_fn in (("tithi", None), ("nakshatra", None), ("yoga", None), ("karana", None)):
        e = pc[key]
        start = datetime.fromisoformat(e["start_utc"])
        end = datetime.fromisoformat(e["end_utc"])
        assert start < datetime.fromtimestamp((jd - 2440587.5) * 86400, UTC) < end
        assert timedelta(hours=5) < end - start < timedelta(hours=35)
    # The running tithi changes at its end instant: evaluate 60 s either side.
    end_jd = float(julian_day_ut(datetime.fromisoformat(pc["tithi"]["end_utc"])))
    before = compute_panchang(eph, CFG, end_jd - 60 / 86400, 28.61, 77.21, 19800)["tithi"]["number"]
    after = compute_panchang(eph, CFG, end_jd + 60 / 86400, 28.61, 77.21, 19800)["tithi"]["number"]
    assert after == before % 30 + 1


def test_vara_uses_sunrise(eph):
    # 2000-01-01 was a Saturday. Delhi sunrise about 07:14 IST.
    before = julian_day_ut(datetime(1999, 12, 31, 23, 30, tzinfo=UTC))  # 05:00 IST Jan 1
    after = julian_day_ut(datetime(2000, 1, 1, 6, 30, tzinfo=UTC))  # 12:00 IST Jan 1
    v_before = compute_panchang(eph, CFG, float(before), 28.61, 77.21, 19800)["vara"]
    v_after = compute_panchang(eph, CFG, float(after), 28.61, 77.21, 19800)["vara"]
    assert v_before["name"]["en"] == "Shukravara" and v_after["name"]["en"] == "Shanivara"
    rise = datetime.fromisoformat(v_after["sunrise_utc"]) + timedelta(hours=5, minutes=30)
    assert rise.hour == 7 and 5 <= rise.minute <= 25


def test_vara_undefined_in_polar_night(eph):
    jd = float(julian_day_ut(datetime(2026, 12, 21, 12, tzinfo=UTC)))
    v = compute_panchang(eph, CFG, jd, 69.65, 18.96, 3600)["vara"]
    assert v.get("status") == "NOT_DEFINED"  # FR-115: Tromso has no sunrise at the solstice


def test_sripati_synthetic_and_chalit_house():
    m = sripati_madhyas(100.0, 10.0)
    assert m[0] == 100.0 and m[9] == 10.0 and m[3] == 190.0 and m[6] == 280.0
    assert [round(x) for x in (m[10], m[11], m[1], m[2], m[4], m[5], m[7], m[8])] == [
        40,
        70,
        130,
        160,
        220,
        250,
        310,
        340,
    ]
    assert bhava_starts(m)[0] == 85.0
    assert (
        chalit_house(100.0, m) == 1 and chalit_house(84.9, m) == 12 and chalit_house(115.0, m) == 2
    )
    houses = {chalit_house(x / 2, m) for x in range(720)}
    assert houses == set(range(1, 13))


def test_avakhada_aries_ashwini():
    a = avakhada(1.0)  # Moon in Ashwini, Mesha
    assert a["gana"]["en"] == "Deva" and a["yoni"]["en"] == "Ashwa" and a["nadi"]["en"] == "Adi"
    assert a["varna"]["en"] == "Kshatriya" and a["vashya"]["en"] == "Chatushpada"
    assert a["rashi_lord"]["en"] == "Mangal" and a["tatva"]["en"] == "Agni"
    assert a["paya"]["en"] == "Swarna" and a["yunja"]["en"] == "Adi"
    assert vashya(9, 5) == "Manava" and vashya(9, 20) == "Chatushpada"
    assert vashya(10, 5) == "Chatushpada" and vashya(10, 20) == "Jalachara"


def test_equal_and_placidus_bhava_and_polar_fallback(eph):
    from parashar.astrocore.bhava import resolve_bhava

    m_eq, s_eq, fb_eq = resolve_bhava("EQUAL", 100.0, 10.0, 28.61, 23.85)
    assert not fb_eq and m_eq[0] == 100.0 and m_eq[1] == 130.0 and s_eq[0] == 85.0

    _, s_pl, fb_pl = resolve_bhava("PLACIDUS", 100.0, 10.0, 28.61, 23.85)
    assert not fb_pl and s_pl[0] == 100.0 and s_pl[9] == 10.0

    _, _, fb_polar = resolve_bhava("PLACIDUS", 100.0, 10.0, 69.6492, 23.85)
    assert fb_polar is True


def test_kundali_includes_new_artifacts(eph):
    k = compute_kundali(
        BirthInput(datetime(1990, 5, 15, 10, 30), 28.6139, 77.209, "Asia/Kolkata"), eph
    )
    assert set(k.charts) == {"D1", "CHANDRA", "D9", "CHALIT"}
    assert all("house_chalit" in p for p in k.planets)
    placed = sorted(p for c in k.charts["CHALIT"].cells for p in c.planets)
    assert placed == sorted(["AS", "SU", "MO", "MA", "ME", "JU", "VE", "SA", "RA", "KE"])
    assert k.panchang["tithi"]["number"] in range(1, 31) and k.avakhada["rashi"]["en"]
