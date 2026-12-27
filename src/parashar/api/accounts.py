"""Browser accounts for private libraries, separate from signed staff/API access."""

import hashlib
import hmac
import secrets
import sqlite3
import time
from collections import defaultdict, deque
from contextlib import closing
from pathlib import Path
from threading import BoundedSemaphore, Lock

from fastapi import FastAPI, HTTPException, Request, Response
from pydantic import BaseModel, Field, SecretStr

from parashar.api.library import LibraryStore

COOKIE = "pc_library_session"
TTL = 7 * 86400
slots = BoundedSemaphore(4)


class Credentials(BaseModel):
    username: str = Field(pattern=r"^[A-Za-z0-9_.-]{3,48}$")
    password: SecretStr = Field(min_length=12, max_length=256)


def digest(password: str, salt: bytes) -> bytes:
    with slots:
        return hashlib.scrypt(password.encode(), salt=salt, n=2**15, r=8, p=3, maxmem=64 * 1024**2)


def session_key(request: Request) -> bytes:
    return hashlib.sha256(request.cookies.get(COOKIE, "").encode()).digest()


class Accounts:
    def __init__(self, app: FastAPI, path: Path):
        self.root = path.parent / (path.name + ".private")
        self.root.mkdir(mode=0o700, exist_ok=True)
        self.path = self.root / "accounts.db"
        self.lock = Lock()
        self.attempts: dict[str, deque[float]] = defaultdict(deque)
        with closing(sqlite3.connect(self.path)) as db:
            db.executescript("""
            CREATE TABLE IF NOT EXISTS users(id TEXT PRIMARY KEY, name TEXT UNIQUE NOT NULL, salt BLOB NOT NULL, verifier BLOB NOT NULL);
            CREATE TABLE IF NOT EXISTS sessions(key BLOB PRIMARY KEY, owner TEXT NOT NULL REFERENCES users(id), expires INTEGER NOT NULL);
            """)
        app.add_api_route("/v1/account/session", self.current, methods=["GET"])
        app.add_api_route("/v1/account/register", self.register, methods=["POST"])
        app.add_api_route("/v1/account/login", self.login, methods=["POST"])
        app.add_api_route("/v1/account/logout", self.logout, methods=["POST"])

    def current(self, request: Request) -> dict[str, str | None]:
        with closing(sqlite3.connect(self.path)) as db:
            row = db.execute(
                "SELECT id,name FROM sessions JOIN users ON owner=id WHERE key=? AND expires>?",
                (session_key(request), int(time.time())),
            ).fetchone()
        return {"id": row[0], "username": row[1]} if row else {"id": None, "username": None}

    def select_library(self, request: Request) -> None:
        uid = self.current(request)["id"]
        if not uid:
            raise HTTPException(401, "Sign in again")
        if request.method != "GET" and request.headers.get("X-Library-Owner") != uid:
            raise HTTPException(403, "Account changed")
        request.state.private_store = LibraryStore(self.root / (uid + ".db"))

    def register(
        self, request: Request, response: Response, credentials: Credentials
    ) -> dict[str, str]:
        return self.authenticate(request, response, credentials, True)

    def login(
        self, request: Request, response: Response, credentials: Credentials
    ) -> dict[str, str]:
        return self.authenticate(request, response, credentials, False)

    def authenticate(
        self, request: Request, response: Response, credentials: Credentials, register: bool
    ) -> dict[str, str]:
        name = credentials.username.lower()
        ip = request.client.host if request.client else "local"
        now = time.monotonic()
        with self.lock:
            for key in list(self.attempts):
                if self.attempts[key][-1] < now - 300:
                    del self.attempts[key]
            for key in ("ip:" + ip, "name:" + name):
                attempts = self.attempts[key]
                while attempts and attempts[0] < now - 300:
                    attempts.popleft()
                if len(attempts) >= 12:
                    raise HTTPException(429, "Too many attempts")
                attempts.append(now)
        token = secrets.token_urlsafe(32)
        with closing(sqlite3.connect(self.path)) as db, db:
            row = db.execute("SELECT id,salt,verifier FROM users WHERE name=?", (name,)).fetchone()
            salt = secrets.token_bytes(16) if register or not row else row[1]
            verifier = digest(credentials.password.get_secret_value(), salt)
            if register:
                uid = secrets.token_hex(16)
                try:
                    db.execute("INSERT INTO users VALUES(?,?,?,?)", (uid, name, salt, verifier))
                except sqlite3.IntegrityError as exc:
                    raise HTTPException(409, "Username unavailable") from exc
            else:
                if not row or not hmac.compare_digest(verifier, row[2]):
                    raise HTTPException(401, "Invalid credentials")
                uid = row[0]
            db.execute(
                "DELETE FROM sessions WHERE key=? OR expires<=?",
                (session_key(request), int(time.time())),
            )
            db.execute(
                "INSERT INTO sessions VALUES(?,?,?)",
                (hashlib.sha256(token.encode()).digest(), uid, int(time.time()) + TTL),
            )
        response.set_cookie(
            COOKIE,
            token,
            max_age=TTL,
            httponly=True,
            samesite="strict",
            secure=request.url.scheme == "https"
            or request.url.hostname not in ("localhost", "127.0.0.1", "::1", "testserver"),
            path="/v1/account",
        )
        return {"id": uid, "username": name}

    def logout(self, request: Request, response: Response) -> dict[str, bool]:
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("DELETE FROM sessions WHERE key=?", (session_key(request),))
        response.delete_cookie(COOKIE, path="/v1/account")
        return {"ok": True}
