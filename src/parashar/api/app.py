"""FastAPI delivery layer (NFR-604). Thin: validate, call astrocore/knowledge, serialize."""

from __future__ import annotations

import csv
import io
import json
import logging
import time
import uuid
from collections import defaultdict, deque
from collections.abc import Awaitable, Callable
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any, Literal
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from fastapi import (
    APIRouter,
    BackgroundTasks,
    Depends,
    FastAPI,
    Header,
    HTTPException,
    Query,
    Request,
)
from fastapi.responses import HTMLResponse, JSONResponse, Response
from pydantic import BaseModel, Field, field_validator

from parashar.api.accounts import Accounts
from parashar.api.library import LibraryStore
from parashar.api.pdf import render_kundali_pdf
from parashar.api.render import (
    render_east_indian_svg,
    render_south_indian_svg,
    render_sudarshan_chakra_svg,
    render_svg,
)
from parashar.api.ui import UI_HTML
from parashar.astrocore.annual_timing import PredictionDateError
from parashar.astrocore.chakras import (
    ghata_chakra,
    kota_chakra,
    pancha_pakshi,
    tithi_pravesh_jd,
)
from parashar.astrocore.charts import build_varga
from parashar.astrocore.complementary import (
    bnn_planetary_chains,
    evaluate_numerology,
    evaluate_vastu,
    lal_kitab_summary,
)
from parashar.astrocore.cross_system import evaluate_cross_system
from parashar.astrocore.dasha import (
    YEAR_DAYS_365_25,
    ashtottari_applicability,
    build_ashtottari_dasha,
    build_kalachakra_dasha,
    build_tribhagi_dasha,
    build_yogini_dasha,
)
from parashar.astrocore.decision import build_decision_brief, classify_question
from parashar.astrocore.evidence_graph import (
    build_integrated_evidence_graph,
    build_prediction_audit,
)
from parashar.astrocore.forecast import forecast_report, scan_events
from parashar.astrocore.gochara import compute_sadesati_windows
from parashar.astrocore.jaimini import (
    argala_analysis,
    arudha_padas_mode,
    ashta_karakas,
    chara_dasha,
    compute_17_upagrahas,
    devata_and_chhayagraha,
    extended_special_lagnas,
    narayana_dasha,
    rashi_drishti,
    shoola_dasha,
    special_lagnas,
    sthira_dasha,
)
from parashar.astrocore.kp import kp_horary_ascendant, kp_ruling_planets, kp_table
from parashar.astrocore.kundali import (
    BirthInput,
    Kundali,
    compute_kundali,
    dasha_rows,
)
from parashar.astrocore.matching import ashta_koota, dasha_koota
from parashar.astrocore.muhurta import (
    full_muhurta,
    list_muhurta_events,
    samskara_muhurta_scan,
    score_muhurta_event,
    vrat_calendar,
)
from parashar.astrocore.naamakshar import name_matches
from parashar.astrocore.panchang import daily_muhurta, samvat_and_masa, vara_weekday_mon0
from parashar.astrocore.prasna import evaluate_prasna
from parashar.astrocore.predictor import compute_10yr_outlook, predict_comprehensive
from parashar.astrocore.safety import detect_distress, safety_brief
from parashar.astrocore.sensitivity import STABILITY_KEYS, analyze_uncertainty, calculate_stability
from parashar.astrocore.source2_tables import AYANAMSA_MODES
from parashar.astrocore.strength import (
    GRAHAS_7,
    ashtakavarga,
    avasthas,
    compute_avasthas,
    functional_nature,
    kakshya_for,
    panchadha_maitri,
    shadbala_summary,
    shodhana_and_pinda,
)
from parashar.astrocore.sukshma import (
    balarishta_check,
    nakshatra_metadata,
    sarvatobhadra_vedha,
    sensitive_points,
    upagrahas,
)
from parashar.astrocore.synastry import build_muhurta_decision, build_synastry_brief
from parashar.astrocore.synthesis import (
    karma_synthesis,
    rectify_birth_time,
    spiritual_upaya,
    synastry_overlay,
)
from parashar.astrocore.varshaphal import (
    compute_varshaphal,
    evaluate_tajika_varshaphal,
    prashna_sphutas,
)
from parashar.astrocore.yearly_narrative import enrich_yearly_outlook_with_narratives
from parashar.astrocore.yogas import detect_doshas, detect_yogas, jaimini_summary
from parashar.contracts.ports import EphemerisConfig, EphemerisPort
from parashar.contracts.zodiac import DASHA_ORDER
from parashar.decision_intelligence import (
    ConversationManager,
    classify_intent,
    investigate_question,
)
from parashar.decision_intelligence.dasha_phala import dasha_reading
from parashar.decision_intelligence.event_judgement import (
    assess_events,
    intersection_windows,
    timing_contacts,
)
from parashar.decision_intelligence.historical_validation_v28 import compute_v28_research_metrics
from parashar.decision_intelligence.matrix import build_predictive_matrix, matrix_to_csv
from parashar.decision_intelligence.monthly_engine import generate_rule_driven_monthly
from parashar.decision_intelligence.pipeline_v20 import run_unified_predictive_pipeline
from parashar.decision_intelligence.response_builder import (
    format_response_mode,
    retrieve_classical_citations,
)
from parashar.decision_intelligence.unified_experience_v27 import (
    build_daily_reading_v27,
    build_lifetime_overview_v27,
    build_unified_annual_v27,
)
from parashar.knowledge.bphs_dasha_loader import register_summary, resolve_dasha_lagna_scenario
from parashar.knowledge.bphs_gate import audit_tier_a_rules, compute_bphs_coverage
from parashar.knowledge.compiler import load_compiled_kb
from parashar.knowledge.corpus import (
    DEFAULT_REGISTRY,
    SCHOOL_PRECEDENCE,
    evaluate_patrika_profile,
    evaluate_ranked_knowledge_bank,
    evaluate_scoring_eligible_rules,
    evaluate_synthesis_rules,
    facts_from_chart_data,
    load_corpus,
)
from parashar.knowledge.dasha_phala import BPHS_EDITION, iter_dasha_lagna_matrix
from parashar.knowledge.dasha_phala import coverage as dasha_coverage
from parashar.knowledge.engine import evaluate
from parashar.knowledge.judgement import JUDGEMENT_FRAMEWORKS, resolve_contradictions
from parashar.knowledge.specialist_engine import (
    check_excluded_domain,
    evaluate_connective_for_chart,
    event_reference_sources,
    load_connective_rules,
    load_specialist_bank,
    validate_connective_graph,
)
from parashar.services.auth import AuthError, resolve_actor
from parashar.services.platform import (
    AccessDeniedError,
    PlatformService,
    ShareExpiredOrRevokedError,
)
from parashar.services.research_lab import ResearchLabStore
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
    dasha_balance_mode: Literal["ANGULAR", "BHAYAT_BHABHOG"] = "ANGULAR"
    ayanamsa: str = "LAHIRI"
    node: Literal["MEAN", "TRUE"] = "MEAN"
    name: str | None = Field(
        default=None, max_length=100, description="Validation only; never stored"
    )
    place_name: str | None = Field(default=None, max_length=120)
    father_name: str | None = Field(default=None, max_length=100)
    mother_name: str | None = Field(default=None, max_length=100)
    gotra: str | None = Field(default=None, max_length=80)
    gender: Literal["M", "F", "O"] = "O"

    @field_validator("local")
    @classmethod
    def _naive(cls, v: datetime) -> datetime:
        if v.tzinfo is not None:
            raise ValueError("local must be naive (no UTC offset); use zone or manual offset")
        return v


class AskRequest(BirthRequest):
    question: str = Field(min_length=2, max_length=500)
    domain: str | None = None
    birth_time_interval_minutes: int = Field(default=0, ge=0, le=120)
    mode: Literal["simple", "detailed", "scholar"] = "detailed"
    lang: Literal["en", "hi"] = "en"


class ChatRequest(BaseModel):
    session_id: str | None = None
    kundali_id: str | None = None
    birth: BirthRequest | None = None
    message: str = Field(min_length=2, max_length=500)
    mode: Literal["simple", "detailed", "scholar"] = "simple"
    lang: Literal["en", "hi"] = "en"
    birth_time_interval_minutes: int = Field(default=0, ge=0, le=120)


class ForecastRequest(BirthRequest):
    start_utc: datetime | None = None

    @field_validator("start_utc")
    @classmethod
    def normalize_start(cls, value: datetime | None) -> datetime | None:
        if value is None:
            return None
        return value.replace(tzinfo=UTC) if value.tzinfo is None else value.astimezone(UTC)

    days: int = Field(default=365, ge=1, le=3660)
    include_aspects: bool = True


class MatchRequest(BaseModel):
    bride: BirthRequest
    groom: BirthRequest


class BtrRequest(BirthRequest):
    window_minutes: int = Field(default=30, ge=5, le=180)
    events: list[dict[str, str]] = Field(default_factory=list)


class SynastryRequest(BaseModel):
    chart_a: BirthRequest
    chart_b: BirthRequest


class MuhurtaDecisionRequest(BirthRequest):
    target_date: str = Field(min_length=8, max_length=32)
    activity: str = Field(default="general", max_length=32)


class SaveKundaliRequest(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    birth: BirthRequest
    calc_config: dict[str, Any] = Field(default_factory=dict)
    mobile: str = Field(default="", max_length=32)
    tags: list[str] = Field(default_factory=lambda: ["Personal"])
    favourite: bool = False
    notes: str = Field(default="", max_length=2000)


class UpdateKundaliRequest(BaseModel):
    name: str | None = None
    mobile: str | None = None
    birth: BirthRequest | None = None
    calc_config: dict[str, Any] | None = None
    tags: list[str] | None = None
    favourite: bool | None = None
    archived: bool | None = None
    notes: str | None = None


class CompareKundaliRequest(BaseModel):
    kundali_id_a: str
    kundali_id_b: str


class CreateReportRequest(BaseModel):
    kundali_id: str
    title: str = Field(default="Comprehensive Vedic Birth Horoscope", max_length=160)
    report_type: str = Field(default="Complete Birth Horoscope", max_length=80)
    language: Literal["en", "hi"] = "hi"
    created_by: dict[str, Any] = Field(
        default_factory=lambda: {"name": "Astrologer", "designation": "Jyotish Consultant"}
    )
    reviewed_by: dict[str, Any] = Field(default_factory=dict)
    organization: dict[str, Any] = Field(
        default_factory=lambda: {"name": "ParasharChakshu Practice"}
    )
    config: dict[str, Any] = Field(default_factory=dict)
    editorial: dict[str, Any] = Field(default_factory=dict)
    status: str = Field(default="Finalized", max_length=32)


class EditEditorialRequest(BaseModel):
    title: str | None = None
    status: str = "Edited"
    editorial: dict[str, Any] = Field(default_factory=dict)


class SavePresetRequest(BaseModel):
    name: str = Field(min_length=2, max_length=80)
    config: dict[str, Any] = Field(default_factory=dict)


class PrasnaEvaluateRequest(BaseModel):
    query_utc: datetime | None = None
    latitude: float = Field(ge=-90.0, le=90.0)
    longitude: float = Field(ge=-180.0, le=180.0)
    target_house: int = Field(default=10, ge=1, le=12)
    question: str = Field(default="", max_length=300)
    ayanamsa: Literal["LAHIRI", "RAMAN", "KP"] = "LAHIRI"
    node: Literal["MEAN", "TRUE"] = "MEAN"


class VarshaphalEvaluateRequest(BirthRequest):
    target_year: int = Field(default=2026, ge=1900, le=2200)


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
            "balance_mode": k.dasha.balance_mode,
            "periods": dasha_rows(k),
        },
    }


def _is_day_birth(sunrise: Any, sunset: Any, birth_utc: datetime) -> bool | None:
    """True when the birth falls between the Vara's sunrise and sunset (None if undefined)."""
    if not sunrise or not sunset:
        return None
    rise = datetime.fromisoformat(str(sunrise))
    set_ = datetime.fromisoformat(str(sunset))
    return rise <= birth_utc < set_


