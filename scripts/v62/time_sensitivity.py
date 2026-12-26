"""Build private alternate inputs for flagged UT or local second mismatches only."""

import argparse
import json
import os
from datetime import UTC, datetime
from pathlib import Path
from zoneinfo import ZoneInfo


def alternate(cases, audit):
    result = []
    for case in cases:
        b = case["birth"]
        check = audit["births"][case["case_id"]]
        if check["local_match"] and check["time_status"] != "DISCREPANCY":
            continue
        if not check["ogdb_ut"]:
            continue
        local = (
            datetime.fromisoformat(check["ogdb_ut"])
            .replace(tzinfo=UTC)
            .astimezone(ZoneInfo(b["zone"]))
        )
        result.append(
            {**case, "birth": {**b, "local_time": local.replace(tzinfo=None).isoformat()}}
        )
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for name in ("cases", "audit", "out"):
        parser.add_argument(name, type=Path)
    a = parser.parse_args()
    changed = alternate(json.loads(a.cases.read_text()), json.loads(a.audit.read_text()))
    os.umask(0o077)
    a.out.write_text(json.dumps(changed))
    print(len(changed))
