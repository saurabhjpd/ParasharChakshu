"""Compare source claims. Agreement with a database is not independent verification."""

import argparse
import csv
import io
import json
import os
import re
import zipfile
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

PROPS = {"FIRST_MARRIAGE": "P26", "PUBLIC_OFFICE_APPOINTMENT": "P39", "FIRST_LIVE_CHILD": "P40"}


def claims(entity, prop):
    return [c for c in entity.get("claims", {}).get(prop, []) if c.get("rank") != "deprecated"]


def times(snaks):
    dates = set()
    for s in snaks:
        val = s.get("datavalue", {}).get("value", {})
        if not isinstance(val, dict) or val.get("precision") not in (9, 10, 11):
            continue
        if (
            not val.get("calendarmodel", "").endswith("/Q1985727")
            or val.get("before")
            or val.get("after")
        ):
            continue
        dates.add(val["time"][1 : {9: 5, 10: 8, 11: 11}[val["precision"]]])
    return dates


def dates(entity):
    return times(c["mainsnak"] for c in claims(entity, "P569"))


def entity(cache, q):
    if not re.fullmatch(r"Q[1-9][0-9]*", q):
        raise ValueError("Bad Wikidata ID")
    path = cache / (q + ".json")
    if not path.exists():
        return {}
    obj = json.loads(path.read_text())
    if obj.get("id") != q:
        raise ValueError("Wrong cached entity")
    return obj


def evidence(obj, obs, cache):
    if not obj:
        return "MISSING_ENTITY"
    found = set()
    prop = PROPS[obs["event_code"]]
    for c in claims(obj, prop):
        if prop == "P40":
            child = c["mainsnak"].get("datavalue", {}).get("value", {}).get("id")
            if child:
                found.update(dates(entity(cache, child)))
        else:
            found.update(times(c.get("qualifiers", {}).get("P580", [])))
    given = obs["event_date"]
    if not found:
        return "NO_USABLE_DATE"
    if any(d.startswith(given) for d in found):
        if prop != "P39" and any(d < given[: len(d)] for d in found):
            return "EARLIER_LISTED"
        return "DATE_PRESENT"
    if any(given.startswith(d) for d in found):
        return "LOWER_PRECISION"
    return "DATE_NOT_FOUND"


def audit(cases, cache):
    with zipfile.ZipFile(cache / "og.zip") as z:
        rows = csv.DictReader(
            io.StringIO(z.read("ogdb-time.csv").decode("utf-8-sig")), delimiter=";"
        )
        og = {r["OGID"]: r for r in rows}
    births = {}
    observations = {}
    for c in cases:
        cid = c["case_id"]
        q = c["group_id"].removeprefix("GRP_")
        w = entity(cache, q)
        b = c["birth"]
        r = og[b["source"]["locator"].split("#")[-1]]
        local = datetime.fromisoformat(b["local_time"])
        utc = local.replace(tzinfo=ZoneInfo(b["zone"])).astimezone(UTC).replace(tzinfo=None)
        ut = r["DATE-UT"]
        delta = (utc - datetime.fromisoformat(ut)).total_seconds() if ut else None
        time_status = (
            "MISSING_UT"
            if delta is None
            else (
                "DISCREPANCY"
                if abs(delta) > 60 * b["time_uncertainty_minutes"]
                else "WITHIN_UNCERTAINTY"
            )
        )
        when = local.date().isoformat()
        wd = dates(w)
        day = (
            "EXACT"
            if when in wd
            else "LOWER_PRECISION"
            if any(when.startswith(t) for t in wd)
            else "CONFLICT"
            if wd
            else "UNAVAILABLE"
        )
        if cid in births:
            raise ValueError("Duplicate case")
        births[cid] = {
            "ogdb_local": r["DATE"],
            "local_match": local == datetime.fromisoformat(r["DATE"]),
            "ut_field_match": b["raw_tz_string"] == "OGDB_DATE_UT=" + ut,
            "ogdb_ut": ut,
            "tz_delta_seconds": delta,
            "time_status": time_status,
            "wikidata_birth": day,
        }
        for o in c["observations"]:
            oid = o["observation_id"]
            if oid in observations:
                raise ValueError("Duplicate observation")
            if not any(a["locator"].rstrip("/").endswith("/" + q) for a in o["evidence"]):
                raise ValueError("Wrong source")
            date = datetime.strptime(
                o["event_date"], {"year": "%Y", "month": "%Y-%m", "day": "%Y-%m-%d"}[o["precision"]]
            )
            if date.year != o["year"] or date.year <= local.year:
                raise ValueError("Invalid year")
            observations[oid] = {
                "case_id": cid,
                "code": o["event_code"],
                "date_check": evidence(w, o, cache),
                "outcome": o["outcome"],
                "review": o["review_status"],
            }
    return {"births": births, "observations": observations}


def summary(a):
    return {
        "births": {
            k: dict(Counter(str(b[k]) for b in a["births"].values()))
            for k in ("local_match", "ut_field_match", "time_status", "wikidata_birth")
        },
        "events": {
            code: dict(
                Counter(o["date_check"] for o in a["observations"].values() if o["code"] == code)
            )
            for code in PROPS
        },
        "labels": dict(Counter(o["outcome"] for o in a["observations"].values())),
        "review": dict(Counter(o["review"] for o in a["observations"].values())),
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for field in ("cases", "cache", "private_out"):
        p.add_argument(field, type=Path)
    args = p.parse_args()
    os.umask(0o077)
    result = audit(json.loads(args.cases.read_text()), args.cache)
    args.private_out.write_text(json.dumps(result))
    print(json.dumps(summary(result), indent=2))
