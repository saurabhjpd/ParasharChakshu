import pytest

from parashar.decision_intelligence.v63_features import (
    RULE_GROUPS,
    directional_score,
    event_features,
)


def example(*ids, missing=()):
    return {"matched": [{"rule_id": r} for r in ids], "unresolved": list(missing)}


def test_event_specific_timing_and_deduplication():
    sample = example(
        "PH-10-14-R01", "PH-10-14-R01", "SC-16A-062-GEN-AD-H9-BEN", "PH-12-25-R01", "PH-10-04-R02"
    )
    marriage = event_features(sample, "FIRST_MARRIAGE")
    child = event_features(sample, "FIRST_LIVE_CHILD")
    assert marriage["timing_marriage_support"] == 1
    assert marriage["period_marriage_support"] == 1
    assert child["timing_childbirth_support"] == 1
    assert directional_score(marriage) == 2
    assert directional_score(child) == 1
    assert directional_score(event_features(sample, "PUBLIC_OFFICE_APPOINTMENT")) is None


def test_natal_caution_separate_and_unknown_never_counts_as_caution():
    sample = example("PH-12-07-R01", "SC-05-003-H5-BENEFIC-PROGENY", missing=("PH-12-26-R01",))
    child = event_features(sample, "FIRST_LIVE_CHILD")
    assert child["natal_childlessness_caution"] == child["natal_progeny_support"] == 1
    assert child["timing_childbirth_support_unknown"] == 1
    assert directional_score(child) == 0
    unavailable = example(missing=("PH-12-25-R01", "PH-12-26-R01", "PH-12-27-R01", "PH-12-29-R01"))
    assert directional_score(event_features(unavailable, "FIRST_LIVE_CHILD")) is None


def test_invalid_score_inputs():
    with pytest.raises(ValueError):
        event_features(example("r", missing=("r",)), "FIRST_MARRIAGE")
    with pytest.raises(ValueError):
        event_features({**example(), "affects_score": True}, "FIRST_MARRIAGE")
    with pytest.raises(ValueError):
        directional_score({"timing_childbirth_support": 1})
    with pytest.raises(KeyError):
        event_features(example(), "PROMOTION")


def test_mapping_unique_and_fixed():
    ids = [r for groups in RULE_GROUPS.values() for rules in groups.values() for r in rules]
    assert len(ids) == len(set(ids)) == 31
