"""Retrospective timing-window harness for historical (Rodden AA/A) cases.

For each scored case the engine computes the natal chart, splits the observed life span
into Vimshottari antardasha (MD/AD) windows, and asks ``predict_comprehensive`` (the same
callable behind ``/v1/kundali/predict``) for each engine domain's ``activation_score`` at
the window midpoint. A window is *flagged* for a domain when that score is at or above the
threshold; the score is treated as the engine's stated confidence.

An event is a hit when its date falls inside a flagged window of its domain. Events with
month or year precision score the fraction of their interval covered by flagged windows.
Hit rates are compared with two null baselines on the same windows: uniform random event
placement (seeded) and an age-preserving shuffle of same-domain events between cases.

Synthetic cases are scored on a separate smoke track and never enter published metrics.

CLI::

    python -m parashar.validation.harness --cases DIR [--cases DIR2] --out report.json
"""

from __future__ import annotations

import argparse
import json
import random
import sys
import zlib
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

from parashar.astrocore.dasha import to_datetime
from parashar.astrocore.kundali import BirthInput, compute_kundali
from parashar.astrocore.predictor import predict_comprehensive
from parashar.contracts.ports import EphemerisConfig, EphemerisPort
from parashar.validation.cases import (
    EVENT_DOMAINS,
    event_interval,
    load_cases,
    scoring_eligibility,
    validate_case,
)
from parashar.validation.metrics import (
    brier_score,
    expected_calibration_error,
    reliability_table,
    wilson_ci,
)

HARNESS_VERSION = "1.0"
MIN_CASES_TO_PUBLISH = 30
DEFAULT_THRESHOLD = 0.5
DEFAULT_SEED = 20261207
RANDOM_BASELINE_DRAWS = 200
INSUFFICIENT = "INSUFFICIENT_DATA"
NOT_PUBLISHED_SYNTHETIC = "NOT_PUBLISHED_SYNTHETIC"

# Event domain -> engine domain in predict_comprehensive. None = engine has no such domain.
ENGINE_DOMAIN_MAP: dict[str, str | None] = {
    "career": "career",
    "finance": "wealth",
    "marriage": "relationships",
    "education": "education",
    "health": "health",
    "children": None,
    "relocation": None,
    "longevity": None,
    "legal": None,
}


@dataclass(frozen=True)
class Window:
    """One Vimshottari MD/AD window clipped to the observed span."""

    start: datetime
    end: datetime
    lords: tuple[str, ...]
    confidence: dict[str, float]


@dataclass(frozen=True)
class EventSpan:
    """One life event as a UTC interval plus its age offset from birth."""

    case_id: str
    event_id: str
    domain: str
    start: datetime
    end: datetime
    age_seconds: float


@dataclass
class CaseRun:
    """Engine windows and events for one case at one birth-time shift."""

    case_id: str
    birth_utc: datetime
    obs_end: datetime
    windows: list[Window]
    events: list[EventSpan] = field(default_factory=list)


def _seconds(a: datetime, b: datetime) -> float:
    return (b - a).total_seconds()


def _overlap(a0: datetime, a1: datetime, b0: datetime, b1: datetime) -> float:
    return max(0.0, _seconds(max(a0, b0), min(a1, b1)))


