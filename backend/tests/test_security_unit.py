from datetime import timedelta

import pytest
from jose import JWTError, jwt

from app.core.config import settings
from app.core.security import create_access_token, get_password_hash, verify_password


class TestPasswordHashing:
    def test_hash_password(self):
        plain_password = "test123"
        hashed = get_password_hash(plain_password)
        assert hashed != plain_password
        assert verify_password(plain_password, hashed)

    def test_verify_password_incorrect(self):
        plain_password = "test123"
        wrong_password = "wrong"
        hashed = get_password_hash(plain_password)
        assert not verify_password(wrong_password, hashed)


class TestJWTToken:
    def test_create_access_token(self):
        token = create_access_token(subject="user123", tenant_id="tenant-1", role="merchant")
        assert token is not None
        assert isinstance(token, str)

    def test_decode_valid_token(self):
        token = create_access_token(subject="user123", tenant_id="tenant-1", role="merchant")
        decoded = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
        assert decoded["sub"] == "user123"
        assert decoded["role"] == "merchant"

    def test_decode_expired_token(self):
        token = create_access_token(
            subject="user123",
            tenant_id="tenant-1",
            role="merchant",
            expires_delta=timedelta(seconds=-1),
        )
        with pytest.raises(JWTError):
            jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
