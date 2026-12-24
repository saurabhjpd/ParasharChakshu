"""Independent coverage and source checks for all Vimshottari paths."""

from itertools import product

from parashar.knowledge.dasha_phala import iter_dasha_lagna_matrix

GRAHAS = ("SU", "MO", "MA", "RA", "JU", "SA", "ME", "KE", "VE")
# Whole-sign ownership in Aries through Pisces, independent of the runtime table.
OWNERS = ("MA", "VE", "ME", "MO", "SU", "ME", "VE", "MA", "JU", "SA", "SA", "JU")


def test_all_periods_and_lagnas_once_with_correct_ownership():
    remaining = set(product(GRAHAS, GRAHAS, GRAHAS, range(1, 13)))
    assert len(remaining) == 8748
    for row in iter_dasha_lagna_matrix():
        lagna = row["lagna"]
        key = (row["md"], row["ad"], row["pd"], lagna)
        assert key in remaining, f"Unexpected or duplicate scenario {key}"
        remaining.remove(key)
        owners = OWNERS[lagna - 1 :] + OWNERS[: lagna - 1]
        expected = {
            planet: [h for h, lord in enumerate(owners, 1) if lord == planet]
            for planet in set(OWNERS)
        }
        assert row["lordships"] == expected, key
    assert not remaining, f"Missing {len(remaining)} scenarios"


def test_source_scope_does_not_promote_derived_or_unverified_readings():
    direct = 0
    for row in iter_dasha_lagna_matrix():
        pair = (row["md"], row["ad"])
        if pair in {("RA", "RA"), ("RA", "JU")}:
            assert row["md_ad_source"] == "BOOK_PASSAGE_UNVERIFIED"
            direct += 1
        else:
            assert row["md_ad_source"] == "DERIVED_CLASSICAL"
        assert row["ad_pd_source"] == "DERIVED_CLASSICAL"
        assert row["explicit_triple"] is False
    assert direct == 2 * 9 * 12


def test_bphs_reference_cycle_is_ad_relative_across_all_md():
    expected = {
        ("SU", "SU"): 2,
        ("MO", "SU"): 19,
        ("RA", "JU"): 30,
        ("JU", "VE"): 42,
        ("SA", "JU"): 55,
        ("ME", "MO"): 60,
        ("KE", "KE"): 65,
        ("VE", "KE"): 82,
    }
    for md in GRAHAS:
        rows = list(iter_dasha_lagna_matrix(md=md, lagna=4))
        assert rows[0]["ad"] == rows[0]["pd"] == md
        assert {r["ad_pd_verse"] for r in rows} == set(range(2, 83))
        for r in rows:
            pair = r["ad"], r["pd"]
            if pair in expected:
                assert r["ad_pd_verse"] == expected[pair]
            assert r["md_ad_chapter"] == 52 + GRAHAS.index(md)
            assert r["reference_status"] == "LOCATOR_ONLY"


def test_every_scenario_executes_the_selected_clauses():
    from parashar.decision_intelligence.dasha_phala import active_lord_profiles, match_passages

    # Synthetic signs exercise rule routing only, not historical outcomes.
    signs = dict(zip(GRAHAS, (1, 2, 3, 4, 5, 6, 7, 10, 11), strict=True))
    for row in iter_dasha_lagna_matrix():
        md, ad, pd = row["md"], row["ad"], row["pd"]
        planets = [
            dict(
                id=p,
                sign=s,
                longitude=(s - 1) * 30 + 7,
                house_whole=(s - row["lagna"]) % 12 + 1,
                lordships=row["lordships"].get(p),
            )
            for p, s in signs.items()
        ]
        result = match_passages(md, ad, planets, pd=pd)
        assert [g["id"] for g in result["groups"]] == row["md_ad_passage_ids"]
        assert [g["id"] for g in result["pratyantar"]["groups"]] == row["pd_passage_ids"]
        profiles = active_lord_profiles(md, ad, pd, planets, row["lagna"])
        for level in ("md", "ad", "pd"):
            actor = row[level]
            assert profiles[level]["id"] == actor
            assert profiles[level]["house_from_ad"] == (signs[actor] - signs[ad]) % 12 + 1
            assert profiles[level]["house_from_md"] == (signs[actor] - signs[md]) % 12 + 1
            assert profiles[level]["lordships"] == row["lordships"].get(actor, [])
        if (md, ad) == ("RA", "JU"):
            assert row["md_ad_verse"] == 8
