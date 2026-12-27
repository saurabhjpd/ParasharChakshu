"""Recheck original source precision without treating absent claims as negative evidence."""

import json
import tarfile
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

from scripts.v62.audit_sources import PROPS, claims, dates, times
from scripts.v62.import_cases import connect
from scripts.v63.benchmark import require


def audit(path):
    with connect("evaluator") as c:
        records = c.execute("""SELECT group_id,event_code,evidence->>'event_date',audit_status FROM
         (SELECT case_id,event_code,evidence,audit->>'date_check' audit_status FROM validation.observations) AS o
         JOIN validation.cases USING(case_id)""").fetchall()
    subjects = {r[0][4:] for r in records}
    require(len(subjects) == 1000 and len(records) == 1269, "Cohort changed")
    births = {}
    props = {}
    with tarfile.open(path, "r:gz") as archive:
        for member in archive:
            if not member.isfile():
                continue
            with archive.extractfile(member) as src:
                row = json.load(src)
            ident = row["id"]
            births[ident] = dates(row)
            if ident in subjects:
                props[ident] = {
                    p: [
                        (
                            cl["mainsnak"].get("datavalue", {}).get("value", {}).get("id"),
                            times(cl.get("qualifiers", {}).get("P580", [])),
                        )
                        for cl in claims(row, p)
                    ]
                    for p in PROPS.values()
                }
    output = defaultdict(Counter)
    for group, event, given, status in records:
        counts = output[event]
        counts["records"] += 1
        p = PROPS[event]
        groups = [births.get(link, set()) if p == "P40" else ds for link, ds in props[group[4:]][p]]
        found = set().union(*groups)
        agree = any(d.startswith(given) for d in found)
        require(agree == (status == "DATE_PRESENT"), "Source mismatch")
        if not agree:
            counts["unmatched"] += 1
            continue
        if len(given) == 10:
            require(date.fromisoformat(given).isoformat() == given, "Invalid date")
            counts["day_match"] += 1
        else:
            counts["month_match" if len(given) == 7 else "year_match"] += 1
        if any(not ds for ds in groups):
            counts["undated_claim"] += 1
        if any(len(ds) > 1 for ds in groups):
            counts["multiple_dates_within_claim"] += 1
        if any(len({d[:4] for d in ds}) > 1 for ds in groups):
            counts["year_disagreement_within_claim"] += 1
        if sum(any(d.startswith(given) for d in ds) for ds in groups) > 1:
            counts["multiple_claims_match"] += 1
    return dict(output)


if __name__ == "__main__":
    print(
        json.dumps(
            audit(Path.home() / ".local/share/parashar-v62/entity-cache.tar.gz"),
            indent=2,
            sort_keys=True,
        )
    )
