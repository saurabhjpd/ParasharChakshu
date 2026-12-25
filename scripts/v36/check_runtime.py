"""Compare complete matrix API responses in separate processes, with file access blocked for PostgreSQL."""

import hashlib
import itertools
import json
import os
import subprocess
import sys
import time
from pathlib import Path


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def run(mode):
    os.environ["KNOWLEDGE_BACKEND"] = mode
    denied = []

    def audit(event, args):
        if event == "open" and isinstance(args[0], str):
            name = os.path.abspath(args[0])
            if ("/parashar/knowledge/" in name or "/.local-books/" in name) and name.endswith(
                (".json", ".jsonl", ".json.gz")
            ):
                denied.append(Path(name).name)
                raise PermissionError("File access forbidden: " + Path(name).name)

    if mode == "postgres":
        sys.addaudithook(audit)
    from fastapi.testclient import TestClient

    from parashar.api.app import create_app
    from parashar.knowledge.bphs_dasha_loader import resolve_dasha_lagna_scenario
    from parashar.timeephem.ephemeris import SkyfieldEphemeris

    scenarios = [
        resolve_dasha_lagna_scenario(*lords, lagna)
        for lords in itertools.product(
            ["SU", "MO", "MA", "ME", "JU", "VE", "SA", "RA", "KE"], repeat=3
        )
        for lagna in range(1, 13)
    ]
    if any(len(x["passage_ids"]) != 3 for x in scenarios):
        raise ValueError("Incomplete passage coverage")
    cases = [
        ("1985-07-04T09:10:00", 23.3432, 85.3094, "Asia/Kolkata", "2026-" + day + "Z")
        for day in [
            "01-15T06:30",
            "02-15T06:30",
            "03-20T06:30",
            "05-25T06:30",
            "07-04T06:30",
            "07-04T06:39",
            "07-15T06:30",
            "11-15T06:30",
            "12-31T06:30",
        ]
    ]
    cases.extend(
        [
            ("1990-05-15T13:00:00", 1.35, 103.82, "Asia/Singapore", "2015-11-03T00:00Z"),
            ("1990-05-15T06:00:00", 51.5, -0.12, "Europe/London", "2015-11-03T00:00Z"),
        ]
    )
    outputs = []
    with TestClient(create_app(SkyfieldEphemeris())) as client:
        for local, lat, lon, zone, at in cases:
            r = client.post(
                "/v1/kundali/predictive-matrix",
                params={"as_of_utc": at},
                json={
                    "local": local,
                    "latitude": lat,
                    "longitude": lon,
                    "zone": zone,
                    "gender": "M",
                },
            )
            r.raise_for_status()
            data = r.json()
            outputs.append({k: digest(v) for k, v in data.items()})
    if denied:
        raise RuntimeError(denied)
    return {"scenarios": len(scenarios), "structure": digest(scenarios), "outputs": outputs}


if __name__ == "__main__":
    if len(sys.argv) > 1:
        print(json.dumps(run(sys.argv[1])))
    else:

        def measure(mode):
            start = time.perf_counter()
            obj = json.loads(subprocess.check_output([sys.executable, __file__, mode]))
            return obj, round(time.perf_counter() - start, 3)

        a, js = measure("json")
        b, pg = measure("postgres")
        diffs = {
            i: [k for k in x.keys() | y.keys() if x.get(k) != y.get(k)]
            for i, (x, y) in enumerate(zip(a["outputs"], b["outputs"], strict=True))
            if x != y
        }
        result = {
            "scenarios": a["scenarios"],
            "structure_equal": a["structure"] == b["structure"],
            "charts": len(a["outputs"]),
            "diffs": diffs,
            "postgres_digest": digest(b),
            "json_digest": digest(a),
        }
        result["seconds"] = {"json": js, "postgres": pg}
        result["cases"] = [
            [digest(x), digest(y)] for x, y in zip(a["outputs"], b["outputs"], strict=True)
        ]
        print(json.dumps(result))
        sys.exit(int(a != b))
