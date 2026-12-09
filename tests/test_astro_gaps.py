"""Acceptance tests for the astrological review gaps AG-01, AG-04, AG-05, AG-07, AG-09, AG-12.

Expected values are from the classical rules recorded in docs/ASTROLOGY_REVIEW_GAPS.md. Tests are
internal-consistency and rule checks; they are not cross-validated against a printed reference.
"""

import pytest

from parashar.astrocore.markers import dignity
from parashar.astrocore.muhurta import _BHADRA_NIVAS
from parashar.astrocore.vargas import varga_sign
from parashar.astrocore.yogas import detect_yogas
from parashar.contracts.dignity import relation_code


def lon(sign: int, deg: float) -> float:
    return (sign - 1) * 30.0 + deg


# AG-01: own sign, Moolatrikona and exaltation
@pytest.mark.parametrize(
    ("body", "sign", "deg", "expected"),
    [
        ("SU", 1, 10, "EXALTED"),
        ("SU", 5, 10, "MOOLATRIKONA"),
        ("SU", 5, 25, "OWN"),  # beyond 20 deg Moolatrikona, still own sign
        ("MO", 2, 15, "EXALTED"),
        ("MO", 4, 15, "OWN"),
        ("MA", 1, 5, "MOOLATRIKONA"),
        ("MA", 1, 20, "OWN"),
        ("MA", 8, 10, "OWN"),
        ("ME", 6, 17, "EXALTED"),  # Mercury exalted in Virgo: exaltation outranks Moolatrikona
        ("ME", 3, 10, "OWN"),  # own sign Gemini
        ("JU", 9, 5, "MOOLATRIKONA"),
        ("JU", 9, 15, "OWN"),
        ("VE", 7, 5, "MOOLATRIKONA"),
        ("VE", 7, 20, "OWN"),
        ("SA", 11, 10, "MOOLATRIKONA"),
        ("SA", 10, 10, "OWN"),
    ],
)
def test_ag01_dignity(body, sign, deg, expected):
    assert dignity(body, lon(sign, deg)) == expected


def test_ag01_moolatrikona_boundary_is_exclusive():
    assert dignity("VE", lon(7, 14.99)) == "MOOLATRIKONA"
    assert dignity("VE", lon(7, 15.0)) == "OWN"


# AG-01: Panchadha Maitri
def test_ag01_relation_codes():
    assert relation_code("SU", "SU", {"SU": 1}) == "SELF"
    assert (
        relation_code("SU", "MO", {"SU": 1, "MO": 2}) == "ADHI_MITRA"
    )  # natural + temporary friend
    assert (
        relation_code("SU", "SA", {"SU": 1, "SA": 1}) == "ADHI_SHATRU"
    )  # natural + temporary enemy
    assert relation_code("MO", "SU", {"MO": 4, "SU": 4}) == "SAMA"  # friend, temporary enemy
    assert relation_code("ME", "MA", {"ME": 3, "MA": 6}) == "MITRA"  # neutral + temporary friend


# AG-07: Shodashamsa, Vimsamsa, Nakshatramsa, Khavedamsa, Akshavedamsa
def test_ag07_start_signs():
    assert varga_sign(lon(1, 0.0), 16) == 1  # movable: Aries
    assert varga_sign(lon(5, 0.0), 16) == 5  # fixed: Leo
    assert varga_sign(lon(9, 0.0), 16) == 9  # dual: Sagittarius
    assert varga_sign(lon(5, 0.0), 20) == 9  # fixed in D20: Sagittarius
    assert varga_sign(lon(3, 0.0), 20) == 5  # dual in D20: Leo
    assert varga_sign(lon(1, 0.0), 27) == 1  # fire: Aries
    assert varga_sign(lon(2, 0.0), 27) == 4  # earth: Cancer
    assert varga_sign(lon(2, 0.0), 40) == 7  # even sign in D40: Libra


@pytest.mark.parametrize("division", [16, 20, 27, 40, 45])
def test_ag07_range_and_coverage(division):
    seen = set()
    for k in range(3600):
        v = varga_sign(k / 10.0, division)
        assert 1 <= v <= 12
        seen.add(v)
    assert seen == set(range(1, 13))


# AG-05: Budhaditya qualification and Kemadruma cancellation
def _planets(pos, asc=1, combust=None):
    combust = combust or {}
    out = []
    for pid, (s, d) in pos.items():
        x = lon(s, d)
        out.append(
            {
                "id": pid,
                "sign": s,
                "longitude": x,
                "house_whole": (s - asc) % 12 + 1,
                "dignity": dignity(pid, x),
                "combust": combust.get(pid, False),
                "retrograde": False,
                "vargottama": False,
            }
        )
    return out


BASE = {
    "SU": (5, 5),
    "MO": (1, 10),
    "MA": (5, 5),
    "ME": (5, 5),
    "JU": (5, 5),
    "VE": (5, 5),
    "SA": (5, 5),
}


def _ids(planets, asc=1):
    return {y["id"] for y in detect_yogas(planets, asc)}


def test_ag05_budhaditya_qualified_only_when_mercury_not_combust():
    pos = dict(BASE, SU=(2, 10), ME=(2, 12))
    yogas = {y["id"]: y for y in detect_yogas(_planets(pos), 1)}
    assert yogas["BUDHADITYA"]["qualified"] is True
    yogas = {y["id"]: y for y in detect_yogas(_planets(pos, combust={"ME": True}), 1)}
    assert yogas["BUDHADITYA"]["qualified"] is False


