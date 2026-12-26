"""Skyfield + JPL kernel adapter implementing EphemerisPort (decisions D-05, D-16).

Free route: Skyfield (MIT) and JPL planetary kernels. No AGPL dependency.
The kernel path is injectable; the dev/CI default is DE421 (about 1900-2053). Production should
point at DE440s (about 1849-2150) to cover the supported 1900-2100 range (spec FR-101).
Out-of-range requests raise.
"""

from __future__ import annotations

import math
import os
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import numpy as np
from skyfield import almanac, nutationlib
from skyfield.api import Loader, load_file, wgs84
from skyfield.jpllib import SpiceKernel

from parashar.contracts.ports import BodyPosition, EphemerisConfig

_SPEED_H = 0.01  # days, central difference half-step

# Ayanamsa table: (epoch JD, mean ayanamsa in degrees at epoch). Lahiri follows the Swiss
# Ephemeris definition (23.250182778 at 1956-09-22, minus nutation 0.004658035 to make it mean).
_AYANAMSAS: dict[str, tuple[float, float]] = {
    # Calibrated constant: +0.1304 arcsec reproduces Swiss Ephemeris 2.10.03 SIDM_LAHIRI to
    # within 0.0003 arcsec over 1900-2050 (tests/oracle). Replace with the ICRC definition once
    # the Astro SME confirms it (ADR D-01).
    "LAHIRI": (2435553.5, 23.250182778 - 0.004658035 + 0.1304 / 3600.0),
    # Swiss Ephemeris sweph.c ayanamsa[] definitions (mean ayanamsa at epoch JD):
    "RAMAN": (2415020.0, 21.01397222222222),
    "KRISHNAMURTI": (2415020.0, 22.36241666666667),
    "KP": (2415020.0, 22.36241666666667),
    "FAGAN_BRADLEY": (2433282.5, 24.04204444444444),
    # True Chitrapaksha: Spica (alpha Virginis) fixed at 180 deg sidereal at J2000.0
    "TRUE_CHITRAPAKSHA": (2451545.0, 23.845872),
    # Source 2 (HorExPro / KUNDLI-PRO) 15-mode parity (Swiss Ephemeris sweph.c & classical epochs):
    "NC_LAHIRI": (2435553.5, 23.250182778 - 0.004658035 + 0.1304 / 3600.0),
    "MOD_NCL": (2435553.5, 23.250182778),
    "BV_RAMAN": (2415020.0, 21.01397222222222),
    "YUKTESHWAR": (2415020.0, 21.18444444444444),
    "JN_BHASIN": (2415020.0, 21.34138888888889),
    "SEPHARIAL": (2415020.0, 21.95888888888889),
    "DEVA_DATTA": (2415020.0, 22.46055555555556),
    "CHANDRA_HARI": (2451545.0, 23.95027777777778),
    "VAKYA": (2435553.5, 23.23555555555556),
    "MANU": (2415020.0, 22.46055555555556),
    "NEWCOMBE": (2415020.0, 22.46666666666667),
    "AGENA": (2433282.5, 24.04204444444444),
    "SAYAN": (2451545.0, 0.0),
    "TROPICAL": (2451545.0, 0.0),
}

AYANAMSA_IDS: dict[str, str] = {
    "LAHIRI": "SKYFIELD_LAHIRI",
    "NC_LAHIRI": "SKYFIELD_LAHIRI",
    "MOD_NCL": "SKYFIELD_MOD_NCL",
    "RAMAN": "SKYFIELD_RAMAN",
    "BV_RAMAN": "SKYFIELD_RAMAN",
    "KRISHNAMURTI": "SKYFIELD_KRISHNAMURTI",
    "KP": "SKYFIELD_KRISHNAMURTI",
    "FAGAN_BRADLEY": "SKYFIELD_FAGAN_BRADLEY",
    "TRUE_CHITRAPAKSHA": "SKYFIELD_TRUE_CHITRAPAKSHA",
    "YUKTESHWAR": "SKYFIELD_YUKTESHWAR",
    "JN_BHASIN": "SKYFIELD_JN_BHASIN",
    "SEPHARIAL": "SKYFIELD_SEPHARIAL",
    "DEVA_DATTA": "SKYFIELD_DEVA_DATTA",
    "CHANDRA_HARI": "SKYFIELD_CHANDRA_HARI",
    "VAKYA": "SKYFIELD_VAKYA",
    "MANU": "SKYFIELD_MANU",
    "NEWCOMBE": "SKYFIELD_NEWCOMBE",
    "AGENA": "SKYFIELD_AGENA",
    "SAYAN": "TROPICAL_SAYAN",
    "TROPICAL": "TROPICAL_SAYAN",
}


