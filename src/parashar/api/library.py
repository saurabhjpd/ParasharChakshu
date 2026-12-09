"""Persistent Kundali, Report, Version & PDF Preset Library (SQLite-backed)."""

from __future__ import annotations

import hashlib
import json
import os
import sqlite3
import uuid
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

ALL_REPORT_SECTIONS: tuple[str, ...] = (
    "birth_panchang",
    "core_charts",
    "varga_charts",
    "planets_shadbala",
    "bhava_analysis",
    "yogas_doshas",
    "ashtakavarga",
    "dasha_md_ad",
    "dasha_pd_sookshma",
    "dasha_yogini_chara",
    "yearly_outlook",
    "life_profile",
    "jaimini",
    "remedies",
    "provenance",
)

BUILTIN_PRESETS: tuple[dict[str, Any], ...] = (
    {
        "id": "preset-standard-personal",
        "name": "Standard Personal Report",
        "config": {
            "report_type": "Complete Birth Horoscope",
            "language": "hi",
            "chart_style": "NORTH",
            "sections": [
                "birth_panchang",
                "core_charts",
                "planets_shadbala",
                "yogas_doshas",
                "dasha_md_ad",
                "yearly_outlook",
                "life_profile",
                "remedies",
            ],
            "dasha": {"depth": "summary", "horizon_years": 10, "date_format": "DD-MM-YYYY"},
            "print_friendly": False,
        },
    },
    {
        "id": "preset-complete-professional",
        "name": "Complete Professional Report",
        "config": {
            "report_type": "Professional Astrologer Report",
            "language": "hi",
            "chart_style": "NORTH",
            "sections": list(ALL_REPORT_SECTIONS),
            "dasha": {"depth": "detailed", "horizon_years": 10, "date_format": "DD-MM-YYYY"},
            "print_friendly": False,
        },
    },
    {
        "id": "preset-marriage-analysis",
        "name": "Marriage Analysis",
        "config": {
            "report_type": "Marriage and Compatibility",
            "language": "hi",
            "chart_style": "NORTH",
            "sections": [
                "birth_panchang",
                "core_charts",
                "varga_charts",
                "yogas_doshas",
                "dasha_md_ad",
                "life_profile",
                "jaimini",
                "remedies",
            ],
            "dasha": {"depth": "detailed", "horizon_years": 10, "date_format": "DD-MM-YYYY"},
            "print_friendly": False,
        },
    },
    {
        "id": "preset-career-analysis",
        "name": "Career Analysis",
        "config": {
            "report_type": "Career and Wealth",
            "language": "hi",
            "chart_style": "NORTH",
            "sections": [
                "birth_panchang",
                "core_charts",
                "varga_charts",
                "planets_shadbala",
                "ashtakavarga",
                "dasha_md_ad",
                "yearly_outlook",
                "jaimini",
            ],
            "dasha": {"depth": "detailed", "horizon_years": 10, "date_format": "DD-MM-YYYY"},
            "print_friendly": False,
        },
    },
    {
        "id": "preset-annual-report",
        "name": "Annual Report",
        "config": {
            "report_type": "Annual Outlook",
            "language": "hi",
            "chart_style": "NORTH",
            "sections": [
                "birth_panchang",
                "core_charts",
                "dasha_md_ad",
                "dasha_pd_sookshma",
                "yearly_outlook",
                "remedies",
            ],
            "dasha": {"depth": "summary", "horizon_years": 1, "date_format": "DD-MM-YYYY"},
            "print_friendly": False,
        },
    },
    {
        "id": "preset-astrologer-custom",
        "name": "Astrologer Custom Template",
        "config": {
            "report_type": "Quick Kundali",
            "language": "hi",
            "chart_style": "NORTH",
            "sections": [
                "birth_panchang",
                "core_charts",
                "planets_shadbala",
                "dasha_md_ad",
            ],
            "dasha": {"depth": "summary", "horizon_years": 5, "date_format": "DD-MM-YYYY"},
            "print_friendly": True,
        },
    },
    {
        "id": "preset-horomode-horoscope",
        "name": "HoroMode 1 — Horoscope",
        "config": {
            "report_type": "Complete Birth Horoscope",
            "language": "hi",
            "chart_style": "NORTH",
            "sections": [
                "birth_panchang",
                "core_charts",
                "planets_shadbala",
                "yogas_doshas",
                "dasha_md_ad",
            ],
            "dasha": {"depth": "summary", "horizon_years": 10, "date_format": "DD-MM-YYYY"},
            "print_friendly": False,
        },
    },
    {
        "id": "preset-horomode-match",
        "name": "HoroMode 2 — Marriage Match",
        "config": {
            "report_type": "Marriage and Compatibility",
            "language": "hi",
            "chart_style": "NORTH",
            "sections": ["birth_panchang", "core_charts", "yogas_doshas", "life_profile"],
            "dasha": {"depth": "summary", "horizon_years": 5, "date_format": "DD-MM-YYYY"},
            "print_friendly": False,
        },
    },
    {
        "id": "preset-horomode-muhurta",
        "name": "HoroMode 3 — Muhurta",
        "config": {
            "report_type": "Muhurta Report",
            "language": "hi",
            "chart_style": "NORTH",
            "sections": ["birth_panchang", "core_charts"],
            "dasha": {"depth": "summary", "horizon_years": 1, "date_format": "DD-MM-YYYY"},
            "print_friendly": False,
        },
    },
    {
        "id": "preset-horomode-varshaphal",
        "name": "HoroMode 4 — Varshaphala",
        "config": {
            "report_type": "Annual Outlook",
            "language": "hi",
            "chart_style": "NORTH",
            "sections": ["birth_panchang", "core_charts", "yearly_outlook"],
            "dasha": {"depth": "summary", "horizon_years": 1, "date_format": "DD-MM-YYYY"},
            "print_friendly": False,
        },
    },
)


