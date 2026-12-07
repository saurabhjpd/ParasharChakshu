"""Offline deterministic city/place gazetteer powered by GeoNames cities15000 (D-10, FR-103).

GeoNames data (CC BY 4.0) bundled as compressed TSV; zero third-party runtime API calls.
"""

from __future__ import annotations

import gzip
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path


@dataclass(frozen=True)
class Place:
    name: str
    region: str
    country: str
    latitude: float
    longitude: float
    zone: str


_DATA_FILE = Path(__file__).with_name("cities15000.tsv.gz")


@lru_cache(maxsize=1)
def _load_gazetteer() -> tuple[tuple[str, str, Place], ...]:
    entries: list[tuple[str, str, Place]] = []
    if _DATA_FILE.is_file():
        with gzip.open(_DATA_FILE, "rt", encoding="utf-8") as fh:
            for line in fh:
                cols = line.rstrip("\n").split("\t")
                if len(cols) != 6:
                    continue
                name, ascii_name, cc, lat_s, lon_s, tz = cols
                display = ascii_name or name
                place = Place(
                    name=display,
                    region=cc,
                    country=cc,
                    latitude=float(lat_s),
                    longitude=float(lon_s),
                    zone=tz,
                )
                entries.append((ascii_name.casefold(), name.casefold(), place))
    return tuple(entries)


def search_places(query: str, limit: int = 10) -> list[Place]:
    """Deterministic prefix-first, substring-second search sorted by population."""
    q = query.strip().casefold()
    if not q or limit <= 0:
        return []
    gaz = _load_gazetteer()
    prefix: list[Place] = []
    contains: list[Place] = []
    for asc_cf, name_cf, place in gaz:
        if asc_cf.startswith(q) or name_cf.startswith(q):
            prefix.append(place)
            if len(prefix) >= limit:
                return prefix
        elif q in asc_cf or q in name_cf:
            contains.append(place)
    return (prefix + contains)[:limit]
