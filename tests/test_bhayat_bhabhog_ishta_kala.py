"""Validation tests for Bhayat, Bhabhog, Bhogya, Ishta Kala, Ghati-Pala-Vighati, and Dasha modes."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient

from parashar.api.app import create_app
from parashar.astrocore.dasha import build_dasha
from parashar.astrocore.kundali import BirthInput, compute_kundali
from parashar.astrocore.panchang import compute_panchang, seconds_to_gpv
from parashar.contracts.ports import EphemerisConfig
from parashar.timeephem.ephemeris import SkyfieldEphemeris
from parashar.timeephem.timeconv import julian_day_ut

CFG = EphemerisConfig()


@pytest.fixture(scope="module")
def eph() -> SkyfieldEphemeris:
    return SkyfieldEphemeris()


def test_ghati_pala_vighati_conversions() -> None:
    assert seconds_to_gpv(0.0)["formatted"] == "00:00:00"
    assert seconds_to_gpv(0.4)["formatted"] == "00:00:01"
    assert seconds_to_gpv(24.0)["formatted"] == "00:01:00"
    assert seconds_to_gpv(1440.0)["formatted"] == "01:00:00"
    assert seconds_to_gpv(86400.0)["formatted"] == "60:00:00"
    # Carry rollover: 59.9999 Palas * 24s -> rounds cleanly to 01:00:00
    assert seconds_to_gpv(1439.99)["formatted"] == "01:00:00"


def test_bhayat_bhabhog_bhogya_and_tithi_identity(eph: SkyfieldEphemeris) -> None:
    # 1. Normal mid-day birth (Delhi)
    jd = float(julian_day_ut(datetime(1990, 5, 15, 5, 0, tzinfo=UTC)))  # 10:30 IST
    pc = compute_panchang(eph, CFG, jd, 28.6139, 77.2090, 19800)
    bhayat = pc["bhayat"]["seconds"]
    bhogya = pc["bhogya"]["seconds"]
    bhabhog = pc["bhabhog"]["seconds"]
    assert abs((bhayat + bhogya) - bhabhog) <= 0.02
    assert 50.0 < pc["bhabhog"]["total_ghatis"] < 70.0
    assert abs(pc["nakshatra"]["elapsed_pct"] + pc["nakshatra"]["remaining_pct"] - 100.0) <= 0.02
    assert abs(pc["tithi"]["elapsed_pct"] + pc["tithi"]["remaining_pct"] - 100.0) <= 0.02

    # 2, 3, 4. Near Nakshatra beginning, near Nakshatra ending, and exact boundary
    n_start_dt = datetime.fromisoformat(pc["nakshatra"]["start_utc"])
    n_end_dt = datetime.fromisoformat(pc["nakshatra"]["end_utc"])

    pc_begin = compute_panchang(
        eph, CFG, float(julian_day_ut(n_start_dt + timedelta(seconds=120))), 28.6139, 77.2090, 19800
    )
    assert pc_begin["bhayat"]["total_ghatis"] < 0.2
    assert pc_begin["nakshatra"]["elapsed_pct"] < 1.0

    pc_end = compute_panchang(
        eph, CFG, float(julian_day_ut(n_end_dt - timedelta(seconds=120))), 28.6139, 77.2090, 19800
    )
    assert pc_end["bhogya"]["total_ghatis"] < 0.2
    assert pc_end["nakshatra"]["remaining_pct"] < 1.0

    pc_exact = compute_panchang(eph, CFG, float(julian_day_ut(n_start_dt)), 28.6139, 77.2090, 19800)
    assert (
        abs(
            (pc_exact["bhayat"]["seconds"] + pc_exact["bhogya"]["seconds"])
            - pc_exact["bhabhog"]["seconds"]
        )
        <= 0.02
    )

    # 5. Tithi boundary case
    t_end_dt = datetime.fromisoformat(pc["tithi"]["end_utc"])
    pc_t_end = compute_panchang(
        eph, CFG, float(julian_day_ut(t_end_dt - timedelta(seconds=30))), 28.6139, 77.2090, 19800
    )
    assert pc_t_end["tithi"]["remaining_seconds"] <= 35.0
    assert pc_t_end["tithi"]["remaining_pct"] < 0.2


def test_ishta_kala_sunrise_midnight_and_timezones(eph: SkyfieldEphemeris) -> None:
    # 6. Pre-sunrise birth (05:00 IST on 2000-01-01 -> uses 1999-12-31 sunrise ~07:14 IST)
    jd_pre = float(julian_day_ut(datetime(1999, 12, 31, 23, 30, tzinfo=UTC)))
    pc_pre = compute_panchang(eph, CFG, jd_pre, 28.6139, 77.2090, 19800)
    assert pc_pre["ishta_kala"]["status"] == "OK"
    assert 50.0 < pc_pre["ishta_kala"]["total_ghatis"] < 60.0

    # Post-sunrise birth (08:00 IST -> ~0.75 h after sunrise -> ~1.9 Ghatis)
    jd_post = float(julian_day_ut(datetime(2000, 1, 1, 2, 30, tzinfo=UTC)))
    pc_post = compute_panchang(eph, CFG, jd_post, 28.6139, 77.2090, 19800)
    assert 0.5 < pc_post["ishta_kala"]["total_ghatis"] < 5.0

    # Polar night -> NOT_DEFINED
    jd_polar = float(julian_day_ut(datetime(2026, 12, 21, 12, 0, tzinfo=UTC)))
    pc_polar = compute_panchang(eph, CFG, jd_polar, 69.65, 18.96, 3600)
    assert pc_polar["ishta_kala"]["status"] == "NOT_DEFINED"

    # 7. Different geographical locations & timezones (New York, Tokyo)
    for local_dt, lat, lon, zone in (
        (datetime(1995, 7, 4, 14, 20), 40.7128, -74.0060, "America/New_York"),
        (datetime(1988, 11, 2, 6, 45), 35.6762, 139.6503, "Asia/Tokyo"),
    ):
        k = compute_kundali(BirthInput(local=local_dt, latitude=lat, longitude=lon, zone=zone), eph)
        assert k.panchang["ishta_kala"]["status"] == "OK"
        assert 0.0 <= k.panchang["ishta_kala"]["total_ghatis"] <= 60.0


def test_dasha_angular_vs_bhayat_bhabhog_and_api_ui_pdf(eph: SkyfieldEphemeris) -> None:
    # 10. Both Vimshottari modes
    inp_ang = BirthInput(
        local=datetime(1990, 5, 15, 10, 30),
        latitude=28.6139,
        longitude=77.2090,
        zone="Asia/Kolkata",
        dasha_balance_mode="ANGULAR",
    )
    inp_bb = BirthInput(
        local=datetime(1990, 5, 15, 10, 30),
        latitude=28.6139,
        longitude=77.2090,
        zone="Asia/Kolkata",
        dasha_balance_mode="BHAYAT_BHABHOG",
    )
    k_ang = compute_kundali(inp_ang, eph)
    k_bb = compute_kundali(inp_bb, eph)
    assert k_ang.dasha.balance_mode == "ANGULAR"
    assert k_bb.dasha.balance_mode == "BHAYAT_BHABHOG"
    assert k_ang.dasha.birth_lord == k_bb.dasha.birth_lord
    # Default ANGULAR must match BirthInput without mode identically and build_dasha(moon_lon) within 6-dp float fmt
    k_default = compute_kundali(
        BirthInput(
            local=datetime(1990, 5, 15, 10, 30),
            latitude=28.6139,
            longitude=77.2090,
            zone="Asia/Kolkata",
        ),
        eph,
    )
    assert k_ang.dasha.balance_years == k_default.dasha.balance_years
    moon_lon = float(next(p["longitude"] for p in k_ang.planets if p["id"] == "MO"))
    assert abs(float(k_ang.dasha.balance_years) - float(build_dasha(moon_lon).balance_years)) < 1e-6
    # BHAYAT_BHABHOG differs slightly due to lunar orbital speed variation, and changes fingerprint
    assert k_ang.manifest["fingerprint"] != k_bb.manifest["fingerprint"]
    assert abs(float(k_ang.dasha.balance_years) - float(k_bb.dasha.balance_years)) < 0.25

    # API, UI, and PDF integration
    client = TestClient(create_app())
    payload = {
        "local": "1990-05-15T10:30:00",
        "zone": "Asia/Kolkata",
        "latitude": 28.6139,
        "longitude": 77.2090,
    }
    r_ang = client.post("/v1/kundali", json=payload).json()
    assert r_ang["dasha"]["balance_mode"] == "ANGULAR"
    assert "bhayat" in r_ang["panchang"] and "bhabhog" in r_ang["panchang"]
    assert "bhogya" in r_ang["panchang"] and "ishta_kala" in r_ang["panchang"]
    assert "elapsed_pct" in r_ang["panchang"]["nakshatra"]
    assert "elapsed_pct" in r_ang["panchang"]["tithi"]

    r_bb = client.post(
        "/v1/kundali", json={**payload, "dasha_balance_mode": "BHAYAT_BHABHOG"}
    ).json()
    assert r_bb["dasha"]["balance_mode"] == "BHAYAT_BHABHOG"

    ui_html = client.get("/").text
    assert "Ishta Kala" in ui_html and "Bhayat" in ui_html and "Bhabhog" in ui_html

    pdf_res = client.post("/v1/kundali/report.pdf?lang=en", json=payload)
    assert pdf_res.status_code == 200 and pdf_res.content[:4] == b"%PDF"
