"""Check local DE440s and all supplied nominal times without outputting personal data."""

import argparse
import hashlib
import json
import math
from datetime import UTC, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from parashar.contracts.ports import EphemerisConfig
from parashar.timeephem.ephemeris import SkyfieldEphemeris, default_kernel_path
from parashar.timeephem.timeconv import julian_day_ut

NAIF_MD5 = "3917ee56769db332790c751e2168843d"
BODIES = ["SU", "MO", "MA", "ME", "JU", "VE", "SA", "RA", "KE"]


def check_kernel(path: Path, cases: Path) -> dict:
    data = path.read_bytes()
    if hashlib.md5(data, usedforsecurity=False).hexdigest() != NAIF_MD5:
        raise ValueError("Expected NAIF de440s.bsp")
    eph = SkyfieldEphemeris(path)
    cfg = EphemerisConfig()
    births = []
    events = []
    for case in json.loads(cases.read_text()):
        b = case["birth"]
        instant = (
            datetime.fromisoformat(b["local_time"])
            .replace(tzinfo=ZoneInfo(b["zone"]))
            .astimezone(UTC)
        )
        jd = float(julian_day_ut(instant))
        asc = eph.ascendant(jd, b["latitude"], b["longitude"], cfg)
        if not 0 <= asc < 360:
            raise ValueError("Invalid ascendant")
        births.append(jd)
        events.extend(
            float(julian_day_ut(datetime(o["year"], 1, 1, tzinfo=UTC)))
            for o in case["observations"]
        )
    dates = births + events
    values = eph.longitudes(dates, cfg, BODIES)
    if any(
        len(values[p]) != len(dates) or not all(0 <= v < 360 for v in values[p]) for p in BODIES
    ):
        raise ValueError("Invalid body longitude")
    for jd in (min(dates), max(dates)):
        if not all(math.isfinite(p.speed) for p in eph.positions(jd, cfg)):
            raise ValueError("Invalid speed")
    return {
        "sha256": hashlib.sha256(data).hexdigest(),
        "births": len(births),
        "event_year_starts": len(events),
        "jd_min": eph.jd_min,
        "jd_max": eph.jd_max,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cases", type=Path)
    args = parser.parse_args()
    print(json.dumps(check_kernel(default_kernel_path(), args.cases)))
