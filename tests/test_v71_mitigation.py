from parashar.decision_intelligence.v71_mitigation import mitigate


def test_period_cap_is_local():
    layer = {
        "support": ["MD:VE:L7", "MD:VE:L7", "AD:VE:H7"],
        "caution": ["MD:VE:COMBUST", "MD:VE:DEBILITATED", "AD:JU:COMBUST"],
    }
    assert mitigate("parent", layer) == {
        "support": 1.5,
        "caution": 2,
        "adjustments": ["MD:VE:HALF_SUPPORT:CAUTION_CAP_1"],
    }
    assert len(layer["support"]) == 3
    fine = mitigate("fine", {"support": ["SD:JU:H5"], "caution": ["SD:JU:DEBILITATED"]})
    assert fine["support"] == 0.5 and fine["caution"] == 1


def test_correlated_natal_rules_only():
    layer = {
        "support": [
            "SC-05-003-H5-BENEFIC-PROGENY",
            "SC-05-004-H5-JU-BENEFIC-PROGENY",
            "D1:JU:KARAKA:OWN",
        ],
        "caution": ["PH-12-07-R01"],
    }
    assert mitigate("natal", layer) == {
        "support": 2,
        "caution": 1,
        "adjustments": ["natal_progeny_support:CAP_1:2"],
    }
    for name in ("varga", "transit", "bindus"):
        assert mitigate(name, layer) == {"support": 3, "caution": 1, "adjustments": []}
