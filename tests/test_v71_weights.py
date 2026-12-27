from parashar.decision_intelligence.v71_weights import weighted_score


def layer(*support):
    return {"support": list(support), "caution": [], "unknown": []}


def test_weights_and_activation():
    natal = {**layer("D1:VE:OWN"), "varga": layer("D9:JU:OWN")}
    period = layer("MD:VE:H7", "PD:JU:H2")
    transit = {**layer("JU_H7"), "ashtakavarga": layer("JU_BAV")}
    full = weighted_score(natal, period, transit)
    assert full["state"] == "SUPPORTED"
    assert full["score"] == 1.0
    assert full["contributions"] == {
        "natal": 0.1,
        "varga": 0.1,
        "parent": 0.2,
        "fine": 0.2,
        "transit": 0.25,
        "bindus": 0.15,
    }
    assert weighted_score(natal, layer(), transit)["state"] == "NO_SIGNAL"
    transit["support"] = []
    assert weighted_score(natal, period, transit)["state"] == "NO_SIGNAL"


def test_threshold_and_missing():
    natal = {**layer(), "varga": layer()}
    natal["varga"]["unknown"] = ["D9:STABILITY_UNCHECKED"]
    period = layer("SD:JU:H2")
    transit = {**layer("JU_H7"), "ashtakavarga": layer("JU_BAV")}
    natal["caution"] = ["D1:VE:DEBILITATED"]
    natal["varga"]["caution"] = ["D9:SA:DEBILITATED"]
    result = weighted_score(natal, period, transit)
    assert result["score"] == 0.40
    assert result["state"] == "SUPPORTED"
    transit["ashtakavarga"] = layer()
    assert weighted_score(natal, period, transit)["state"] == "NO_SIGNAL"
    period["unknown"] = ["D1:LAGNA"]
    assert weighted_score(natal, period, transit)["state"] == "UNKNOWN"