def compute_case_run(
    case: dict[str, Any],
    eph: EphemerisPort,
    cfg: EphemerisConfig,
    shift_minutes: float = 0.0,
) -> CaseRun:
    """Compute chart + domain-confidence windows for a case, optionally shifting birth time."""
    b = case["birth"]
    local = datetime.fromisoformat(str(b["local_time"])) + timedelta(minutes=shift_minutes)
    lat, lon = float(b["latitude"]), float(b["longitude"])
    inp = BirthInput(local=local, latitude=lat, longitude=lon, zone=str(b["zone"]))
    k = compute_kundali(inp, eph, cfg, include_panchang=False)
    birth_utc = k.birth_utc if k.birth_utc.tzinfo else k.birth_utc.replace(tzinfo=UTC)
    zone = ZoneInfo(str(b["zone"]))
    ect = datetime.fromisoformat(str(case["events_complete_through"])) + timedelta(days=1)
    obs_end = ect.replace(tzinfo=zone).astimezone(UTC)
    gender = str(case.get("gender", "O"))
    windows: list[Window] = []
    for maha in k.dasha.maha:
        for antar in maha.children:
            s = to_datetime(birth_utc, antar.start)
            e = to_datetime(birth_utc, antar.end)
            s, e = max(s, birth_utc), min(e, obs_end)
            if e <= s:
                continue
            mid = s + (e - s) / 2
            pred = predict_comprehensive(k, eph, cfg, lat, lon, as_of_utc=mid, gender=gender)
            conf = {str(d["domain"]): float(d["activation_score"]) for d in pred["domains"]}
            windows.append(Window(s, e, tuple(antar.lords), conf))
    run = CaseRun(str(case["case_id"]), birth_utc, obs_end, windows)
    for ev in case["events"]:
        s0, e0 = event_interval(str(ev["date"]), str(ev["date_precision"]))
        s1 = s0.replace(tzinfo=zone).astimezone(UTC)
        e1 = e0.replace(tzinfo=zone).astimezone(UTC)
        run.events.append(
            EventSpan(
                run.case_id,
                str(ev["event_id"]),
                str(ev["domain"]),
                s1,
                e1,
                _seconds(birth_utc, s1),
            )
        )
    return run


def coverage(
    start: datetime, end: datetime, windows: Sequence[Window], eng: str, threshold: float
) -> float:
    """Fraction of [start, end) inside windows flagged for engine domain ``eng``."""
    total = _seconds(start, end)
    if total <= 0:
        return 0.0
    inside = sum(
        _overlap(start, end, w.start, w.end)
        for w in windows
        if w.confidence.get(eng, 0.0) >= threshold
    )
    return min(1.0, inside / total)


def _random_baseline(run: CaseRun, ev: EventSpan, eng: str, threshold: float, seed: int) -> float:
    length = _seconds(ev.start, ev.end)
    span = _seconds(run.birth_utc, run.obs_end) - length
    if span <= 0:
        return coverage(ev.start, ev.end, run.windows, eng, threshold)
    rng = random.Random(seed ^ zlib.crc32(f"{run.case_id}:{ev.event_id}".encode()))
    tot = 0.0
    for _ in range(RANDOM_BASELINE_DRAWS):
        s = run.birth_utc + timedelta(seconds=rng.uniform(0.0, span))
        tot += coverage(s, s + timedelta(seconds=length), run.windows, eng, threshold)
    return tot / RANDOM_BASELINE_DRAWS


def _shuffle_baseline(
    run: CaseRun, ev: EventSpan, eng: str, threshold: float, pool: Sequence[EventSpan]
) -> float | None:
    """Mean coverage when other cases' same-domain event ages are placed on this chart."""
    vals: list[float] = []
    for other in pool:
        if other.case_id == run.case_id or other.domain != ev.domain:
            continue
        s = run.birth_utc + timedelta(seconds=other.age_seconds)
        e = s + (other.end - other.start)
        if s < run.birth_utc or e > run.obs_end:
            continue
        vals.append(coverage(s, e, run.windows, eng, threshold))
    return sum(vals) / len(vals) if vals else None


def _window_outcomes(run: CaseRun, domain: str, eng: str) -> tuple[list[float], list[float]]:
    """Per-window (stated confidence, outcome) pairs for one event domain."""
    probs: list[float] = []
    ys: list[float] = []
    evs = [e for e in run.events if e.domain == domain]
    for w in run.windows:
        y = 0.0
        for e in evs:
            length = _seconds(e.start, e.end)
            if length > 0:
                y = max(y, _overlap(e.start, e.end, w.start, w.end) / length)
        probs.append(w.confidence.get(eng, 0.0))
        ys.append(y)
    return probs, ys


