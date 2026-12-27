from parashar.decision_intelligence.v68_judgement import decide


def test_layer_requirements():
    def layer(*support):
        return {"support": list(support), "caution": [], "unknown": []}

    natal = {**layer("D1"), "varga": layer()}
    transit = {**layer("JU"), "ashtakavarga": layer("JU")}
    period = layer("AD:VE", "PD:MO")
    assert decide(natal, period, transit)["state"] == "SUPPORTED"
    assert decide(natal, layer("AD:VE"), transit)["state"] == "NO_SIGNAL"
    assert decide(natal, layer("PD:MO"), transit)["state"] == "NO_SIGNAL"
    transit["ashtakavarga"]["caution"].append("SA")
    assert decide(natal, period, transit)["conflicts"] == ["bindus"]
    assert decide(natal, period, transit)["state"] == "NO_SIGNAL"
    transit["unknown"].append("MOON")
    assert decide(natal, period, transit)["state"] == "UNKNOWN"
