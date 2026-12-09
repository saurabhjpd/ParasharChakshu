"""Astrology Research Laboratory: Historical Chart Repository, Combination Search & Hypothesis Evaluator (Workstream 5)."""

from __future__ import annotations

import json
import os
import sqlite3
import uuid
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


def _default_research_db() -> Path:
    env = os.environ.get("PARASHAR_RESEARCH_DB_PATH")
    if env:
        return Path(env)
    return Path("/tmp/parashar_research_lab.db")


class ResearchLabStore:
    """SQLite-backed research repository for multi-chart combination search and rule validation."""

    def __init__(self, db_path: Path | str | None = None) -> None:
        self.db_path = Path(db_path) if db_path else _default_research_db()
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _conn(self) -> sqlite3.Connection:
        con = sqlite3.connect(self.db_path)
        con.row_factory = sqlite3.Row
        return con

    def _init_schema(self) -> None:
        with self._conn() as con:
            con.execute(
                """
                CREATE TABLE IF NOT EXISTS research_charts (
                    case_id TEXT PRIMARY KEY,
                    source TEXT NOT NULL,
                    reliability TEXT NOT NULL,
                    asc_sign INTEGER NOT NULL,
                    birth_lord TEXT NOT NULL,
                    planets_json TEXT NOT NULL,
                    yogas_json TEXT NOT NULL,
                    events_json TEXT NOT NULL,
                    birth_json TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )

    def add_chart(
        self,
        *,
        case_id: str | None = None,
        source: str,
        reliability: str = "VERIFIED",
        asc_sign: int,
        birth_lord: str,
        planets: list[dict[str, Any]],
        yogas: list[str],
        events: list[dict[str, Any]],
        birth: dict[str, Any],
    ) -> dict[str, Any]:
        cid = case_id or f"res-{uuid.uuid4().hex[:8]}"
        now = datetime.now(UTC).isoformat()
        with self._conn() as con:
            con.execute(
                """
                INSERT OR REPLACE INTO research_charts
                (case_id, source, reliability, asc_sign, birth_lord, planets_json, yogas_json, events_json, birth_json, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    cid,
                    source,
                    reliability,
                    int(asc_sign),
                    birth_lord,
                    json.dumps(planets),
                    json.dumps(yogas),
                    json.dumps(events),
                    json.dumps(birth),
                    now,
                ),
            )
        return {"case_id": cid, "source": source, "asc_sign": asc_sign, "events_count": len(events)}

    def search_charts(
        self,
        *,
        planet_in_house: str | None = None,
        yoga_name: str | None = None,
        dasha_lord: str | None = None,
        asc_sign: int | None = None,
        event_domain: str | None = None,
        limit: int = 100,
    ) -> list[dict[str, Any]]:
        """Search research charts by planetary placement (e.g. JU:10), Yoga, Dasha lord, Lagna, or event."""
        with self._conn() as con:
            rows = con.execute("SELECT * FROM research_charts ORDER BY created_at DESC").fetchall()

        target_pid, target_h = None, None
        if planet_in_house and ":" in planet_in_house:
            p_str, h_str = planet_in_house.split(":", 1)
            target_pid = p_str.strip().upper()
            target_h = int(h_str.strip())

        results: list[dict[str, Any]] = []
        for r in rows:
            if asc_sign is not None and int(r["asc_sign"]) != int(asc_sign):
                continue
            if dasha_lord and str(r["birth_lord"]).upper() != dasha_lord.strip().upper():
                continue
            planets = json.loads(r["planets_json"])
            yogas = json.loads(r["yogas_json"])
            events = json.loads(r["events_json"])

            if target_pid and target_h is not None:
                if not any(
                    str(p.get("id")).upper() == target_pid
                    and int(p.get("house_whole") or 0) == target_h
                    for p in planets
                ):
                    continue
            if yoga_name:
                q_y = yoga_name.strip().lower()
                if not any(q_y in str(y).lower() for y in yogas):
                    continue
            if event_domain:
                q_d = event_domain.strip().lower()
                if not any(q_d == str(ev.get("domain", "")).lower() for ev in events):
                    continue

            results.append(
                {
                    "case_id": r["case_id"],
                    "source": r["source"],
                    "reliability": r["reliability"],
                    "asc_sign": int(r["asc_sign"]),
                    "birth_lord": r["birth_lord"],
                    "yogas": yogas,
                    "events": events,
                }
            )
            if len(results) >= limit:
                break
        return results

    def evaluate_hypothesis(
        self,
        *,
        condition_type: str,
        condition_value: str,
        target_event_domain: str,
    ) -> dict[str, Any]:
        """Run a rule hypothesis (planet_in_house or yoga) against stored charts and compute TP/FP/FN/Precision/Recall."""
        with self._conn() as con:
            rows = con.execute("SELECT * FROM research_charts").fetchall()

        tp = fp = fn = tn = 0
        q_dom = target_event_domain.strip().lower()
        ctype = condition_type.strip().lower()

        for r in rows:
            planets = json.loads(r["planets_json"])
            yogas = json.loads(r["yogas_json"])
            events = json.loads(r["events_json"])
            actual = any(str(ev.get("domain", "")).lower() == q_dom for ev in events)

            predicted = False
            if ctype == "planet_in_house" and ":" in condition_value:
                pid, h_str = condition_value.split(":", 1)
                predicted = any(
                    str(p.get("id")).upper() == pid.strip().upper()
                    and int(p.get("house_whole") or 0) == int(h_str.strip())
                    for p in planets
                )
            elif ctype == "yoga":
                q_y = condition_value.strip().lower()
                predicted = any(q_y in str(y).lower() for y in yogas)

            if predicted and actual:
                tp += 1
            elif predicted and not actual:
                fp += 1
            elif not predicted and actual:
                fn += 1
            else:
                tn += 1

        precision = round(tp / (tp + fp), 4) if (tp + fp) > 0 else 0.0
        recall = round(tp / (tp + fn), 4) if (tp + fn) > 0 else 0.0
        return {
            "total_charts": len(rows),
            "condition_type": ctype,
            "condition_value": condition_value,
            "target_event_domain": target_event_domain,
            "tp": tp,
            "fp": fp,
            "fn": fn,
            "tn": tn,
            "precision": precision,
            "recall": recall,
        }