def score_track(
    runs: Sequence[CaseRun],
    threshold: float,
    seed: int,
    track: str,
) -> dict[str, Any]:
    """Per-domain and overall metrics for one track (PUBLISHED or SYNTHETIC_SMOKE)."""
    pool = [e for r in runs for e in r.events]
    per_domain: dict[str, Any] = {}
    all_hits: list[float] = []
    all_rand: list[float] = []
    all_shuf: list[float] = []
    all_p: list[float] = []
    all_y: list[float] = []
    for domain in EVENT_DOMAINS:
        eng = ENGINE_DOMAIN_MAP[domain]
        cases_with = sorted({r.case_id for r in runs for e in r.events if e.domain == domain})
        n_events = sum(1 for r in runs for e in r.events if e.domain == domain)
        if eng is None:
            per_domain[domain] = {
                "status": "NO_ENGINE_DOMAIN",
                "engine_domain": None,
                "n_cases": len(cases_with),
                "n_events": n_events,
            }
            continue
        hits: list[float] = []
        rand: list[float] = []
        shuf: list[float] = []
        probs: list[float] = []
        ys: list[float] = []
        flagged_time = 0.0
        span_time = 0.0
        for r in runs:
            for ev in (e for e in r.events if e.domain == domain):
                hits.append(coverage(ev.start, ev.end, r.windows, eng, threshold))
                rand.append(_random_baseline(r, ev, eng, threshold, seed))
                sb = _shuffle_baseline(r, ev, eng, threshold, pool)
                if sb is not None:
                    shuf.append(sb)
            if any(e.domain == domain for e in r.events):
                p, y = _window_outcomes(r, domain, eng)
                probs.extend(p)
                ys.extend(y)
                span_time += _seconds(r.birth_utc, r.obs_end)
                flagged_time += sum(
                    _seconds(w.start, w.end)
                    for w in r.windows
                    if w.confidence.get(eng, 0.0) >= threshold
                )
        per_domain[domain] = _summarise(
            hits,
            rand,
            shuf,
            probs,
            ys,
            len(cases_with),
            track,
            flagged_fraction=(flagged_time / span_time) if span_time else None,
            engine_domain=eng,
        )
        all_hits += hits
        all_rand += rand
        all_shuf += shuf
        all_p += probs
        all_y += ys
    overall = _summarise(
        all_hits,
        all_rand,
        all_shuf,
        all_p,
        all_y,
        len(runs),
        track,
        flagged_fraction=None,
        engine_domain=None,
    )
    return {"track": track, "n_cases": len(runs), "domains": per_domain, "overall": overall}


def _summarise(
    hits: Sequence[float],
    rand: Sequence[float],
    shuf: Sequence[float],
    probs: Sequence[float],
    ys: Sequence[float],
    n_cases: int,
    track: str,
    flagged_fraction: float | None,
    engine_domain: str | None,
) -> dict[str, Any]:
    n = len(hits)
    hit_rate = sum(hits) / n if n else None
    lo, hi = wilson_ci(sum(hits), n) if n else (None, None)
    b_rand = sum(rand) / len(rand) if rand else None
    b_shuf = sum(shuf) / len(shuf) if shuf else None
    baseline = b_shuf if b_shuf is not None else b_rand
    lift = (hit_rate / baseline) if (hit_rate is not None and baseline) else None
    if track == "SYNTHETIC_SMOKE":
        published: object = NOT_PUBLISHED_SYNTHETIC
        status = NOT_PUBLISHED_SYNTHETIC
    elif n == 0 or n_cases < MIN_CASES_TO_PUBLISH:
        published = INSUFFICIENT
        status = INSUFFICIENT
    else:
        published = round(hit_rate, 4) if hit_rate is not None else INSUFFICIENT
        status = "PUBLISHED"
    return {
        "status": status,
        "engine_domain": engine_domain,
        "n_cases": n_cases,
        "n_events": n,
        "published_hit_rate": published,
        "hit_rate": hit_rate,
        "hit_rate_wilson95": [lo, hi],
        "baseline_random_uniform": b_rand,
        "baseline_age_shuffle": b_shuf,
        "baseline_used": "age_shuffle" if b_shuf is not None else "random_uniform",
        "lift": lift,
        "flagged_time_fraction": flagged_fraction,
        "n_windows": len(probs),
        "brier": brier_score(probs, ys),
        "ece": expected_calibration_error(probs, ys),
        "reliability": reliability_table(probs, ys),
    }


