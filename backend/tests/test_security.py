from jose import jwt

from app.core import security
from app.core.config import settings


def test_password_hash_and_verify():
    pw = "Secret123!"
    hashed = security.get_password_hash(pw)
    assert security.verify_password(pw, hashed)


def test_create_token_contains_claims():
    token = security.create_access_token(subject="user-1", tenant_id="tenant-1", role="merchant")
    payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
    assert payload["sub"] == "user-1"
    assert payload["tenant_id"] == "tenant-1"
    assert payload["role"] == "merchant"
