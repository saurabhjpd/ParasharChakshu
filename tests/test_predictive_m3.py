"""Tests for M3 Predictive Jyotish modules (FR-901..FR-913)."""

from __future__ import annotations

from datetime import UTC, datetime

import pytest
from fastapi.testclient import TestClient

from parashar.api.app import create_app
from parashar.astrocore.charts import build_varga
from parashar.astrocore.dasha import build_dasha, build_yogini_dasha, sookshma_periods
from parashar.astrocore.gochara import chandrabala, tara_bala, vedha_check
from parashar.astrocore.panchang import daily_muhurta, samvat_and_masa
from parashar.astrocore.strength import ashtakavarga, avasthas, functional_nature, panchadha_maitri
from parashar.astrocore.vargas import varga_sign
from parashar.timeephem.ephemeris import SkyfieldEphemeris

BODY = {
    "local": "2026-09-09T18:50:00",
    "latitude": 25.1449,
    "longitude": 82.5653,
    "zone": "Asia/Kolkata",
}


@pytest.fixture(scope="module")
def eph() -> SkyfieldEphemeris:
    return SkyfieldEphemeris()


def test_shodashvarga_and_ashtakavarga_337():
    assert varga_sign(5.0, 2) == 5  # Mesha first half -> Simha Hora
    assert varga_sign(20.0, 2) == 4  # Mesha second half -> Karka Hora
    assert varga_sign(15.0, 10) in range(1, 13)
    ch = build_varga(10, 337.37, {"SU": 142.65, "MO": 122.1})
    assert ch.kind == "D10" and len(ch.cells) == 12

    ak = ashtakavarga(12, {"SU": 5, "MO": 5, "MA": 3, "ME": 6, "JU": 4, "VE": 7, "SA": 12})
    assert ak["total_sav"] == 337
    assert sum(ak["sav"]) == 337
    assert sum(ak["bav"]["SU"]) == 48 and sum(ak["bav"]["JU"]) == 56


def test_maitri_functional_avastha_vedha_yogini_samvat():
    m = panchadha_maitri({"SU": 5, "MO": 5, "MA": 3, "ME": 6, "JU": 4, "VE": 7, "SA": 12})
    assert m["SU"]["JU"] in ("ADHI_MITRA", "MITRA")
    fn = functional_nature(12)  # Meena Lagna
    assert fn["MA"]["role"] in ("YOGAKARAKA", "BENEFIC", "NEUTRAL")
    assert avasthas(5, 2.0, "OWN") == {"baladi": "BALA", "jagradadi": "JAGRATA"}

    vc = vedha_check({"JU": 2, "MO": 5, "SU": 11}, natal_moon_sign=1)
    assert vc["JU"]["benefic"] is True
    assert tara_bala(10, 10)["tara"] == 1
    assert chandrabala(11, 1)["auspicious"] is True

    d = build_dasha(122.1)
    sook = sookshma_periods(d.maha[0].children[0].children[0])
    assert len(sook) == 9
    yog = build_yogini_dasha(122.1, datetime(2026, 9, 9, 13, 20, tzinfo=UTC))
    assert len(yog) == 8 and sum(y["years"] for y in yog) == 36

    sm = samvat_and_masa(142.65, 29, 2026, 9)
    assert sm["vikram_samvat"] == 2083 and sm["shaka_samvat"] == 1948
    mu = daily_muhurta("2026-09-09T00:13:24+00:00", "2026-09-09T12:40:31+00:00", 2)
    assert mu["rahukaal"] is not None and mu["abhijit"] is not None


def test_api_predictive_analysis_endpoint(eph):
    c = TestClient(create_app(eph))
    r = c.post("/v1/kundali/analysis", json=BODY)
    assert r.status_code == 200
    data = r.json()
    assert set(data["vargas"]) == {"D2", "D3", "D4", "D7", "D10", "D12", "D24", "D60"}
    assert data["ashtakavarga"]["total_sav"] == 337
    assert len(data["jaimini"]["chara_karakas"]) == 7
    assert data["samvat_masa"]["vikram_samvat"] == 2083
    assert len(data["yogini_dasha"]) == 8