def _now_iso() -> str:
    return datetime.now(UTC).isoformat()


def _default_db_path() -> Path:
    env = os.environ.get("PARASHAR_DB_PATH")
    if env:
        return Path(env)
    return Path("/tmp/parashar_library.db")


class LibraryStore:
    """Thread-safe SQLite store for Kundali profiles, Reports, Versions, and Presets."""

    def __init__(self, db_path: str | Path | None = None) -> None:
        self.db_path = Path(db_path) if db_path else _default_db_path()
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _conn(self) -> sqlite3.Connection:
        con = sqlite3.connect(str(self.db_path))
        con.row_factory = sqlite3.Row
        return con

    def _init_schema(self) -> None:
        with self._conn() as con:
            con.executescript(
                """
                CREATE TABLE IF NOT EXISTS kundalis (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    mobile TEXT DEFAULT '',
                    dob TEXT NOT NULL,
                    birth_json TEXT NOT NULL,
                    calc_config_json TEXT NOT NULL,
                    tags_json TEXT NOT NULL DEFAULT '["Personal"]',
                    favourite INTEGER NOT NULL DEFAULT 0,
                    archived INTEGER NOT NULL DEFAULT 0,
                    notes TEXT DEFAULT '',
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS reports (
                    id TEXT PRIMARY KEY,
                    kundali_id TEXT NOT NULL,
                    title TEXT NOT NULL,
                    report_type TEXT NOT NULL,
                    language TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'Finalized',
                    current_version TEXT NOT NULL DEFAULT '1.0',
                    created_by_json TEXT NOT NULL,
                    reviewed_by_json TEXT NOT NULL,
                    organization_json TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    FOREIGN KEY (kundali_id) REFERENCES kundalis(id)
                );
                CREATE TABLE IF NOT EXISTS report_versions (
                    id TEXT PRIMARY KEY,
                    report_id TEXT NOT NULL,
                    version TEXT NOT NULL,
                    mode TEXT NOT NULL,
                    data_hash TEXT NOT NULL,
                    calc_snapshot_json TEXT NOT NULL,
                    config_json TEXT NOT NULL,
                    editorial_json TEXT NOT NULL,
                    engine_version TEXT NOT NULL,
                    rule_corpus_version TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (report_id) REFERENCES reports(id)
                );
                CREATE TABLE IF NOT EXISTS pdf_presets (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    is_builtin INTEGER NOT NULL DEFAULT 0,
                    config_json TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                """
            )
            for p in BUILTIN_PRESETS:
                con.execute(
                    "INSERT OR IGNORE INTO pdf_presets (id, name, is_builtin, config_json, created_at) VALUES (?, ?, 1, ?, ?)",
                    (p["id"], p["name"], json.dumps(p["config"]), _now_iso()),
                )

    # --- Kundali CRUD ---
    @staticmethod
    def _row_to_kundali(row: sqlite3.Row) -> dict[str, Any]:
        return {
            "id": row["id"],
            "name": row["name"],
            "mobile": row["mobile"],
            "dob": row["dob"],
            "birth": json.loads(row["birth_json"]),
            "calc_config": json.loads(row["calc_config_json"]),
            "tags": json.loads(row["tags_json"]),
            "favourite": bool(row["favourite"]),
            "archived": bool(row["archived"]),
            "notes": row["notes"],
            "created_at": row["created_at"],
            "updated_at": row["updated_at"],
        }

    def save_kundali(
        self,
        *,
        name: str,
        birth: dict[str, Any],
        calc_config: dict[str, Any] | None = None,
        mobile: str = "",
        tags: list[str] | None = None,
        favourite: bool = False,
        notes: str = "",
    ) -> dict[str, Any]:
        kid = f"KP-{uuid.uuid4().hex[:8].upper()}"
        now = _now_iso()
        dob = str(birth.get("local", ""))[:10]
        with self._conn() as con:
            con.execute(
                """
                INSERT INTO kundalis (id, name, mobile, dob, birth_json, calc_config_json, tags_json, favourite, archived, notes, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, 0, ?, ?, ?)
                """,
                (
                    kid,
                    name.strip() or "Unnamed Profile",
                    mobile.strip(),
                    dob,
                    json.dumps(birth),
                    json.dumps(calc_config or {}),
                    json.dumps(tags or ["Personal"]),
                    1 if favourite else 0,
                    notes,
                    now,
                    now,
                ),
            )
        return self.get_kundali(kid)  # type: ignore[return-value]

    def get_kundali(self, kid: str) -> dict[str, Any] | None:
        with self._conn() as con:
            row = con.execute("SELECT * FROM kundalis WHERE id = ?", (kid,)).fetchone()
        return self._row_to_kundali(row) if row else None

    def list_kundalis(
        self,
        *,
        q: str = "",
        tag: str = "",
        include_archived: bool = False,
    ) -> list[dict[str, Any]]:
        sql = "SELECT * FROM kundalis WHERE 1=1"
        params: list[Any] = []
        if not include_archived:
            sql += " AND archived = 0"
        if q.strip():
            like = f"%{q.strip()}%"
            sql += " AND (name LIKE ? OR mobile LIKE ? OR dob LIKE ? OR id LIKE ?)"
            params.extend([like, like, like, like])
        sql += " ORDER BY favourite DESC, updated_at DESC"
        with self._conn() as con:
            rows = [self._row_to_kundali(r) for r in con.execute(sql, params).fetchall()]
        if tag.strip():
            t_low = tag.strip().lower()
            rows = [r for r in rows if any(str(t).lower() == t_low for t in r["tags"])]
        return rows

    def update_kundali(self, kid: str, patch: dict[str, Any]) -> dict[str, Any] | None:
        cur = self.get_kundali(kid)
        if not cur:
            return None
        name = patch.get("name", cur["name"])
        mobile = patch.get("mobile", cur["mobile"])
        birth = patch.get("birth", cur["birth"])
        dob = str(birth.get("local", cur["dob"]))[:10]
        calc_config = patch.get("calc_config", cur["calc_config"])
        tags = patch.get("tags", cur["tags"])
        favourite = bool(patch.get("favourite", cur["favourite"]))
        archived = bool(patch.get("archived", cur["archived"]))
        notes = patch.get("notes", cur["notes"])
        now = _now_iso()
        with self._conn() as con:
            con.execute(
                """
                UPDATE kundalis
                SET name=?, mobile=?, dob=?, birth_json=?, calc_config_json=?, tags_json=?,
                    favourite=?, archived=?, notes=?, updated_at=?
                WHERE id=?
                """,
                (
                    name,
                    mobile,
                    dob,
                    json.dumps(birth),
                    json.dumps(calc_config),
                    json.dumps(tags),
                    1 if favourite else 0,
                    1 if archived else 0,
                    notes,
                    now,
                    kid,
                ),
            )
        return self.get_kundali(kid)

    def duplicate_kundali(self, kid: str) -> dict[str, Any] | None:
        cur = self.get_kundali(kid)
        if not cur:
            return None
        return self.save_kundali(
            name=f"{cur['name']} (Copy)",
            birth=cur["birth"],
            calc_config=cur["calc_config"],
            mobile=cur["mobile"],
            tags=cur["tags"],
            favourite=False,
            notes=cur["notes"],
        )

    def delete_kundali(self, kid: str) -> bool:
        with self._conn() as con:
            cur = con.execute("DELETE FROM kundalis WHERE id = ?", (kid,))
            return cur.rowcount > 0

    # --- Reports & Versioning ---
    @staticmethod
    def _row_to_report(row: sqlite3.Row) -> dict[str, Any]:
        return {
            "id": row["id"],
            "kundali_id": row["kundali_id"],
            "title": row["title"],
            "report_type": row["report_type"],
            "language": row["language"],
            "status": row["status"],
            "current_version": row["current_version"],
            "created_by": json.loads(row["created_by_json"]),
            "reviewed_by": json.loads(row["reviewed_by_json"]),
            "organization": json.loads(row["organization_json"]),
            "created_at": row["created_at"],
            "updated_at": row["updated_at"],
        }

    @staticmethod
    def _row_to_version(row: sqlite3.Row) -> dict[str, Any]:
        return {
            "id": row["id"],
            "report_id": row["report_id"],
            "version": row["version"],
            "mode": row["mode"],
            "data_hash": row["data_hash"],
            "calc_snapshot": json.loads(row["calc_snapshot_json"]),
            "config": json.loads(row["config_json"]),
            "editorial": json.loads(row["editorial_json"]),
            "engine_version": row["engine_version"],
            "rule_corpus_version": row["rule_corpus_version"],
            "created_at": row["created_at"],
        }

    def create_report(
        self,
        *,
        kundali_id: str,
        title: str,
        report_type: str,
        language: str,
        created_by: dict[str, Any],
        reviewed_by: dict[str, Any],
        organization: dict[str, Any],
        calc_snapshot: dict[str, Any],
        config: dict[str, Any],
        editorial: dict[str, Any] | None = None,
        status: str = "Finalized",
    ) -> dict[str, Any]:
        yr = datetime.now(UTC).year
        rid = f"PC-{yr}-{uuid.uuid4().hex[:6].upper()}"
        now = _now_iso()
        data_hash = hashlib.sha256(
            json.dumps({"calc": calc_snapshot, "config": config}, sort_keys=True).encode("utf-8")
        ).hexdigest()
        with self._conn() as con:
            con.execute(
                """
                INSERT INTO reports (id, kundali_id, title, report_type, language, status, current_version,
                    created_by_json, reviewed_by_json, organization_json, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, '1.0', ?, ?, ?, ?, ?)
                """,
                (
                    rid,
                    kundali_id,
                    title,
                    report_type,
                    language,
                    status,
                    json.dumps(created_by),
                    json.dumps(reviewed_by),
                    json.dumps(organization),
                    now,
                    now,
                ),
            )
            con.execute(
                """
                INSERT INTO report_versions (id, report_id, version, mode, data_hash, calc_snapshot_json,
                    config_json, editorial_json, engine_version, rule_corpus_version, created_at)
                VALUES (?, ?, '1.0', 'INITIAL', ?, ?, ?, ?, 'ParasharChakshu-2.x', 'KB-3.0-513', ?)
                """,
                (
                    uuid.uuid4().hex,
                    rid,
                    data_hash,
                    json.dumps(calc_snapshot),
                    json.dumps(config),
                    json.dumps(editorial or {}),
                    now,
                ),
            )
        return self.get_report(rid)  # type: ignore[return-value]

    def get_report(self, rid: str) -> dict[str, Any] | None:
        with self._conn() as con:
            row = con.execute("SELECT * FROM reports WHERE id = ?", (rid,)).fetchone()
            if not row:
                return None
            vers = con.execute(
                "SELECT * FROM report_versions WHERE report_id = ? ORDER BY created_at ASC",
                (rid,),
            ).fetchall()
        rep = self._row_to_report(row)
        rep["versions"] = [self._row_to_version(v) for v in vers]
        return rep

    def list_reports(
        self,
        *,
        kundali_id: str = "",
        status: str = "",
    ) -> list[dict[str, Any]]:
        sql = "SELECT * FROM reports WHERE 1=1"
        params: list[Any] = []
        if kundali_id.strip():
            sql += " AND kundali_id = ?"
            params.append(kundali_id.strip())
        if status.strip():
            sql += " AND status = ?"
            params.append(status.strip())
        sql += " ORDER BY updated_at DESC"
        with self._conn() as con:
            return [self._row_to_report(r) for r in con.execute(sql, params).fetchall()]

    @staticmethod
    def _next_minor(cur_ver: str) -> str:
        parts = cur_ver.split(".")
        try:
            maj = int(parts[0])
            mn = int(parts[1]) + 1 if len(parts) > 1 else 1
            return f"{maj}.{mn}"
        except ValueError:
            return "1.1"

    def add_report_version(
        self,
        rid: str,
        *,
        mode: str,
        title: str | None = None,
        status: str = "Edited",
        calc_snapshot: dict[str, Any] | None = None,
        config: dict[str, Any] | None = None,
        editorial: dict[str, Any] | None = None,
    ) -> dict[str, Any] | None:
        rep = self.get_report(rid)
        if not rep:
            return None
        latest = rep["versions"][-1]
        next_ver = self._next_minor(rep["current_version"])
        new_calc = calc_snapshot if calc_snapshot is not None else latest["calc_snapshot"]
        new_cfg = config if config is not None else latest["config"]
        new_ed = editorial if editorial is not None else latest["editorial"]
        now = _now_iso()
        data_hash = hashlib.sha256(
            json.dumps(
                {"calc": new_calc, "config": new_cfg, "editorial": new_ed}, sort_keys=True
            ).encode("utf-8")
        ).hexdigest()
        with self._conn() as con:
            con.execute(
                """
                INSERT INTO report_versions (id, report_id, version, mode, data_hash, calc_snapshot_json,
                    config_json, editorial_json, engine_version, rule_corpus_version, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'ParasharChakshu-2.x', 'KB-3.0-513', ?)
                """,
                (
                    uuid.uuid4().hex,
                    rid,
                    next_ver,
                    mode,
                    data_hash,
                    json.dumps(new_calc),
                    json.dumps(new_cfg),
                    json.dumps(new_ed),
                    now,
                ),
            )
            con.execute(
                "UPDATE reports SET title = ?, status = ?, current_version = ?, updated_at = ? WHERE id = ?",
                (title or rep["title"], status, next_ver, now, rid),
            )
        return self.get_report(rid)

    def duplicate_report(self, rid: str) -> dict[str, Any] | None:
        rep = self.get_report(rid)
        if not rep or not rep["versions"]:
            return None
        latest = rep["versions"][-1]
        return self.create_report(
            kundali_id=rep["kundali_id"],
            title=f"{rep['title']} (Copy)",
            report_type=rep["report_type"],
            language=rep["language"],
            created_by=rep["created_by"],
            reviewed_by=rep["reviewed_by"],
            organization=rep["organization"],
            calc_snapshot=latest["calc_snapshot"],
            config=latest["config"],
            editorial=latest["editorial"],
            status="Draft",
        )

    # --- PDF Presets ---
    def list_presets(self) -> list[dict[str, Any]]:
        with self._conn() as con:
            rows = con.execute(
                "SELECT * FROM pdf_presets ORDER BY is_builtin DESC, created_at ASC"
            ).fetchall()
        return [
            {
                "id": r["id"],
                "name": r["name"],
                "is_builtin": bool(r["is_builtin"]),
                "config": json.loads(r["config_json"]),
            }
            for r in rows
        ]

    def save_preset(self, name: str, config: dict[str, Any]) -> dict[str, Any]:
        pid = f"preset-{uuid.uuid4().hex[:8]}"
        now = _now_iso()
        with self._conn() as con:
            con.execute(
                "INSERT INTO pdf_presets (id, name, is_builtin, config_json, created_at) VALUES (?, ?, 0, ?, ?)",
                (pid, name.strip(), json.dumps(config), now),
            )
        return {"id": pid, "name": name.strip(), "is_builtin": False, "config": config}