class EphemerisMissing(RuntimeError):
    """Kernel file absent: refuse to start, never fall back silently (FR-311)."""


class EphemerisRangeError(ValueError):
    code = "EPHEMERIS_RANGE"


class UnsupportedAyanamsa(ValueError):
    code = "AYANAMSA_UNSUPPORTED"


KERNEL_ENV = "PARASHAR_EPHEMERIS_KERNEL"


def default_kernel_path() -> Path:
    """Kernel path from PARASHAR_EPHEMERIS_KERNEL, else the DE421 file bundled by skyfield-data."""
    configured = os.environ.get(KERNEL_ENV)
    if configured:
        return Path(configured)
    try:
        import skyfield_data
    except ImportError as exc:
        raise EphemerisMissing("no kernel path given and skyfield-data is not installed") from exc
    return Path(os.path.dirname(skyfield_data.__file__)) / "data" / "de421.bsp"


def _precession_arcsec(t_centuries: Any) -> Any:
    """General precession in longitude from J2000 (IAU 2006, Capitaine et al. 2003), arcseconds."""
    t = t_centuries
    return (
        5028.796195 * t
        + 1.1054348 * t**2
        + 0.00007964 * t**3
        - 0.000023857 * t**4
        - 0.0000000383 * t**5
    )


def mean_node_longitude(jd_tt: Any) -> Any:
    """Mean ascending node of the Moon, mean equinox of date, degrees (Meeus ch. 47)."""
    t = (jd_tt - 2451545.0) / 36525.0
    om = 125.0445479 - 1934.1362891 * t + 0.0020754 * t**2 + t**3 / 467441 - t**4 / 60616000
    return om % 360.0