def sensitivity(
    base: Sequence[CaseRun],
    shifted: dict[str, tuple[CaseRun, CaseRun] | None],
    threshold: float,
) -> dict[str, Any]:
    """Hit-rate at -u/0/+u and fraction of events whose hit status (cov>=0.5) flips."""
    out: dict[str, Any] = {}
    for domain in EVENT_DOMAINS:
        eng = ENGINE_DOMAIN_MAP[domain]
        if eng is None:
            continue
        cov0: list[float] = []
        covm: list[float] = []
        covp: list[float] = []
        flips = 0
        for r in base:
            pair = shifted.get(r.case_id)
            if pair is None:
                continue
            rm, rp = pair
            for ev, evm, evp in zip(r.events, rm.events, rp.events, strict=True):
                if ev.domain != domain:
                    continue
                c0 = coverage(ev.start, ev.end, r.windows, eng, threshold)
                cm = coverage(evm.start, evm.end, rm.windows, eng, threshold)
                cp = coverage(evp.start, evp.end, rp.windows, eng, threshold)
                cov0.append(c0)
                covm.append(cm)
                covp.append(cp)
                if (cm >= 0.5) != (c0 >= 0.5) or (cp >= 0.5) != (c0 >= 0.5):
                    flips += 1
        n = len(cov0)
        out[domain] = {
            "n_events": n,
            "hit_rate_minus_u": sum(covm) / n if n else None,
            "hit_rate_nominal": sum(cov0) / n if n else None,
            "hit_rate_plus_u": sum(covp) / n if n else None,
            "event_flip_rate": flips / n if n else None,
        }
    return out


def audit_manifest(manifest_path: Path) -> dict[str, Any]:
    """Report each manifest chart's fixture/label files as PRESENT or MISSING (never a pass)."""
    if not manifest_path.is_file():
        return {"manifest": str(manifest_path), "status": "MISSING", "charts": []}
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    root = manifest_path.parent
    rows: list[dict[str, Any]] = []
    for ch in manifest.get("charts", []):
        row: dict[str, Any] = {"chart_id": ch.get("chart_id")}
        for key in ("fixture_ref", "expert_label_ref"):
            ref = ch.get(key)
            row[key] = ref
            row[key.replace("_ref", "_status")] = (
                "PRESENT" if ref and (root / str(ref)).is_file() else "MISSING"
            )
        row["scorable"] = row["fixture_status"] == "PRESENT" and (
            row["expert_label_status"] == "PRESENT"
        )
        rows.append(row)
    missing_fx = sum(1 for r in rows if r["fixture_status"] == "MISSING")
    missing_lb = sum(1 for r in rows if r["expert_label_status"] == "MISSING")
    return {
        "manifest": str(manifest_path),
        "status": "INCOMPLETE" if (missing_fx or missing_lb) else "COMPLETE",
        "charts_total": len(rows),
        "fixtures_missing": missing_fx,
        "expert_labels_missing": missing_lb,
        "charts_scorable": sum(1 for r in rows if r["scorable"]),
        "charts": rows,
    }


