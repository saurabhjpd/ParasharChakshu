"""FastAPI delivery layer (NFR-604). Thin: validate, call astrocore, serialize. No astrology here."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import Response
from pydantic import BaseModel, Field, field_validator

from parashar.api.render import render_svg
from parashar.astrocore.forecast_service import MAX_SYNC_DAYS, WindowTooLong, compute_forecast
from parashar.astrocore.kundali import (
    BirthInput,
    Kundali,
    compute_kundali,
    dasha_rows,
)
from parashar.astrocore.naamakshar import name_matches
from parashar.contracts.ports import EphemerisConfig, EphemerisPort
from parashar.timeephem.ephemeris import (
    EphemerisRangeError,
    SkyfieldEphemeris,
    UnsupportedAyanamsa,
)
from parashar.timeephem.timeconv import (
    AmbiguousLocalTime,
    NonexistentLocalTime,
    TimeInputError,
)


class ForecastRequest(BaseModel):
    birth: BirthRequest
    start: datetime = Field(description="Window start, UTC, ISO 8601")
    days: int = Field(default=365, ge=1, le=MAX_SYNC_DAYS)


class BirthRequest(BaseModel):
    local: datetime = Field(description="Naive local civil time, ISO 8601")
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180, description="East positive")
    zone: str | None = None
    fold: Literal["first", "second"] | None = None
    manual_offset_seconds: int | None = Field(default=None, ge=-50400, le=50400)
    use_lmt: bool = False
    year_length: Literal["365.25", "365.2425", "360"] = "365.25"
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
            "dasha": {
                "birth_lord": k.dasha.birth_lord,
                "balance_years": f"{float(k.dasha.balance_years):.6f}",
                "periods": dasha_rows(k),
            },
        }

    @app.post("/v1/forecast")
    def forecast(req: ForecastRequest) -> dict[str, Any]:
        from datetime import UTC

        from parashar.timeephem.timeconv import julian_day_ut

        k = run(req.birth)
        b = req.birth
        inp = BirthInput(
            local=b.local,
            latitude=b.latitude,
            longitude=b.longitude,
            zone=b.zone,
            fold=b.fold,
            manual_offset_seconds=b.manual_offset_seconds,
            use_lmt=b.use_lmt,
            year_length=b.year_length,
        )
        start = req.start if req.start.tzinfo else req.start.replace(tzinfo=UTC)
        jd0 = float(julian_day_ut(start.astimezone(UTC)))
        try:
            return compute_forecast(
                inp,
                k,
                engine(),
                EphemerisConfig(ayanamsa=b.ayanamsa, node=b.node),
                jd0,
                jd0 + req.days,
            )
        except (WindowTooLong, EphemerisRangeError) as e:
            raise HTTPException(422, {"code": e.code, "message": str(e)}) from e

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

    return app
