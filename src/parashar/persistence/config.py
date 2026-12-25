"""Environment-driven PostgreSQL persistence configuration.

Never embeds or logs database credentials.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

KnowledgeBackendMode = Literal["json", "postgres", "shadow"]

_DEFAULT_ENV_FILE = Path(".env.v36.local")


def _parse_env_file(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    if not path.is_file():
        return values
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        values[key.strip()] = val.strip()
    return values


@dataclass(frozen=True)
class PersistenceConfig:
    backend: KnowledgeBackendMode
    host: str
    port: int
    database: str
    app_url: str | None
    migrator_url: str | None
    reader_url: str | None
    release_id: str | None

    def url_for(self, role: Literal["app", "migrator", "reader"] = "app") -> str:
        url = {"app": self.app_url, "migrator": self.migrator_url, "reader": self.reader_url}[role]
        if not url:
            raise RuntimeError(
                f"PostgreSQL URL for role '{role}' is not configured. "
                f"Set PC_KNOWLEDGE_{role.upper()}_URL or provide .env.v36.local."
            )
        return url

    def redacted_summary(self) -> dict[str, object]:
        return {
            "backend": self.backend,
            "host": self.host,
            "port": self.port,
            "database": self.database,
            "app_url_configured": bool(self.app_url),
            "migrator_url_configured": bool(self.migrator_url),
            "reader_url_configured": bool(self.reader_url),
            "release_id": self.release_id,
        }


def load_persistence_config(env_file: Path | None = None) -> PersistenceConfig:
    """Load persistence configuration from environment variables and optional local env file."""
    file_path = env_file
    if file_path is None:
        candidate = os.environ.get("PC_KNOWLEDGE_ENV_FILE")
        if candidate:
            file_path = Path(candidate)
        else:
            repo_root = Path(__file__).resolve().parents[3]
            root_env = repo_root / _DEFAULT_ENV_FILE
            file_path = root_env if root_env.is_file() else _DEFAULT_ENV_FILE

    file_vals = _parse_env_file(file_path)

    def get(key: str, default: str | None = None) -> str | None:
        val = os.environ.get(key)
        if val is not None and val != "":
            return val
        return file_vals.get(key, default)

    raw_backend = (get("KNOWLEDGE_BACKEND", "json") or "json").strip().lower()
    if raw_backend not in ("json", "postgres", "shadow"):
        raise ValueError(
            f"Invalid KNOWLEDGE_BACKEND='{raw_backend}'. Expected one of: json, postgres, shadow."
        )
    backend: KnowledgeBackendMode = raw_backend  # type: ignore[assignment]

    return PersistenceConfig(
        backend=backend,
        host=get("PC_KNOWLEDGE_HOST", "127.0.0.1") or "127.0.0.1",
        port=int(get("PC_KNOWLEDGE_PORT", "5432") or "5432"),
        database=get("PC_KNOWLEDGE_DB", "parashar_knowledge") or "parashar_knowledge",
        app_url=get("PC_KNOWLEDGE_APP_URL"),
        migrator_url=get("PC_KNOWLEDGE_MIGRATOR_URL"),
        reader_url=get("PC_KNOWLEDGE_READER_URL"),
        release_id=get("PC_KNOWLEDGE_RELEASE_ID"),
    )
