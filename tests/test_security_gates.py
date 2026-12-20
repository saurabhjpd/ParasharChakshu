"""Permanent automated security & access-control regression tests (S-1, S-2)."""

from __future__ import annotations

import pytest

from parashar.services.auth import AuthError, issue_actor_token, resolve_actor
from parashar.services.platform import AccessDeniedError, PlatformService


def test_strict_auth_fails_closed_without_configured_secret(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("PARASHAR_AUTH_SECRET", raising=False)
    monkeypatch.setenv("PARASHAR_REQUIRE_SIGNED_AUTH", "true")
    with pytest.raises(AuthError):
        resolve_actor(authorization="Bearer abc.def")
    with pytest.raises(AuthError):
        resolve_actor(x_actor_id="alice", x_actor_role="ADMIN")


def test_old_hardcoded_secret_cannot_forge_admin_token(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("PARASHAR_AUTH_SECRET", raising=False)
    forged = issue_actor_token("attacker", "ADMIN", secret="parashar-dev-ephemeral-secret")
    with pytest.raises(AuthError):
        resolve_actor(authorization=f"Bearer {forged}", require_signed=False)


def test_unsigned_headers_cannot_elevate_to_admin() -> None:
    aid, role = resolve_actor(x_actor_id="alice", x_actor_role="ADMIN", require_signed=False)
    assert aid == "alice"
    assert role != "ADMIN"


def test_default_actor_has_no_admin_bypass_in_platform() -> None:
    with pytest.raises(AccessDeniedError):
        PlatformService._check_access("alice", "bob", "default", "USER")
    with pytest.raises(AccessDeniedError):
        PlatformService._check_access("alice", "bob", "default", "ASTROLOGER")
    # Real ADMIN and owner/assigned still succeed
    PlatformService._check_access("alice", "bob", "admin1", "ADMIN")
    PlatformService._check_access("alice", "bob", "alice", "USER")
    PlatformService._check_access("alice", "bob", "bob", "ASTROLOGER")