class SkyfieldEphemeris:
    BODIES = ("SU", "MO", "ME", "VE", "MA", "JU", "SA")

    def __init__(self, kernel_path: str | os.PathLike[str] | None = None) -> None:
        path = Path(kernel_path) if kernel_path else default_kernel_path()
        if not path.is_file():
            raise EphemerisMissing(f"ephemeris kernel not found: {path}")
        self.kernel_path = path
        self._kernel: SpiceKernel = load_file(str(path))
        self._ts = Loader(str(path.parent), verbose=False).timescale()
        segs = self._kernel.spk.segments
        self.jd_min = max(s.start_jd for s in segs)
        self.jd_max = min(s.end_jd for s in segs)
        self._earth = self._kernel["earth"]
        names = {n for _, ns in self._kernel.names().items() for n in ns}

        def pick(planet: str) -> Any:
            return self._kernel[planet if planet.upper() in names else f"{planet} barycenter"]

        self._bodies = {
            "SU": self._kernel["sun"],
            "MO": self._kernel["moon"],
            "ME": pick("mercury"),
            "VE": pick("venus"),
            "MA": pick("mars"),
            "JU": pick("jupiter"),
            "SA": pick("saturn"),
        }

    # -- helpers -----------------------------------------------------------------------
    def _guard(self, jd_ut: float) -> None:
        if not (self.jd_min + 1 <= jd_ut <= self.jd_max - 1):
            raise EphemerisRangeError(
                f"JD {jd_ut} outside kernel coverage [{self.jd_min}, {self.jd_max}]"
            )

    def _time(self, jd_ut: float) -> Any:
        self._guard(jd_ut)
        return self._ts.ut1_jd(jd_ut)

    def delta_t(self, jd_ut: float) -> float:
        return float(self._ts.ut1_jd(jd_ut).delta_t)

    def delta_t_uncertainty(self, jd_ut: float) -> float:
        """Conservative deltaT uncertainty in seconds (FR-114, NFR-105). ASSUMED model.

        Basis: measured disagreement between two published deltaT models (docs/VALIDATION.md):
        up to 0.7 s in 1955-1970, below 0.05 s in 1980-2025, growing about 0.15 s per year after 2026.
        """
        year = 2000.0 + (jd_ut - 2451545.0) / 365.25
        if year < 1972.0:
            return 0.7
        if year <= 2026.0:
            return 0.1
        return 0.1 + 0.15 * (year - 2026.0)

    def ayanamsa_value(self, jd_ut: float, config: EphemerisConfig) -> float:
        """Ayanamsa in degrees as subtracted from true-of-date tropical longitude."""
        if config.ayanamsa not in _AYANAMSAS:
            raise UnsupportedAyanamsa(config.ayanamsa)
        t = self._time(jd_ut)
        return self._ayanamsa_at(t, config)

    def _ayanamsa_at(self, t: Any, config: EphemerisConfig, nutation: bool | None = None) -> float:
        if config.ayanamsa not in _AYANAMSAS:
            raise UnsupportedAyanamsa(config.ayanamsa)
        if config.ayanamsa in ("SAYAN", "TROPICAL"):
            return 0.0
        t0, a0 = _AYANAMSAS[config.ayanamsa]
        cent = (float(t.tt) - 2451545.0) / 36525.0
        cent0 = (t0 - 2451545.0) / 36525.0
        mean = a0 + (_precession_arcsec(cent) - _precession_arcsec(cent0)) / 3600.0
        use_nut = config.ayanamsa_includes_nutation if nutation is None else nutation
        if use_nut:
            dpsi = float(nutationlib.iau2000b_radians(t)[0])
            mean += math.degrees(dpsi)
        return float(mean)

    def _tropical_lon(self, body: Any, t: Any) -> Any:
        app = self._earth.at(t).observe(body).apparent()
        return app.ecliptic_latlon(epoch="date")

    def _ayanamsa_vec(self, t: Any, config: EphemerisConfig, nutation: bool | None = None) -> Any:
        if config.ayanamsa not in _AYANAMSAS:
            raise UnsupportedAyanamsa(config.ayanamsa)
        if config.ayanamsa in ("SAYAN", "TROPICAL"):
            return np.zeros_like(np.asarray(t.tt, dtype=float))
        t0, a0 = _AYANAMSAS[config.ayanamsa]
        cent = (np.asarray(t.tt) - 2451545.0) / 36525.0
        cent0 = (t0 - 2451545.0) / 36525.0
        mean: Any = a0 + (_precession_arcsec(cent) - _precession_arcsec(cent0)) / 3600.0
        use_nut = config.ayanamsa_includes_nutation if nutation is None else nutation
        if use_nut:
            mean = mean + np.degrees(np.asarray(nutationlib.iau2000b_radians(t)[0]))
        return mean

    def longitudes(
        self, jd_ut: Sequence[float], config: EphemerisConfig, bodies: Sequence[str]
    ) -> dict[str, list[float]]:
        """Vectorised sidereal longitudes for scanning (FR-511). One timescale call per request."""
        arr = np.asarray(jd_ut, dtype=float)
        self._guard(float(arr.min()))
        self._guard(float(arr.max()))
        t = self._ts.ut1_jd(arr)
        ay = self._ayanamsa_vec(t, config)
        out: dict[str, list[float]] = {}
        for b in bodies:
            if b in self._bodies:
                lon = np.asarray(self._tropical_lon(self._bodies[b], t)[1].degrees)
                out[b] = ((lon - ay) % 360.0).tolist()
            elif b in ("RA", "KE"):
                if config.node == "MEAN":
                    ay_mean = self._ayanamsa_vec(
                        t, config, nutation=False
                    )  # mean node is in the mean frame
                    rahu = (np.asarray(mean_node_longitude(np.asarray(t.tt))) - ay_mean) % 360.0
                elif config.node == "TRUE":
                    rahu = np.array(
                        [
                            (self._osculating_node(float(j)) - a) % 360.0
                            for j, a in zip(arr, ay, strict=True)
                        ]
                    )
                else:
                    raise ValueError(f"node must be MEAN or TRUE, got {config.node!r}")
                out[b] = (rahu if b == "RA" else (rahu + 180.0) % 360.0).tolist()
            else:
                raise ValueError(f"unknown body {b!r}")
        return out

    # -- port --------------------------------------------------------------------------
    def eclipse_exclusions(self, jd_ut: float) -> dict[str, bool]:
        """Exclude impossible alignments, withholding near-contact cases.

        Bound both apparent radii plus the full terrestrial parallax at each
        distance. The same bound excludes any overlap with Earth's penumbra
        at opposition. Never infer a visible eclipse from longitude alone.
        """
        observer = self._earth.at(self._ts.ut1_jd(jd_ut))
        sun, moon = (observer.observe(self._bodies[p]).apparent() for p in ("SU", "MO"))
        separation = float(sun.separation_from(moon).radians)
        # Outward-rounded upper bounds in km, including the observer radius.
        limit = math.asin((696000 + 6400) / float(sun.distance().km)) + math.asin(
            (1740 + 6400) / float(moon.distance().km)
        )
        result = {}
        if separation > limit:
            result["event.during_solar_eclipse"] = False
        if math.pi - separation > limit:
            result["event.during_lunar_eclipse"] = False
        return result

    def positions(self, jd_ut: float, config: EphemerisConfig) -> list[BodyPosition]:
        self._guard(jd_ut - _SPEED_H)
        self._guard(jd_ut + _SPEED_H)
        ts = self._ts
        t3 = ts.ut1_jd([jd_ut - _SPEED_H, jd_ut, jd_ut + _SPEED_H])
        ay = [
            self._ayanamsa_at(ts.ut1_jd(j), config)
            for j in (jd_ut - _SPEED_H, jd_ut, jd_ut + _SPEED_H)
        ]
        out: list[BodyPosition] = []
        for pid in self.BODIES:
            lon = self._tropical_lon(self._bodies[pid], t3)[1].degrees
            sid = [(float(lon[i]) - ay[i]) % 360.0 for i in range(3)]
            out.append(BodyPosition(pid, sid[1], _speed(sid)))
        rahu = self._rahu(jd_ut, config, ay)
        out.append(rahu)
        ketu_lon = (rahu.longitude + 180.0) % 360.0
        out.append(BodyPosition("KE", ketu_lon, rahu.speed))  # FR-307
        return out

    def _rahu(self, jd_ut: float, config: EphemerisConfig, ay: list[float]) -> BodyPosition:
        if config.node == "MEAN":
            vals = []
            for j in (jd_ut - _SPEED_H, jd_ut, jd_ut + _SPEED_H):
                tj = self._ts.ut1_jd(j)
                a = self._ayanamsa_at(tj, config, nutation=False)  # mean node: mean frame
                vals.append((mean_node_longitude(float(tj.tt)) - a) % 360.0)
            return BodyPosition("RA", vals[1], _speed(vals))
        if config.node == "TRUE":
            vals = [
                (self._osculating_node(j) - a) % 360.0
                for j, a in zip((jd_ut - _SPEED_H, jd_ut, jd_ut + _SPEED_H), ay, strict=True)
            ]
            return BodyPosition("RA", vals[1], _speed(vals))
        raise ValueError(f"node must be MEAN or TRUE, got {config.node!r}")

    def _osculating_node(self, jd_ut: float) -> float:
        """Osculating ascending node of the Moon's geocentric orbit (ecliptic of date)."""
        d = 0.01
        t_mid = self._ts.ut1_jd(jd_ut)
        vecs = []
        for j in (jd_ut - d, jd_ut + d):
            t = self._ts.ut1_jd(j)
            lat, lon, dist = (
                self._earth.at(t).observe(self._bodies["MO"]).ecliptic_latlon(epoch=t_mid)
            )
            la, lo = lat.radians, lon.radians
            vecs.append(
                (
                    dist.au * math.cos(la) * math.cos(lo),
                    dist.au * math.cos(la) * math.sin(lo),
                    dist.au * math.sin(la),
                )
            )
        (x0, y0, z0), (x1, y1, z1) = vecs
        pos = ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
        vel = ((x1 - x0) / (2 * d), (y1 - y0) / (2 * d), (z1 - z0) / (2 * d))
        hx = pos[1] * vel[2] - pos[2] * vel[1]
        hy = pos[2] * vel[0] - pos[0] * vel[2]
        return math.degrees(math.atan2(hx, -hy)) % 360.0

    def ascendant(
        self, jd_ut: float, lat: float, lon_east: float, config: EphemerisConfig
    ) -> float:
        t = self._time(jd_ut)
        ramc = math.radians((float(t.gast) * 15.0 + lon_east) % 360.0)
        dpsi_deps = nutationlib.iau2000b_radians(t)
        eps = math.radians(float(nutationlib.mean_obliquity(t.tdb)) / 3600.0) + float(dpsi_deps[1])
        phi = math.radians(lat)
        lam_rad = math.atan2(
            math.cos(ramc), -(math.sin(ramc) * math.cos(eps) + math.tan(phi) * math.sin(eps))
        )
        # Ensure eastern horizon intersection (dot product with East vector (-sin(ramc), cos(ramc), 0) > 0),
        # fixing the 180-deg flip at polar latitudes (review finding A-1).
        east_dot = -math.sin(ramc) * math.cos(lam_rad) + math.cos(ramc) * math.sin(
            lam_rad
        ) * math.cos(eps)
        if east_dot < 0.0:
            lam_rad += math.pi
        lam = math.degrees(lam_rad) % 360.0
        return (lam - self._ayanamsa_at(t, config)) % 360.0

    def midheaven(self, jd_ut: float, lon_east: float, config: EphemerisConfig) -> float:
        """Sidereal Medium Coeli (MC) longitude in degrees."""
        t = self._time(jd_ut)
        ramc = math.radians((float(t.gast) * 15.0 + lon_east) % 360.0)
        dpsi_deps = nutationlib.iau2000b_radians(t)
        eps = math.radians(float(nutationlib.mean_obliquity(t.tdb)) / 3600.0) + float(dpsi_deps[1])
        lam = math.degrees(math.atan2(math.sin(ramc), math.cos(ramc) * math.cos(eps)))
        return (lam - self._ayanamsa_at(t, config)) % 360.0

    def sun_rise_set(
        self, jd_start: float, jd_end: float, lat: float, lon_east: float
    ) -> list[tuple[float, str]]:
        """Sunrise and sunset instants (JD UT) in a window; standard refraction, upper limb."""
        self._guard(jd_start)
        self._guard(jd_end)
        topos = wgs84.latlon(lat, lon_east)
        f = almanac.sunrise_sunset(self._kernel, topos)
        times, events = almanac.find_discrete(self._ts.ut1_jd(jd_start), self._ts.ut1_jd(jd_end), f)
        return [
            (float(t.ut1), "rise" if int(e) == 1 else "set")
            for t, e in zip(times, events, strict=True)
        ]


def _speed(sid: list[float]) -> float:
    """Signed central-difference speed in deg/day with wrap handling."""
    diff = (sid[2] - sid[0] + 180.0) % 360.0 - 180.0
    return diff / (2 * _SPEED_H)
