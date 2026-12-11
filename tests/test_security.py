from datetime import timedelta

import jwt
import pytest

from app.auth import create_access_token, hash_password, verify_password
from app.config import Settings, settings


def test_password_hash_uses_salt_and_verifies():
    first = hash_password("correct horse battery staple")
    second = hash_password("correct horse battery staple")
    assert first != second
    assert verify_password("correct horse battery staple", first)
    assert not verify_password("wrong password", first)


def test_access_token_contains_admin_claims_and_expiry():
    token = create_access_token("operator")
    payload = jwt.decode(
        token,
        settings.JWT_SECRET,
        algorithms=[settings.JWT_ALGORITHM],
    )
    assert payload["sub"] == "operator"
    assert payload["role"] == "admin"
    assert payload["exp"] > payload["iat"]


def test_production_configuration_fails_closed_when_secret_missing(monkeypatch):
    monkeypatch.setattr(Settings, "IS_PRODUCTION", True)
    monkeypatch.setattr(Settings, "JWT_SECRET", "")
    monkeypatch.setattr(Settings, "ADMIN_USERNAME", "operator")
    monkeypatch.setattr(Settings, "ADMIN_PASSWORD", "a-strong-password")
    with pytest.raises(RuntimeError, match="JWT_SECRET"):
        Settings.validate_production()
