"""FastAPI delivery layer (NFR-604). Thin: validate, call astrocore/knowledge, serialize."""

from __future__ import annotations

import logging
import time
import uuid
from collections import defaultdict, deque
from collections.abc import Awaitable, Callable
from datetime import datetime
from typing import Any, Literal
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from fastapi import BackgroundTasks, FastAPI, HTTPException, Query, Request
from fastapi.responses import HTMLResponse, JSONResponse, Response
from pydantic import BaseModel, Field, field_validator

from parashar.api.pdf import render_kundali_pdf
from parashar.api.render import render_svg
from parashar.api.ui import UI_HTML
from parashar.astrocore.charts import build_varga
from parashar.astrocore.dasha import YEAR_DAYS_365_25, build_yogini_dasha
from parashar.astrocore.forecast import forecast_report
from parashar.astrocore.kundali import (
    BirthInput,
    Kundali,
    compute_kundali,
    dasha_rows,
)
from parashar.astrocore.naamakshar import name_matches
from parashar.astrocore.panchang import daily_muhurta, samvat_and_masa
from parashar.astrocore.sensitivity import analyze_uncertainty
from parashar.astrocore.strength import (
    GRAHAS_7,
    ashtakavarga,
    avasthas,
    functional_nature,
    panchadha_maitri,
    shadbala_summary,
)
from parashar.astrocore.yogas import detect_doshas, detect_yogas, jaimini_summary
from parashar.contracts.ports import EphemerisConfig, EphemerisPort
from parashar.knowledge.corpus import (
    DEFAULT_REGISTRY,
    SCHOOL_PRECEDENCE,
    facts_from_chart_data,
    load_corpus,
)
from parashar.knowledge.engine import evaluate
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
    julian_day_ut,
)

logger = logging.getLogger("parashar.api")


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


class ForecastRequest(BirthRequest):
    start_utc: datetime | None = None
    days: int = Field(default=365, ge=1, le=3660)
    include_aspects: bool = True


def _chart_json(k: Kundali) -> dict[str, Any]:
    return {
        name: [{"house": c.house, "rashi": c.rashi, "planets": list(c.planets)} for c in ch.cells]
        for name, ch in k.charts.items()
    }


