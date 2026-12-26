from parashar.decision_intelligence.v61_ph_generic import contexts


def test_ph_generic_scoped_overlays():
    facts = {
        "lagna.sign": 1,
        **{
            p + ".sign": s
            for p, s in zip(
                ("SU", "MO", "MA", "ME", "JU", "VE", "SA", "RA", "KE"),
                (1, 2, 3, 4, 5, 6, 7, 8, 2),
                strict=True,
            )
        },
    }

    def rows(code):
        return contexts(f"PH-{code}-R01", facts) or []

    assert rows("15-01") == []
    assert rows("16-30")[4]["twelfth_lord.in_target_bhava"]
    assert not rows("16-30")[3]["twelfth_lord.in_target_bhava"]
    assert rows("16-19")[3]["bhava.occupied_by_sixth_lord"]
    assert not rows("15-09")[0]["lagna_lord.conjunct_with_bhava_lord"]
    assert not any(
        r["planet.is_kendra_lord"] and r["planet.is_trikona_lord"] for r in rows("20-47")
    )
    assert rows("25-22") == []
    facts.update({"sav.house_1_bindus": 30, "sav.house_2_bindus": 31})
    assert not rows("24-40")[0]["sav.sign_is_high_bindu"]
    assert rows("24-40")[1]["sav.sign_is_high_bindu"]
    assert "sav.sign_is_high_bindu" not in rows("24-40")[2]
    facts.update({"transit.contexts": {"SATURN": {"transit.house_from_moon": 4}}, "MA.d9_sign": 1})
    ctx = rows("17-01")[0]["transit.contexts"]["SATURN"]
    assert ctx["transit.navamsha_or_trine_of"] == ["bhava.8th_lord_navamsha"]
    assert ctx["_target_coverage"]["transit.navamsha_or_trine_of"] == ["bhava.8th_lord_navamsha"]
    facts["_v61_transits"] = {"MA": 0, "VE": 29}
    assert rows("16-35")[0]["lagna_lord_bhava_lord.yoga_active"]
    facts["lagna.sign"] = 2
    assert any(
        r["planet.code"] == "SA" and r["planet.is_kendra_lord"] and r["planet.is_trikona_lord"]
        for r in rows("20-47")
    )
