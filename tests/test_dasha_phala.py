from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import pytest
from fastapi.testclient import TestClient

from parashar.api.app import create_app
from parashar.api.pdf import _period_reading_html
from parashar.decision_intelligence.dasha_phala import match_passages
from parashar.knowledge.dasha_phala import coverage

BIRTH = dict(local="1990-05-15T10:30:00", latitude=28.6139, longitude=77.2090, zone="Asia/Kolkata")


@pytest.fixture(scope="module")
def client(tmp_path_factory):
    with TestClient(create_app(db_path=tmp_path_factory.mktemp("dasha") / "app.db")) as c:
        yield c


def test_pair_coverage(client):
    data = client.get("/v1/knowledge/dasha-coverage").json()
    assert data == coverage()
    assert len({(r["md"], r["ad"]) for r in data["pairs"]}) == 81
    assert data["with_reference"] == 81 and data["with_conditions"] == 81
    assert data["with_book_passages"] == 2 and data["with_derived_classical"] == 79
    assert data["pd_combinations"] == 729
    assert sum(len(r["passage_ids"]) for r in data["pairs"]) == 8 + 79 * 4


def test_jupiter_combined_triggers_count_once():
    ju = dict(
        id="JU",
        sign=4,
        longitude=91,
        house_whole=10,
        dignity="EXALTED",
        combust=False,
        retrograde=True,
    )
    result = match_passages("RA", "JU", [ju])
    assert result["balance"] == "MIXED"
    assert result["by_topic"]["career"] == {
        "SUPPORT": ["JDF-RA-JU-01"],
        "CAUTION": ["JDF-RA-JU-02"],
    }
    assert "career" in result["conflicts"]
    assert {c["key"] for c in result["groups"][0]["conditions"] if c["matched"]} >= {
        "exalted",
        "kendra",
        "exalted_d9",
    }
    assert match_passages("RA", "JU", [dict(ju, retrograde=False)])["balance"] == "SUPPORT"
    derived_ju_ra = match_passages("JU", "RA", [dict(id="RA", sign=2, house_whole=11)])
    assert (
        derived_ju_ra["groups"] and derived_ju_ra["groups"][0]["source_type"] == "DERIVED_CLASSICAL"
    )


def test_all_nine_planets_and_729_pd_paths():
    planets = [
        dict(id=pid, sign=((i * 2) % 12) + 1, house_whole=((i * 2) % 12) + 1, longitude=i * 30.0)
        for i, pid in enumerate(("SU", "MO", "MA", "ME", "JU", "VE", "SA", "RA", "KE"))
    ]
    for md in ("SU", "MO", "MA", "ME", "JU", "VE", "SA", "RA", "KE"):
        for ad in ("SU", "MO", "MA", "ME", "JU", "VE", "SA", "RA", "KE"):
            res = match_passages(md, ad, planets, pd="VE")
            assert res["groups"]
            assert res["pratyantar"]["pd"] == "VE" and len(res["pratyantar"]["groups"]) == 2


def test_predictive_dashboard_and_matrix_endpoints(client):
    dash = client.get("/v1/knowledge/predictive-dashboard").json()
    assert dash["compiled_kb"]["total_rules"] == 8082
    assert dash["dasha_coverage"]["md_ad_with_conditions"] == 81
    assert dash["verification"]["sme_approved_scoring_rules"] == 0

    mat = client.post(
        "/v1/kundali/predictive-matrix",
        params={"as_of_utc": "2015-11-03T10:55:11Z"},
        json=BIRTH,
    )
    assert mat.status_code == 200, mat.text
    body = mat.json()
    assert body["matrix"]["summary"]["total_evaluated"] > 800
    assert body["domain_judgements"]["domain_count"] == 15

    csv_resp = client.post(
        "/v1/kundali/predictive-matrix",
        params={"as_of_utc": "2015-11-03T10:55:11Z", "format": "csv"},
        json=BIRTH,
    )
    assert csv_resp.status_code == 200
    assert "rule_id,group,source_type" in csv_resp.text


def test_sixth_house_preserves_both_directions_and_unknowns():
    rahu = dict(id="RA", sign=1, house_whole=6)
    result = match_passages("RA", "RA", [rahu])
    assert result["balance"] == "MIXED" and "family" in result["conflicts"]
    assert [r["id"] for r in result["groups"] if r["status"] == "MATCH"] == [
        "JDF-RA-RA-02",
        "JDF-RA-RA-04",
    ]
    assert {
        c["key"] for g in result["groups"] for c in g["conditions"] if c["matched"] is None
    } == {
        "node_exalted",
        "node_debilitated",
        "yogakaraka",
        "benefic_join",
        "malefic_join",
        "benefic_aspect",
        "malefic_aspect",
    }
    other = match_passages("RA", "RA", [dict(rahu, house_whole=7)])
    assert other["balance"] == "INSUFFICIENT"
    assert not any(g["reading"] for g in other["groups"])


