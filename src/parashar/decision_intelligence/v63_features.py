"""Experimental event features for the V61 research release only.

The exact reviewed outcome IDs and limits are recorded in docs/v63/FEATURES.md.
An active condition is a covariate, never a probability or a production score.
"""

from typing import Any

RULE_GROUPS: dict[str, dict[str, list[str]]] = {
    "FIRST_MARRIAGE": {
        "natal_early_marriage_support": [
            "SC-06-059-EARLY-MARRIAGE-H7L-NEAR-LAGNA",
            "SC-06-060-EARLY-MARRIAGE-H1-H2-H7-BEN",
            "SC-06-061-EARLY-MARRIAGE-PARAVATA-MRIDU",
        ],
        "timing_marriage_support": ["PH-10-12-R02", "PH-10-13-R01", "PH-10-14-R01"],
        "period_marriage_support": [
            "SC-16A-018-RA-H11",
            "SC-16A-062-GEN-AD-H9-BEN",
            "SC-16A-117-MO-H9-BEN-AD",
            "SC-16B-13-MA-H9-BEN",
            "SC-16B-51-ME-KEN-BEN",
            "SC-16B-56-ME-H3-11-BEN",
        ],
    },
    "FIRST_LIVE_CHILD": {
        "natal_progeny_support": [
            "SC-05-003-H5-BENEFIC-PROGENY",
            "SC-05-004-H5-JU-BENEFIC-PROGENY",
            "SC-05-005-H1L-IN-H5-STRONG-JU",
            "SC-05-006-JU-H5L-STRONG-H1L-ASPECT",
            "SC-05-007-JU-H5L-VAISHESHIKAMSA",
            "SC-05-008-H2L-IN-H5-JU-ASPECT",
            "SC-05-009-H1L-H5L-SAMBANDHA",
            "SC-05-010-H1L-H5L-KENDRA-H2L-STRONG",
            "SC-05-011-H5L-NAVAMSHA-LORD-BENEFIC",
            "SC-05-012-H1L-H9L-H7-H2L-H1",
            "SC-05-013-H7L-ASSOCIATE-D9-LORD-ASPECTED",
            "SC-05-019-H5L-MRIDVAMSA-GOPURAMSA",
            "SC-05-020-D9-LORDS-H5L-H1L-JU",
            "SC-05-021-H5L-H9L-PARAVATAMSA",
        ],
        "natal_childlessness_caution": ["PH-12-07-R01"],
        "timing_childbirth_support": [
            "PH-12-25-R01",
            "PH-12-26-R01",
            "PH-12-27-R01",
            "PH-12-29-R01",
        ],
    },
    "PUBLIC_OFFICE_APPOINTMENT": {},
}


def event_features(snapshot: dict[str, Any], event_code: str) -> dict[str, float]:
    """Count distinct matched and unresolved rules separately for each fixed group."""
    groups = RULE_GROUPS[event_code]
    if not groups:
        return {}
    if snapshot.get("affects_score") or snapshot.get("scoring_eligibility"):
        raise ValueError("Expected an unscored research snapshot")
    hits = {entry["rule_id"] for entry in snapshot["matched"]}
    unknown = set(snapshot["unresolved"])
    if hits & unknown:
        raise ValueError("Ambiguous rule state")
    features = {}
    for label, ids in groups.items():
        features[label] = float(len(hits.intersection(ids)))
        features[label + "_unknown"] = float(len(unknown.intersection(ids)))
    return features


def directional_score(features: dict[str, float]) -> float | None:
    """Untrained active evidence count for within-event ranking, not a probability."""
    if not features:
        return None
    for groups in RULE_GROUPS.values():
        if set(features) == set(groups) | {name + "_unknown" for name in groups}:
            break
    else:
        raise ValueError("Expected the complete feature set for one endpoint")
    resolved = 0
    score = 0.0
    for key, ids in groups.items():
        matches, unknown = features[key], features[key + "_unknown"]
        if not (0 <= matches <= len(ids) and 0 <= unknown <= len(ids) - matches):
            raise ValueError("Invalid rule counts")
        if key.startswith(("timing_", "period_")):
            resolved += len(ids) - int(unknown)
            score += matches if key.endswith("_support") else -matches
    return score if resolved else None


def research_event_scores(snapshot: dict[str, Any]) -> dict[str, Any]:
    """Expose bounded evidence counts only in explicit candidate research responses."""
    hits = {entry["rule_id"] for entry in snapshot["matched"]}
    result = {}
    for code, groups in RULE_GROUPS.items():
        features = event_features(snapshot, code)
        count = directional_score(features)
        result[code] = {
            "status": "UNSUPPORTED"
            if not groups
            else "ABSTAIN"
            if count is None
            else "RESEARCH_ONLY",
            "timing_score": count,
            "features": features,
            "matched_rule_ids": sorted(hits & {rid for ids in groups.values() for rid in ids}),
            "unit": "active_rule_count",
            "probability": None,
            "affects_score": False,
        }
    return result