def run_harness(
    case_dirs: Iterable[Path],
    eph: EphemerisPort,
    cfg: EphemerisConfig | None = None,
    threshold: float = DEFAULT_THRESHOLD,
    seed: int = DEFAULT_SEED,
    with_sensitivity: bool = True,
    manifest_path: Path | None = None,
) -> dict[str, Any]:
    """Validate, score and summarise all cases found in ``case_dirs``."""
    config = cfg or EphemerisConfig()
    rejected: list[dict[str, Any]] = []
    tracks: dict[str, list[tuple[dict[str, Any], CaseRun]]] = {
        "PUBLISHED": [],
        "SYNTHETIC_SMOKE": [],
    }
    seen_ids: set[str] = set()
    for d in case_dirs:
        for path, raw in load_cases(Path(d)):
            if isinstance(raw, dict) and "__parse_error__" in raw:
                rejected.append(
                    {"file": str(path), "reason": f"JSON_PARSE_ERROR: {raw['__parse_error__']}"}
                )
                continue
            errs = validate_case(raw)
            if errs:
                rejected.append({"file": str(path), "reason": "SCHEMA_INVALID", "errors": errs})
                continue
            assert isinstance(raw, dict)
            cid = str(raw["case_id"])
            if cid in seen_ids:
                rejected.append({"file": str(path), "reason": f"DUPLICATE_CASE_ID {cid}"})
                continue
            seen_ids.add(cid)
            elig = scoring_eligibility(raw)
            if not elig.scored:
                rejected.append({"file": str(path), "case_id": cid, "reason": elig.reason})
                continue
            tracks[elig.track].append((raw, compute_case_run(raw, eph, config)))
    report: dict[str, Any] = {
        "harness_version": HARNESS_VERSION,
        "generated_utc": datetime.now(UTC).replace(microsecond=0).isoformat(),
        "method": {
            "window_unit": "VIMSHOTTARI_ANTARDASHA",
            "confidence_source": "predict_comprehensive.domains[].activation_score at window midpoint",
            "flag_threshold": threshold,
            "seed": seed,
            "random_baseline_draws": RANDOM_BASELINE_DRAWS,
            "min_cases_to_publish": MIN_CASES_TO_PUBLISH,
            "engine_domain_map": ENGINE_DOMAIN_MAP,
            "ayanamsa": config.ayanamsa,
            "node": config.node,
        },
        "rejected": rejected,
        "tracks": {},
    }
    for name, items in tracks.items():
        runs = [r for _, r in items]
        summary = score_track(runs, threshold, seed, name)
        summary["case_ids"] = [r.case_id for r in runs]
        if with_sensitivity and runs:
            shifted: dict[str, tuple[CaseRun, CaseRun] | None] = {}
            for case, r in items:
                u = float(case["birth"]["time_uncertainty_minutes"])
                shifted[r.case_id] = (
                    None
                    if u <= 0
                    else (
                        compute_case_run(case, eph, config, -u),
                        compute_case_run(case, eph, config, u),
                    )
                )
            summary["birth_time_sensitivity"] = sensitivity(runs, shifted, threshold)
        report["tracks"][name] = summary
    pub = report["tracks"]["PUBLISHED"]["overall"]
    report["published_hit_rate"] = pub["published_hit_rate"]
    if manifest_path is not None:
        report["manifest_audit"] = audit_manifest(manifest_path)
    return report


def _fmt(v: object, pct: bool = False) -> str:
    if v is None:
        return "–"
    if isinstance(v, float):
        return f"{v * 100:.1f}%" if pct else f"{v:.3f}"
    return str(v)