def test_ag05_kemadruma_present_then_cancelled_by_kendra_planet():
    pos = dict(BASE)  # Moon Aries; every other graha in Leo, no planet in 2nd or 12th from Moon
    assert "KEMADRUMA" in _ids(_planets(pos))
    pos_cancel = dict(pos, JU=(4, 3))  # Jupiter in Cancer: kendra from the Lagna
    assert "KEMADRUMA" not in _ids(_planets(pos_cancel))


# AG-05 / AG-01 link: Shasha (Saturn own sign in kendra)
def test_ag01_shasha_fires_for_saturn_in_own_sign_kendra():
    pos = dict(BASE, SA=(10, 10))  # Saturn Capricorn 10 deg, 10th from Aries Lagna
    assert "MAHAPURUSHA_SA" in _ids(_planets(pos))


# AG-09: Bhadra Nivas table
def test_ag09_bhadra_nivas_mapping():
    assert _BHADRA_NIVAS[1] == _BHADRA_NIVAS[2] == _BHADRA_NIVAS[3] == _BHADRA_NIVAS[8] == "Swarga"
    assert (
        _BHADRA_NIVAS[4]
        == _BHADRA_NIVAS[5]
        == _BHADRA_NIVAS[11]
        == _BHADRA_NIVAS[12]
        == "Mrityuloka"
    )
    assert _BHADRA_NIVAS[6] == _BHADRA_NIVAS[7] == _BHADRA_NIVAS[9] == _BHADRA_NIVAS[10] == "Patala"
    assert set(_BHADRA_NIVAS) == set(range(1, 13))


# Remaining AG-05 rules: Gajakesari, Raja (exchange, yogakaraka), Neecha Bhanga (self in kendra),
# Lakshmi (Lagna lord), Saraswati (Jupiter maitri)
def _yoga_map(planets, asc=1):
    return {y["id"]: y for y in detect_yogas(planets, asc)}


def test_ag05_gajakesari_qualified_unless_jupiter_or_moon_weak():
    pos = dict(BASE, JU=(4, 3), MO=(1, 10))  # Jupiter in a kendra from Moon (Aries)
    assert _yoga_map(_planets(pos))["GAJAKESARI"]["qualified"] is True
    assert _yoga_map(_planets(pos, combust={"JU": True}))["GAJAKESARI"]["qualified"] is False


def test_ag05_raja_exchange_formation_and_yogakaraka_flag():
    # Aries Lagna. Moon (kendra lord, Cancer) in Leo; Sun (trikona lord, Leo) in Cancer: exchange.
    # Mars and Jupiter kept apart so no conjunction Raja pre-empts the exchange.
    pos = dict(BASE, MO=(5, 10), SU=(4, 10), MA=(3, 5), JU=(9, 10))
    raja = [y for y in detect_yogas(_planets(pos), 1) if y["id"].startswith("RAJA_")]
    assert any(y.get("formation") == "EXCHANGE" for y in raja)
    assert all("yogakaraka" in y for y in raja)


def test_ag05_neecha_bhanga_when_debilitated_planet_is_in_kendra_from_moon():
    # Sun debilitated in Libra (7). Moon in Cancer (4): Libra is the 4th from the Moon (kendra).
    pos = dict(BASE, SU=(7, 10), MO=(4, 10))
    assert "NEECHA_BHANGA_SU" in _yoga_map(_planets(pos))


def test_ag05_lakshmi_qualified_only_when_lagna_lord_is_strong():
    # Jupiter (9th lord) own in Sagittarius; Mars (Lagna lord) weak in the 3rd house.
    weak = dict(BASE, JU=(9, 10), MA=(3, 5))
    assert _yoga_map(_planets(weak))["LAKSHMI"]["qualified"] is False
    strong = dict(BASE, JU=(9, 10), MA=(1, 5))  # Mars own in Aries, Lagna
    assert _yoga_map(_planets(strong))["LAKSHMI"]["qualified"] is True


def test_ag05_saraswati_uses_jupiter_maitri_not_a_missing_dignity_string():
    pos = dict(BASE)
    planets = _planets(pos)
    assert "SARASWATI" not in _yoga_map(planets)
    for row in planets:
        if row["id"] == "JU":
            row["relation_to_sign_lord"] = "MITRA"
    assert "SARASWATI" in _yoga_map(planets)


# AG-08: distress safeguard
def test_ag08_distress_detection_and_safe_response():
    from parashar.astrocore.safety import detect_distress, safety_brief

    assert detect_distress("I want to end my life")
    assert detect_distress("मैं आत्महत्या करना चाहता हूँ")
    assert not detect_distress("Will I get a job change in 2027?")
    brief = safety_brief("hi")
    assert brief["route"] == "SAFETY" and brief["prediction"] is None
    assert "14416" in brief["message"]["en"]


def test_ag08_ask_endpoint_returns_safety_route_before_any_prediction():
    from fastapi.testclient import TestClient

    from parashar.api.app import create_app

    body = {
        "local": "1990-05-15T10:30:00",
        "latitude": 28.6139,
        "longitude": 77.209,
        "zone": "Asia/Kolkata",
        "question": "I feel I want to die",
    }
    res = TestClient(create_app()).post("/v1/kundali/ask", json=body)
    assert res.status_code == 200
    assert res.json()["route"] == "SAFETY" and res.json()["prediction"] is None
