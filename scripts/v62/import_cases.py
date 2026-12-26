"""Insert-only private cohort import. Enforce isolation even for an accidental wrong DSN."""

import argparse
import json
from pathlib import Path

import psycopg
from psycopg.types.json import Jsonb


def connect(role):
    if role not in ("loader", "evaluator", "predictor"):
        raise ValueError("Unknown role")
    c = psycopg.connect(
        (Path.home() / ".config/parashar-v62" / (role + ".dsn")).read_text().strip()
    )
    if c.info.dbname != "parashar_validation_v62" or c.info.user != "pc_v62_" + role:
        c.close()
        raise ValueError("Wrong database or role")
    return c


def load_cases(cases, audit):
    records = []
    events = []
    for x in cases:
        cid = x["case_id"]
        b = x["birth"]
        if (
            x["synthetic"] is not False
            or x["quality_tier"] != "TIER_C"
            or x["rodden_rating"] != "UNRATED"
        ):
            raise ValueError("Cohort changed")
        records.append(
            (
                cid,
                x["group_id"],
                b["local_time"],
                b["latitude"],
                b["longitude"],
                b["zone"],
                x["gender"],
                b["time_uncertainty_minutes"],
                Jsonb({k: v for k, v in x.items() if k != "observations"}),
                Jsonb(audit["births"][cid]),
            )
        )
        for o in x["observations"]:
            oid = o["observation_id"]
            checked = audit["observations"][oid]
            if (
                checked["case_id"] != cid
                or checked["code"] != o["event_code"]
                or o["review_status"] != "PENDING"
            ):
                raise ValueError("Audit mismatch")
            events.append(
                (
                    oid,
                    cid,
                    o["event_code"],
                    o["year"],
                    o["outcome"],
                    o["review_status"],
                    Jsonb(o),
                    Jsonb(checked),
                )
            )
    if len({r[0] for r in records}) != len(records) or len({r[0] for r in events}) != len(events):
        raise ValueError("Duplicate ID")
    with connect("loader") as conn, conn.cursor() as cur:
        cur.executemany(
            """INSERT INTO validation.cases VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        ON CONFLICT(case_id) DO NOTHING""",
            records,
        )
        births = cur.rowcount
        cur.executemany(
            """INSERT INTO validation.observations
        (observation_id,case_id,event_code,year,outcome,review_status,evidence,audit)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s) ON CONFLICT(observation_id) DO NOTHING""",
            events,
        )
        inserted = cur.rowcount
        for table, key, payload, rows in [
            ("cases", "case_id", "source_payload", records),
            ("observations", "observation_id", "evidence", events),
        ]:
            # Identifiers are constants above, never taken from an input case.
            actual = {
                i: (p, a)
                for i, p, a in cur.execute(f"SELECT {key},{payload},audit FROM validation.{table}")
            }
            if actual != {r[0]: (r[-2].obj, r[-1].obj) for r in rows}:
                raise ValueError("Immutable dataset differs")
        return births, inserted


def verify():
    with connect("predictor") as c:
        for t in ("cases", "observations", "replays"):
            if c.execute(
                "select has_table_privilege(current_user,%s,'SELECT')", ("validation." + t,)
            ).fetchone()[0]:
                raise ValueError("Unexpected predictor access")
        visible = c.execute("select count(*) from validation.forecast_inputs").fetchone()[0]
    with connect("evaluator") as c:
        total, eligible, negative = (
            c.execute("""select count(*),count(*) filter(where scoring_eligible),
          count(*) filter(where outcome='NO_EVENT') from validation.observations""").fetchone()
        )
        if eligible:
            raise ValueError("Research data promoted")
    return {
        "subjects": visible,
        "events": total,
        "eligible": eligible,
        "negative": negative,
        "labels_hidden": True,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("cases", type=Path)
    p.add_argument("audit", type=Path)
    args = p.parse_args()
    data = json.loads(args.cases.read_text())
    checked = json.loads(args.audit.read_text())
    print("Inserted", load_cases(data, checked))
    print("Rerun", load_cases(data, checked))
    print(json.dumps(verify()))