def render_markdown(report: dict[str, Any]) -> str:
    """Human-readable summary of a harness report."""
    lines = [
        "# Historical Jyotish timing-window validation",
        "",
        (
            f"Harness {report['harness_version']}, generated {report['generated_utc']}. "
            f"Flag threshold {report['method']['flag_threshold']}, seed {report['method']['seed']}."
        ),
        "",
        (
            f"**Published overall hit rate: {report['published_hit_rate']}** "
            f"(needs >= {MIN_CASES_TO_PUBLISH} scored Rodden AA/A cases per domain)."
        ),
        "",
    ]
    for name, t in report["tracks"].items():
        title = (
            "Published track (real Rodden AA/A cases)"
            if name == "PUBLISHED"
            else ("Synthetic smoke track (NOT real data, never published)")
        )
        lines += [f"## {title}", "", f"Cases: {t['n_cases']}", ""]
        lines += [
            (
                "| Domain | Status | Cases | Events | Hit rate | Wilson 95% | Baseline | Lift "
                "| Brier | ECE |"
            ),
            "|---|---|---|---|---|---|---|---|---|---|",
        ]
        rows = list(t["domains"].items()) + [("OVERALL", t["overall"])]
        for dom, m in rows:
            if m["status"] == "NO_ENGINE_DOMAIN":
                lines.append(
                    f"| {dom} | NO_ENGINE_DOMAIN | {m['n_cases']} | {m['n_events']} "
                    "| – | – | – | – | – | – |"
                )
                continue
            lo, hi = m["hit_rate_wilson95"]
            ci = "–" if lo is None else f"{lo * 100:.1f}–{hi * 100:.1f}%"
            lines.append(
                f"| {dom} | {m['status']} | {m['n_cases']} | {m['n_events']} "
                f"| {_fmt(m['hit_rate'], True)} | {ci} | {_fmt(m['baseline_age_shuffle'] if m['baseline_used'] == 'age_shuffle' else m['baseline_random_uniform'], True)} "
                f"| {_fmt(m['lift'])} | {_fmt(m['brier'])} | {_fmt(m['ece'])} |"
            )
        sens = t.get("birth_time_sensitivity")
        if sens:
            lines += [
                "",
                "Birth-time sensitivity (hit rate at -u / nominal / +u, event flip rate):",
                "",
                "| Domain | -u | nominal | +u | flip rate |",
                "|---|---|---|---|---|",
            ]
            for dom, s in sens.items():
                lines.append(
                    f"| {dom} | {_fmt(s['hit_rate_minus_u'], True)} | "
                    f"{_fmt(s['hit_rate_nominal'], True)} | {_fmt(s['hit_rate_plus_u'], True)} "
                    f"| {_fmt(s['event_flip_rate'], True)} |"
                )
        lines.append("")
    if report["rejected"]:
        lines += ["## Rejected cases", ""]
        for r in report["rejected"]:
            lines.append(f"- `{r['file']}`: {r['reason']}")
        lines.append("")
    audit = report.get("manifest_audit")
    if audit:
        lines += [
            "## Golden manifest audit",
            "",
            (
                f"Status {audit['status']}: {audit.get('fixtures_missing', 0)} chart fixtures MISSING, "
                f"{audit.get('expert_labels_missing', 0)} expert labels MISSING, "
                f"{audit.get('charts_scorable', 0)} scorable. Missing files are never counted as passes."
            ),
            "",
        ]
    return "\n".join(lines)


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entry point."""
    ap = argparse.ArgumentParser(prog="python -m parashar.validation.harness")
    ap.add_argument("--cases", action="append", required=True, type=Path, help="case directory")
    ap.add_argument("--out", required=True, type=Path, help="JSON report path")
    ap.add_argument("--md", type=Path, default=None, help="Markdown report path")
    ap.add_argument("--threshold", type=float, default=DEFAULT_THRESHOLD)
    ap.add_argument("--seed", type=int, default=DEFAULT_SEED)
    ap.add_argument("--no-sensitivity", action="store_true")
    ap.add_argument("--manifest", type=Path, default=None)
    args = ap.parse_args(argv)
    from parashar.timeephem.ephemeris import SkyfieldEphemeris

    report = run_harness(
        args.cases,
        SkyfieldEphemeris(),
        threshold=args.threshold,
        seed=args.seed,
        with_sensitivity=not args.no_sensitivity,
        manifest_path=args.manifest,
    )
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2, default=str) + "\n", encoding="utf-8")
    md_path = args.md or args.out.with_suffix(".md")
    md = render_markdown(report)
    md_path.write_text(md + "\n", encoding="utf-8")
    sys.stdout.write(md + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
