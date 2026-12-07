"""FastAPI delivery layer (NFR-604). Thin: validate, call astrocore, serialize. No astrology here."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import Response
from pydantic import BaseModel, Field, field_validator

from parashar.api.render import render_svg
from parashar.astrocore.kundali import (
    BirthInput,
    Kundali,
    compute_kundali,
    dasha_rows,
)
from parashar.astrocore.naamakshar import name_matches
from parashar.astrocore.sensitivity import analyze_uncertainty
from parashar.contracts.ports import EphemerisConfig, EphemerisPort
from parashar.timeephem.ephemeris import (
    EphemerisRangeError,
    SkyfieldEphemeris,
    UnsupportedAyanamsa,
)
from parashar.timeephem.geocoding import search_places
from parashar.timeephem.timeconv import (
    AmbiguousLocalTime,
    NonexistentLocalTime,
    TimeInputError,
)


class BirthRequest(BaseModel):
    local: datetime = Field(description="Naive local civil time, ISO 8601")
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180, description="East positive")
    zone: str | None = None
    fold: Literal["first", "second"] | None = None
    manual_offset_seconds: int | None = Field(default=None, ge=-50400, le=50400)
    use_lmt: bool = False
    year_length: Literal["365.25", "365.2425", "360"] = "365.25"
    bhava_system: Literal["SRIPATI", "EQUAL", "PLACIDUS"] = "SRIPATI"
    ayanamsa: str = "LAHIRI"
    node: Literal["MEAN", "TRUE"] = "MEAN"
    name: str | None = Field(
        default=None, max_length=100, description="Validation only; never stored"
    )

    @field_validator("local")
    @classmethod
    def _naive(cls, v: datetime) -> datetime:
        if v.tzinfo is not None:
            raise ValueError("local must be naive (no UTC offset); use zone or manual offset")
        return v


def _chart_json(k: Kundali) -> dict[str, Any]:
    return {
        name: [{"house": c.house, "rashi": c.rashi, "planets": list(c.planets)} for c in ch.cells]
        for name, ch in k.charts.items()
    }


def create_app(eph: EphemerisPort | None = None) -> FastAPI:
    app = FastAPI(title="Parashar Chakshu", version="0.1.0")
    holder: dict[str, EphemerisPort] = {}

    def engine() -> EphemerisPort:
        if eph is not None:
            return eph
        if "e" not in holder:
            holder["e"] = SkyfieldEphemeris()
        return holder["e"]

    def run(req: BirthRequest) -> Kundali:
        inp = BirthInput(
            local=req.local,
            latitude=req.latitude,
            longitude=req.longitude,
            zone=req.zone,
            fold=req.fold,
            manual_offset_seconds=req.manual_offset_seconds,
            use_lmt=req.use_lmt,
            year_length=req.year_length,
            bhava_system=req.bhava_system,
        )
        cfg = EphemerisConfig(ayanamsa=req.ayanamsa, node=req.node)
        try:
            return compute_kundali(inp, engine(), cfg)
        except AmbiguousLocalTime as e:
            raise HTTPException(
                422,
                {
                    "code": e.code,
                    "first_utc": e.first.isoformat(),
                    "second_utc": e.second.isoformat(),
                },
            ) from e
        except NonexistentLocalTime as e:
            raise HTTPException(
                422,
                {
                    "code": e.code,
                    "nearest_before_utc": e.before.isoformat(),
                    "nearest_after_utc": e.after.isoformat(),
                },
            ) from e
        except TimeInputError as e:
            raise HTTPException(422, {"code": e.code, "message": str(e)}) from e
        except EphemerisRangeError as e:
            raise HTTPException(422, {"code": e.code, "message": str(e)}) from e
        except UnsupportedAyanamsa as e:
            raise HTTPException(422, {"code": e.code, "message": str(e)}) from e
        except ValueError as e:
            raise HTTPException(422, {"code": "INPUT_INVALID", "message": str(e)}) from e

    @app.post("/v1/kundali")
    def kundali(req: BirthRequest) -> dict[str, Any]:
        k = run(req)
        moon = next(p for p in k.planets if p["id"] == "MO")
        name_check = None
        if req.name:
            name_check = {
                "expected_syllable": k.naam_akshar,
                "matches": name_matches(req.name, moon["nakshatra"], moon["pada"]),
            }
        return {
            "naam_akshar": k.naam_akshar,
            "panchang": k.panchang,
            "avakhada": k.avakhada,
            "name_check": name_check,
            "manifest": k.manifest,
            "lagna": k.lagna,
            "planets": k.planets,
            "charts": _chart_json(k),
            "chalit_shifts": [
                {
                    "id": p["id"],
                    "house_whole": p["house_whole"],
                    "house_chalit": p["house_chalit"],
                }
                for p in k.planets
                if p["house_chalit"] != p["house_whole"]
            ],
            "dasha": {
                "birth_lord": k.dasha.birth_lord,
                "balance_years": f"{float(k.dasha.balance_years):.6f}",
                "periods": dasha_rows(k),
            },
        }

    @app.post("/v1/kundali/chart.svg")
    def chart_svg(
        req: BirthRequest,
        chart: Literal["D1", "CHANDRA", "D9", "CHALIT"] = "D1",
        lang: Literal["en", "hi"] = "en",
        devanagari_digits: bool = Query(default=False),
    ) -> Response:
        k = run(req)
        return Response(
            render_svg(k.charts[chart], lang, devanagari_digits), media_type="image/svg+xml"
        )

    @app.post("/v1/kundali/uncertainty")
    def uncertainty(
        req: BirthRequest,
        mode: Literal["EXACT", "APPROX", "UNKNOWN"] = "APPROX",
        window_minutes: int | None = Query(default=30, ge=1, le=720),
    ) -> dict[str, Any]:
        inp = BirthInput(
            local=req.local,
            latitude=req.latitude,
            longitude=req.longitude,
            zone=req.zone,
            fold=req.fold,
            manual_offset_seconds=req.manual_offset_seconds,
            use_lmt=req.use_lmt,
            year_length=req.year_length,
            bhava_system=req.bhava_system,
        )
        cfg = EphemerisConfig(ayanamsa=req.ayanamsa, node=req.node)
        try:
            return analyze_uncertainty(inp, engine(), cfg, mode=mode, window_minutes=window_minutes)
        except (
            AmbiguousLocalTime,
            NonexistentLocalTime,
            TimeInputError,
            EphemerisRangeError,
            UnsupportedAyanamsa,
            ValueError,
        ) as e:
            raise HTTPException(
                422, {"code": getattr(e, "code", "INPUT_INVALID"), "message": str(e)}
            ) from e

    @app.get("/v1/places")
    def places(
        q: str = Query(min_length=1, max_length=100), limit: int = Query(default=10, ge=1, le=50)
    ) -> list[dict[str, Any]]:
        return [
            {
                "name": p.name,
                "region": p.region,
                "country": p.country,
                "latitude": p.latitude,
                "longitude": p.longitude,
                "zone": p.zone,
            }
            for p in search_places(q, limit=limit)
        ]

    return app
