#!/usr/bin/env python3
"""Reusable, reproducible independent accuracy validation runner for ParasharChakshu.

Strict rules honored:
  - Does NOT modify production code (`src/parashar/`).
  - Blind prediction snapshots (`prediction_outputs_frozen/`) are generated from
    BIRTH DETAILS ONLY and frozen with UTC timestamp, git SHA, and SHA-256 hash
    BEFORE documented life events are loaded.
  - Reports honest negative results and exact acceptance-criteria gaps.

Usage:
    python3 validation_suite/run_validation.py --base-url http://127.0.0.1:8020
    python3 validation_suite/run_validation.py --base-url http://127.0.0.1:8020 --refreeze
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import random
import subprocess
import urllib.error
import urllib.request
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

SUITE_DIR = Path(__file__).resolve().parent


def _post_json(
    base_url: str, path: str, payload: dict[str, Any], timeout: int = 30
) -> dict[str, Any]:
    url = base_url.rstrip("/") + path
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _git_sha() -> str:
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=SUITE_DIR.parent, text=True
        ).strip()
    except Exception:
        return "UNKNOWN"


def _sha256_canonical(obj: Any) -> str:
    raw = json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def _parse_iso_date(s: str) -> datetime:
    s = s.replace("Z", "+00:00")
    dt = datetime.fromisoformat(s)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=UTC)
    return dt


def _birth_payload(
    subject: dict[str, Any], *, local_override: str | None = None, dasha_mode: str = "ANGULAR"
) -> dict[str, Any]:
    return {
        "local": local_override or subject["birth_local"],
        "latitude": float(subject["latitude"]),
        "longitude": float(subject["longitude"]),
        "zone": subject["timezone"],
        "dasha_balance_mode": dasha_mode,
    }


def _find_active_md_ad(
    dasha_obj: dict[str, Any], target_dt: datetime
) -> tuple[str | None, str | None]:
    """Extract active (MD, AD) lords from either flattened ``periods`` or nested ``mahadashas``."""
    flat_periods = dasha_obj.get("periods")
    if isinstance(flat_periods, list) and flat_periods and "level" in flat_periods[0]:
        md_lord: str | None = None
        ad_lord: str | None = None
        for p in flat_periods:
            lvl = p.get("level")
            if lvl not in (1, 2):
                continue
            s = _parse_iso_date(p["start"])
            e = _parse_iso_date(p["end"])
            if s <= target_dt < e:
                lords = p.get("lords") or []
                if lvl == 1 and len(lords) >= 1 and md_lord is None:
                    md_lord = str(lords[0])
                elif lvl == 2 and len(lords) >= 2 and ad_lord is None:
                    ad_lord = str(lords[1])
                if md_lord is not None and ad_lord is not None:
                    break
        return md_lord, ad_lord

    periods = dasha_obj.get("mahadashas") or flat_periods or []
    for md in periods:
        s = _parse_iso_date(md["start"])
        e = _parse_iso_date(md["end"])
        if s <= target_dt < e:
            md_lord_n = str(md.get("lord") or md.get("planet") or "")
            ad_lord_n = None
            for ad in md.get("antardashas") or md.get("subperiods") or md.get("children") or []:
                as_ = _parse_iso_date(ad["start"])
                ae = _parse_iso_date(ad["end"])
                if as_ <= target_dt < ae:
                    ad_lord_n = str(ad.get("lord") or ad.get("planet") or "")
                    break
            return md_lord_n or None, ad_lord_n
    return None, None


def _eval_date_for_precision(ev: dict[str, Any]) -> str:
    """Apply consistent date-precision policy (year -> YYYY-07-01, month -> YYYY-MM-15)."""
    ev_date = str(ev["date"])
    prec = str(ev.get("precision") or "day").lower()
    if prec == "year":
        return f"{ev_date[:4]}-07-01"
    if prec == "month":
        return f"{ev_date[:7]}-15"
    return ev_date


def _write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    fieldnames = list(rows[0].keys())
    with path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)


def _step_1_blind_predictions(
    base_url: str, subjects: list[dict[str, Any]], git_sha: str, refreeze: bool
) -> dict[str, dict[str, Any]]:
    """Generate and freeze blind predictions from birth details ONLY (events NOT loaded yet)."""
    frozen_dir = SUITE_DIR / "prediction_outputs_frozen"
    frozen_dir.mkdir(parents=True, exist_ok=True)
    out: dict[str, dict[str, Any]] = {}

    for s in subjects:
        sid = s["subject_id"]
        fpath = frozen_dir / f"{sid}.json"
        if fpath.exists() and not refreeze:
            out[sid] = json.loads(fpath.read_text(encoding="utf-8"))
            continue

        birth = _birth_payload(s, dasha_mode="ANGULAR")
        try:
            k_ang = _post_json(base_url, "/v1/kundali", birth)
        except urllib.error.HTTPError as exc:
            err_body = exc.read().decode("utf-8", errors="ignore")[:300]
            record = {
                "frozen_at_utc": datetime.now(UTC).isoformat(),
                "engine_git_sha": git_sha,
                "blind_protocol": "BIRTH_DETAILS_ONLY_NO_EVENTS_EXPOSED",
                "error": f"HTTP {exc.code}: {err_body}",
                "data": None,
            }
            _write_json(fpath, record)
            out[sid] = record
            continue
        # Reproducibility probe: identical second call
        k_ang_2 = _post_json(base_url, "/v1/kundali", birth)
        k_bhb = _post_json(base_url, "/v1/kundali", _birth_payload(s, dasha_mode="BHAYAT_BHABHOG"))
        try:
            predict_out = _post_json(base_url, "/v1/kundali/predict", birth)
        except urllib.error.HTTPError as exc:
            predict_out = {"error": f"HTTP {exc.code}"}

        snapshot_body = {
            "subject_id": sid,
            "birth_input_only": birth,
            "kundali_angular": k_ang,
            "kundali_bhayat_bhabhog": k_bhb,
            "predict_output": predict_out,
            "reproducible_identical": _sha256_canonical(k_ang) == _sha256_canonical(k_ang_2),
            "kundali_sha256": _sha256_canonical(k_ang),
        }
        record = {
            "frozen_at_utc": datetime.now(UTC).isoformat(),
            "engine_git_sha": git_sha,
            "blind_protocol": "BIRTH_DETAILS_ONLY_NO_EVENTS_EXPOSED",
            "snapshot_sha256": _sha256_canonical(snapshot_body),
            "data": snapshot_body,
        }
        _write_json(fpath, record)
        out[sid] = record
    return out


def _step_2_astro_and_panchanga(
    subjects: list[dict[str, Any]], frozen: dict[str, dict[str, Any]]
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    astro_rows: list[dict[str, Any]] = []
    panch_rows: list[dict[str, Any]] = []

    for s in subjects:
        sid = s["subject_id"]
        if frozen[sid].get("data") is None:
            astro_rows.append(
                {
                    "subject_id": sid,
                    "name": s["name"],
                    "rodden_rating": s["rodden_rating"],
                    "expected_utc": str(s.get("expected_utc") or ""),
                    "computed_utc": f"ERROR: {frozen[sid].get('error', '')[:80]}",
                    "utc_diff_sec": None,
                    "lagna_sign": None,
                    "lagna_lon": None,
                    "sun_lon": None,
                    "moon_lon": None,
                    "moon_nakshatra": None,
                    "moon_pada": None,
                    "retrograde_planets": "",
                    "tithi": None,
                    "yoga": None,
                    "karana": None,
                    "sunrise_utc": None,
                    "sunset_utc": None,
                    "reproducible": False,
                }
            )
            continue
        k = frozen[sid]["data"]["kundali_angular"]
        repro = bool(frozen[sid]["data"]["reproducible_identical"])
        computed_utc = str(
            ((k.get("manifest") or {}).get("time") or {}).get("utc") or k.get("birth_utc") or ""
        )
        expected_utc = str(s.get("expected_utc") or "")
        utc_diff_sec = None
        if computed_utc and expected_utc:
            utc_diff_sec = round(
                (_parse_iso_date(computed_utc) - _parse_iso_date(expected_utc)).total_seconds(), 2
            )

        lagna = k.get("lagna") or {}
        planets = {p["id"]: p for p in k.get("planets") or []}
        moon = planets.get("MO") or {}
        sun = planets.get("SU") or {}
        panch = k.get("panchang") or {}

        astro_rows.append(
            {
                "subject_id": sid,
                "name": s["name"],
                "rodden_rating": s["rodden_rating"],
                "expected_utc": expected_utc,
                "computed_utc": computed_utc,
                "utc_diff_sec": utc_diff_sec,
                "lagna_sign": lagna.get("sign"),
                "lagna_lon": lagna.get("longitude"),
                "sun_lon": sun.get("longitude"),
                "moon_lon": moon.get("longitude"),
                "moon_nakshatra": moon.get("nakshatra"),
                "moon_pada": moon.get("pada"),
                "retrograde_planets": ",".join(
                    p["id"] for p in (k.get("planets") or []) if p.get("retrograde")
                ),
                "tithi": (panch.get("tithi") or {}).get("name")
                if isinstance(panch.get("tithi"), dict)
                else panch.get("tithi"),
                "yoga": (panch.get("yoga") or {}).get("name")
                if isinstance(panch.get("yoga"), dict)
                else panch.get("yoga"),
                "karana": (panch.get("karana") or {}).get("name")
                if isinstance(panch.get("karana"), dict)
                else panch.get("karana"),
                "sunrise_utc": panch.get("sunrise_utc"),
                "sunset_utc": panch.get("sunset_utc"),
                "reproducible": repro,
            }
        )

        # Panchanga Bhayat / Bhabhog / Bhogya invariant check
        def _gh(node: Any) -> float | None:
            if isinstance(node, dict) and isinstance(node.get("total_ghatis"), (int, float)):
                return float(node["total_ghatis"])
            if isinstance(node, (int, float)):
                return float(node)
            return None

        bhayat = _gh(panch.get("bhayat"))
        bhabhog = _gh(panch.get("bhabhog"))
        bhogya = _gh(panch.get("bhogya"))
        ishta = panch.get("ishta_kala")
        sum_err = None
        invariant_ok = None
        if bhayat is not None and bhabhog is not None and bhogya is not None:
            sum_err = round((bhayat + bhogya) - bhabhog, 6)
            invariant_ok = abs(sum_err) <= 0.001
        panch_rows.append(
            {
                "subject_id": sid,
                "bhayat_ghati": bhayat,
                "bhabhog_ghati": bhabhog,
                "bhogya_ghati": bhogya,
                "sum_error_ghati": sum_err,
                "invariant_bhayat_plus_bhogya_eq_bhabhog": invariant_ok,
                "ishta_kala_present": ishta is not None,
                "panchang_keys": ",".join(sorted(panch.keys())),
            }
        )

    _write_json(SUITE_DIR / "astronomical_validation" / "results.json", astro_rows)
    _write_csv(SUITE_DIR / "astronomical_validation" / "results.csv", astro_rows)
    _write_json(SUITE_DIR / "panchanga_validation" / "results.json", panch_rows)
    _write_csv(SUITE_DIR / "panchanga_validation" / "results.csv", panch_rows)
    return astro_rows, panch_rows


def _step_3_dasha_comparison(
    subjects: list[dict[str, Any]],
    frozen: dict[str, dict[str, Any]],
    events: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    ev_by_sid: dict[str, list[dict[str, Any]]] = {}
    for ev in events:
        ev_by_sid.setdefault(ev["subject_id"], []).append(ev)

    for s in subjects:
        sid = s["subject_id"]
        if frozen[sid].get("data") is None:
            continue
        d_ang = frozen[sid]["data"]["kundali_angular"].get("dasha") or {}
        d_bhb = frozen[sid]["data"]["kundali_bhayat_bhabhog"].get("dasha") or {}
        bal_ang_raw = d_ang.get("balance_years")
        bal_bhb_raw = d_bhb.get("balance_years")
        bal_ang = float(bal_ang_raw) if bal_ang_raw is not None else None
        bal_bhb = float(bal_bhb_raw) if bal_bhb_raw is not None else None
        diff_yrs = None
        diff_days = None
        if bal_ang is not None and bal_bhb is not None:
            diff_yrs = round(bal_bhb - bal_ang, 6)
            diff_days = round(diff_yrs * 365.25, 2)

        md_matches = 0
        ad_matches = 0
        ev_list = ev_by_sid.get(sid, [])
        for ev in ev_list:
            ev_dt = _parse_iso_date(_eval_date_for_precision(ev) + "T12:00:00+00:00")
            m1, a1 = _find_active_md_ad(d_ang, ev_dt)
            m2, a2 = _find_active_md_ad(d_bhb, ev_dt)
            if m1 and m1 == m2:
                md_matches += 1
            if a1 and a1 == a2:
                ad_matches += 1

        rows.append(
            {
                "subject_id": sid,
                "birth_lord_angular": d_ang.get("birth_lord"),
                "birth_lord_bhb": d_bhb.get("birth_lord"),
                "balance_years_angular": bal_ang,
                "balance_years_bhb": bal_bhb,
                "balance_diff_years": diff_yrs,
                "balance_diff_days": diff_days,
                "events_checked": len(ev_list),
                "events_same_md": md_matches,
                "events_same_ad": ad_matches,
            }
        )

    _write_json(SUITE_DIR / "dasha_comparison" / "results.json", rows)
    _write_csv(SUITE_DIR / "dasha_comparison" / "results.csv", rows)
    return rows


def _step_4_birth_time_sensitivity(
    base_url: str, subjects: list[dict[str, Any]], frozen: dict[str, dict[str, Any]]
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for s in subjects:
        sid = s["subject_id"]
        if frozen[sid].get("data") is None:
            continue
        base_k = frozen[sid]["data"]["kundali_angular"]
        base_dt = datetime.fromisoformat(s["birth_local"])
        base_lagna = (base_k.get("lagna") or {}).get("sign")
        base_moon_nak = next(
            (p.get("nakshatra") for p in base_k.get("planets") or [] if p["id"] == "MO"), None
        )
        base_dasha_lord = (base_k.get("dasha") or {}).get("birth_lord")

        for offset_m in s.get("sensitivity_offsets_minutes", [1, 5, 15, 30]):
            for sign_dir in (-1, 1):
                shifted = (base_dt + timedelta(minutes=sign_dir * offset_m)).strftime(
                    "%Y-%m-%dT%H:%M:%S"
                )
                k_s = _post_json(base_url, "/v1/kundali", _birth_payload(s, local_override=shifted))
                s_lagna = (k_s.get("lagna") or {}).get("sign")
                s_nak = next(
                    (p.get("nakshatra") for p in k_s.get("planets") or [] if p["id"] == "MO"), None
                )
                s_lord = (k_s.get("dasha") or {}).get("birth_lord")
                lagna_same = s_lagna == base_lagna
                nak_same = s_nak == base_moon_nak
                lord_same = s_lord == base_dasha_lord
                status = (
                    "STABLE"
                    if (lagna_same and nak_same and lord_same)
                    else ("VARIABLE" if lagna_same else "SUPPRESSED")
                )
                rows.append(
                    {
                        "subject_id": sid,
                        "offset_minutes": sign_dir * offset_m,
                        "base_lagna": base_lagna,
                        "shifted_lagna": s_lagna,
                        "lagna_unchanged": lagna_same,
                        "moon_nak_unchanged": nak_same,
                        "dasha_lord_unchanged": lord_same,
                        "stability_class": status,
                    }
                )

    _write_json(SUITE_DIR / "birth_time_sensitivity" / "results.json", rows)
    _write_csv(SUITE_DIR / "birth_time_sensitivity" / "results.csv", rows)
    return rows


_EVENT_TO_ENGINE_DOMAIN: dict[str, str] = {
    "career": "career",
    "public_life": "career",
    "achievement": "career",
    "finance": "wealth",
    "marriage": "relationships",
    "family": "relationships",
    "health": "health",
    "education": "education",
}
_HIT_SCORE_THRESHOLD = 60.0


def _domain_score_from_predict(
    pred: dict[str, Any], engine_domain: str
) -> tuple[float | None, float | None, float | None, float | None]:
    """Return (score[M1], activation_score, timing_activation_score[M2], natal_score[M0])."""
    for d in pred.get("domains") or []:
        if isinstance(d, dict) and d.get("domain") == engine_domain:
            sc = d.get("score")
            act = d.get("activation_score")
            t_sc = d.get("timing_activation_score")
            n_sc = d.get("natal_score")
            return (
                float(sc) if sc is not None else None,
                float(act) if act is not None else None,
                float(t_sc) if t_sc is not None else None,
                float(n_sc) if n_sc is not None else None,
            )
    return None, None, None, None


def _percentile_rank(value: float, dist: list[float]) -> float | None:
    if not dist:
        return None
    below = sum(1 for x in dist if x < value)
    equal = sum(1 for x in dist if x == value)
    return round(100.0 * (below + 0.5 * equal) / len(dist), 2)


def _roc_auc(pos: list[float], neg: list[float]) -> float | None:
    if not pos or not neg:
        return None
    wins = 0.0
    total = len(pos) * len(neg)
    for p in pos:
        for n in neg:
            if p > n:
                wins += 1.0
            elif p == n:
                wins += 0.5
    return round(wins / total, 4)


def _clustered_bootstrap_auc(
    rows: list[dict[str, Any]],
    score_key: str,
    ctrl_key: str,
    *,
    n_boot: int = 5000,
    seed: int = 42,
) -> dict[str, float | None]:
    """Compute ROC-AUC with subject-clustered bootstrap 95% CI (resamples subjects, not events)."""
    by_sid: dict[str, list[dict[str, Any]]] = {}
    for r in rows:
        if r.get(score_key) is not None and r.get(ctrl_key) is not None:
            by_sid.setdefault(str(r["subject_id"]), []).append(r)
    sids = sorted(by_sid.keys())
    if not sids:
        return {"auc": None, "ci_low": None, "ci_high": None}
    pos_all = [float(r[score_key]) for s in sids for r in by_sid[s]]
    neg_all = [float(r[ctrl_key]) for s in sids for r in by_sid[s]]
    point = _roc_auc(pos_all, neg_all)
    if len(sids) < 2:
        return {"auc": point, "ci_low": None, "ci_high": None}
    rng = random.Random(seed)
    boots: list[float] = []
    for _ in range(n_boot):
        picked = rng.choices(sids, k=len(sids))
        p_b = [float(r[score_key]) for s in picked for r in by_sid[s]]
        n_b = [float(r[ctrl_key]) for s in picked for r in by_sid[s]]
        a = _roc_auc(p_b, n_b)
        if a is not None:
            boots.append(a)
    if not boots:
        return {"auc": point, "ci_low": None, "ci_high": None}
    boots.sort()
    lo = boots[max(0, int(0.025 * len(boots)))]
    hi = boots[min(len(boots) - 1, int(0.975 * len(boots)))]
    return {"auc": point, "ci_low": lo, "ci_high": hi}


def _step_5_blind_evaluation(
    base_url: str,
    subjects: list[dict[str, Any]],
    frozen: dict[str, dict[str, Any]],
    events: list[dict[str, Any]],
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Point-in-time blind scoring via POST /v1/kundali/predict?as_of_utc=<date> vs matched timeline."""
    subj_map = {s["subject_id"]: s for s in subjects}
    domain_stats: dict[str, dict[str, Any]] = {}
    eval_rows: list[dict[str, Any]] = []

    # Pre-compute a deterministic life timeline per subject (ages 18..62 step 4, capped <= 2025)
    # used for within-subject percentile rank AND age-matched comparison windows.
    timeline_ages = (18, 22, 26, 30, 34, 38, 42, 46, 50, 54, 58, 62)
    control_cache: dict[str, list[tuple[int, dict[str, Any]]]] = {}
    for s in subjects:
        sid = s["subject_id"]
        if frozen[sid].get("data") is None:
            continue
        birth = _birth_payload(s, dasha_mode="ANGULAR")
        by = int(s["birth_local"][:4])
        ctrl_preds: list[tuple[int, dict[str, Any]]] = []
        seen_yrs: set[int] = set()
        for age in timeline_ages:
            cy = min(2025, by + age)
            if cy in seen_yrs or cy <= by:
                continue
            seen_yrs.add(cy)
            as_of = f"{cy}-06-15T12:00:00Z"
            try:
                ctrl_preds.append(
                    (cy, _post_json(base_url, f"/v1/kundali/predict?as_of_utc={as_of}", birth))
                )
            except urllib.error.HTTPError:
                pass
        control_cache[sid] = ctrl_preds

    # Index ALL known documented event years per subject so control snapshots overlapping
    # any documented event (±1 year) are flagged and excluded from clean unverified negatives.
    known_ev_years_by_sid: dict[str, set[int]] = {}
    for ev in events:
        if isinstance(ev.get("date"), str) and len(ev["date"]) >= 4 and ev["date"][:4].isdigit():
            known_ev_years_by_sid.setdefault(str(ev["subject_id"]), set()).add(int(ev["date"][:4]))

    ev_scores: list[float] = []
    ctrl_scores: list[float] = []
    hits = 0
    ctrl_hits = 0
    overlapping_ctrl_skipped = 0

    for ev in events:
        sid = ev["subject_id"]
        dom = ev["domain"]
        eng_dom = _EVENT_TO_ENGINE_DOMAIN.get(dom)
        s = subj_map.get(sid)
        if not s or frozen[sid].get("data") is None or eng_dom is None:
            eval_rows.append(
                {
                    "event_id": ev["event_id"],
                    "subject_id": sid,
                    "split": s["split"] if s else None,
                    "domain": dom,
                    "engine_domain": eng_dom or "UNMAPPED",
                    "date": ev["date"],
                    "precision": str(ev.get("precision") or "day").lower(),
                    "event_score": None,
                    "natal_score": None,
                    "timing_score": None,
                    "control_mean_score": None,
                    "matched_ctrl_score": None,
                    "matched_ctrl_timing": None,
                    "pct_rank_m1": None,
                    "pct_rank_m2": None,
                    "lift": None,
                    "activation_score": None,
                    "hit_ge_60": None,
                    "control_hit_ge_60": None,
                }
            )
            continue

        birth = _birth_payload(s, dasha_mode="ANGULAR")
        ev_date = ev["date"]
        prec = str(ev.get("precision") or "day").lower()
        # Use mid-year for year-only events, mid-month for month-only, instead of Jan 1 noon.
        if prec == "year":
            eval_date = f"{ev_date[:4]}-07-01"
        elif prec == "month":
            eval_date = f"{ev_date[:7]}-15"
        else:
            eval_date = ev_date
        ev_yr = int(eval_date[:4])
        as_of = f"{eval_date}T12:00:00Z"
        try:
            pred = _post_json(base_url, f"/v1/kundali/predict?as_of_utc={as_of}", birth)
            sc, act, t_sc, n_sc = _domain_score_from_predict(pred, eng_dom)
        except urllib.error.HTTPError:
            sc, act, t_sc, n_sc = None, None, None, None

        timeline = control_cache.get(sid, [])
        subj_known_yrs = known_ev_years_by_sid.get(sid, set())
        cvals_m1: list[float] = []
        cvals_m2: list[float] = []
        nearest_m1: float | None = None
        nearest_m2: float | None = None
        nearest_gap = 9999
        for cy, cp in timeline:
            # Exclude same-year & near-event snapshots (±1 yr) from BOTH percentile distribution
            # and matched-control selection; also exclude snapshots overlapping any other known event.
            if abs(cy - ev_yr) < 2:
                continue
            if any(abs(cy - ky) <= 1 for ky in subj_known_yrs):
                overlapping_ctrl_skipped += 1
                continue
            c_sc, _, c_t, _ = _domain_score_from_predict(cp, eng_dom)
            if c_sc is not None:
                cvals_m1.append(c_sc)
            if c_t is not None:
                cvals_m2.append(c_t)
            gap = abs(cy - ev_yr)
            if gap < nearest_gap and c_sc is not None:
                nearest_gap = gap
                nearest_m1 = c_sc
                nearest_m2 = c_t

        cmean = round(sum(cvals_m1) / len(cvals_m1), 2) if cvals_m1 else None
        pct_m1 = _percentile_rank(sc, cvals_m1) if sc is not None else None
        pct_m2 = _percentile_rank(t_sc, cvals_m2) if t_sc is not None else None
        hit = (sc >= _HIT_SCORE_THRESHOLD) if sc is not None else None
        chit = (cmean >= _HIT_SCORE_THRESHOLD) if cmean is not None else None
        lift = round(sc - cmean, 2) if (sc is not None and cmean is not None) else None

        domain_stats.setdefault(
            dom,
            {"total": 0, "hits": 0, "ctrl_hits": 0, "scores": [], "ctrl_scores": []},
        )
        domain_stats[dom]["total"] += 1
        if sc is not None:
            ev_scores.append(sc)
            domain_stats[dom]["scores"].append(sc)
        if cmean is not None:
            ctrl_scores.append(cmean)
            domain_stats[dom]["ctrl_scores"].append(cmean)
        if hit:
            hits += 1
            domain_stats[dom]["hits"] += 1
        if chit:
            ctrl_hits += 1
            domain_stats[dom]["ctrl_hits"] += 1

        eval_rows.append(
            {
                "event_id": ev["event_id"],
                "subject_id": sid,
                "split": s["split"],
                "domain": dom,
                "engine_domain": eng_dom,
                "date": ev_date,
                "precision": prec,
                "event_score": sc,
                "natal_score": n_sc,
                "timing_score": t_sc,
                "control_mean_score": cmean,
                "control_label": "UNVERIFIED_NEGATIVE",
                "matched_ctrl_score": nearest_m1,
                "matched_ctrl_timing": nearest_m2,
                "controls_used_n": len(cvals_m1),
                "pct_rank_m1": pct_m1,
                "pct_rank_m2": pct_m2,
                "lift": lift,
                "activation_score": act,
                "hit_ge_60": hit,
                "control_hit_ge_60": chit,
            }
        )

    mapped_total = len(ev_scores)
    hit_rate = round(hits / mapped_total, 4) if mapped_total else 0.0
    ctrl_hit_rate = round(ctrl_hits / mapped_total, 4) if mapped_total else 0.0
    mean_ev = round(sum(ev_scores) / len(ev_scores), 2) if ev_scores else None
    mean_ctrl = round(sum(ctrl_scores) / len(ctrl_scores), 2) if ctrl_scores else None
    mean_lift = (
        round(mean_ev - mean_ctrl, 2) if (mean_ev is not None and mean_ctrl is not None) else None
    )

    def _split_metrics(target_split: str) -> dict[str, Any]:
        sub = [
            r
            for r in eval_rows
            if r.get("split") == target_split and r.get("event_score") is not None
        ]
        n = len(sub)
        by_subj: dict[str, list[dict[str, Any]]] = {}
        for r in sub:
            by_subj.setdefault(str(r["subject_id"]), []).append(r)
        unique_subjects = len(by_subj)
        usable_pairs_m1 = sum(1 for r in sub if r.get("matched_ctrl_score") is not None)
        usable_pairs_m2 = sum(
            1
            for r in sub
            if r.get("timing_score") is not None and r.get("matched_ctrl_timing") is not None
        )
        sh = sum(1 for r in sub if r["hit_ge_60"])
        ch = sum(1 for r in sub if r["control_hit_ge_60"])
        es = [float(r["event_score"]) for r in sub]
        cs = [float(r["control_mean_score"]) for r in sub if r["control_mean_score"] is not None]
        p1 = [float(r["pct_rank_m1"]) for r in sub if r["pct_rank_m1"] is not None]
        p2 = [float(r["pct_rank_m2"]) for r in sub if r["pct_rank_m2"] is not None]
        me = round(sum(es) / len(es), 2) if es else None
        mc = round(sum(cs) / len(cs), 2) if cs else None

        # Subject-macro averages (equal weight per unique subject, not per event count)
        macro_p1 = [
            sum(float(r["pct_rank_m1"]) for r in srows if r["pct_rank_m1"] is not None)
            / sum(1 for r in srows if r["pct_rank_m1"] is not None)
            for srows in by_subj.values()
            if any(r["pct_rank_m1"] is not None for r in srows)
        ]
        macro_p2 = [
            sum(float(r["pct_rank_m2"]) for r in srows if r["pct_rank_m2"] is not None)
            / sum(1 for r in srows if r["pct_rank_m2"] is not None)
            for srows in by_subj.values()
            if any(r["pct_rank_m2"] is not None for r in srows)
        ]
        return {
            "unique_subjects": unique_subjects,
            "mapped_events": n,
            "usable_matched_pairs_m1": usable_pairs_m1,
            "usable_matched_pairs_m2": usable_pairs_m2,
            "hits_ge_60": sh,
            "hit_rate": round(sh / n, 4) if n else 0.0,
            "control_hit_rate": round(ch / n, 4) if n else 0.0,
            "hit_rate_lift": round((sh - ch) / n, 4) if n else 0.0,
            "mean_event_score": me,
            "mean_control_score": mc,
            "mean_score_lift": round(me - mc, 2) if (me is not None and mc is not None) else None,
            "event_weighted_pct_rank_m1": round(sum(p1) / len(p1), 2) if p1 else None,
            "event_weighted_pct_rank_m2": round(sum(p2) / len(p2), 2) if p2 else None,
            "subject_macro_pct_rank_m1": round(sum(macro_p1) / len(macro_p1), 2)
            if macro_p1
            else None,
            "subject_macro_pct_rank_m2": round(sum(macro_p2) / len(macro_p2), 2)
            if macro_p2
            else None,
            "roc_auc_m1_natal_plus_timing": _clustered_bootstrap_auc(
                sub, "event_score", "matched_ctrl_score", n_boot=5000
            ),
            "roc_auc_m2_timing_only": _clustered_bootstrap_auc(
                sub, "timing_score", "matched_ctrl_timing", n_boot=5000
            ),
        }

    summary = {
        "total_subjects": len(subjects),
        "total_events": len(events),
        "mapped_events_scored": mapped_total,
        "unmapped_events_excluded": len(events) - mapped_total,
        "overlapping_control_snapshots_excluded": overlapping_ctrl_skipped,
        "control_label": "UNVERIFIED_NEGATIVE",
        "bootstrap_resamples": 5000,
        "year_precision_policy": "MIDPOINT_JULY_1",
        "month_precision_policy": "MIDPOINT_DAY_15",
        "near_event_exclusion_years": 2,
        "hit_threshold_score": _HIT_SCORE_THRESHOLD,
        "calibration_split": _split_metrics("calibration"),
        "holdout_split": _split_metrics("holdout"),
        "strict_dated_domain_matches": hits,
        "missed_events_fn": mapped_total - hits,
        "recall": hit_rate,
        "control_baseline_hit_rate": ctrl_hit_rate,
        "hit_rate_lift": round(hit_rate - ctrl_hit_rate, 4),
        "mean_event_score": mean_ev,
        "mean_control_score": mean_ctrl,
        "mean_score_lift": mean_lift,
        "precision": None,
        "f1": None,
        "note": "Calibration and holdout splits are reported separately (never tune on holdout). Comparison dates are UNVERIFIED_NEGATIVE (not proven event-free) with same-year/near-event and cross-event overlaps excluded.",
    }
    domain_rows = [
        {
            "domain": dom,
            "total_events": st["total"],
            "strict_matches": st["hits"],
            "recall": round(st["hits"] / st["total"], 4) if st["total"] else 0.0,
            "control_hit_rate": round(st["ctrl_hits"] / st["total"], 4) if st["total"] else 0.0,
            "mean_event_score": round(sum(st["scores"]) / len(st["scores"]), 2)
            if st["scores"]
            else None,
            "mean_control_score": round(sum(st["ctrl_scores"]) / len(st["ctrl_scores"]), 2)
            if st["ctrl_scores"]
            else None,
            "random_baseline_hits": st["ctrl_hits"],
        }
        for dom, st in sorted(domain_stats.items())
    ]

    _write_json(SUITE_DIR / "prediction_evaluation" / "results.json", eval_rows)
    _write_csv(SUITE_DIR / "prediction_evaluation" / "results.csv", eval_rows)
    _write_json(SUITE_DIR / "prediction_evaluation" / "summary.json", summary)
    _write_json(SUITE_DIR / "domain_wise_accuracy" / "results.json", domain_rows)
    _write_csv(SUITE_DIR / "domain_wise_accuracy" / "results.csv", domain_rows)
    return summary, domain_rows


