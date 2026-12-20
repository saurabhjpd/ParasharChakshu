"""Fifty synthetic, deterministic test charts for oracle cross-checks.

These are generated birth moments, not real people. They cover 1901-2099, both hemispheres,
latitudes up to +/-66 deg, all weekdays, and births before and after sunrise.
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class OracleChart:
    chart_id: str
    local: datetime  # naive civil time in `zone`
    latitude: float
    longitude: float  # east positive
    zone: str


_PLACES = (
    (28.6139, 77.2090, "Asia/Kolkata"),
    (19.0760, 72.8777, "Asia/Kolkata"),
    (13.0827, 80.2707, "Asia/Kolkata"),
    (22.5726, 88.3639, "Asia/Kolkata"),
    (26.9124, 75.7873, "Asia/Kolkata"),
    (27.7172, 85.3240, "Asia/Kathmandu"),
    (51.5074, -0.1278, "Europe/London"),
    (40.7128, -74.0060, "America/New_York"),
    (-33.8688, 151.2093, "Australia/Sydney"),
    (-23.5505, -46.6333, "America/Sao_Paulo"),
    (1.3521, 103.8198, "Asia/Singapore"),
    (64.1466, -21.9426, "Atlantic/Reykjavik"),
    (-26.2041, 28.0473, "Africa/Johannesburg"),
)


def oracle_charts(n: int = 50, seed: int = 20261220) -> list[OracleChart]:
    rng = random.Random(seed)
    out: list[OracleChart] = []
    for i in range(n):
        lat, lon, zone = _PLACES[i % len(_PLACES)]
        local = datetime(
            rng.randint(1901, 2099),
            rng.randint(1, 12),
            rng.randint(1, 28),
            rng.randint(0, 23),
            rng.randint(0, 59),
        )
        out.append(OracleChart(f"OC{i + 1:03d}", local, lat, lon, zone))
    return out


CHARTS50 = oracle_charts()
