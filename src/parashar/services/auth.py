"""Sprint 7: Trusted HMAC-SHA256 Actor Authentication & Role Hardening."""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import secrets

# Per-process random fallback used ONLY in non-strict dev/test mode when
# PARASHAR_AUTH_SECRET is not set. Never predictable across processes.
_EPHEMERAL_DEV_SECRET = secrets.token_hex(32)


class AuthError(PermissionError):
    """Raised when actor authentication fails or is missing in strict mode."""


def _secret(override: str | None = None, *, require_configured: bool = False) -> str:
    if override:
        return override
    env = os.environ.get("PARASHAR_AUTH_SECRET", "").strip()
    if env:
        return env
    if require_configured:
        raise AuthError("PARASHAR_AUTH_SECRET must be configured when signed auth is required")
    return _EPHEMERAL_DEV_SECRET


def issue_actor_token(actor_id: str, actor_role: str, secret: str | None = None) -> str:
    """Issue a signed HMAC-SHA256 bearer token for trusted actor identity & role."""
    payload = json.dumps(
        {"sub": actor_id, "role": actor_role.upper()}, separators=(",", ":")
    ).encode("utf-8")
    b64 = base64.urlsafe_b64encode(payload).decode("ascii").rstrip("=")
    sig = hmac.new(_secret(secret).encode("utf-8"), b64.encode("ascii"), hashlib.sha256).hexdigest()
    return f"{b64}.{sig}"


def verify_actor_token(
    token: str, secret: str | None = None, *, require_configured: bool = False
) -> tuple[str, str]:
    """Verify signed HMAC-SHA256 bearer token and return (actor_id, actor_role)."""
    if "." not in token:
        raise AuthError("Malformed bearer token")
    b64, sig = token.split(".", 1)
    expected = hmac.new(
        _secret(secret, require_configured=require_configured).encode("utf-8"),
        b64.encode("ascii"),
        hashlib.sha256,
    ).hexdigest()
    if not hmac.compare_digest(sig, expected):
        raise AuthError("Invalid token signature")
    padded = b64 + "=" * (-len(b64) % 4)
    data = json.loads(base64.urlsafe_b64decode(padded).decode("utf-8"))
    sub = str(data.get("sub", "")).strip()
    role = str(data.get("role", "USER")).strip().upper()
    if not sub or role not in ("USER", "ASTROLOGER", "ADMIN"):
        raise AuthError("Invalid actor claims")
    return sub, role


def resolve_actor(
    *,
    authorization: str | None = None,
    x_actor_id: str | None = None,
    x_actor_role: str | None = None,
    require_signed: bool | None = None,
    secret: str | None = None,
) -> tuple[str, str]:
    """Resolve (actor_id, actor_role) safely; never trust unsigned ADMIN claims."""
    strict = (
        require_signed
        if require_signed is not None
        else os.environ.get("PARASHAR_REQUIRE_SIGNED_AUTH", "").lower() == "true"
    )
    if authorization and authorization.lower().startswith("bearer "):
        tok = authorization[7:].strip()
        return verify_actor_token(tok, secret=secret, require_configured=strict)
    if strict:
        raise AuthError("Signed Bearer token required")
    aid = (x_actor_id or "default").strip() or "default"
    raw_role = (x_actor_role or "ASTROLOGER").strip().upper()
    # Never allow untrusted unsigned headers to elevate to ADMIN
    safe_role = (
        "ASTROLOGER"
        if raw_role == "ADMIN"
        else (raw_role if raw_role in ("USER", "ASTROLOGER") else "USER")
    )
    return aid, safe_role