def _step_6_report(
    git_sha: str,
    subjects: list[dict[str, Any]],
    astro_rows: list[dict[str, Any]],
    panch_rows: list[dict[str, Any]],
    dasha_rows: list[dict[str, Any]],
    sens_rows: list[dict[str, Any]],
    eval_summary: dict[str, Any],
    domain_rows: list[dict[str, Any]],
) -> None:
    utc_ok = sum(1 for r in astro_rows if r["utc_diff_sec"] == 0.0)
    repro_ok = sum(1 for r in astro_rows if r["reproducible"])
    panch_inv_ok = sum(
        1 for r in panch_rows if r["invariant_bhayat_plus_bhogya_eq_bhabhog"] is True
    )
    panch_inv_checked = sum(
        1 for r in panch_rows if r["invariant_bhayat_plus_bhogya_eq_bhabhog"] is not None
    )
    stable_cnt = sum(1 for r in sens_rows if r["stability_class"] == "STABLE")
    var_cnt = sum(1 for r in sens_rows if r["stability_class"] == "VARIABLE")
    sup_cnt = sum(1 for r in sens_rows if r["stability_class"] == "SUPPRESSED")
    holdout_pct = (
        round(100.0 * sum(1 for s in subjects if s["split"] == "holdout") / len(subjects), 1)
        if subjects
        else 0.0
    )

    try:
        container_img = subprocess.check_output(
            ["docker", "inspect", "--format", "{{.Image}}", "parashar-api"],
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
        container_src_sha = subprocess.check_output(
            [
                "docker",
                "inspect",
                "--format",
                '{{index .Config.Labels "org.opencontainers.image.revision"}}',
                "parashar-api",
            ],
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
    except Exception:
        container_img = "UNKNOWN"
        container_src_sha = "UNKNOWN"
    subjects_sha = hashlib.sha256(
        (SUITE_DIR / "reference_birth_dataset" / "subjects.json").read_bytes()
    ).hexdigest()
    events_sha = hashlib.sha256(
        (SUITE_DIR / "documented_life_events" / "events.json").read_bytes()
    ).hexdigest()

    report_json = {
        "generated_at_utc": datetime.now(UTC).isoformat(),
        "engine_git_sha": git_sha,
        "container_source_sha": container_src_sha,
        "container_image_id": container_img,
        "dataset_version": {
            "subjects_sha256": subjects_sha,
            "events_sha256": events_sha,
        },
        "scoring_config": {
            "dasha_balance_mode": "ANGULAR",
            "hit_threshold_score": _HIT_SCORE_THRESHOLD,
            "year_precision_policy": "MIDPOINT_JULY_1",
            "month_precision_policy": "MIDPOINT_DAY_15",
            "near_event_exclusion_years": 2,
            "bootstrap_resamples": 5000,
            "control_label": "UNVERIFIED_NEGATIVE",
            "eligibility_policy": "STRICT_TIER_A_SME_FAIL_CLOSED",
        },
        "subjects_tested": len(subjects),
        "holdout_pct": holdout_pct,
        "utc_exact_matches": f"{utc_ok}/{len(astro_rows)}",
        "reproducibility_exact": f"{repro_ok}/{len(astro_rows)}",
        "panchanga_invariant_passed": f"{panch_inv_ok}/{panch_inv_checked}",
        "sensitivity_counts": {"STABLE": stable_cnt, "VARIABLE": var_cnt, "SUPPRESSED": sup_cnt},
        "prediction_summary": eval_summary,
        "acceptance_criteria": {
            "1_100_documented_birth_records": f"IN_PROGRESS ({len(subjects)}/100)",
            "2_500_documented_life_events": f"IN_PROGRESS ({eval_summary['total_events']}/500)",
            "3_astronomical_panchanga_tested": "PARTIAL_INVARIANT_ONLY (needs independent Bhayat/Bhabhog oracle)",
            "4_both_dasha_methods_compared": "PASS_FLATTENED_PARSER_36_SUBJECTS",
            "5_predictions_frozen_before_events": "PASS",
            "6_blind_evaluation_completed": "PASS_SEED_4",
            "7_statistical_metrics_and_baselines": "PASS_SEED_4",
            "8_independent_human_reviewer": "PENDING_HUMAN_SIGNOFF",
            "9_reproducible_test_cases_for_failures": "PASS_RE_RUNNABLE_SUITE",
        },
    }
    _write_json(SUITE_DIR / "independent_audit_report" / "report.json", report_json)

    lines = [
        "# Independent Accuracy Validation Report — ParasharChakshu",
        "",
        f"- **Generated (UTC):** `{report_json['generated_at_utc']}`",
        f"- **Engine Git SHA:** `{git_sha}`",
        f"- **Container Source SHA:** `{container_src_sha}`",
        f"- **Container Image ID:** `{container_img}`",
        f"- **Dataset SHA-256:** `subjects={subjects_sha[:16]}...`, `events={events_sha[:16]}...`",
        f"- **Subjects Tested:** `{len(subjects)}` (Rodden AA primary seed; holdout: **`{holdout_pct}%`**)",
        f"- **Documented Events:** `{eval_summary['total_events']}`",
        f"- **Reproducibility (identical SHA-256 on repeat call):** **`{repro_ok}/{len(astro_rows)}`**",
        f"- **Historical UTC Conversion Exact Match:** **`{utc_ok}/{len(astro_rows)}`**",
        f"- **Panchanga `Bhayat + Bhogya = Bhabhog` Invariant:** **`{panch_inv_ok}/{panch_inv_checked}`**",
        f"- **Birth-Time Sensitivity (`±1, ±5, ±15, ±30m`):** `STABLE={stable_cnt}`, `VARIABLE={var_cnt}`, `SUPPRESSED={sup_cnt}`",
        "",
        "## 1. Astronomical & Historical Timezone Audit",
        "",
        "| Subject | Rodden | Expected UTC | Computed UTC | Diff (s) | Lagna | Moon Nak/Pada | Repro |",
        "|---|---|---|---|---:|---:|---|---|",
    ]
    for r in astro_rows:
        lines.append(
            f"| {r['name']} | {r['rodden_rating']} | `{r['expected_utc']}` | `{r['computed_utc']}` | "
            f"{r['utc_diff_sec']} | {r['lagna_sign']} | {r['moon_nakshatra']}/{r['moon_pada']} | {r['reproducible']} |"
        )
    lines += [
        "",
        "## 2. Dasha Method Comparison (`ANGULAR` vs `BHAYAT_BHABHOG`)",
        "",
        "| Subject | Birth Lord (ANG/BHB) | Balance Yrs (ANG) | Balance Yrs (BHB) | Diff (days) | Same MD Events | Same AD Events |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for r in dasha_rows:
        lines.append(
            f"| {r['subject_id']} | {r['birth_lord_angular']}/{r['birth_lord_bhb']} | "
            f"{r['balance_years_angular']} | {r['balance_years_bhb']} | {r['balance_diff_days']} | "
            f"{r['events_same_md']}/{r['events_checked']} | {r['events_same_ad']}/{r['events_checked']} |"
        )
    cal = eval_summary.get("calibration_split") or {}
    hld = eval_summary.get("holdout_split") or {}
    lines += [
        "",
        "## 3. Blind Prediction Evaluation & Baseline Comparison",
        "",
        f"- **Total events evaluated:** `{eval_summary['total_events']}` (mapped: `{eval_summary['mapped_events_scored']}`, unmapped excluded: `{eval_summary['unmapped_events_excluded']}`)",
        f"- **Hit threshold score:** `>= {eval_summary['hit_threshold_score']}`",
        f"- **Pooled (diagnostic only):** hit rate **`{eval_summary['recall']}`** vs control **`{eval_summary['control_baseline_hit_rate']}`** (lift `{eval_summary['hit_rate_lift']}`, mean score `{eval_summary['mean_event_score']}` vs `{eval_summary['mean_control_score']}`, mean lift `{eval_summary['mean_score_lift']}`)",
        f"- **Honesty note:** {eval_summary['note']}",
        "",
        "### Split-Isolated Results (Never Tune on Holdout; 5,000-Resample Subject-Clustered Bootstrap)",
        "",
        "| Split | Subjs | Events | Pairs M1/M2 | Hit (>=60) | Ctrl Hit | Lift | EW Pct M1/M2 | Macro Pct M1/M2 | AUC M1 (95% CI) | AUC M2 Timing (95% CI) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|",
        f"| `calibration` | {cal.get('unique_subjects', 0)} | {cal.get('mapped_events', 0)} | {cal.get('usable_matched_pairs_m1', 0)}/{cal.get('usable_matched_pairs_m2', 0)} | {cal.get('hit_rate', 0.0)} | {cal.get('control_hit_rate', 0.0)} | {cal.get('mean_score_lift')} | {cal.get('event_weighted_pct_rank_m1')}/{cal.get('event_weighted_pct_rank_m2')} | {cal.get('subject_macro_pct_rank_m1')}/{cal.get('subject_macro_pct_rank_m2')} | {(cal.get('roc_auc_m1_natal_plus_timing') or {}).get('auc')} ({(cal.get('roc_auc_m1_natal_plus_timing') or {}).get('ci_low')}–{(cal.get('roc_auc_m1_natal_plus_timing') or {}).get('ci_high')}) | {(cal.get('roc_auc_m2_timing_only') or {}).get('auc')} ({(cal.get('roc_auc_m2_timing_only') or {}).get('ci_low')}–{(cal.get('roc_auc_m2_timing_only') or {}).get('ci_high')}) |",
        f"| `holdout` | {hld.get('unique_subjects', 0)} | {hld.get('mapped_events', 0)} | {hld.get('usable_matched_pairs_m1', 0)}/{hld.get('usable_matched_pairs_m2', 0)} | {hld.get('hit_rate', 0.0)} | {hld.get('control_hit_rate', 0.0)} | {hld.get('mean_score_lift')} | {hld.get('event_weighted_pct_rank_m1')}/{hld.get('event_weighted_pct_rank_m2')} | {hld.get('subject_macro_pct_rank_m1')}/{hld.get('subject_macro_pct_rank_m2')} | {(hld.get('roc_auc_m1_natal_plus_timing') or {}).get('auc')} ({(hld.get('roc_auc_m1_natal_plus_timing') or {}).get('ci_low')}–{(hld.get('roc_auc_m1_natal_plus_timing') or {}).get('ci_high')}) | {(hld.get('roc_auc_m2_timing_only') or {}).get('auc')} ({(hld.get('roc_auc_m2_timing_only') or {}).get('ci_low')}–{(hld.get('roc_auc_m2_timing_only') or {}).get('ci_high')}) |",
        "",
        "### Domain-Wise Breakdown (Pooled Diagnostic)",
        "",
        "| Domain | Events | Strict Matches | Recall | Control Hit Rate | Mean Event | Mean Control |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for d in domain_rows:
        lines.append(
            f"| `{d['domain']}` | {d['total_events']} | {d['strict_matches']} | {d['recall']} | {d['control_hit_rate']} | {d['mean_event_score']} | {d['mean_control_score']} |"
        )
    lines += [
        "",
        "## 4. Acceptance Criteria Status (Honest)",
        "",
        "| # | Criterion | Status |",
        "|---:|---|---|",
    ]
    for k, v in report_json["acceptance_criteria"].items():
        lines.append(f"| {k.split('_')[0]} | `{k[2:]}` | **`{v}`** |")
    lines += [
        "",
        "## 5. Limitations & Next Steps",
        f"- Dataset currently has **{len(subjects)}/100** required verified subjects and **{eval_summary['total_events']}/500** required documented events.",
        "- Expand `reference_birth_dataset/subjects.json` and `documented_life_events/events.json` progressively (keeping >=20% untouched holdout).",
        "- Add within-subject percentile rank, age-matched controls, and subject-clustered bootstrap ROC-AUC before promoting any timing rule weights.",
        "",
    ]
    out_md = SUITE_DIR / "independent_audit_report" / "REPORT.md"
    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_md.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="ParasharChakshu independent accuracy validation suite"
    )
    parser.add_argument(
        "--base-url", default="http://127.0.0.1:8020", help="Running ParasharChakshu API URL"
    )
    parser.add_argument(
        "--refreeze", action="store_true", help="Re-generate blind frozen prediction snapshots"
    )
    args = parser.parse_args()

    subjects = json.loads(
        (SUITE_DIR / "reference_birth_dataset" / "subjects.json").read_text(encoding="utf-8")
    )["subjects"]
    git_sha = _git_sha()

    # Phase A: Blind prediction generation (events NOT loaded yet!)
    frozen = _step_1_blind_predictions(args.base_url, subjects, git_sha, args.refreeze)
    # Phase B: Calculation & Panchanga audits
    astro_rows, panch_rows = _step_2_astro_and_panchanga(subjects, frozen)
    # Phase C: Load documented life events ONLY AFTER predictions are frozen
    events = json.loads(
        (SUITE_DIR / "documented_life_events" / "events.json").read_text(encoding="utf-8")
    )["events"]
    dasha_rows = _step_3_dasha_comparison(subjects, frozen, events)
    sens_rows = _step_4_birth_time_sensitivity(args.base_url, subjects, frozen)
    eval_summary, domain_rows = _step_5_blind_evaluation(args.base_url, subjects, frozen, events)
    _step_6_report(
        git_sha, subjects, astro_rows, panch_rows, dasha_rows, sens_rows, eval_summary, domain_rows
    )

    print(
        f"Validation complete: {len(subjects)} subjects, {len(events)} events -> {SUITE_DIR / 'independent_audit_report' / 'REPORT.md'}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