def create_app(
    eph: EphemerisPort | None = None,
    rate_limit_rpm: int = 600,
    db_path: str | Path | None = None,
    enable_candidate_research: bool = False,
) -> FastAPI:
    from parashar.decision_intelligence.candidate_research import research_snapshot

    app = FastAPI(title="Parashar Chakshu", version="0.2.0")
    store = LibraryStore(db_path=db_path)
    accounts = Accounts(app, store.db_path)
    profiles = APIRouter()
    plat = PlatformService(db_path=db_path)
    conv_mgr = ConversationManager()
    holder: dict[str, EphemerisPort] = {}
    kb_rules, kb_hash = load_corpus()
    compiled_kb = load_compiled_kb()
    jobs: dict[str, dict[str, Any]] = {}
    hits: dict[str, deque[float]] = defaultdict(deque)
    kundali_cache: dict[tuple[Any, ...], Kundali] = {}

    @app.exception_handler(PredictionDateError)
    async def prediction_date_error(request: Request, exc: PredictionDateError) -> JSONResponse:
        return JSONResponse(
            status_code=422,
            content={"detail": {"code": "PREDICTION_DATE_OUT_OF_RANGE", "message": str(exc)}},
        )

    @app.middleware("http")
    async def _rate_limit_and_log(
        request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        # S-3: enforce actor authentication on private library & research routes
        path = request.url.path
        if (
            path.startswith("/v1/account/")
            and request.method != "GET"
            and request.headers.get("X-PC-Client") != "web"
        ):
            return JSONResponse(status_code=403, content={"detail": "Browser header required"})
        if path.startswith(("/v1/library/kundalis", "/v1/library/reports", "/v1/research/")):
            try:
                resolve_actor(
                    authorization=request.headers.get("Authorization"),
                    x_actor_id=request.headers.get("X-Actor-Id"),
                    x_actor_role=request.headers.get("X-Actor-Role"),
                )
            except AuthError as exc:
                return JSONResponse(
                    status_code=401,
                    content={"detail": {"code": "UNAUTHORIZED", "message": str(exc)}},
                )

        # NFR-413 / S-7: sliding-window rate limit keyed on real client IP (bounded dict)
        if rate_limit_rpm > 0:
            xff = request.headers.get("X-Forwarded-For", "").strip()
            real_ip = request.headers.get("X-Real-IP", "").strip()
            client = (
                xff.split(",", 1)[0].strip()
                if xff
                else (real_ip or (request.client.host if request.client else "local"))
            )
            if len(hits) > 10000 and client not in hits:
                hits.pop(next(iter(hits)))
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
        req_id = request.headers.get("X-Request-Id") or uuid.uuid4().hex[:12]
        t0 = time.monotonic()
        resp = await call_next(request)
        if path.startswith("/v1/account/"):
            resp.headers["Cache-Control"] = "no-store"
        ms = round((time.monotonic() - t0) * 1000.0, 2)
        resp.headers["X-Request-Id"] = req_id
        # S-6: baseline HTTP security headers
        resp.headers.setdefault("Strict-Transport-Security", "max-age=31536000; includeSubDomains")
        resp.headers.setdefault("X-Content-Type-Options", "nosniff")
        resp.headers.setdefault("X-Frame-Options", "DENY")
        resp.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        resp.headers.setdefault("Permissions-Policy", "geolocation=(), microphone=(), camera=()")
        resp.headers.setdefault(
            "Content-Security-Policy",
            "default-src 'self'; script-src 'self' 'unsafe-inline'; "
            "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
            "font-src 'self' https://fonts.gstatic.com data:; "
            "img-src 'self' data: blob:; connect-src 'self'; frame-ancestors 'none'",
        )
        logger.info(
            "%s %s -> %d (%.2f ms) [%s]",
            request.method,
            request.url.path,
            resp.status_code,
            ms,
            req_id,
        )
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
            dasha_balance_mode=req.dasha_balance_mode,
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
            inp.dasha_balance_mode,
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

    @app.get("/favicon.ico")
    def favicon() -> Response:
        svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="6" fill="#b45309"/><text x="16" y="22" font-size="18" text-anchor="middle" fill="#fff">प</text></svg>'
        return Response(svg, media_type="image/svg+xml")

    @app.post("/v1/kundali")
    def kundali(req: BirthRequest) -> dict[str, Any]:
        return _serialize_kundali(run(req), req.name)

    @app.post("/v1/kundali/chart.svg")
    def chart_svg(
        req: BirthRequest,
        chart: Literal["D1", "CHANDRA", "D9", "CHALIT"] = "D1",
        lang: Literal["en", "hi"] = "hi",
        devanagari_digits: bool = Query(default=True),
        style: Literal["NORTH", "SOUTH", "EAST"] = Query(default="NORTH"),
    ) -> Response:
        k = run(req)
        ch = k.charts[chart]
        if style == "SOUTH":
            svg_out = render_south_indian_svg(ch, lang, devanagari_digits)
        elif style == "EAST":
            svg_out = render_east_indian_svg(ch, lang, devanagari_digits)
        else:
            svg_out = render_svg(ch, lang, devanagari_digits)
        return Response(svg_out, media_type="image/svg+xml")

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
        fn = functional_nature(asc_sign)
        facts = facts_from_chart_data(
            k.lagna,
            k.planets,
            k.dasha.birth_lord,
            yogas=yogas,
            sav=av_ak["sav"],
            func_nature=fn,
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

    def _build_pdf_bytes(
        req: BirthRequest,
        *,
        as_of_utc: datetime | None = None,
        birth_time_interval_minutes: int = 0,
        lang: Literal["en", "hi"] = "hi",
        devanagari_digits: bool | None = None,
        display_zone: str = "Asia/Kolkata",
        extended: bool = True,
        hide_provenance: bool = True,
        report_meta: dict[str, Any] | None = None,
        chart_style: Literal["NORTH", "SOUTH", "EAST"] = "NORTH",
    ) -> bytes:
        k = run(req)
        data = _serialize_kundali(k, req.name)
        asc_sign = int(k.lagna["sign"])
        psigns = {p["id"]: int(p["sign"]) for p in k.planets if p["id"] in GRAHAS_7}
        yogas = detect_yogas(k.planets, asc_sign)
        av_ak = ashtakavarga(asc_sign, psigns)
        fn = functional_nature(asc_sign)
        facts = facts_from_chart_data(
            k.lagna,
            k.planets,
            k.dasha.birth_lord,
            yogas=yogas,
            sav=av_ak["sav"],
            func_nature=fn,
        )
        ev = evaluate(kb_rules, facts, DEFAULT_REGISTRY, school_precedence=SCHOOL_PRECEDENCE)
        kb_rule_map = {r.id: r for r in kb_rules}
        stmts = [
            {
                "rule_id": s.rule_id,
                "tier": s.tier,
                "text": s.text,
                "provenance": kb_rule_map[s.rule_id].provenance,
                "facts_used": s.facts,
            }
            for s in ev.statements
        ]
        ext: dict[str, Any] | None = None
        if extended:
            plons = {p["id"]: float(p["longitude"]) for p in k.planets}
            sb = shadbala_summary(
                k.planets,
                asc_sign,
                kundali=k,
                eph=engine(),
                config=EphemerisConfig(ayanamsa=req.ayanamsa, node=req.node),
            )
            doshas = detect_doshas(k.planets, asc_sign)
            dev_ch = devata_and_chhayagraha(k.planets, asc_sign)
            ks = karma_synthesis(sb, av_ak["sav"], asc_sign, yogas, doshas, k.dasha.birth_lord)
            cfg = EphemerisConfig(ayanamsa=req.ayanamsa, node=req.node)
            report_instant = as_of_utc or datetime.now(UTC)
            if report_instant.tzinfo is None:
                report_instant = report_instant.replace(tzinfo=UTC)
            report_year = report_instant.astimezone(ZoneInfo(req.zone or "UTC")).year
            pred = predict_comprehensive(
                k,
                engine(),
                cfg,
                req.latitude,
                req.longitude,
                as_of_utc=report_instant,
                gender=req.gender,
            )
            sm = samvat_and_masa(
                plons["SU"], int(k.panchang["tithi"]["number"]), req.local.year, req.local.month
            )
            sens = sensitive_points(k.planets, float(k.lagna["longitude"]))
            upaya = spiritual_upaya(dev_ch["ishta_devata"], fn, sb)
            m_lbl = (
                ("मांगलिक" if lang == "hi" else "Manglik")
                if doshas["manglik"]["present"]
                else ("अमांगलिक" if lang == "hi" else "Non-Manglik")
            )
            ks_lbl = (
                ("कालसर्प" if lang == "hi" else "Kaal Sarpa")
                if doshas["kaal_sarpa"]
                else ("कालसर्प रहित" if lang == "hi" else "No Kaal Sarpa")
            )
            asc_lon = float(k.lagna["longitude"])
            psigns_all = {p["id"]: int(p["sign"]) for p in k.planets}
            stab_pdf = calculate_stability(
                _to_birth_input(req), engine(), cfg, birth_time_interval_minutes
            )
            pred["varga_stability"] = stab_pdf
            conf_pdf = {f"confidence.{ck}": float(stab_pdf[ck]) for ck in STABILITY_KEYS}
            pdf_domains = pred.get("domains") or []
            pdf_year_evidence: dict[str, Any] = {
                "supporting_domains": [
                    str(d["domain"])
                    for d in pdf_domains
                    if isinstance(d, dict) and d.get("timing_polarity") == "SUPPORTIVE"
                ],
                "caution_domains": [
                    str(d["domain"])
                    for d in pdf_domains
                    if isinstance(d, dict) and d.get("timing_polarity") == "CAUTIOUS"
                ],
                "birth_time_confidence": conf_pdf,
            }
            pdf_health = next(
                (d for d in pdf_domains if isinstance(d, dict) and d.get("domain") == "health"),
                None,
            )
            mat_pdf = build_predictive_matrix(k, pred, include_bphs_waves=True)
            v20_pdf = run_unified_predictive_pipeline(
                k, {**pred, "varga_stability": stab_pdf}, matrix=mat_pdf
            )
            ext = {
                "d10": build_varga(10, asc_lon, plons),
                "vargas": {
                    f"D{div}": build_varga(div, asc_lon, plons)
                    for div in (2, 3, 4, 7, 12, 24, 30, 60)
                },
                "sav": av_ak["sav"],
                "bav": av_ak["bav"],
                "shodhana": shodhana_and_pinda(av_ak["bav"], psigns),
                "sav_total": av_ak["total_sav"],
                "shadbala": sb,
                "yogas": [y["name"][lang] for y in yogas],
                "yogas_full": yogas,
                "doshas_full": doshas,
                "doshas_summary": f"{m_lbl} · {ks_lbl}",
                "ishta": dev_ch["ishta_devata"]["deity"][lang],
                "karma": f"{ks['karma_class']} ({ks['confidence_score']}%)",
                "samvat_masa": sm,
                "domains": pred["domains"],
                "patrika_profile": evaluate_patrika_profile(pred.pop("patrika_facts")),
                "ranked_insights": evaluate_ranked_knowledge_bank(
                    pred["normalized_facts"], confidence_map=conf_pdf, limit=12
                ),
                "normalized_facts": pred["normalized_facts"],
                "kartari": pred["kartari"],
                "neecha_bhanga": pred["neecha_bhanga"],
                "gajakesari": pred["gajakesari"],
                "period_interaction": pred["period_interaction"],
                "jaimini_profile": pred.get("jaimini_profile"),
                "panchadha_maitri": panchadha_maitri(psigns),
                "avasthas": compute_avasthas(k.planets),
                "upagrahas_17": compute_17_upagrahas(plons["SU"], asc_lon),
                "extended_special_lagnas": extended_special_lagnas(
                    asc_lon,
                    plons["SU"],
                    plons["MO"],
                    k.birth_utc,
                    k.panchang["vara"].get("sunrise_utc"),
                ),
                "arudha_padas": arudha_padas_mode(psigns_all, asc_sign, mode="TRADITIONAL"),
                "tribhagi_dasha": build_tribhagi_dasha(plons["MO"], k.birth_utc, YEAR_DAYS_365_25),
                "kp": kp_table(k.planets, asc_lon),
                "sadesati_windows": compute_sadesati_windows(
                    engine(),
                    cfg,
                    int(next(p for p in k.planets if p["id"] == "MO")["sign"]),
                    float(julian_day_ut(k.birth_utc)),
                    years=30,
                ),
                "varshaphal": evaluate_tajika_varshaphal(
                    engine(),
                    cfg,
                    plons["SU"],
                    asc_sign,
                    float(julian_day_ut(k.birth_utc)),
                    req.latitude,
                    req.longitude,
                    report_year,
                    req.local.year,
                ),
                "annual_v27": build_unified_annual_v27(
                    k,
                    engine(),
                    cfg,
                    year=report_year,
                    latitude=req.latitude,
                    longitude=req.longitude,
                    zone=req.zone or "UTC",
                    gender=req.gender,
                    varga_stability=stab_pdf,
                ),
                "yogini_all": build_yogini_dasha(plons["MO"], k.birth_utc, YEAR_DAYS_365_25),
                "chara_all": chara_dasha(
                    psigns_all, asc_sign, k.birth_utc, planet_longitudes=plons
                ),
                "yearly_outlook": enrich_yearly_outlook_with_narratives(
                    compute_10yr_outlook(
                        k, engine(), cfg, av_ak, asc_sign, report_instant.year - 3, years=11
                    ),
                    current_year=report_instant.year,
                    asc_sign=asc_sign,
                    planets=k.planets,
                    birth_date=req.local.date(),
                    current_year_evidence=pdf_year_evidence,
                    health_domain_evidence=pdf_health,
                    birth_time_confidence=conf_pdf,
                ),
                "confidence": stab_pdf,
                "subject_meta": {
                    "name": req.name,
                    "place_name": req.place_name,
                    "father_name": req.father_name,
                    "mother_name": req.mother_name,
                    "gotra": req.gotra,
                },
                "gender": req.gender,
                "hide_provenance": hide_provenance,
                "eff_scores": pred["effective_planet_scores"],
                "func_nature": fn,
                "dasha_conv": pred["dasha_convergence"],
                "dasha_reading": dasha_reading(k, pred, stab_pdf),
                "v20_pipeline": v20_pdf,
                "domain_judgements_15": {
                    "active_period": v20_pdf["active_period"],
                    "domain_count": v20_pdf["domain_count"],
                    "domains": v20_pdf["domains"],
                    "varga_concordance": v20_pdf["varga_concordance"],
                },
                "avayogi": sens["yogi"]["avayogi_lord"],
                "upaya": upaya,
                "report_meta": report_meta,
                "chart_style": chart_style,
            }
            if enable_candidate_research:
                ext["candidate_research"] = research_snapshot(
                    k, pred, report_instant, engine(), cfg, req.gender
                )
        elif chart_style != "NORTH":
            ext = {"chart_style": chart_style}
        return render_kundali_pdf(
            data,
            k.charts,
            stmts,
            lang=lang,
            display_zone=display_zone,
            devanagari_digits=devanagari_digits,
            extended_data=ext,
        )

    @app.post("/v1/kundali/report.pdf")
    def report_pdf(
        req: BirthRequest,
        as_of_utc: datetime | None = None,
        birth_time_interval_minutes: int = Query(default=0, ge=0, le=120),
        lang: Literal["en", "hi"] = "hi",
        devanagari_digits: bool | None = Query(default=None),
        display_zone: str = Query(default="Asia/Kolkata"),
        extended: bool = Query(default=True),
        hide_provenance: bool = Query(default=True),
        chart_style: Literal["NORTH", "SOUTH", "EAST"] = Query(default="NORTH"),
    ) -> Response:
        try:
            ZoneInfo(display_zone)
        except ZoneInfoNotFoundError as exc:
            raise HTTPException(
                422, {"code": "TIME_ZONE_INVALID", "message": f"unknown zone: {display_zone}"}
            ) from exc
        pdf_bytes = _build_pdf_bytes(
            req,
            as_of_utc=as_of_utc,
            birth_time_interval_minutes=birth_time_interval_minutes,
            lang=lang,
            devanagari_digits=devanagari_digits,
            display_zone=display_zone,
            extended=extended,
            hide_provenance=hide_provenance,
            chart_style=chart_style,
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
            "shadbala": shadbala_summary(
                k.planets,
                asc_sign,
                kundali=k,
                eph=engine(),
                config=EphemerisConfig(ayanamsa=req.ayanamsa, node=req.node),
            ),
            "yogas": detect_yogas(k.planets, asc_sign),
            "doshas": detect_doshas(k.planets, asc_sign),
            "jaimini": jaimini_summary(k.planets, asc_sign),
            "yogini_dasha": build_yogini_dasha(plons["MO"], k.birth_utc, YEAR_DAYS_365_25),
            "samvat_masa": samvat_and_masa(su_lon, tithi_n, req.local.year, req.local.month),
            "muhurta": daily_muhurta(
                k.panchang["vara"].get("sunrise_utc"),
                k.panchang.get("sunset_utc"),
                vara_weekday_mon0(k.panchang, req.local.weekday()),
            ),
        }

    @app.post("/v1/kundali/master")
    def master_reading(req: BirthRequest) -> dict[str, Any]:
        k = run(req)
        asc_lon = float(k.lagna["longitude"])
        asc_sign = int(k.lagna["sign"])
        plons = {p["id"]: float(p["longitude"]) for p in k.planets}
        psigns_all = {p["id"]: int(p["sign"]) for p in k.planets}
        psigns7 = {p["id"]: int(p["sign"]) for p in k.planets if p["id"] in GRAHAS_7}
        moon = next(p for p in k.planets if p["id"] == "MO")
        sr = k.panchang["vara"].get("sunrise_utc")
        ss = k.panchang.get("sunset_utc")

        ak = ashtakavarga(asc_sign, psigns7)
        sb = shadbala_summary(
            k.planets,
            asc_sign,
            kundali=k,
            eph=engine(),
            config=EphemerisConfig(ayanamsa=req.ayanamsa, node=req.node),
        )
        fn = functional_nature(asc_sign)
        yogas = detect_yogas(k.planets, asc_sign)
        doshas = detect_doshas(k.planets, asc_sign)
        dev_ch = devata_and_chhayagraha(k.planets, asc_sign)
        vara_mon0 = vara_weekday_mon0(k.panchang, req.local.weekday())
        up = upagrahas(sr, ss, vara_mon0, asc_lon, plons["SU"])
        ks = karma_synthesis(sb, ak["sav"], asc_sign, yogas, doshas, k.dasha.birth_lord)
        return {
            "jaimini": {
                "chara_dasha": chara_dasha(
                    psigns_all, asc_sign, k.birth_utc, planet_longitudes=plons
                ),
                "rashi_drishti_lagna": rashi_drishti(asc_sign),
                "argala_lagna": argala_analysis(psigns_all, asc_sign),
                "special_lagnas": special_lagnas(asc_lon, plons["SU"], k.birth_utc, sr),
                "extended_special_lagnas": extended_special_lagnas(
                    asc_lon, plons["SU"], plons["MO"], k.birth_utc, sr
                ),
                "arudha_padas_traditional": arudha_padas_mode(
                    psigns_all, asc_sign, mode="TRADITIONAL"
                ),
                "arudha_padas_conditional": arudha_padas_mode(
                    psigns_all, asc_sign, mode="CONDITIONAL"
                ),
                **dev_ch,
            },
            "ashtottari_dasha": build_ashtottari_dasha(plons["MO"], k.birth_utc, YEAR_DAYS_365_25),
            "ashtottari_applicability": ashtottari_applicability(
                psigns_all,
                asc_sign,
                sun_longitude=plons["SU"],
                moon_longitude=plons["MO"],
                is_day_birth=_is_day_birth(sr, ss, k.birth_utc),
            ),
            "narayana_dasha": narayana_dasha(
                psigns_all, asc_sign, k.birth_utc, cycles=2, planet_longitudes=plons
            ),
            "kalachakra_dasha": build_kalachakra_dasha(plons["MO"], k.birth_utc, YEAR_DAYS_365_25),
            "shodhana_pinda": shodhana_and_pinda(ak["bav"], psigns7),
            "kakshya": {pid: kakshya_for(plons[pid]) for pid in GRAHAS_7},
            "upagrahas": up,
            "upagrahas_17": compute_17_upagrahas(plons["SU"], asc_lon),
            "avasthas": compute_avasthas(k.planets),
            "panchadha_maitri": panchadha_maitri(psigns7),
            "kp": kp_table(k.planets, asc_lon),
            "tribhagi_dasha": build_tribhagi_dasha(plons["MO"], k.birth_utc, YEAR_DAYS_365_25),
            "sudarshan_svg": render_sudarshan_chakra_svg(
                k.planets, asc_sign, int(moon["sign"]), int(plons["SU"] // 30) + 1
            ),
            "sensitive_points": sensitive_points(k.planets, asc_lon),
            "balarishta": balarishta_check(k.planets, asc_sign),
            "sarvatobhadra": sarvatobhadra_vedha(
                int(moon["nakshatra"]), {p["id"]: int(p["nakshatra"]) for p in k.planets}
            ),
            "moon_nakshatra_meta": nakshatra_metadata(int(moon["nakshatra"])),
            "prashna": prashna_sphutas(
                asc_lon, plons["MO"], plons["SU"], plons["RA"], up["gulika"]["longitude"]
            ),
            "full_muhurta": full_muhurta(
                sr,
                ss,
                vara_weekday_mon0(k.panchang, req.local.weekday()),
                int(moon["nakshatra"]),
                int(moon["sign"]),
                int(k.panchang["tithi"]["number"]),
            ),
            "karma_synthesis": ks,
            "spiritual_upaya": spiritual_upaya(dev_ch["ishta_devata"], fn, sb),
        }

    @app.post("/v1/kundali/varshaphal")
    def varshaphal(
        req: BirthRequest, target_year: int = Query(default=2026, ge=1900, le=2100)
    ) -> dict[str, Any]:
        k = run(req)
        cfg = EphemerisConfig(ayanamsa=req.ayanamsa, node=req.node)
        su_lon = float(next(p for p in k.planets if p["id"] == "SU")["longitude"])
        jd0 = float(julian_day_ut(k.birth_utc))
        return compute_varshaphal(
            engine(),
            cfg,
            su_lon,
            int(k.lagna["sign"]),
            jd0,
            req.latitude,
            req.longitude,
            target_year,
            req.local.year,
        )

    @app.post("/v1/matchmaking")
    def matchmaking(req: MatchRequest) -> dict[str, Any]:
        kb = run(req.bride)
        kg = run(req.groom)
        mo_b = float(next(p for p in kb.planets if p["id"] == "MO")["longitude"])
        mo_g = float(next(p for p in kg.planets if p["id"] == "MO")["longitude"])
        db = detect_doshas(kb.planets, int(kb.lagna["sign"]))
        dg = detect_doshas(kg.planets, int(kg.lagna["sign"]))
        return {
            "ashta_koota": ashta_koota(
                mo_b, mo_g, db["manglik"]["present"], dg["manglik"]["present"]
            ),
            "dasha_koota": dasha_koota(mo_b, mo_g),
        }

    @app.post("/v1/muhurta")
    def muhurta_scan(
        req: BirthRequest, days: int = Query(default=30, ge=1, le=365)
    ) -> dict[str, Any]:
        k = run(req)
        cfg = EphemerisConfig(ayanamsa=req.ayanamsa, node=req.node)
        jd0 = float(julian_day_ut(k.birth_utc))
        moon = next(p for p in k.planets if p["id"] == "MO")
        return {
            "vrats": vrat_calendar(engine(), cfg, jd0, jd0 + days),
            "samskara_dates": samskara_muhurta_scan(
                engine(), cfg, jd0, days, int(moon["nakshatra"]), int(moon["sign"])
            ),
        }

    @app.get("/v1/ayanamsas")
    def ayanamsas_catalog() -> dict[str, Any]:
        return {"count": len(AYANAMSA_MODES), "modes": AYANAMSA_MODES}

    @app.get("/v1/muhurta/events")
    def muhurta_events_catalog(category: str | None = Query(default=None)) -> dict[str, Any]:
        events = list_muhurta_events(category)
        return {"count": len(events), "events": events}

    @app.post("/v1/muhurta/score")
    def muhurta_event_score(body: dict[str, Any]) -> dict[str, Any]:
        mcode = str(body.get("mcode", ""))
        active = list(body.get("active_elements", []))
        doshas = list(body.get("dosha_elements", []))
        try:
            return score_muhurta_event(mcode, active, doshas)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.post("/v1/kundali/sadesati-windows")
    def sadesati_windows(
        req: BirthRequest, years: int = Query(default=30, ge=1, le=100)
    ) -> dict[str, Any]:
        k = run(req)
        cfg = EphemerisConfig(ayanamsa=req.ayanamsa, node=req.node)
        jd0 = float(julian_day_ut(k.birth_utc))
        moon = next(p for p in k.planets if p["id"] == "MO")
        windows = compute_sadesati_windows(engine(), cfg, int(moon["sign"]), jd0, years=years)
        return {"ayanamsa": req.ayanamsa, "natal_moon_sign": int(moon["sign"]), "windows": windows}

    research_lab = ResearchLabStore()

    @app.post("/v1/kundali/cross-system")
    def cross_system_analysis(
        req: BirthRequest,
        domain: str = Query(default="career"),
    ) -> dict[str, Any]:
        k = run(req)
        cfg = EphemerisConfig(ayanamsa=req.ayanamsa, node=req.node)
        pred = predict_comprehensive(
            k, engine(), cfg, req.latitude, req.longitude, as_of_utc=datetime.now(UTC)
        )
        dom_map = {d["domain"]: d for d in pred["domains"]}
        dom_data = dom_map.get(domain.lower(), pred["domains"][0])
        asc_lon = float(k.lagna["longitude"])
        plons = {p["id"]: float(p["longitude"]) for p in k.planets}
        kp_data = kp_table(k.planets, asc_lon)
        vp = evaluate_tajika_varshaphal(
            engine(),
            cfg,
            plons["SU"],
            int(k.lagna["sign"]),
            float(julian_day_ut(k.birth_utc)),
            req.latitude,
            req.longitude,
            datetime.now(UTC).year,
            req.local.year,
        )
        ranked = evaluate_ranked_knowledge_bank(pred["normalized_facts"], limit=8)
        return evaluate_cross_system(
            domain=domain.lower(),
            domain_data=dom_data,
            kp_data=kp_data,
            jaimini_data=pred,
            varga_concordance=pred.get("varga_concordance"),
            period_interaction=pred["period_interaction"],
            varshaphal=vp,
            ranked_insights=ranked,
        )

    @app.post("/v1/kundali/ask-what-if")
    def ask_what_if(
        req: AskRequest,
        delta_minutes: int = Query(default=15, ge=-120, le=120),
        mode: Literal["simple", "detailed", "scholar"] = Query(default="detailed"),
        lang: Literal["en", "hi", "hinglish"] = Query(default="en"),
    ) -> dict[str, Any]:
        b1 = ask_question_endpoint(req)
        req2 = req.model_copy(update={"local": req.local + timedelta(minutes=delta_minutes)})
        b2 = ask_question_endpoint(req2)
        k1 = run(req)
        k2 = run(req2)
        from parashar.knowledge.corpus import load_sources_registry

        sources_reg = {row["source_id"]: row for row in load_sources_registry()}
        citations = retrieve_classical_citations(b1.get("evidence_trace", []), sources_reg)
        return {
            "base": format_response_mode(b1, mode=mode, lang=lang),
            "shifted": {
                "delta_minutes": delta_minutes,
                "shifted_local": req2.local.isoformat(),
                "lagna_sign": int(k2.lagna["sign"]),
                "base_lagna_sign": int(k1.lagna["sign"]),
                "lagna_changed": int(k2.lagna["sign"]) != int(k1.lagna["sign"]),
                "summary": b2.get("summary"),
            },
            "classical_citations": citations,
        }

    @app.post("/v1/research/charts")
    def research_import_chart(body: dict[str, Any]) -> dict[str, Any]:
        req = BirthRequest.model_validate(body["birth"])
        k = run(req)
        yogas = [y["name"]["en"] for y in detect_yogas(k.planets, int(k.lagna["sign"]))]
        return research_lab.add_chart(
            case_id=body.get("case_id"),
            source=str(body.get("source", "user_submitted")),
            reliability=str(body.get("reliability", "VERIFIED")),
            asc_sign=int(k.lagna["sign"]),
            birth_lord=k.dasha.birth_lord,
            planets=k.planets,
            yogas=yogas,
            events=list(body.get("events", [])),
            birth=body["birth"],
        )

    @app.get("/v1/research/search")
    def research_search(
        planet_in_house: str | None = Query(default=None),
        yoga_name: str | None = Query(default=None),
        dasha_lord: str | None = Query(default=None),
        asc_sign: int | None = Query(default=None),
        event_domain: str | None = Query(default=None),
        varga_d9_planet: str | None = Query(default=None),
        planet_deg_range: str | None = Query(default=None),
        limit: int = Query(default=100, ge=1, le=500),
    ) -> dict[str, Any]:
        matches = research_lab.search_charts(
            planet_in_house=planet_in_house,
            yoga_name=yoga_name,
            dasha_lord=dasha_lord,
            asc_sign=asc_sign,
            event_domain=event_domain,
            varga_d9_planet=varga_d9_planet,
            planet_deg_range=planet_deg_range,
            limit=limit,
        )
        return {"count": len(matches), "charts": matches}

    @app.post("/v1/research/bulk-import")
    def research_bulk_import(body: dict[str, Any]) -> dict[str, Any]:
        imported: list[dict[str, Any]] = []
        for item in body.get("charts", []):
            imported.append(research_import_chart(item))
        return {"imported_count": len(imported), "charts": imported}

    @app.post("/v1/research/annotate")
    def research_annotate(body: dict[str, Any]) -> dict[str, Any]:
        return research_lab.add_annotation(
            case_id=str(body["case_id"]),
            reviewer=str(body.get("reviewer", "sme-1")),
            rating=int(body.get("rating", 3)),
            notes=str(body.get("notes", "")),
        )

    @app.post("/v1/research/corrections")
    def research_save_correction(body: dict[str, Any]) -> dict[str, Any]:
        return research_lab.save_correction(
            question=str(body.get("question", "")),
            original_summary=str(body.get("original_summary", "")),
            corrected_text=str(body.get("corrected_text", "")),
            astrologer_id=str(body.get("astrologer_id", "astro-1")),
        )

    @app.get("/v1/research/dashboard")
    def research_dashboard() -> dict[str, Any]:
        return research_lab.dashboard_summary()

    @app.post("/v1/research/experiment")
    def research_experiment(body: dict[str, Any]) -> dict[str, Any]:
        return research_lab.evaluate_hypothesis(
            condition_type=str(body.get("condition_type", "planet_in_house")),
            condition_value=str(body.get("condition_value", "JU:10")),
            target_event_domain=str(body.get("target_event_domain", "career")),
        )

    @app.post("/v1/workspace/appointments")
    def create_appointment(
        body: dict[str, Any],
        x_actor_id: str | None = Header(default=None, alias="X-Actor-Id"),
        x_actor_role: str | None = Header(default=None, alias="X-Actor-Role"),
        authorization: str | None = Header(default=None, alias="Authorization"),
    ) -> dict[str, Any]:
        aid, _role = _actor(x_actor_id, x_actor_role, authorization)
        return plat.schedule_appointment(
            client_id=str(body.get("client_id", "general")),
            title=str(body.get("title", "Consultation")),
            scheduled_at=str(body.get("scheduled_at", datetime.now(UTC).isoformat())),
            notes=str(body.get("notes", "")),
            actor_id=aid,
        )

    @app.get("/v1/workspace/appointments")
    def get_appointments(
        x_actor_id: str | None = Header(default=None, alias="X-Actor-Id"),
        x_actor_role: str | None = Header(default=None, alias="X-Actor-Role"),
        authorization: str | None = Header(default=None, alias="Authorization"),
    ) -> list[dict[str, Any]]:
        aid, role = _actor(x_actor_id, x_actor_role, authorization)
        return plat.list_appointments(actor_id=aid, actor_role=role)

    @app.post("/v1/kp/horary")
    def kp_horary(
        req: BirthRequest,
        horary_number: int = Query(default=1, ge=1, le=249),
    ) -> dict[str, Any]:
        k = run(req)
        mo = next(p for p in k.planets if p["id"] == "MO")
        day_lords = ("MO", "MA", "ME", "JU", "VE", "SA", "SU")
        return {
            "horary": kp_horary_ascendant(horary_number),
            "ruling_planets": kp_ruling_planets(
                float(mo["longitude"]),
                float(k.lagna["longitude"]),
                day_lords[vara_weekday_mon0(k.panchang, req.local.weekday())],
            ),
        }

    @app.post("/v1/kundali/chakras")
    def traditional_chakras(req: BirthRequest) -> dict[str, Any]:
        k = run(req)
        cfg = EphemerisConfig(ayanamsa=req.ayanamsa, node=req.node)
        mo = next(p for p in k.planets if p["id"] == "MO")
        su = next(p for p in k.planets if p["id"] == "SU")
        pnaks = {p["id"]: int(p["nakshatra"]) for p in k.planets}
        asc_sign = int(k.lagna["sign"])
        return {
            "kota_chakra": kota_chakra(pnaks, int(mo["nakshatra"])),
            "ghata_chakra": ghata_chakra(int(mo["sign"])),
            "pancha_pakshi": pancha_pakshi(
                int(mo["nakshatra"]), k.panchang["tithi"]["paksha"] == "SHUKLA"
            ),
            "tithi_pravesh": tithi_pravesh_jd(
                engine(),
                cfg,
                float(su["longitude"]),
                float(mo["longitude"]),
                float(julian_day_ut(k.birth_utc)),
                max(0, datetime.now(UTC).year - req.local.year),
            ),
            "ashta_karakas": ashta_karakas(k.planets),
            "sthira_dasha": sthira_dasha(k.birth_utc, asc_sign),
            "shoola_dasha": shoola_dasha(k.birth_utc, asc_sign),
            "bnn_chains": bnn_planetary_chains(k.planets),
            "lal_kitab": lal_kitab_summary(k.planets),
        }

    @app.post("/v1/complementary/numerology")
    def complementary_numerology(body: dict[str, Any]) -> dict[str, Any]:
        return evaluate_numerology(
            name=str(body.get("name", "Sample")),
            birth_date=str(body.get("birth_date", "1990-01-01")),
            gender=str(body.get("gender", "M")),
        )

    @app.post("/v1/complementary/vastu")
    def complementary_vastu(body: dict[str, Any]) -> dict[str, Any]:
        return evaluate_vastu(
            birth_year=int(body.get("birth_year", 1990)),
            gender=str(body.get("gender", "M")),
            facing=str(body.get("facing", "North")),
        )

    @app.post("/v1/kundali/export")
    def export_kundali_data(
        req: BirthRequest,
        fmt: Literal["csv", "json", "html"] = Query(default="csv"),
    ) -> Response:
        k = run(req)
        if fmt == "json":
            return Response(
                json.dumps(_serialize_kundali(k, req.name), indent=2, ensure_ascii=False),
                media_type="application/json",
            )
        if fmt == "html":
            rows_html = "".join(
                f"<tr><td>{p['id']}</td><td>{p['sign_name']}</td><td>{p['degree']}</td><td>{p['nakshatra_name']}</td><td>H{p['house_whole']}</td></tr>"
                for p in k.planets
            )
            html = f"<!doctype html><html><body><h2>ParasharChakshu Export</h2><table border='1'><tr><th>Body</th><th>Sign</th><th>Deg</th><th>Nakshatra</th><th>House</th></tr>{rows_html}</table></body></html>"
            return Response(html, media_type="text/html")
        csv_lines = ["body,sign,sign_name,degree,nakshatra,pada,house_whole,house_chalit,dignity"]
        for p in k.planets:
            csv_lines.append(
                f"{p['id']},{p['sign']},{p['sign_name']},{p['degree']},{p['nakshatra_name']},{p['pada']},{p['house_whole']},{p['house_chalit']},{p['dignity']}"
            )
        return Response(
            "\n".join(csv_lines),
            media_type="text/csv",
            headers={"Content-Disposition": 'attachment; filename="kundali-planets.csv"'},
        )

    @app.get("/v1/ecosystem/manifest")
    def ecosystem_manifest() -> dict[str, Any]:
        return {
            "platform": "ParasharChakshu",
            "api_version": "v1",
            "mcp_tools": [
                {"name": "compute_kundali", "endpoint": "POST /v1/kundali"},
                {"name": "ask_astrologer", "endpoint": "POST /v1/kundali/ask"},
                {"name": "cross_system_analysis", "endpoint": "POST /v1/kundali/cross-system"},
                {"name": "kp_horary", "endpoint": "POST /v1/kp/horary"},
                {"name": "varshaphal", "endpoint": "POST /v1/varshaphal/evaluate"},
                {"name": "muhurta_score", "endpoint": "POST /v1/muhurta/score"},
                {"name": "research_search", "endpoint": "GET /v1/research/search"},
            ],
        }

    @app.post("/v1/kundali/btr")
    def birth_time_rectification(req: BtrRequest) -> list[dict[str, Any]]:
        inp = _to_birth_input(req)
        cfg = EphemerisConfig(ayanamsa=req.ayanamsa, node=req.node)
        return rectify_birth_time(inp, engine(), cfg, req.window_minutes, req.events)

    @app.post("/v1/kundali/synastry")
    def synastry(req: SynastryRequest) -> dict[str, Any]:
        return synastry_overlay(run(req.chart_a), run(req.chart_b))

    @app.post("/v1/kundali/synastry-brief")
    def synastry_brief(req: SynastryRequest) -> dict[str, Any]:
        return build_synastry_brief(run(req.chart_a), run(req.chart_b))

    @app.post("/v1/kundali/muhurta-decision")
    def muhurta_decision(req: MuhurtaDecisionRequest) -> dict[str, Any]:
        k = run(req)
        cfg = EphemerisConfig(ayanamsa=req.ayanamsa, node=req.node)
        try:
            return build_muhurta_decision(
                k,
                engine(),
                cfg,
                latitude=req.latitude,
                longitude=req.longitude,
                target_date=req.target_date,
                activity=req.activity,
            )
        except EphemerisRangeError as e:
            raise HTTPException(422, {"code": e.code, "message": str(e)}) from e

    @app.get("/v1/knowledge/dasha-coverage")
    def period_coverage() -> dict[str, Any]:
        return dasha_coverage()

    @app.get("/v1/knowledge/dasha-register")
    def dasha_register_view(
        md: str | None = None,
        ad: str | None = None,
        pd: str | None = None,
        lagna: int | None = Query(default=None, ge=1, le=12),
    ) -> dict[str, Any]:
        if md and ad and pd and lagna is not None:
            return resolve_dasha_lagna_scenario(md.upper(), ad.upper(), pd.upper(), lagna)
        return register_summary()

    @app.get("/v1/knowledge/dasha-lagna-matrix", response_model=None)
    def dasha_lagna_matrix(
        md: str | None = None,
        ad: str | None = None,
        pd: str | None = None,
        lagna: int | None = Query(None, ge=1, le=12),
        format: Literal["json", "csv"] = "json",
    ) -> dict[str, Any] | Response:
        """Structural scenarios, not computed birth charts or event forecasts."""
        for value in (md, ad, pd):
            if value is not None and value not in DASHA_ORDER:
                raise HTTPException(422, detail=f"Use a planet code from {', '.join(DASHA_ORDER)}")
        rows = iter_dasha_lagna_matrix(md=md, ad=ad, pd=pd, lagna=lagna)
        if format == "json":
            data = list(rows)
            return {"count": len(data), "rows": data, "reference_edition": BPHS_EDITION}
        buffer = io.StringIO()
        writer = csv.writer(buffer)
        planets = ("SU", "MO", "MA", "ME", "JU", "VE", "SA")
        columns = (
            "scenario_id",
            "md",
            "ad",
            "pd",
            "lagna",
            "md_ad_source",
            "ad_pd_source",
            "explicit_triple",
            "reference_status",
            "md_ad_chapter",
            "md_ad_verse",
            "ad_pd_chapter",
            "ad_pd_verse",
        )
        writer.writerow(
            [
                *columns,
                *(f"{p}_houses" for p in planets),
                "md_ad_passage_ids",
                "pd_passage_ids",
                "edition",
            ]
        )
        for row in rows:
            writer.writerow(
                [
                    *(row[k] for k in columns),
                    *(" | ".join(map(str, row["lordships"][p])) for p in planets),
                    " | ".join(row["md_ad_passage_ids"]),
                    " | ".join(row["pd_passage_ids"]),
                    BPHS_EDITION,
                ]
            )
        return Response(
            buffer.getvalue(),
            media_type="text/csv",
            headers={"Content-Disposition": 'attachment; filename="dasha-lagna-matrix.csv"'},
        )

    @app.get("/v1/knowledge/predictive-dashboard")
    def predictive_dashboard() -> dict[str, Any]:
        dc = dasha_coverage()
        meta = compiled_kb.meta
        return {
            "compiled_kb": {
                "total_rules": meta["total_rules"],
                "unique_ids": meta["unique_ids"],
                "group_counts": meta["group_counts"],
                "integrity_ok": compiled_kb.verify_integrity(),
            },
            "dasha_coverage": {
                "md_ad_total": dc["total"],
                "md_ad_with_reference": dc["with_reference"],
                "md_ad_with_conditions": dc["with_conditions"],
                "md_ad_book_passages": dc["with_book_passages"],
                "md_ad_derived_classical": dc["with_derived_classical"],
                "md_ad_pd_combinations": dc["pd_combinations"],
                "ad_pd_pairs": dc["ad_pd_pairs"],
                "lagna_scenarios": dc["lagna_scenarios"],
                "explicit_triples": dc["explicit_triples"],
            },
            "verification": {
                "sme_approved_scoring_rules": 0,
                "bphs_chapters_structurally_covered": 97,
                "bphs_chapters_total": 97,
                "note": "Zero unverified rules contribute to numerical domain scores.",
            },
        }

    @app.post("/v1/kundali/predictive-matrix", response_model=None)
    def predictive_matrix(
        req: BirthRequest,
        as_of_utc: datetime | None = None,
        include_bphs_waves: bool = True,
        birth_time_interval_minutes: int = Query(default=0, ge=0, le=120),
        format: str = Query(default="json", pattern="^(json|csv)$"),
    ) -> dict[str, Any] | Response:
        k = run(req)
        cfg = EphemerisConfig(ayanamsa=req.ayanamsa, node=req.node)
        try:
            pred = predict_comprehensive(
                k,
                engine(),
                cfg,
                req.latitude,
                req.longitude,
                as_of_utc=as_of_utc,
                gender=req.gender,
            )
            pred["varga_stability"] = calculate_stability(
                _to_birth_input(req), engine(), cfg, birth_time_interval_minutes
            )
            mat = build_predictive_matrix(k, pred, include_bphs_waves=include_bphs_waves)
            if format == "csv":
                return Response(
                    content=matrix_to_csv(mat),
                    media_type="text/csv; charset=utf-8",
                    headers={"Content-Disposition": 'attachment; filename="predictive-matrix.csv"'},
                )
            v20 = run_unified_predictive_pipeline(k, pred, matrix=mat)
            dj = {
                "active_period": v20["active_period"],
                "rule_contribution_summary": v20["rule_contribution_summary"],
                "planetary_capacity": v20["planetary_capacity"],
                "varga_concordance": v20["varga_concordance"],
                "domain_count": v20["domain_count"],
                "domains": v20["domains"],
            }
            return {
                "pipeline_version": v20["pipeline_version"],
                "matrix": mat,
                "domain_judgements": dj,
                "event_judgements_20": {"event_count": v20["event_count"], "events": v20["events"]},
                "synthesized_events": v20["synthesized_events"],
                "conflict_reconciliations": v20["conflict_reconciliations"],
                "bilingual_cards": v20["bilingual_cards"],
                "governance": v20["governance"],
            }
        except EphemerisRangeError as exc:
            raise HTTPException(422, {"code": exc.code, "message": str(exc)}) from exc

    @app.post("/v1/kundali/dasha-reading")
    def read_period(
        req: BirthRequest,
        as_of_utc: datetime,
        birth_time_interval_minutes: int = Query(default=0, ge=0, le=120),
    ) -> dict[str, Any]:
        k = run(req)
        cfg = EphemerisConfig(ayanamsa=req.ayanamsa, node=req.node)
        try:
            pred = predict_comprehensive(
                k,
                engine(),
                cfg,
                req.latitude,
                req.longitude,
                as_of_utc=as_of_utc,
                gender=req.gender,
            )
            stab = calculate_stability(
                _to_birth_input(req),
                engine(),
                cfg,
                birth_time_interval_minutes,
                period_instant=datetime.fromisoformat(pred["as_of_utc"]),
            )
            return dasha_reading(k, pred, stab)
        except EphemerisRangeError as exc:
            raise HTTPException(422, {"code": exc.code, "message": str(exc)}) from exc

    @app.post("/v1/kundali/predict")
    def predict(
        req: BirthRequest,
        as_of_utc: datetime | None = Query(default=None),  # noqa: B008
        timing_year: int | None = Query(default=None, ge=1850, le=2149),
        include_evidence_audit: bool = Query(default=False),
        research_window_days: int = Query(default=0, ge=0, le=730),
        birth_time_interval_minutes: int = Query(default=0, ge=0, le=120),
    ) -> dict[str, Any]:
        k = run(req)
        cfg = EphemerisConfig(ayanamsa=req.ayanamsa, node=req.node)
        if research_window_days and not include_evidence_audit:
            raise HTTPException(422, "research_window_days requires include_evidence_audit")
        # Single normalized UTC instant used consistently across predictor, outlook, age, Muntha, and connective rules.
        prediction_instant = as_of_utc if as_of_utc is not None else datetime.now(UTC)
        if prediction_instant.tzinfo is None:
            prediction_instant = prediction_instant.replace(tzinfo=UTC)
        else:
            prediction_instant = prediction_instant.astimezone(UTC)
        cur_yr = prediction_instant.year
        try:
            pred = predict_comprehensive(
                k,
                engine(),
                cfg,
                req.latitude,
                req.longitude,
                as_of_utc=prediction_instant,
                gender=req.gender,
            )
            stab = calculate_stability(
                _to_birth_input(req),
                engine(),
                cfg,
                birth_time_interval_minutes,
                period_instant=prediction_instant,
            )
            pred["dasha_reading"] = dasha_reading(k, pred, stab)
            conf_map = {f"confidence.{ck}": float(stab[ck]) for ck in STABILITY_KEYS}
            pred["confidence"] = stab
            pred["normalized_facts"].update(conf_map)
            pred["patrika_profile"] = evaluate_patrika_profile(pred.pop("patrika_facts"))
            pred["synthesis_statements"] = [
                {**s, "evidence_grade": "EXPLORATORY_NON_SME"}
                for s in evaluate_synthesis_rules(
                    pred["normalized_facts"],
                    confidence_map=conf_map,
                )
            ]
            decisions: dict[str, str] = {}
            context: list[dict[str, Any]] = []
            pred["ranked_insights"] = [
                {**r, "evidence_grade": "EXPLORATORY_NON_SME"}
                for r in evaluate_ranked_knowledge_bank(
                    pred["normalized_facts"],
                    confidence_map=conf_map,
                    decisions=decisions if include_evidence_audit else None,
                    context=context,
                    limit=8,
                )
            ]
            asc_sign = int(k.lagna["sign"])
            psigns = {p["id"]: int(p["sign"]) for p in k.planets if p["id"] in GRAHAS_7}
            ak = ashtakavarga(asc_sign, psigns)
            strict_ev_rules = evaluate_scoring_eligible_rules(
                pred["normalized_facts"],
                confidence_map=conf_map,
            )
            dom_list = pred.get("domains") or []
            cur_year_ev: dict[str, Any] = {
                "eligibility_policy": "STRICT_TIER_A_SME_FAIL_CLOSED",
                "supporting_domains": [
                    str(d["domain"])
                    for d in dom_list
                    if isinstance(d, dict) and d.get("timing_polarity") == "SUPPORTIVE"
                ],
                "caution_domains": [
                    str(d["domain"])
                    for d in dom_list
                    if isinstance(d, dict) and d.get("timing_polarity") == "CAUTIOUS"
                ],
                "ranked_rule_ids": [
                    str(r["rule_id"])
                    for r in strict_ev_rules
                    if isinstance(r, dict) and r.get("rule_id")
                ],
                "display_insight_rule_ids": [
                    str(r["rule_id"])
                    for r in (pred.get("ranked_insights") or [])
                    if isinstance(r, dict) and r.get("rule_id")
                ],
                "birth_time_confidence": conf_map,
            }
            health_dom = next(
                (d for d in dom_list if isinstance(d, dict) and d.get("domain") == "health"),
                None,
            )
            pred["yearly_outlook"] = enrich_yearly_outlook_with_narratives(
                compute_10yr_outlook(k, engine(), cfg, ak, asc_sign, cur_yr - 3, years=11),
                current_year=cur_yr,
                asc_sign=asc_sign,
                planets=k.planets,
                current_year_evidence=cur_year_ev,
                birth_date=req.local.date(),
                health_domain_evidence=health_dom,
                birth_time_confidence=conf_map,
            )
            moon_p = next(p for p in k.planets if p["id"] == "MO")
            moon_sign = int(moon_p["sign"])
            tg_planets = (pred.get("transit_gate") or {}).get("planets") or {}
            ju_mh = (tg_planets.get("JU") or {}).get("house_from_moon")
            sa_mh = (tg_planets.get("SA") or {}).get("house_from_moon")
            vim_active = (pred.get("dasha_convergence") or {}).get("vimshottari") or []
            md_active = str(vim_active[0]) if vim_active else ""
            ad_active = str(vim_active[1]) if len(vim_active) > 1 else ""
            vp_sum = pred.get("varshaphal_summary") or {}
            pred["connective_insights"] = evaluate_connective_for_chart(
                asc_sign=asc_sign if stab["lagna"] == 1.0 else 0,
                moon_nakshatra_idx=int(moon_p["nakshatra"]),
                moon_pada=int(moon_p["pada"]),
                moon_sign=moon_sign,
                md_lord=md_active,
                ad_lord=ad_active,
                ju_moon_house=ju_mh,
                sa_moon_house=sa_mh,
                muntha_house=vp_sum.get("muntha_house") if stab["lagna"] == 1.0 else None,
                mudda_lord=vp_sum.get("active_mudda_lord"),
                limit=24,
            )
            if include_evidence_audit:
                audit = build_prediction_audit(k, pred, stab)
                audit["ranking_decisions"] = decisions
                audit["context_rules"] = context
                pred["evidence_audit"] = audit
                graph = audit["judgement_graph"]
            else:
                graph = build_integrated_evidence_graph(k, pred, stab)
            events = assess_events(pred, graph, stab, context)
            pred["event_judgements"] = events
            pred["event_references"] = event_reference_sources(
                {
                    rid
                    for event in events.values()
                    for rid in event.get("connective_reference_ids", [])
                }
            )
            if include_evidence_audit:
                end = prediction_instant + timedelta(days=research_window_days)
                contacts = audit["research_contacts"] = {}
                if stab["lagna"] == 1.0:
                    changes = (
                        scan_events(
                            engine(),
                            cfg,
                            float(julian_day_ut(prediction_instant)),
                            float(julian_day_ut(end)),
                            bodies=("JU", "SA"),
                            natal_lagna_sign=asc_sign,
                        )
                        if research_window_days
                        else []
                    )
                    for intent, event in events.items():
                        house = event["houses"][0]
                        contacts[intent] = timing_contacts(
                            house,
                            pred["normalized_facts"],
                            vim_active,
                            {p: tg_planets[p]["house_from_lagna"] for p in ("JU", "SA")},
                        )
                        if research_window_days:
                            contacts[intent]["windows"] = intersection_windows(
                                house,
                                pred,
                                pred["yearly_outlook"],
                                changes,
                                prediction_instant,
                                end,
                            )
                audit["research_status"] = "UNVALIDATED_EXCLUDED_FROM_SCORES"
            if enable_candidate_research:
                pred["candidate_research"] = research_snapshot(
                    k, pred, prediction_instant, engine(), cfg, req.gender
                )
            if timing_year is not None:
                from parashar.decision_intelligence.v68_judgement import annual_timing
                from parashar.decision_intelligence.v71_annual import weighted_report

                if not req.zone:
                    raise HTTPException(422, "Annual timing requires an IANA birth zone")
                try:
                    ZoneInfo(req.zone)
                except (ZoneInfoNotFoundError, ValueError) as exc:
                    raise HTTPException(422, "Invalid timing zone") from exc
                research = pred.get("candidate_research")
                matched = {r["rule_id"] for r in research["matched"]} if research else None
                stability = None
                if birth_time_interval_minutes:
                    stability = calculate_stability(
                        _to_birth_input(req), engine(), cfg, birth_time_interval_minutes
                    )
                pred["event_timing_v70"] = annual_timing(
                    k, engine(), cfg, timing_year, req.zone, matched, stability=stability
                )
                pred["event_timing_v71"] = weighted_report(pred["event_timing_v70"])
            return pred
        except EphemerisRangeError as e:
            raise HTTPException(422, {"code": e.code, "message": str(e)}) from e

    def attach_judgement(
        k: Kundali,
        pred: dict[str, Any],
        stab: dict[str, Any],
        question: str,
        context: list[dict[str, Any]],
        domain: str,
    ) -> None:
        ic = classify_intent(question)
        if ic["r03_restricted"] or domain != ic["domain"]:
            return
        graph = build_integrated_evidence_graph(k, pred, stab)
        event = assess_events(pred, graph, stab, context).get(ic["intent"])
        if event:
            refs = set(event.get("context_rule_ids", []))
            event["sources"] = [r for r in context if r["rule_id"] in refs]
            event["connective_references"] = event_reference_sources(
                set(event.get("connective_reference_ids", []))
            )
            pred["event_judgement"] = event

    @app.post("/v1/kundali/ask")
    def ask_question_endpoint(req: AskRequest) -> dict[str, Any]:
        if detect_distress(req.question):
            return safety_brief(req.lang)
        intent = classify_intent(req.question)
        target_dom = req.domain or intent["domain"]
        if target_dom == "general" and not req.domain:
            # Keep the older classifier's explicit bilingual health/education keywords.
            target_dom = classify_question(req.question)
        if target_dom not in {
            "career",
            "relationships",
            "family",
            "education",
            "wealth",
            "health",
            "general",
        }:
            raise HTTPException(422, "Unsupported decision domain")
        try:
            k, pred, stab, yearly, ranked = _prepare_decision_inputs(
                req, req.question, req.birth_time_interval_minutes, target_dom
            )
            if (
                target_dom in ("family", "general")
                or stab["lagna"] != 1.0
                or intent["r03_restricted"]
            ):
                brief = investigate_question(
                    question=req.question,
                    k=k,
                    pred=pred,
                    stability=stab,
                    yearly_outlook=yearly,
                    ranked_insights=ranked,
                    mode=req.mode,
                    lang=req.lang,
                    domain_override=target_dom,
                )
                if brief.get("r03_blocked"):
                    return brief
                brief["natal_indications"] = {
                    "supporting": [],
                    "qualifying": [],
                    "context": ranked if stab["lagna"] == 1.0 else [],
                }
                brief["birth_time_reliability"] = "HIGH" if stab["lagna"] == 1.0 else "LOW"
                brief["practical_considerations"] = {
                    "en": ["Check independent evidence before relying on an interpretation."],
                    "hi": ["व्याख्या पर भरोसा करने से पहले स्वतंत्र साक्ष्यों की जाँच करें।"],
                }
                return brief
            return build_decision_brief(
                question=req.question,
                pred=pred,
                confidence=stab,
                yearly_outlook=yearly,
                ranked_insights=ranked,
                domain_override=target_dom,
                judgement_framework=JUDGEMENT_FRAMEWORKS.get(target_dom, {}),
                contradiction_resolution=resolve_contradictions(ranked),
            )
        except EphemerisRangeError as e:
            raise HTTPException(422, {"code": e.code, "message": str(e)}) from e

    def _run_forecast(req: ForecastRequest) -> dict[str, Any]:
        k = run(req)
        cfg = EphemerisConfig(ayanamsa=req.ayanamsa, node=req.node)
        start = req.start_utc or k.birth_utc
        jd0 = float(julian_day_ut(start))
        jd1 = jd0 + req.days
        natal_lons = {p["id"]: float(p["longitude"]) for p in k.planets}
        moon = next(p for p in k.planets if p["id"] == "MO")
        rep = forecast_report(
            engine(),
            cfg,
            jd0,
            jd1,
            natal_lagna_sign=int(k.lagna["sign"]),
            natal_moon_sign=int(moon["sign"]),
            natal_lons=natal_lons,
            include_aspects=req.include_aspects,
        )
        m_start = req.start_utc or max(k.birth_utc, datetime.now(UTC))
        m_zone = req.zone or "UTC"
        m_start = m_start.astimezone(ZoneInfo(m_zone))
        rep["monthly_phaladesh"] = generate_rule_driven_monthly(
            k,
            engine(),
            cfg,
            latitude=req.latitude,
            longitude=req.longitude,
            zone=m_zone,
            start_year=m_start.year,
            start_month=m_start.month,
            months=12,
            gender=req.gender,
        )
        return rep

    @app.post("/v1/kundali/predictions/v27")
    def unified_predictions_v27(req: ForecastRequest) -> dict[str, Any]:
        k = run(req)
        cfg = EphemerisConfig(ayanamsa=req.ayanamsa, node=req.node)
        ref_dt = req.start_utc or max(k.birth_utc, datetime.now(UTC))
        m_zone = req.zone or "UTC"
        if ref_dt < k.birth_utc:
            raise PredictionDateError("The prediction instant precedes birth.")
        annual = build_unified_annual_v27(
            k,
            engine(),
            cfg,
            year=ref_dt.astimezone(ZoneInfo(m_zone)).year,
            latitude=req.latitude,
            longitude=req.longitude,
            zone=m_zone,
            gender=req.gender,
        )
        daily = build_daily_reading_v27(
            k,
            engine(),
            cfg,
            day_utc=ref_dt,
            latitude=req.latitude,
            longitude=req.longitude,
            zone=m_zone,
        )
        lifetime = build_lifetime_overview_v27(k, engine())
        return {
            "daily": daily,
            "monthly": annual["monthly_predictions"],
            "annual_24": annual,
            "lifetime": lifetime,
            "research_metrics_v28": compute_v28_research_metrics([]),
        }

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
            except Exception as exc:  # noqa: BLE001  # pragma: no cover
                jobs[job_id] = {"status": "FAILED", "error": str(exc)}

        bg.add_task(worker)
        return {"job_id": job_id, "status": "PENDING"}

    @app.get("/v1/forecast/jobs/{job_id}")
    def forecast_job_status(job_id: str) -> dict[str, Any]:
        if job_id not in jobs:
            raise HTTPException(404, {"code": "JOB_NOT_FOUND", "message": job_id})
        return {"job_id": job_id, **jobs[job_id]}

    @app.get("/v1/knowledge/specialist/{system}")
    def specialist_knowledge(system: str) -> dict[str, Any]:
        sys_u = system.strip().upper()
        if sys_u not in ("PRASNA", "MUHURTA", "TAJIKA", "SAMHITA"):
            raise HTTPException(404, {"code": "UNKNOWN_SYSTEM", "message": system})
        rules = load_specialist_bank(sys_u)  # type: ignore[arg-type]
        return {"system": sys_u, "count": len(rules), "rules": rules}

    @app.get("/v1/knowledge/bphs/coverage")
    def bphs_coverage() -> dict[str, Any]:
        """Live canonical 97-chapter BPHS Calculation vs Interpretive coverage & Tier-A gate."""
        audit = audit_tier_a_rules()
        return {
            "coverage": compute_bphs_coverage(),
            "tier_a_gate": {
                "tier_a_total": audit["tier_a_total"],
                "tier_a_compliant": audit["tier_a_compliant"],
                "tier_a_violations": audit["tier_a_violations"],
            },
        }

    @app.get("/v1/knowledge/compiled")
    def compiled_knowledge(
        rule_id: str | None = Query(default=None, alias="id"),
        bank: str | None = Query(default=None),
        group: str | None = Query(default=None),
        legacy_key: str | None = Query(default=None),
        include_drafts: bool = Query(default=False),
        limit: int = Query(default=50, ge=1, le=200),
    ) -> dict[str, Any]:
        """O(1) indexed lookup over the lossless compiled knowledge bank bundle."""
        if rule_id:
            found = compiled_kb.lookup_by_id(rule_id)
            if not found:
                raise HTTPException(404, {"code": "RULE_NOT_FOUND", "message": rule_id})
            return {"count": 1, "rules": [found]}
        if legacy_key:
            matches = compiled_kb.lookup_by_legacy_key(legacy_key)
            return {"count": len(matches), "rules": matches[:limit]}
        if bank:
            matches = compiled_kb.lookup_by_bank(bank, include_drafts=include_drafts)
            return {"count": len(matches), "rules": matches[:limit]}
        if group:
            matches = compiled_kb.lookup_by_group(group, include_drafts=include_drafts)
            return {"count": len(matches), "rules": matches[:limit]}
        return {
            "meta": {
                "schema_version": compiled_kb.meta["schema_version"],
                "total_rules": compiled_kb.meta["total_rules"],
                "unique_ids": compiled_kb.meta["unique_ids"],
                "source_count": compiled_kb.meta["source_count"],
                "group_counts": compiled_kb.meta["group_counts"],
                "bank_counts": compiled_kb.meta["bank_counts"],
                "integrity_ok": compiled_kb.verify_integrity(),
            }
        }

    @app.get("/v1/knowledge/connective")
    def connective_knowledge(
        bank: str | None = Query(default=None),
        include_drafts: bool = Query(default=False),
    ) -> dict[str, Any]:
        return load_connective_rules(bank=bank, include_drafts=include_drafts)

    @app.get("/v1/knowledge/connective/validate")
    def connective_validate() -> dict[str, Any]:
        return validate_connective_graph()

    @app.get("/v1/knowledge/guard")
    def knowledge_domain_guard(topic: str = Query(min_length=1)) -> dict[str, Any]:
        return check_excluded_domain(topic)

    @app.get("/v1/knowledge/legacy")
    def legacy_knowledge(
        source: str | None = Query(default=None),
        table: str | None = Query(default=None),
        q: str | None = Query(default=None),
        limit: int = Query(default=50, ge=1, le=500),
    ) -> dict[str, Any]:
        # L-1: Disabled pending legal/IP review of legacy imported corpus.
        raise HTTPException(
            410,
            {
                "code": "LEGACY_CORPUS_DISABLED",
                "message": "Endpoint disabled pending legal/IP review (L-1).",
            },
        )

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

    # --- Kundali & Report Management System (Library, Versioning & Presets) ---
    def selected_store(request: Request) -> LibraryStore:
        selected: LibraryStore = getattr(request.state, "private_store", store)
        return selected

    @profiles.get("/library/kundalis")
    def lib_list_kundalis(
        request: Request,
        q: str = Query(default=""),
        tag: str = Query(default=""),
        include_archived: bool = Query(default=False),
    ) -> list[dict[str, Any]]:
        return selected_store(request).list_kundalis(
            q=q, tag=tag, include_archived=include_archived
        )

    @profiles.post("/library/kundalis")
    def lib_save_kundali(request: Request, req: SaveKundaliRequest) -> dict[str, Any]:
        return selected_store(request).save_kundali(
            name=req.name,
            birth=req.birth.model_dump(mode="json"),
            calc_config=req.calc_config,
            mobile=req.mobile,
            tags=req.tags,
            favourite=req.favourite,
            notes=req.notes,
        )

    @profiles.get("/library/kundalis/{kid}")
    def lib_get_kundali(request: Request, kid: str) -> dict[str, Any]:
        item = selected_store(request).get_kundali(kid)
        if not item:
            raise HTTPException(404, {"code": "KUNDALI_NOT_FOUND", "message": kid})
        return item

    @profiles.patch("/library/kundalis/{kid}")
    def lib_update_kundali(request: Request, kid: str, req: UpdateKundaliRequest) -> dict[str, Any]:
        patch = req.model_dump(exclude_none=True, mode="json")
        item = selected_store(request).update_kundali(kid, patch)
        if not item:
            raise HTTPException(404, {"code": "KUNDALI_NOT_FOUND", "message": kid})
        return item

    @profiles.post("/library/kundalis/{kid}/duplicate")
    def lib_duplicate_kundali(request: Request, kid: str) -> dict[str, Any]:
        item = selected_store(request).duplicate_kundali(kid)
        if not item:
            raise HTTPException(404, {"code": "KUNDALI_NOT_FOUND", "message": kid})
        return item

    @profiles.delete("/library/kundalis/{kid}")
    def lib_delete_kundali(request: Request, kid: str) -> dict[str, Any]:
        if not selected_store(request).delete_kundali(kid):
            raise HTTPException(404, {"code": "KUNDALI_NOT_FOUND", "message": kid})
        return {"deleted": True, "id": kid}

    @profiles.post("/library/kundalis/compare")
    def lib_compare_kundalis(request: Request, req: CompareKundaliRequest) -> dict[str, Any]:
        ka = selected_store(request).get_kundali(req.kundali_id_a)
        kb = selected_store(request).get_kundali(req.kundali_id_b)
        if not ka or not kb:
            raise HTTPException(
                404, {"code": "KUNDALI_NOT_FOUND", "message": "One or both IDs missing"}
            )
        ba = BirthRequest.model_validate(ka["birth"])
        bb = BirthRequest.model_validate(kb["birth"])
        return {
            "profile_a": {"id": ka["id"], "name": ka["name"]},
            "profile_b": {"id": kb["id"], "name": kb["name"]},
            "synastry": build_synastry_brief(run(ba), run(bb)),
        }

    @profiles.get("/library/reports")
    def lib_list_reports(
        request: Request,
        kundali_id: str = Query(default=""),
        status: str = Query(default=""),
    ) -> list[dict[str, Any]]:
        return selected_store(request).list_reports(kundali_id=kundali_id, status=status)

    @profiles.post("/library/reports")
    def lib_create_report(request: Request, req: CreateReportRequest) -> dict[str, Any]:
        k_prof = selected_store(request).get_kundali(req.kundali_id)
        if not k_prof:
            raise HTTPException(404, {"code": "KUNDALI_NOT_FOUND", "message": req.kundali_id})
        breq = BirthRequest.model_validate(k_prof["birth"])
        k = run(breq)
        snap = {
            "lagna": k.lagna,
            "birth_utc": k.birth_utc.isoformat(),
            "ayanamsa": breq.ayanamsa,
            "bhava_system": breq.bhava_system,
        }
        return selected_store(request).create_report(
            kundali_id=req.kundali_id,
            title=req.title,
            report_type=req.report_type,
            language=req.language,
            created_by=req.created_by,
            reviewed_by=req.reviewed_by,
            organization=req.organization,
            calc_snapshot=snap,
            config=req.config,
            editorial=req.editorial,
            status=req.status,
        )

    @profiles.get("/library/reports/{rid}")
    def lib_get_report(request: Request, rid: str) -> dict[str, Any]:
        rep = selected_store(request).get_report(rid)
        if not rep:
            raise HTTPException(404, {"code": "REPORT_NOT_FOUND", "message": rid})
        return rep

    @profiles.post("/library/reports/{rid}/edit-editorial")
    def lib_edit_editorial(request: Request, rid: str, req: EditEditorialRequest) -> dict[str, Any]:
        rep = selected_store(request).add_report_version(
            rid,
            mode="EDITORIAL",
            title=req.title,
            status=req.status,
            editorial=req.editorial,
        )
        if not rep:
            raise HTTPException(404, {"code": "REPORT_NOT_FOUND", "message": rid})
        return rep

    @profiles.post("/library/reports/{rid}/regenerate")
    def lib_regenerate_report(request: Request, rid: str) -> dict[str, Any]:
        rep = selected_store(request).get_report(rid)
        if not rep:
            raise HTTPException(404, {"code": "REPORT_NOT_FOUND", "message": rid})
        k_prof = selected_store(request).get_kundali(rep["kundali_id"])
        if not k_prof:
            raise HTTPException(404, {"code": "KUNDALI_NOT_FOUND", "message": rep["kundali_id"]})
        breq = BirthRequest.model_validate(k_prof["birth"])
        k = run(breq)
        snap = {
            "lagna": k.lagna,
            "birth_utc": k.birth_utc.isoformat(),
            "ayanamsa": breq.ayanamsa,
            "bhava_system": breq.bhava_system,
        }
        updated = selected_store(request).add_report_version(
            rid,
            mode="RECALCULATED",
            status="Finalized",
            calc_snapshot=snap,
        )
        assert updated is not None
        return updated

    @profiles.post("/library/reports/{rid}/duplicate")
    def lib_duplicate_report(request: Request, rid: str) -> dict[str, Any]:
        rep = selected_store(request).duplicate_report(rid)
        if not rep:
            raise HTTPException(404, {"code": "REPORT_NOT_FOUND", "message": rid})
        return rep

    @profiles.get("/library/reports/{rid}/pdf")
    def lib_report_pdf(request: Request, rid: str) -> Response:
        rep = selected_store(request).get_report(rid)
        if not rep or not rep.get("versions"):
            raise HTTPException(404, {"code": "REPORT_NOT_FOUND", "message": rid})
        k_prof = selected_store(request).get_kundali(rep["kundali_id"])
        if not k_prof:
            raise HTTPException(404, {"code": "KUNDALI_NOT_FOUND", "message": rep["kundali_id"]})
        latest = rep["versions"][-1]
        cfg_map = latest["config"]
        breq = BirthRequest.model_validate(k_prof["birth"])
        lang_val: Literal["en", "hi"] = "en" if rep["language"] == "en" else "hi"
        rmeta = {
            "report_id": rep["id"],
            "version": rep["current_version"],
            "title": rep["title"],
            "created_by": rep["created_by"],
            "reviewed_by": rep["reviewed_by"],
            "organization": rep["organization"],
            "sections": cfg_map.get("sections", []),
            "editorial": latest["editorial"],
            "print_friendly": bool(cfg_map.get("print_friendly", False)),
            "watermark": cfg_map.get("watermark", ""),
        }
        pdf_bytes = _build_pdf_bytes(
            breq,
            lang=lang_val,
            display_zone=breq.zone or "Asia/Kolkata",
            extended=True,
            hide_provenance="provenance" not in (cfg_map.get("sections") or []),
            report_meta=rmeta,
        )
        return Response(
            pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f'attachment; filename="{rep["id"]}-v{rep["current_version"]}.pdf"'
            },
        )

    @profiles.get("/reports/verify/{rid}")
    def verify_report(request: Request, rid: str) -> dict[str, Any]:
        rep = selected_store(request).get_report(rid)
        if not rep or not rep.get("versions"):
            raise HTTPException(404, {"code": "REPORT_NOT_FOUND", "message": rid})
        latest = rep["versions"][-1]
        return {
            "verified": True,
            "report_id": rep["id"],
            "title": rep["title"],
            "version": rep["current_version"],
            "status": rep["status"],
            "data_hash": latest["data_hash"],
            "engine_version": latest["engine_version"],
            "rule_corpus_version": latest["rule_corpus_version"],
            "generated_at": latest["created_at"],
            "created_by": rep["created_by"],
            "reviewed_by": rep["reviewed_by"],
            "organization": rep["organization"],
        }

    app.include_router(profiles, prefix="/v1")
    app.include_router(
        profiles, prefix="/v1/account", dependencies=[Depends(accounts.select_library)]
    )

    @app.get("/v1/library/presets")
    def lib_list_presets() -> list[dict[str, Any]]:
        return store.list_presets()

    @app.post("/v1/library/presets")
    def lib_save_preset(req: SavePresetRequest) -> dict[str, Any]:
        return store.save_preset(req.name, req.config)

    @app.post("/v1/prasna/evaluate")
    def prasna_evaluate(req: PrasnaEvaluateRequest) -> dict[str, Any]:
        cfg = EphemerisConfig(ayanamsa=req.ayanamsa, node=req.node)
        return evaluate_prasna(
            query_utc=req.query_utc or datetime.now(UTC),
            latitude=req.latitude,
            longitude=req.longitude,
            eph=engine(),
            cfg=cfg,
            target_house=req.target_house,
            question=req.question,
        )

    @app.post("/v1/varshaphal/evaluate")
    def varshaphal_evaluate(req: VarshaphalEvaluateRequest) -> dict[str, Any]:
        k = run(req)
        cfg = EphemerisConfig(ayanamsa=req.ayanamsa, node=req.node)
        su = next(p for p in k.planets if p["id"] == "SU")
        birth_jd = float(julian_day_ut(k.birth_utc))
        return evaluate_tajika_varshaphal(
            engine(),
            cfg,
            float(su["longitude"]),
            int(k.lagna["sign"]),
            birth_jd,
            req.latitude,
            req.longitude,
            req.target_year,
            k.birth_utc.year,
        )

    def _prepare_decision_inputs(
        breq: BirthRequest,
        question: str,
        iv_min: int,
        domain_override: str | None = None,
    ) -> tuple[Kundali, dict[str, Any], dict[str, Any], list[dict[str, Any]], list[dict[str, Any]]]:
        k = run(breq)
        cfg = EphemerisConfig(ayanamsa=breq.ayanamsa, node=breq.node)
        decision_instant = datetime.now(UTC)
        pred = predict_comprehensive(
            k,
            engine(),
            cfg,
            breq.latitude,
            breq.longitude,
            as_of_utc=decision_instant,
            gender=breq.gender,
        )
        stab = calculate_stability(
            _to_birth_input(breq), engine(), cfg, iv_min, period_instant=decision_instant
        )
        pred["dasha_reading"] = dasha_reading(k, pred, stab)
        conf_map = {f"confidence.{ck}": float(stab[ck]) for ck in STABILITY_KEYS}
        pred["normalized_facts"].update(conf_map)
        domain = domain_override or classify_intent(question)["domain"]
        context: list[dict[str, Any]] = []
        ranked = evaluate_ranked_knowledge_bank(
            pred["normalized_facts"],
            confidence_map=conf_map,
            limit=8,
            primary_domain=domain,
            context=context,
        )
        asc_sign = int(k.lagna["sign"])
        psigns = {p["id"]: int(p["sign"]) for p in k.planets if p["id"] in GRAHAS_7}
        ak = ashtakavarga(asc_sign, psigns)
        yearly = enrich_yearly_outlook_with_narratives(
            compute_10yr_outlook(
                k, engine(), cfg, ak, asc_sign, decision_instant.year - 3, years=11
            ),
            current_year=decision_instant.year,
            asc_sign=asc_sign,
            planets=k.planets,
            birth_date=breq.local.date(),
            birth_time_confidence=conf_map,
        )
        attach_judgement(k, pred, stab, question, context, domain)
        return k, pred, stab, yearly, ranked

    @app.post("/v1/decision/investigate")
    def decision_investigate(req: AskRequest) -> dict[str, Any]:
        if detect_distress(req.question):
            return safety_brief(req.lang)
        k, pred, stab, yearly, ranked = _prepare_decision_inputs(
            req, req.question, req.birth_time_interval_minutes
        )
        return investigate_question(
            question=req.question,
            k=k,
            pred=pred,
            stability=stab,
            yearly_outlook=yearly,
            ranked_insights=ranked,
            mode=req.mode,
            lang=req.lang,
        )

    @app.post("/v1/decision/chat")
    def decision_chat(req: ChatRequest) -> dict[str, Any]:
        breq = req.birth
        if breq is None and req.kundali_id:
            prof = store.get_kundali(req.kundali_id)
            if not prof:
                raise HTTPException(404, {"code": "KUNDALI_NOT_FOUND", "message": req.kundali_id})
            breq = BirthRequest.model_validate(prof["birth"])
        if breq is None:
            raise HTTPException(
                422, {"code": "BIRTH_REQUIRED", "message": "Provide birth or kundali_id"}
            )
        k, pred, stab, yearly, ranked = _prepare_decision_inputs(
            breq, req.message, req.birth_time_interval_minutes
        )
        return conv_mgr.reply(
            session_id=req.session_id,
            kundali_id=req.kundali_id,
            message=req.message,
            k=k,
            pred=pred,
            stability=stab,
            yearly_outlook=yearly,
            ranked_insights=ranked,
            mode=req.mode,
            lang=req.lang,
        )

    def _actor(
        authorization: str | None,
        x_actor_id: str | None,
        x_actor_role: str | None,
    ) -> tuple[str, str]:
        try:
            return resolve_actor(
                authorization=authorization,
                x_actor_id=x_actor_id,
                x_actor_role=x_actor_role,
            )
        except AuthError as exc:
            raise HTTPException(401, {"code": "UNAUTHORIZED", "message": str(exc)}) from exc

    @app.get("/v1/health/ready")
    def health_ready() -> dict[str, Any]:
        ephem_ok = engine() is not None
        kb_ok = len(kb_rules) > 0
        db_ok = len(store.list_presets()) >= 6
        return {
            "status": "READY" if (ephem_ok and kb_ok and db_ok) else "DEGRADED",
            "checks": {"ephemeris": ephem_ok, "knowledge_bank": kb_ok, "database": db_ok},
            "kb_hash": kb_hash[:16],
        }

    # --- Sprint 6: Client Management, Consultation Copilot, Sharing & Workspace ---
    @app.post("/v1/clients")
    def create_client(
        body: dict[str, Any],
        authorization: str | None = Header(default=None),
        x_actor_id: str = Header(default="default"),
        x_actor_role: str = Header(default="ASTROLOGER"),
    ) -> dict[str, Any]:
        aid, _ = _actor(authorization, x_actor_id, x_actor_role)
        return plat.create_client(
            name=str(body.get("name", "Client")),
            contact=dict(body.get("contact") or {}),
            consent=bool(body.get("consent", True)),
            notes=str(body.get("notes", "")),
            tags=list(body.get("tags") or ["Client"]),
            kundali_ids=list(body.get("kundali_ids") or []),
            created_by=aid,
            assigned_astrologer=str(body.get("assigned_astrologer", aid)),
        )

    @app.get("/v1/clients")
    def list_clients(
        authorization: str | None = Header(default=None),
        x_actor_id: str = Header(default="default"),
        x_actor_role: str = Header(default="ASTROLOGER"),
    ) -> list[dict[str, Any]]:
        aid, role = _actor(authorization, x_actor_id, x_actor_role)
        return plat.list_clients(actor_id=aid, actor_role=role)

    @app.get("/v1/clients/{cid}")
    def get_client(
        cid: str,
        authorization: str | None = Header(default=None),
        x_actor_id: str = Header(default="default"),
        x_actor_role: str = Header(default="ASTROLOGER"),
    ) -> dict[str, Any]:
        aid, role = _actor(authorization, x_actor_id, x_actor_role)
        try:
            item = plat.get_client(cid, actor_id=aid, actor_role=role)
        except AccessDeniedError as exc:
            raise HTTPException(403, {"code": "ACCESS_DENIED", "message": str(exc)}) from exc
        if not item:
            raise HTTPException(404, {"code": "CLIENT_NOT_FOUND", "message": cid})
        return item

    @app.patch("/v1/clients/{cid}")
    def update_client(
        cid: str,
        body: dict[str, Any],
        authorization: str | None = Header(default=None),
        x_actor_id: str = Header(default="default"),
        x_actor_role: str = Header(default="ASTROLOGER"),
    ) -> dict[str, Any]:
        aid, role = _actor(authorization, x_actor_id, x_actor_role)
        try:
            item = plat.update_client(cid, body, actor_id=aid, actor_role=role)
        except AccessDeniedError as exc:
            raise HTTPException(403, {"code": "ACCESS_DENIED", "message": str(exc)}) from exc
        if not item:
            raise HTTPException(404, {"code": "CLIENT_NOT_FOUND", "message": cid})
        return item

    @app.post("/v1/consultations")
    def create_consultation(
        body: dict[str, Any],
        authorization: str | None = Header(default=None),
        x_actor_id: str = Header(default="default"),
        x_actor_role: str = Header(default="ASTROLOGER"),
    ) -> dict[str, Any]:
        aid, _ = _actor(authorization, x_actor_id, x_actor_role)
        cid = str(body.get("client_id", ""))
        kid = str(body.get("kundali_id", ""))
        q = str(body.get("question", ""))
        k_prof = store.get_kundali(kid)
        if not k_prof:
            raise HTTPException(404, {"code": "KUNDALI_NOT_FOUND", "message": kid})
        breq = BirthRequest.model_validate(k_prof["birth"])
        k, pred, stab, yearly, ranked = _prepare_decision_inputs(breq, q, 15)
        inv = investigate_question(
            question=q,
            k=k,
            pred=pred,
            stability=stab,
            yearly_outlook=yearly,
            ranked_insights=ranked,
            mode="scholar",
            lang="en",
        )
        return plat.create_consultation(
            client_id=cid,
            kundali_id=kid,
            question=q,
            investigation=inv,
            astrologer_notes=str(body.get("astrologer_notes", "")),
            follow_up_date=str(body.get("follow_up_date", "")),
            follow_up_questions=list(body.get("follow_up_questions") or []),
            created_by=aid,
        )

    @app.get("/v1/consultations")
    def list_consultations(
        client_id: str = Query(default=""),
        authorization: str | None = Header(default=None),
        x_actor_id: str = Header(default="default"),
        x_actor_role: str = Header(default="ASTROLOGER"),
    ) -> list[dict[str, Any]]:
        aid, role = _actor(authorization, x_actor_id, x_actor_role)
        return plat.list_consultations(client_id=client_id, actor_id=aid, actor_role=role)

    @app.get("/v1/consultations/{con_id}")
    def get_consultation(
        con_id: str,
        authorization: str | None = Header(default=None),
        x_actor_id: str = Header(default="default"),
        x_actor_role: str = Header(default="ASTROLOGER"),
    ) -> dict[str, Any]:
        aid, role = _actor(authorization, x_actor_id, x_actor_role)
        try:
            item = plat.get_consultation(con_id, actor_id=aid, actor_role=role)
        except AccessDeniedError as exc:
            raise HTTPException(403, {"code": "ACCESS_DENIED", "message": str(exc)}) from exc
        if not item:
            raise HTTPException(404, {"code": "CONSULTATION_NOT_FOUND", "message": con_id})
        return item

    @app.patch("/v1/consultations/{con_id}")
    def update_consultation(
        con_id: str,
        body: dict[str, Any],
        authorization: str | None = Header(default=None),
        x_actor_id: str = Header(default="default"),
        x_actor_role: str = Header(default="ASTROLOGER"),
    ) -> dict[str, Any]:
        aid, role = _actor(authorization, x_actor_id, x_actor_role)
        try:
            item = plat.update_consultation(con_id, body, actor_id=aid, actor_role=role)
        except AccessDeniedError as exc:
            raise HTTPException(403, {"code": "ACCESS_DENIED", "message": str(exc)}) from exc
        if not item:
            raise HTTPException(404, {"code": "CONSULTATION_NOT_FOUND", "message": con_id})
        return item

    @app.post("/v1/reports/{rid}/share")
    def share_report(
        rid: str,
        body: dict[str, Any] | None = None,
        authorization: str | None = Header(default=None),
        x_actor_id: str = Header(default="default"),
        x_actor_role: str = Header(default="ASTROLOGER"),
    ) -> dict[str, Any]:
        aid, _ = _actor(authorization, x_actor_id, x_actor_role)
        if not store.get_report(rid):
            raise HTTPException(404, {"code": "REPORT_NOT_FOUND", "message": rid})
        cfg_b = body or {}
        return plat.create_share_link(
            report_id=rid,
            created_by=aid,
            is_public=bool(cfg_b.get("is_public", False)),
            ttl_hours=int(cfg_b.get("ttl_hours", 72)),
        )

    @app.get("/v1/share/{token}")
    def resolve_share(token: str) -> dict[str, Any]:
        try:
            link = plat.resolve_share_link(token)
        except ShareExpiredOrRevokedError as exc:
            raise HTTPException(410, {"code": "SHARE_UNAVAILABLE", "message": str(exc)}) from exc
        if not link:
            raise HTTPException(404, {"code": "SHARE_NOT_FOUND", "message": token})
        rep = store.get_report(link["report_id"])
        return {"share": link, "report": rep}

    @app.post("/v1/share/{token}/revoke")
    def revoke_share(
        token: str,
        authorization: str | None = Header(default=None),
        x_actor_id: str = Header(default="default"),
        x_actor_role: str = Header(default="ASTROLOGER"),
    ) -> dict[str, Any]:
        aid, role = _actor(authorization, x_actor_id, x_actor_role)
        try:
            ok = plat.revoke_share_link(token, actor_id=aid, actor_role=role)
        except AccessDeniedError as exc:
            raise HTTPException(403, {"code": "ACCESS_DENIED", "message": str(exc)}) from exc
        if not ok:
            raise HTTPException(404, {"code": "SHARE_NOT_FOUND", "message": token})
        return {"revoked": True, "token": token}

    @app.get("/v1/workspace/dashboard")
    def workspace_dashboard(
        authorization: str | None = Header(default=None),
        x_actor_id: str = Header(default="default"),
        x_actor_role: str = Header(default="ASTROLOGER"),
    ) -> dict[str, Any]:
        aid, role = _actor(authorization, x_actor_id, x_actor_role)
        kundalis = store.list_kundalis()
        reports = store.list_reports()
        clients = plat.list_clients(actor_id=aid, actor_role=role)
        consults = plat.list_consultations(actor_id=aid, actor_role=role)
        return {
            "modes": ["STANDARD", "PROFESSIONAL"],
            "counts": {
                "clients": len(clients),
                "kundalis": len(kundalis),
                "reports": len(reports),
                "consultations": len(consults),
            },
            "recent_kundalis": kundalis[:5],
            "recent_reports": reports[:5],
            "upcoming_follow_ups": [c for c in consults if c.get("follow_up_date")][:5],
            "favourites": [k for k in kundalis if k.get("favourite")][:5],
            "presets": store.list_presets(),
        }

    return app
