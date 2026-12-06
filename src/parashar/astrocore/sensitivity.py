"""Birth-time sensitivity by sampling (precursor to FR-205 root-finding).

Samples the chart every minute across a window and reports the minute offsets at which a
watched quantity changes. Resolution is 1 minute; exact boundary instants need root-finding.
"""

from __future__ import annotations

import itertools
from dataclasses import replace
from datetime import timedelta
from typing import Any

from parashar.astrocore.kundali import BirthInput, compute_kundali
from parashar.contracts.ports import EphemerisConfig, EphemerisPort


def snapshot(inp: BirthInput, eph: EphemerisPort, cfg: EphemerisConfig) -> dict[str, Any]:
    k = compute_kundali(inp, eph, cfg)
    moon = next(p for p in k.planets if p["id"] == "MO")
    return {
        "lagna_sign": k.lagna["sign_name"],
        "d9_lagna": k.charts["D9"].cells[0].rashi,
        "moon_sign": moon["sign_name"],
        "moon_nakshatra": moon["nakshatra_name"],
        "moon_pada": moon["pada"],
        "naam_akshar": k.naam_akshar["en"],
        "birth_dasha_lord": k.dasha.birth_lord,
    }


def scan(
    inp: BirthInput,
    eph: EphemerisPort,
    cfg: EphemerisConfig | None = None,
    minutes: int = 60,
) -> tuple[list[dict[str, Any]], list[tuple[int, dict[str, Any]]]]:
    """Return (changes, samples): changes are rows {offset_min, key, from, to}."""
    cfg = cfg or EphemerisConfig()
    samples: list[tuple[int, dict[str, Any]]] = []
    for m in range(-minutes, minutes + 1):
        local = inp.local + timedelta(minutes=m)
        samples.append((m, snapshot(replace(inp, local=local), eph, cfg)))
    changes: list[dict[str, Any]] = []
    for (_, a), (m, b) in itertools.pairwise(samples):
        for key in a:
            if a[key] != b[key]:
                changes.append({"offset_min": m, "key": key, "from": a[key], "to": b[key]})
    return changes, samples
