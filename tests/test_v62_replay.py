from datetime import datetime

import pytest

from parashar.timeephem.timeconv import OutOfRange, resolve_tzdb
from scripts.v62.audit_sources import evidence
from scripts.v62.compare import index, trend
from scripts.v62.replay import inputs


def test_historical_range_is_explicit_and_bounded():
    instant = datetime(1850, 1, 14, 12)
    with pytest.raises(OutOfRange):
        resolve_tzdb(instant, "Europe/Paris")
    assert resolve_tzdb(instant, "Europe/Paris", historical_research=True).utc.year == 1850
    for year in [1849, 2101]:
        with pytest.raises(OutOfRange):
            resolve_tzdb(datetime(year, 1, 1), "Europe/Paris", historical_research=True)


def test_annual_replay_does_not_pass_labels_to_forecaster():
    birth = {"local_time": "1920-01-01T10:00", "latitude": 10, "longitude": 20, "zone": "UTC"}
    c = {
        "case_id": "C",
        "birth": birth,
        "gender": "M",
        "observations": [{"year": 1950, "event_code": "ONE"}, {"year": 1950, "event_code": "TWO"}],
    }
    assert inputs([c]) == [("C", "1920-01-01T10:00", 10, 20, "UTC", "M", 1950)]


def test_empty_history_is_never_a_negative(tmp_path):
    o = {"event_code": "FIRST_MARRIAGE", "event_date": "1986-04-02"}
    assert evidence({}, o, tmp_path) == "MISSING_ENTITY"
    assert evidence({"claims": {}}, o, tmp_path) == "NO_USABLE_DATE"

    def claim(year, precision):
        return {
            "qualifiers": {
                "P580": [
                    {
                        "datavalue": {
                            "value": {
                                "time": f"+{year}-04-02T00:00:00Z",
                                "precision": precision,
                                "calendarmodel": "http://www.wikidata.org/entity/Q1985727",
                            }
                        }
                    }
                ]
            }
        }

    def check(*dates):
        return evidence({"claims": {"P26": list(dates)}}, o, tmp_path)

    assert check(claim(1986, 9)) == "LOWER_PRECISION"
    assert check(claim(1986, 11)) == "DATE_PRESENT"
    assert check(claim(1986, 11), claim(1980, 11)) == "EARLIER_LISTED"


def test_parity_requires_unique_complete_windows():
    r = {
        "case": "A",
        "year": 1910,
        "scores": dict.fromkeys(range(5), 0),
        "events": dict.fromkeys(range(20), "x"),
        "matrix": "abc",
    }
    for values in ([], [r, r], [{**r, "error": "failed"}], [{**r, "year": 1920}]):
        with pytest.raises(ValueError):
            index(values, {("A", 1910)})


def test_paired_signal_ties_and_changes():
    def samples(year, values):
        return {(n, year): {"scores": {"relationships": val}} for n, val in enumerate(values)}

    now = samples(1920, [0.4, 0.3, 0.6])
    before = samples(1919, [0.1, 0.5, 0.6])
    assert trend(now, before, now.keys()) == {"higher": 1, "lower": 1, "equal": 1}
