"""Command-line validation report. Prints everything the engine computes for one birth record.

Nothing is stored or sent anywhere. Example:
  python -m parashar.api.cli --local 1990-05-15T10:30 --lat 28.6139 --lon 77.2090 \\
      --zone Asia/Kolkata --asof 2026-12-06 --name "Some Name"
"""

from __future__ import annotations

import argparse
from datetime import UTC, datetime
from fractions import Fraction

from parashar.astrocore.dasha import running_at, to_datetime
from parashar.astrocore.gochara import gochara_house, saturn_phase
from parashar.astrocore.kundali import BirthInput, compute_kundali
from parashar.astrocore.naamakshar import name_matches
from parashar.astrocore.positions import classify, format_dms
from parashar.astrocore.sensitivity import scan
from parashar.contracts.ports import EphemerisConfig
from parashar.contracts.zodiac import SIGNS
from parashar.timeephem.ephemeris import SkyfieldEphemeris
from parashar.timeephem.timeconv import julian_day_ut


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--local", required=True, help="naive local time, e.g. 1990-05-15T10:30")
    ap.add_argument("--lat", type=float, required=True)
    ap.add_argument("--lon", type=float, required=True, help="east positive")
    ap.add_argument("--zone", default="Asia/Kolkata")
    ap.add_argument("--asof", default=None, help="date for Dasha and Gochara, default today UTC")
    ap.add_argument("--name", default=None, help="validate name syllable against Moon pada")
    ap.add_argument("--rashi", default=None, help="expected Moon sign (e.g. Makara) to validate")
    ap.add_argument("--scan-minutes", type=int, default=45)
    ap.add_argument("--node", default="MEAN", choices=["MEAN", "TRUE"])
    a = ap.parse_args(argv)

    eph = SkyfieldEphemeris()
    cfg = EphemerisConfig(node=a.node)
    inp = BirthInput(datetime.fromisoformat(a.local), a.lat, a.lon, a.zone)
    k = compute_kundali(inp, eph, cfg)
    m = k.manifest
    print(
        f"UTC {m['time']['utc']}  JD(UT) {m['time']['jd_ut']}  deltaT {m['time']['delta_t_seconds']} s"
    )
    print(
        f"ayanamsa {m['config']['ayanamsa']} = {m['config']['ayanamsa_value']}  node {m['config']['node']}"
    )
    print(f"fingerprint {m['fingerprint']}\n")
    print(
        f"Lagna {k.lagna['sign_name']} {k.lagna['degree']}  nakshatra {k.lagna['nakshatra']} pada {k.lagna['pada']}"
    )
    print("Planet  Sign        Degree     Nakshatra (pada)        Flags")
    for p in k.planets:
        flags = [
            f
            for f, on in (
                ("R", p["retrograde"]),
                ("Combust", p["combust"]),
                ("Vargottama", p["vargottama"]),
            )
            if on
        ] + ([p["dignity"]] if p["dignity"] else [])
        print(
            f"{p['id']:<7} {p['sign_name']:<11} {p['degree']:<10} {p['nakshatra_name']} ({p['pada']})".ljust(
                58
            )
            + " ".join(flags)
        )
    print("\nHouses (D1 / Chandra / D9): house: rashi planets")
    for h in range(12):
        row = []
        for name in ("D1", "CHANDRA", "D9"):
            cell = k.charts[name].cells[h]
            row.append(f"{cell.rashi:>2} {','.join(cell.planets) or '-'}".ljust(16))
        print(f"H{h + 1:<3}", " | ".join(row))
    moon = next(p for p in k.planets if p["id"] == "MO")
    print("\nBhava Chalit (planets whose bhava differs from whole-sign house):")
    shifted = [p for p in k.planets if p["house_whole"] != p["house_chalit"]]
    for p in shifted:
        print(f"  {p['id']}: whole-sign H{p['house_whole']} -> chalit H{p['house_chalit']}")
    if not shifted:
        print("  none")
    pc = k.panchang
    print("\nPanchang (UTC):")
    vara = pc["vara"]
    print(f"  Vara      {vara.get('name', {}).get('en', vara)}")
    for key in ("tithi", "nakshatra", "yoga", "karana"):
        e = pc[key]
        extra = f" ({e['paksha']})" if key == "tithi" else ""
        print(
            f"  {key.title():<9} {e['number']:>2} {e['name']['en']}{extra}  {e['start_utc']} -> {e['end_utc']}"
        )
    av = k.avakhada
    print("\nAvakhada: " + ", ".join(f"{key} {v['en']}" for key, v in av.items()))
    print(f"\nNaam-akshar for Moon pada: {k.naam_akshar['en']} / {k.naam_akshar['hi']}")
    if a.name:
        ok = name_matches(a.name, moon["nakshatra"], moon["pada"])
        print(f"VALIDATE name starts with syllable: {'PASS' if ok else 'FAIL'}")
    if a.rashi:
        ok = moon["sign_name"].lower() == a.rashi.lower()
        print(
            f"VALIDATE Moon sign {a.rashi}: {'PASS' if ok else 'FAIL'} (computed {moon['sign_name']})"
        )

    d = k.dasha
    print(
        f"\nVimshottari: birth lord {d.birth_lord}, balance {float(d.balance_years):.4f} yr (year = {m['config']['dasha_year_days']} d)"
    )
    for md in d.maha[:6]:
        print(
            f"  {md.lords[0]:<3} {to_datetime(k.birth_utc, md.start).date()} -> {to_datetime(k.birth_utc, md.end).date()}"
        )
    asof = datetime.fromisoformat(a.asof).replace(tzinfo=UTC) if a.asof else datetime.now(UTC)
    path = running_at(d, Fraction((asof - k.birth_utc).total_seconds()))
    print(f"Running on {asof.date()}:")
    for per in path:
        print(
            f"  L{per.level} {'-'.join(per.lords)}  {to_datetime(k.birth_utc, per.start).date()} -> {to_datetime(k.birth_utc, per.end).date()}"
        )

    lag, moon_sign = k.lagna["sign"], moon["sign"]
    print(f"\nGochara on {asof.date()}")
    sat_sign = 0
    for b in eph.positions(float(julian_day_ut(asof)), cfg):
        s = classify(b.longitude).sign
        if b.body == "SA":
            sat_sign = s
        r = "R" if b.speed < 0 and b.body not in ("SU", "MO") else " "
        print(
            f"  {b.body} {SIGNS[s - 1][0]:<10} {format_dms(classify(b.longitude).deg_in_sign)} {r}  from Lagna H{gochara_house(s, lag)}  from Moon H{gochara_house(s, moon_sign)}"
        )
    print(f"  Saturn phase from Moon: {saturn_phase(sat_sign, moon_sign) or 'none'}")

    changes, samples = scan(inp, eph, cfg, a.scan_minutes)
    print(f"\nSensitivity (1-minute sampling, +/-{a.scan_minutes} min around given time):")
    for ch in changes:
        print(f"  {ch['offset_min']:+d} min: {ch['key']} {ch['from']} -> {ch['to']}")
    if a.name:
        ok_offsets = [
            off for off, snap in samples if name_matches(a.name, 0 + _nak(snap), snap["moon_pada"])
        ]
        if ok_offsets:
            print(
                f"  Name syllable consistent for offsets {min(ok_offsets):+d}..{max(ok_offsets):+d} min"
            )


def _nak(snap: dict[str, object]) -> int:
    from parashar.contracts.zodiac import NAKSHATRAS

    names = [n[0] for n in NAKSHATRAS]
    return names.index(str(snap["moon_nakshatra"])) + 1


if __name__ == "__main__":
    main()