def test_rahu_conjunction_and_aspect():
    result = match_passages(
        "RA",
        "RA",
        [
            dict(id="RA", sign=1, house_whole=1),
            dict(id="VE", sign=1),
            dict(id="SA", sign=11),
            dict(id="KE", sign=7),
        ],
    )
    triggers = {
        c["key"]: c["value"] for g in result["groups"] for c in g["conditions"] if c["matched"]
    }
    assert triggers == {"benefic_join": ["VE"], "malefic_aspect": ["SA"]}


def read(client, instant, minutes=0):
    response = client.post(
        "/v1/kundali/dasha-reading",
        params={"as_of_utc": instant, "birth_time_interval_minutes": minutes},
        json=BIRTH,
    )
    assert response.status_code == 200, response.text
    return response.json()


def test_actual_period_boundaries_and_uncertainty(client):
    first = read(client, "2013-04-16T00:00:00Z")
    assert (first["md"], first["ad"]) == ("RA", "RA")
    edge = datetime.fromisoformat(first["periods"][1]["end_utc_exclusive"])
    assert read(client, (edge - timedelta(microseconds=1)).isoformat())["ad"] == "RA"
    assert read(client, edge.isoformat())["ad"] == "JU"
    uncertain = read(client, edge.isoformat(), 5)
    assert uncertain["status"] == "UNSTABLE" and not uncertain["groups"]
    assert not uncertain["general_rules"]
    assert uncertain["scenario"] is None and "dasha_lords" not in uncertain


def test_prediction_and_pdf_share_reading(client):
    when = "2015-11-03T10:55:11Z"
    reading = read(client, when)
    assert [reading[key] for key in ("md", "ad", "pd")] == ["RA", "JU", "VE"]
    assert reading["affects_score"] is False and reading["source"]["review"] == "UNVERIFIED"
    pred = client.post("/v1/kundali/predict", json=BIRTH, params={"as_of_utc": when}).json()
    assert pred["dasha_reading"] == reading
    assert reading["by_topic"]["career"]["CAUTION"] == ["JDF-RA-JU-02"]
    assert pred["event_judgements"]["promotion"]["dasha_evidence"] == {}
    for lang in ("en", "hi"):
        html = _period_reading_html(reading, lang, ZoneInfo("Asia/Kolkata"), False)
        assert reading["summary"][lang] in html
        assert any(g["reading"][lang] in html for g in reading["groups"] if g["reading"])
    other = read(client, "2018-06-19T00:00:00Z")
    assert other["status"] == "DERIVED_CLASSICAL" and other["groups"]
    assert all(g["source_type"] == "DERIVED_CLASSICAL" for g in other["groups"])
    html = _period_reading_html(other, "en", ZoneInfo("Asia/Kolkata"), False)
    assert "derived from general principles" in html and "Jyotish Dasha-Phal" not in html
    assert other["source"] is None


def test_lagna_export_and_selected_period_agree(client):
    import csv
    import io

    url = "/v1/knowledge/dasha-lagna-matrix"
    result = client.get(url, params={"md": "RA", "ad": "JU", "pd": "VE"}).json()
    assert result["count"] == 12
    assert client.get(url, params={"pd": "XX"}).status_code == 422
    assert client.get(url, params={"lagna": 13}).status_code == 422
    instant = "2015-11-03T00:00:00Z"
    reading = read(client, instant)
    mat = client.post(
        "/v1/kundali/predictive-matrix", params={"as_of_utc": instant}, json=BIRTH
    ).json()["matrix"]
    scenario = reading["scenario"]
    assert scenario in result["rows"] and scenario == mat["scenario"]
    assert scenario["ad_pd_verse"] == 42
    assert scenario["pd_passage_ids"] == [g["id"] for g in reading["pratyantar"]["groups"]]
    for lang in ("en", "hi"):
        html = _period_reading_html(reading, lang, ZoneInfo("Asia/Kolkata"), False)
        for g in reading["groups"] + reading["pratyantar"]["groups"]:
            if g["status"] == "MATCH":
                assert html.count(g["reading"][lang]) == 1
    export = client.get(url, params={"format": "csv"})
    assert export.status_code == 200
    rows = list(csv.DictReader(io.StringIO(export.text)))
    assert len(rows) == len({r["scenario_id"] for r in rows}) == 8748
    row = next(r for r in rows if r["scenario_id"] == scenario["scenario_id"])
    assert row["JU_houses"] == " | ".join(map(str, scenario["lordships"]["JU"]))