def _serialize_kundali(k: Kundali, req_name: str | None = None) -> dict[str, Any]:
    moon = next(p for p in k.planets if p["id"] == "MO")
    name_check = None
    if req_name:
        name_check = {
            "expected_syllable": k.naam_akshar,
            "matches": name_matches(req_name, moon["nakshatra"], moon["pada"]),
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


def create_app(
    eph: EphemerisPort | None = None,
    rate_limit_rpm: int = 240,
) -> FastAPI:
    app = FastAPI(title="Parashar Chakshu", version="0.2.0")
    holder: dict[str, EphemerisPort] = {}
    kb_rules, kb_hash = load_corpus()
    jobs: dict[str, dict[str, Any]] = {}
    hits: dict[str, deque[float]] = defaultdict(deque)
    kundali_cache: dict[tuple[Any, ...], Kundali] = {}

    @app.middleware("http")
    async def _rate_limit_and_log(
        request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        # NFR-413: sliding-window rate limit per client IP
        if rate_limit_rpm > 0:
            client = request.client.host if request.client else "local"
            now = time.monotonic()
            q = hits[client]
            while q and now - q[0] > 60.0:
                q.popleft()
            if len(q) >= rate_limit_rpm:
                return JSONResponse(
                    status_code=429,
                    content={"detail": {"code": "RATE_LIMITED", "message": "Too many requests"}},
                )
            q.append(now)

        # NFR-406: PII-free request logging (no query strings, bodies, names, or coordinates)
        t0 = time.monotonic()
        resp = await call_next(request)
        ms = round((time.monotonic() - t0) * 1000.0, 2)
        logger.info("%s %s -> %d (%.2f ms)", request.method, request.url.path, resp.status_code, ms)
        return resp

    def engine() -> EphemerisPort:
        if eph is not None:
            return eph
        if "e" not in holder:
            holder["e"] = SkyfieldEphemeris()
        return holder["e"]

    def _to_birth_input(req: BirthRequest) -> BirthInput:
        return BirthInput(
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

    def run(req: BirthRequest) -> Kundali:
        inp = _to_birth_input(req)
        cfg = EphemerisConfig(ayanamsa=req.ayanamsa, node=req.node)
        cache_key = (
            inp.local.isoformat(),
            inp.latitude,
            inp.longitude,
            inp.zone,
            inp.fold,
            inp.manual_offset_seconds,
            inp.use_lmt,
            inp.year_length,
            inp.bhava_system,
            cfg.ayanamsa,
            cfg.node,
            cfg.ayanamsa_includes_nutation,
        )
        cached = kundali_cache.get(cache_key)
        if cached is not None:
            return cached
        try:
            res = compute_kundali(inp, engine(), cfg)
            if len(kundali_cache) >= 64:
                kundali_cache.pop(next(iter(kundali_cache)))
            kundali_cache[cache_key] = res
            return res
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

    @app.get("/", response_class=HTMLResponse)
    def ui() -> str:
        return UI_HTML

    @app.post("/v1/kundali")
    def kundali(req: BirthRequest) -> dict[str, Any]:
        return _serialize_kundali(run(req), req.name)

    @app.post("/v1/kundali/chart.svg")
    def chart_svg(
        req: BirthRequest,
        chart: Literal["D1", "CHANDRA", "D9", "CHALIT"] = "D1",
        lang: Literal["en", "hi"] = "hi",
        devanagari_digits: bool = Query(default=True),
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
        inp = _to_birth_input(req)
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

    @app.post("/v1/kundali/interpret")
    def interpret(req: BirthRequest) -> dict[str, Any]:
        k = run(req)
        asc_sign = int(k.lagna["sign"])
        psigns = {p["id"]: int(p["sign"]) for p in k.planets if p["id"] in GRAHAS_7}
        yogas = detect_yogas(k.planets, asc_sign)
        av_ak = ashtakavarga(asc_sign, psigns)
        facts = facts_from_chart_data(
            k.lagna, k.planets, k.dasha.birth_lord, yogas=yogas, sav=av_ak["sav"]
        )
        ev = evaluate(kb_rules, facts, DEFAULT_REGISTRY, school_precedence=SCHOOL_PRECEDENCE)
        return {
            "kb_release_hash": kb_hash,
            "school_precedence": list(SCHOOL_PRECEDENCE),
            "status": ev.status,
            "reason_codes": list(ev.reason_codes),
            "statements": [
                {
                    "rule_id": s.rule_id,
                    "tier": s.tier,
                    "language_class": s.language_class,
                    "facts": s.facts,
                    "text": s.text,
                    "flags": list(s.flags),
                }
                for s in ev.statements
            ],
        }

    @app.post("/v1/kundali/report.pdf")
    def report_pdf(
        req: BirthRequest,
        lang: Literal["en", "hi"] = "hi",
        devanagari_digits: bool | None = Query(default=None),
        display_zone: str = Query(default="Asia/Kolkata"),
    ) -> Response:
        try:
            ZoneInfo(display_zone)
        except ZoneInfoNotFoundError as exc:
            raise HTTPException(
                422, {"code": "TIME_ZONE_INVALID", "message": f"unknown zone: {display_zone}"}
            ) from exc
        k = run(req)
        data = _serialize_kundali(k, req.name)
        asc_sign = int(k.lagna["sign"])
        psigns = {p["id"]: int(p["sign"]) for p in k.planets if p["id"] in GRAHAS_7}
        yogas = detect_yogas(k.planets, asc_sign)
        av_ak = ashtakavarga(asc_sign, psigns)
        facts = facts_from_chart_data(
            k.lagna, k.planets, k.dasha.birth_lord, yogas=yogas, sav=av_ak["sav"]
        )
        ev = evaluate(kb_rules, facts, DEFAULT_REGISTRY, school_precedence=SCHOOL_PRECEDENCE)
        stmts = [{"rule_id": s.rule_id, "tier": s.tier, "text": s.text} for s in ev.statements]
        pdf_bytes = render_kundali_pdf(
            data,
            k.charts,
            stmts,
            lang=lang,
            display_zone=display_zone,
            devanagari_digits=devanagari_digits,
        )
        return Response(
            pdf_bytes,
            media_type="application/pdf",
            headers={"Content-Disposition": 'attachment; filename="kundali-report.pdf"'},
        )

    @app.post("/v1/kundali/analysis")
    def predictive_analysis(req: BirthRequest) -> dict[str, Any]:
        k = run(req)
        asc_lon = float(k.lagna["longitude"])
        asc_sign = int(k.lagna["sign"])
        plons = {p["id"]: float(p["longitude"]) for p in k.planets}
        psigns7 = {p["id"]: int(p["sign"]) for p in k.planets if p["id"] in GRAHAS_7}
        vargas = {
            f"D{d}": [
                {"house": c.house, "rashi": c.rashi, "planets": list(c.planets)}
                for c in build_varga(d, asc_lon, plons).cells
            ]
            for d in (2, 3, 4, 7, 10, 12, 24, 60)
        }
        av_map = {
            p["id"]: avasthas(int(p["sign"]), float(p["longitude"]) % 30.0, p["dignity"])
            for p in k.planets
            if p["id"] in GRAHAS_7
        }
        su_lon = plons["SU"]
        tithi_n = int(k.panchang["tithi"]["number"])
        return {
            "vargas": vargas,
            "ashtakavarga": ashtakavarga(asc_sign, psigns7),
            "panchadha_maitri": panchadha_maitri(psigns7),
            "functional_nature": functional_nature(asc_sign),
            "avasthas": av_map,
            "shadbala": shadbala_summary(k.planets, asc_sign),
            "yogas": detect_yogas(k.planets, asc_sign),
            "doshas": detect_doshas(k.planets, asc_sign),
            "jaimini": jaimini_summary(k.planets, asc_sign),
            "yogini_dasha": build_yogini_dasha(plons["MO"], k.birth_utc, YEAR_DAYS_365_25),
            "samvat_masa": samvat_and_masa(su_lon, tithi_n, req.local.year, req.local.month),
            "muhurta": daily_muhurta(
                k.panchang["vara"].get("sunrise_utc"),
                k.panchang.get("sunset_utc"),
                req.local.weekday(),
            ),
        }

    def _run_forecast(req: ForecastRequest) -> dict[str, Any]:
        k = run(req)
        cfg = EphemerisConfig(ayanamsa=req.ayanamsa, node=req.node)
        start = req.start_utc or k.birth_utc
        jd0 = float(julian_day_ut(start))
        jd1 = jd0 + req.days
        natal_lons = {p["id"]: float(p["longitude"]) for p in k.planets}
        moon = next(p for p in k.planets if p["id"] == "MO")
        return forecast_report(
            engine(),
            cfg,
            jd0,
            jd1,
            natal_lagna_sign=int(k.lagna["sign"]),
            natal_moon_sign=int(moon["sign"]),
            natal_lons=natal_lons,
            include_aspects=req.include_aspects,
        )

    @app.post("/v1/forecast")
    def forecast(req: ForecastRequest) -> dict[str, Any]:
        return _run_forecast(req)

    @app.post("/v1/forecast/jobs")
    def forecast_job_create(req: ForecastRequest, bg: BackgroundTasks) -> dict[str, str]:
        job_id = uuid.uuid4().hex
        jobs[job_id] = {"status": "PENDING", "result": None}

        def worker() -> None:
            try:
                jobs[job_id] = {"status": "DONE", "result": _run_forecast(req)}
            except Exception as exc:  # pragma: no cover
                jobs[job_id] = {"status": "FAILED", "error": str(exc)}

        bg.add_task(worker)
        return {"job_id": job_id, "status": "PENDING"}

    @app.get("/v1/forecast/jobs/{job_id}")
    def forecast_job_status(job_id: str) -> dict[str, Any]:
        if job_id not in jobs:
            raise HTTPException(404, {"code": "JOB_NOT_FOUND", "message": job_id})
        return {"job_id": job_id, **jobs[job_id]}

    @app.get("/v1/places")
    def places(
        q: str = Query(min_length=1, max_length=100),
        limit: int = Query(default=10, ge=1, le=50),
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
