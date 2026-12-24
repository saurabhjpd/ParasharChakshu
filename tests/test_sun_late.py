"""Independent counterfactuals for Ch. 52 verses 32–73."""

import pytest

from parashar.knowledge.dasha_clause_evaluator import (
    evaluate_clause,
    evaluate_period_clauses,
    load_sun_classical_clauses,
)


def p(pid, sign, **facts):
    return dict(id=pid, sign=sign, **facts)


_NEG_LAGNA = {"SU-JU-C02": 2, "SU-SA-C05": 1, "SU-ME-C04": 1, "SU-VE-C03": 5}
_FIXTURES = [
    ("SU-JU-C01", 1, [p("JU", 6, d9_sign=9)], [p("JU", 6, d9_sign=4)], [p("JU", 6)]),
    ("SU-JU-C02", 1, [p("JU", 1)], [p("JU", 1)], []),
    (
        "SU-JU-C03",
        1,
        [p("SU", 1), p("JU", 6)],
        [p("JU", 12), *[p(g, 1) for g in ("SU", "MA", "SA", "RA", "KE")]],
        [p("JU", 12), p("SU", 1)],
    ),
    ("SU-SA-C01", 1, [p("SA", 5)], [p("SA", 6)], []),
    ("SU-SA-C02", 1, [p("SA", 7), p("VE", 7)], [p("SA", 7), p("VE", 1), p("ME", 1)], [p("SA", 7)]),
    (
        "SU-SA-C03",
        1,
        [p("SU", 1), p("SA", 8)],
        [p("SA", 6), *[p(g, 1) for g in ("SU", "MA", "RA", "KE")]],
        [p("SA", 6)],
    ),
    ("SU-SA-C04", 1, [p("SA", 1)], [p("SA", 7)], []),
    ("SU-SA-C05", 9, [p("SA", 7)], [p("SA", 7)], []),
    ("SU-ME-C01", 1, [p("ME", 5)], [p("ME", 6)], []),
    ("SU-ME-C02", 1, [p("ME", 9)], [p("ME", 4)], []),
    ("SU-ME-C03", 1, [p("SU", 1), p("ME", 12)], [p("SU", 1), p("ME", 1)], [p("ME", 12)]),
    ("SU-ME-C04", 5, [p("ME", 1)], [p("ME", 1)], []),
    ("SU-ME-C05", 1, [p("ME", 4), p("JU", 4)], [p("ME", 4), p("JU", 5)], [p("ME", 4)]),
    ("SU-ME-C06", 1, [p("SU", 3), p("ME", 3)], [p("SU", 3), p("ME", 4)], [p("ME", 3)]),
    ("SU-KE-C02", 1, [p("SU", 1), p("KE", 8)], [p("SU", 1), p("KE", 6)], [p("KE", 8)]),
    ("SU-KE-C03", 1, [p("KE", 6)], [p("KE", 8)], []),
    ("SU-KE-C04", 1, [p("KE", 7)], [p("KE", 6)], []),
    ("SU-VE-C01", 1, [p("VE", 8, d9_sign=7)], [p("VE", 8, d9_sign=12)], [p("VE", 8)]),
    ("SU-VE-C02", 1, [p("SU", 1), p("VE", 12)], [p("SU", 1), p("VE", 2)], [p("VE", 12)]),
    ("SU-VE-C03", 1, [p("VE", 1)], [p("VE", 1)], []),
    ("SU-VE-C04", 1, [p("VE", 2), p("ME", 2)], [p("VE", 2), p("ME", 1), p("MA", 1)], [p("VE", 2)]),
]
for ad, first in (("SA", 6), ("ME", 7), ("KE", 5), ("VE", 5)):
    for i, phase in enumerate(("START", "MIDDLE", "END")):
        companions = [p("MA", 3)] if ad == "KE" else []
        _FIXTURES.append(
            (
                f"SU-{ad}-C{first + i:02d}",
                1,
                [p(ad, 3, ad_phase=phase), *companions],
                [p(ad, 3, ad_phase="MIDDLE" if i == 0 else "START"), *companions],
                [p(ad, 3), *companions],
            )
        )


@pytest.mark.parametrize("cid,lagna,pos,neg,miss", _FIXTURES)
def test_late_sun(cid, lagna, pos, neg, miss):
    clause = next(c for c in load_sun_classical_clauses() if c["clause_id"] == cid)
    assert evaluate_clause(clause, pos, lagna_sign=lagna)["status"] == "MATCH"
    assert (
        evaluate_clause(clause, neg, lagna_sign=_NEG_LAGNA.get(cid, lagna))["status"] == "NO_MATCH"
    )
    assert evaluate_clause(clause, miss, lagna_sign=lagna)["status"] == "UNKNOWN"
    ad = cid.split("-")[1]

    def active(disabled):
        res = evaluate_period_clauses(
            "SU", ad, None, pos, lagna_sign=lagna, disabled_clause_ids=disabled
        )
        return {o["outcome_id"] for o in res["matched_outcomes"]}

    full = active(set())
    assert full - active({cid}) == {o["outcome_id"] for o in clause["outcomes"]}
