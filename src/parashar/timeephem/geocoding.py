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
_SOURCE2_PLACES_FILE = Path(__file__).with_name("source2_places.tsv.gz")


@lru_cache(maxsize=1)
def _load_gazetteer() -> tuple[tuple[str, str, Place], ...]:
    entries: list[tuple[str, str, Place]] = []
    seen_names: set[str] = set()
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
                cf = display.casefold()
                seen_names.add(cf)
                entries.append((ascii_name.casefold(), name.casefold(), place))
    if _SOURCE2_PLACES_FILE.is_file():
        with gzip.open(_SOURCE2_PLACES_FILE, "rt", encoding="utf-8") as fh:
            for line in fh:
                cols = line.rstrip("\n").split("\t")
                if len(cols) < 5:
                    continue
                name, country, lat_s, lon_s, tz = cols[:5]
                cf = name.casefold()
                if cf in seen_names:
                    continue
                seen_names.add(cf)
                place = Place(
                    name=name,
                    region=country,
                    country=country,
                    latitude=float(lat_s),
                    longitude=float(lon_s),
                    zone=tz if tz != "Etc/GMT" else "UTC",
                )
                entries.append((cf, cf, place))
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


# Offline fallback GMT offsets (hours) for 185 countries extracted from Source 2 (Recos.dat)
COUNTRY_GMT_OFFSETS: dict[str, float] = {
    "afghanistan": 4.5,
    "albania": 1.0,
    "algeria": 1.0,
    "andorra": 1.0,
    "angola": 1.0,
    "antigua & bar.": -4.0,
    "argentina": -3.0,
    "armenia": 3.0,
    "australia": 9.5,
    "austria": 1.0,
    "bahrain": 4.0,
    "bangladesh": 6.0,
    "barbados": -4.0,
    "belgium": 1.0,
    "belize": -6.0,
    "benin": 1.0,
    "bhutan": 5.5,
    "bolivia": -4.0,
    "bosnia & herz.": 1.0,
    "botswana": 2.0,
    "brazil": -3.0,
    "brunei": 8.0,
    "bulgaria": 2.0,
    "burkina & fasso": -0.0,
    "burundi": 2.0,
    "cambodia": 7.0,
    "cameroon": 1.0,
    "canada": -5.0,
    "canary is.": -5.0,
    "cen. afr. rep.": 1.0,
    "chad": 1.0,
    "chile": -4.0,
    "china": 8.0,
    "colombia": -5.0,
    "comoros": 3.0,
    "congo": 1.0,
    "cook is.": -10.0,
    "costa rica": -6.0,
    "croatia": 1.0,
    "cuba": -5.0,
    "cyprus": 2.0,
    "czecho": 1.0,
    "denmark": 1.0,
    "dominica": -4.0,
    "dominican rep.": -4.0,
    "ecuador": -5.0,
    "egypt": 2.0,
    "eq. guinea": 1.0,
    "estonia": 2.0,
    "ethiopia": 3.0,
    "fiji": 12.0,
    "finland": 2.0,
    "france": 1.0,
    "gabon": 1.0,
    "gambia": -0.0,
    "georgia": 3.0,
    "germany": 1.0,
    "ghana": -0.0,
    "greece": 2.0,
    "grenada": -4.0,
    "guadeloupe": -4.0,
    "guam": 10.0,
    "guiana": -4.0,
    "guinea": -0.0,
    "guinea-bissau": -0.0,
    "guyana": -3.0,
    "haiti": -5.0,
    "honduras": -6.0,
    "hungary": 1.0,
    "iceland": -0.0,
    "india": 5.5,
    "indonesia": 7.0,
    "iran": 3.5,
    "iraq": 3.0,
    "ireland": -0.0,
    "israel": 2.0,
    "italy": 1.0,
    "ivory coast": -0.0,
    "jamaica": -5.0,
    "japan": 9.0,
    "jordan": 2.0,
    "kazakhstan": 5.0,
    "kenya": 3.0,
    "kiribati": 12.0,
    "kuwait": 3.0,
    "kyrgyzstan": 5.0,
    "laos": 7.0,
    "latvia": 2.0,
    "lebanon": 2.0,
    "lesotho": 2.0,
    "liberia": -0.0,
    "libya": 1.0,
    "liechtenstein": 1.0,
    "lithuania": 2.0,
    "macedonia": 1.0,
    "madeira": -1.0,
    "malaysia": 8.0,
    "maldives": 5.0,
    "mali": -0.0,
    "malta": 1.0,
    "malwi": 2.0,
    "marshall is.": 11.0,
    "martinique": -4.0,
    "mauritania": -0.0,
    "mauritius": 4.0,
    "mexico": -6.0,
    "moldova": 2.0,
    "mongolia": 8.0,
    "montserrat": -4.0,
    "morocco": 1.0,
    "mozambique": 2.0,
    "myanmar": 6.0,
    "namibia": 2.0,
    "nepal": 5.5,
    "netherlands": 1.0,
    "new caledonia": 11.0,
    "new zealand": 12.0,
    "nicaragua": -6.0,
    "niger": 1.0,
    "nigeria": 1.0,
    "north korea": 8.0,
    "north marianasch": 10.0,
    "norway": 1.0,
    "oman": 4.0,
    "pakistan": 5.0,
    "panama": -5.0,
    "papua new guinea": 10.0,
    "paraguay": -4.0,
    "peru": -5.0,
    "philippines": 8.0,
    "poland": 1.0,
    "portugal": -0.0,
    "puerto rico": -4.0,
    "romania": 2.0,
    "russia": 2.0,
    "rwanda": 2.0,
    "saint lucia": -4.0,
    "samoa": -11.0,
    "sao tome & e-pri": -0.0,
    "saudi arabia": 3.0,
    "senegal": -0.0,
    "seychelles": 4.0,
    "sierra leone": -0.0,
    "singapore": 8.0,
    "slovenia": 1.0,
    "solomon is.": 11.0,
    "somalia": 3.0,
    "south africa": 2.0,
    "south korea": 9.0,
    "spain": 1.0,
    "sri lanka": 5.5,
    "st. kitts-nevis": -4.0,
    "st. vin. & gren.": -4.0,
    "sudan": 2.0,
    "suriname": -3.0,
    "swaziland": 2.0,
    "sweden": 1.0,
    "switzerland": 1.0,
    "syria": 2.0,
    "taiwan": 8.0,
    "tajikistan": 4.0,
    "tanzania": 3.0,
    "thailand": 7.0,
    "togo": 0.0,
    "trinidad &tobago": -4.0,
    "tunisia": 1.0,
    "turkey": 3.0,
    "turkmenistan": 4.0,
    "tuvalu": 12.0,
    "u.a.e.": 4.0,
    "u.k.": -0.0,
    "u.s.a.": -6.0,
    "uganda": 3.0,
    "ukraine": 2.0,
    "uruguay": -3.0,
    "uzbekistan": 5.0,
    "venezuella": -4.0,
    "vietnam": 7.0,
    "virgin is. (uk)": -4.0,
    "west sahara": -1.0,
    "yemen north": 3.0,
    "yugoslavia": 1.0,
    "zaire": 2.0,
    "zambia": 2.0,
    "zimbabwe": 2.0,
}


def lookup_country_gmt_offset(country_name: str) -> float | None:
    """Return deterministic GMT offset in hours for a country name (offline fallback)."""
    q = country_name.strip().casefold()
    if not q:
        return None
    if q in COUNTRY_GMT_OFFSETS:
        return COUNTRY_GMT_OFFSETS[q]
    for k, v in COUNTRY_GMT_OFFSETS.items():
        if q in k or k in q:
            return v
    return None
