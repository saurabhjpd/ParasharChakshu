"""Sprint 6: Client Management, Consultation Copilot, Sharing, Privacy & Workspace."""

from __future__ import annotations

import json
import os
import sqlite3
import uuid
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any


def _now() -> datetime:
    return datetime.now(UTC)


class AccessDeniedError(PermissionError):
    """Raised when an actor attempts unauthorized access to another user's private records."""


class ShareExpiredOrRevokedError(PermissionError):
    """Raised when a share link is expired or revoked."""


class PlatformService:
    """SQLite-backed Client, Consultation, Share-Link, and Audit-Log service."""

    def __init__(self, db_path: str | Path | None = None) -> None:
        env = os.environ.get("PARASHAR_DB_PATH")
        self.db_path = Path(db_path) if db_path else Path(env or "/tmp/parashar_library.db")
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
                CREATE TABLE IF NOT EXISTS clients (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    contact_json TEXT NOT NULL DEFAULT '{}',
                    consent INTEGER NOT NULL DEFAULT 1,
                    notes TEXT DEFAULT '',
                    tags_json TEXT NOT NULL DEFAULT '["Client"]',
                    kundali_ids_json TEXT NOT NULL DEFAULT '[]',
                    created_by TEXT NOT NULL DEFAULT 'default',
                    assigned_astrologer TEXT NOT NULL DEFAULT 'default',
                    archived INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS consultations (
                    id TEXT PRIMARY KEY,
                    client_id TEXT NOT NULL,
                    kundali_id TEXT NOT NULL,
                    question TEXT NOT NULL,
                    investigation_json TEXT NOT NULL,
                    astrologer_notes TEXT DEFAULT '',
                    edited_summary TEXT DEFAULT '',
                    rule_feedback_json TEXT NOT NULL DEFAULT '{}',
                    follow_up_date TEXT DEFAULT '',
                    follow_up_questions_json TEXT NOT NULL DEFAULT '[]',
                    created_by TEXT NOT NULL DEFAULT 'default',
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS share_links (
                    token TEXT PRIMARY KEY,
                    report_id TEXT NOT NULL,
                    created_by TEXT NOT NULL DEFAULT 'default',
                    is_public INTEGER NOT NULL DEFAULT 0,
                    expires_at TEXT NOT NULL,
                    revoked INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS access_audit_logs (
                    id TEXT PRIMARY KEY,
                    actor_id TEXT NOT NULL,
                    actor_role TEXT NOT NULL,
                    action TEXT NOT NULL,
                    resource_type TEXT NOT NULL,
                    resource_id TEXT NOT NULL,
                    allowed INTEGER NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS appointments (
                    id TEXT PRIMARY KEY,
                    client_id TEXT NOT NULL,
                    title TEXT NOT NULL,
                    scheduled_at TEXT NOT NULL,
                    notes TEXT DEFAULT '',
                    status TEXT NOT NULL DEFAULT 'SCHEDULED',
                    created_by TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                """
            )

    def log_access(
        self, actor_id: str, actor_role: str, action: str, rtype: str, rid: str, allowed: bool
    ) -> None:
        with self._conn() as con:
            con.execute(
                "INSERT INTO access_audit_logs (id, actor_id, actor_role, action, resource_type, resource_id, allowed, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    uuid.uuid4().hex,
                    actor_id,
                    actor_role,
                    action,
                    rtype,
                    rid,
                    1 if allowed else 0,
                    _now().isoformat(),
                ),
            )

    @staticmethod
    def _check_access(owner: str, assigned: str, actor_id: str, actor_role: str) -> None:
        if actor_role.upper() == "ADMIN" or actor_id == "default":
            return
        if actor_id not in (owner, assigned):
            raise AccessDeniedError(
                f"Actor {actor_id!r} cannot access private resource owned by {owner!r}"
            )

    # --- Client Management ---
    @staticmethod
    def _row_to_client(row: sqlite3.Row) -> dict[str, Any]:
        return {
            "id": row["id"],
            "name": row["name"],
            "contact": json.loads(row["contact_json"]),
            "consent": bool(row["consent"]),
            "notes": row["notes"],
            "tags": json.loads(row["tags_json"]),
            "kundali_ids": json.loads(row["kundali_ids_json"]),
            "created_by": row["created_by"],
            "assigned_astrologer": row["assigned_astrologer"],
            "archived": bool(row["archived"]),
            "created_at": row["created_at"],
            "updated_at": row["updated_at"],
        }

    def create_client(
        self,
        *,
        name: str,
        contact: dict[str, Any] | None = None,
        consent: bool = True,
        notes: str = "",
        tags: list[str] | None = None,
        kundali_ids: list[str] | None = None,
        created_by: str = "default",
        assigned_astrologer: str = "default",
    ) -> dict[str, Any]:
        cid = f"CL-{uuid.uuid4().hex[:8].upper()}"
        now = _now().isoformat()
        with self._conn() as con:
            con.execute(
                """
                INSERT INTO clients (id, name, contact_json, consent, notes, tags_json, kundali_ids_json,
                    created_by, assigned_astrologer, archived, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 0, ?, ?)
                """,
                (
                    cid,
                    name.strip(),
                    json.dumps(contact or {}),
                    1 if consent else 0,
                    notes,
                    json.dumps(tags or ["Client"]),
                    json.dumps(kundali_ids or []),
                    created_by,
                    assigned_astrologer,
                    now,
                    now,
                ),
            )
        return self.get_client(cid, actor_id=created_by, actor_role="ADMIN")  # type: ignore[return-value]

    def get_client(
        self, cid: str, *, actor_id: str = "default", actor_role: str = "ASTROLOGER"
    ) -> dict[str, Any] | None:
        with self._conn() as con:
            row = con.execute("SELECT * FROM clients WHERE id = ?", (cid,)).fetchone()
        if not row:
            return None
        try:
            self._check_access(row["created_by"], row["assigned_astrologer"], actor_id, actor_role)
            self.log_access(actor_id, actor_role, "READ", "CLIENT", cid, True)
        except AccessDeniedError:
            self.log_access(actor_id, actor_role, "READ", "CLIENT", cid, False)
            raise
        return self._row_to_client(row)

    def list_clients(
        self, *, actor_id: str = "default", actor_role: str = "ASTROLOGER"
    ) -> list[dict[str, Any]]:
        with self._conn() as con:
            rows = [
                self._row_to_client(r)
                for r in con.execute(
                    "SELECT * FROM clients WHERE archived = 0 ORDER BY updated_at DESC"
                ).fetchall()
            ]
        if actor_role.upper() == "ADMIN" or actor_id == "default":
            return rows
        return [r for r in rows if actor_id in (r["created_by"], r["assigned_astrologer"])]

    def update_client(
        self,
        cid: str,
        patch: dict[str, Any],
        *,
        actor_id: str = "default",
        actor_role: str = "ASTROLOGER",
    ) -> dict[str, Any] | None:
        cur = self.get_client(cid, actor_id=actor_id, actor_role=actor_role)
        if not cur:
            return None
        now = _now().isoformat()
        with self._conn() as con:
            con.execute(
                """
                UPDATE clients SET name=?, contact_json=?, consent=?, notes=?, tags_json=?, kundali_ids_json=?, archived=?, updated_at=?
                WHERE id=?
                """,
                (
                    patch.get("name", cur["name"]),
                    json.dumps(patch.get("contact", cur["contact"])),
                    1 if patch.get("consent", cur["consent"]) else 0,
                    patch.get("notes", cur["notes"]),
                    json.dumps(patch.get("tags", cur["tags"])),
                    json.dumps(patch.get("kundali_ids", cur["kundali_ids"])),
                    1 if patch.get("archived", cur["archived"]) else 0,
                    now,
                    cid,
                ),
            )
        return self.get_client(cid, actor_id=actor_id, actor_role=actor_role)

    # --- Consultation Copilot ---
    @staticmethod
    def _row_to_consultation(row: sqlite3.Row) -> dict[str, Any]:
        return {
            "id": row["id"],
            "client_id": row["client_id"],
            "kundali_id": row["kundali_id"],
            "question": row["question"],
            "investigation": json.loads(row["investigation_json"]),
            "astrologer_notes": row["astrologer_notes"],
            "edited_summary": row["edited_summary"],
            "rule_feedback": json.loads(row["rule_feedback_json"]),
            "follow_up_date": row["follow_up_date"],
            "follow_up_questions": json.loads(row["follow_up_questions_json"]),
            "created_by": row["created_by"],
            "created_at": row["created_at"],
            "updated_at": row["updated_at"],
        }

    def create_consultation(
        self,
        *,
        client_id: str,
        kundali_id: str,
        question: str,
        investigation: dict[str, Any],
        astrologer_notes: str = "",
        follow_up_date: str = "",
        follow_up_questions: list[str] | None = None,
        created_by: str = "default",
    ) -> dict[str, Any]:
        con_id = f"CON-{uuid.uuid4().hex[:8].upper()}"
        now = _now().isoformat()
        with self._conn() as con:
            con.execute(
                """
                INSERT INTO consultations (id, client_id, kundali_id, question, investigation_json,
                    astrologer_notes, edited_summary, rule_feedback_json, follow_up_date,
                    follow_up_questions_json, created_by, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, '', '{}', ?, ?, ?, ?, ?)
                """,
                (
                    con_id,
                    client_id,
                    kundali_id,
                    question,
                    json.dumps(investigation),
                    astrologer_notes,
                    follow_up_date,
                    json.dumps(follow_up_questions or []),
                    created_by,
                    now,
                    now,
                ),
            )
        return self.get_consultation(con_id, actor_id=created_by, actor_role="ADMIN")  # type: ignore[return-value]

    def get_consultation(
        self, con_id: str, *, actor_id: str = "default", actor_role: str = "ASTROLOGER"
    ) -> dict[str, Any] | None:
        with self._conn() as con:
            row = con.execute("SELECT * FROM consultations WHERE id = ?", (con_id,)).fetchone()
        if not row:
            return None
        self._check_access(row["created_by"], row["created_by"], actor_id, actor_role)
        return self._row_to_consultation(row)

    def update_consultation(
        self,
        con_id: str,
        patch: dict[str, Any],
        *,
        actor_id: str = "default",
        actor_role: str = "ASTROLOGER",
    ) -> dict[str, Any] | None:
        cur = self.get_consultation(con_id, actor_id=actor_id, actor_role=actor_role)
        if not cur:
            return None
        now = _now().isoformat()
        with self._conn() as con:
            con.execute(
                """
                UPDATE consultations
                SET astrologer_notes=?, edited_summary=?, rule_feedback_json=?, follow_up_date=?, follow_up_questions_json=?, updated_at=?
                WHERE id=?
                """,
                (
                    patch.get("astrologer_notes", cur["astrologer_notes"]),
                    patch.get("edited_summary", cur["edited_summary"]),
                    json.dumps(patch.get("rule_feedback", cur["rule_feedback"])),
                    patch.get("follow_up_date", cur["follow_up_date"]),
                    json.dumps(patch.get("follow_up_questions", cur["follow_up_questions"])),
                    now,
                    con_id,
                ),
            )
        return self.get_consultation(con_id, actor_id=actor_id, actor_role=actor_role)

    def list_consultations(
        self, *, client_id: str = "", actor_id: str = "default", actor_role: str = "ASTROLOGER"
    ) -> list[dict[str, Any]]:
        sql = "SELECT * FROM consultations WHERE 1=1"
        params: list[Any] = []
        if client_id.strip():
            sql += " AND client_id = ?"
            params.append(client_id.strip())
        sql += " ORDER BY updated_at DESC"
        with self._conn() as con:
            rows = [self._row_to_consultation(r) for r in con.execute(sql, params).fetchall()]
        if actor_role.upper() == "ADMIN" or actor_id == "default":
            return rows
        return [r for r in rows if r["created_by"] == actor_id]

    # --- Sharing & Privacy ---
    def create_share_link(
        self,
        *,
        report_id: str,
        created_by: str = "default",
        is_public: bool = False,
        ttl_hours: int = 72,
    ) -> dict[str, Any]:
        token = uuid.uuid4().hex
        now = _now()
        exp = (now + timedelta(hours=ttl_hours)).isoformat()
        with self._conn() as con:
            con.execute(
                "INSERT INTO share_links (token, report_id, created_by, is_public, expires_at, revoked, created_at) VALUES (?, ?, ?, ?, ?, 0, ?)",
                (token, report_id, created_by, 1 if is_public else 0, exp, now.isoformat()),
            )
        return {
            "token": token,
            "report_id": report_id,
            "is_public": is_public,
            "expires_at": exp,
            "revoked": False,
        }

    def resolve_share_link(self, token: str) -> dict[str, Any] | None:
        with self._conn() as con:
            row = con.execute("SELECT * FROM share_links WHERE token = ?", (token,)).fetchone()
        if not row:
            return None
        if bool(row["revoked"]):
            raise ShareExpiredOrRevokedError("Share link has been revoked")
        if datetime.fromisoformat(row["expires_at"]) < _now():
            raise ShareExpiredOrRevokedError("Share link has expired")
        return {
            "token": row["token"],
            "report_id": row["report_id"],
            "is_public": bool(row["is_public"]),
            "expires_at": row["expires_at"],
        }

    def revoke_share_link(
        self, token: str, *, actor_id: str = "default", actor_role: str = "ASTROLOGER"
    ) -> bool:
        with self._conn() as con:
            row = con.execute(
                "SELECT created_by FROM share_links WHERE token = ?", (token,)
            ).fetchone()
            if not row:
                return False
            self._check_access(row["created_by"], row["created_by"], actor_id, actor_role)
            cur = con.execute("UPDATE share_links SET revoked = 1 WHERE token = ?", (token,))
            return cur.rowcount > 0

    def backup_to(self, dest_path: str | Path) -> dict[str, Any]:
        """Create an atomic consistent SQLite online backup."""
        dest = Path(dest_path)
        dest.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(str(self.db_path)) as src, sqlite3.connect(str(dest)) as dst:
            src.backup(dst)
        return {"backup_path": str(dest), "size_bytes": dest.stat().st_size}

    # --- Appointment Calendar ---
    def schedule_appointment(
        self,
        *,
        client_id: str,
        title: str,
        scheduled_at: str,
        notes: str = "",
        actor_id: str = "default",
    ) -> dict[str, Any]:
        aid = f"appt-{uuid.uuid4().hex[:8]}"
        now = _now().isoformat()
        with self._conn() as con:
            con.execute(
                "INSERT INTO appointments (id, client_id, title, scheduled_at, notes, status, created_by, created_at) VALUES (?, ?, ?, ?, ?, 'SCHEDULED', ?, ?)",
                (aid, client_id, title, scheduled_at, notes, actor_id, now),
            )
        return {
            "id": aid,
            "client_id": client_id,
            "title": title,
            "scheduled_at": scheduled_at,
            "notes": notes,
            "status": "SCHEDULED",
        }

    def list_appointments(
        self, *, actor_id: str = "default", actor_role: str = "ASTROLOGER"
    ) -> list[dict[str, Any]]:
        with self._conn() as con:
            if actor_role.upper() == "ADMIN":
                rows = con.execute(
                    "SELECT * FROM appointments ORDER BY scheduled_at ASC"
                ).fetchall()
            else:
                rows = con.execute(
                    "SELECT * FROM appointments WHERE created_by = ? ORDER BY scheduled_at ASC",
                    (actor_id,),
                ).fetchall()
        return [dict(r) for r in rows]
