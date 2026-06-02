import os
import sys

import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import asyncio
from app.db.session import engine
from app.db.base import Base
import app.models  # noqa

async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
        
        from sqlalchemy import insert
        from app.models import Tenant, User
        await conn.execute(
            insert(Tenant).values(id="22222222-2222-2222-2222-22222222222b", name="Test Tenant", is_active=True)
        )
        await conn.execute(
            insert(User).values(
                id="11111111-1111-1111-1111-11111111111a",
                tenant_id="22222222-2222-2222-2222-22222222222b",
                email="test-user@example.com",
                role="super_admin",
                is_active=True
            )
        )

asyncio.run(init_db())

from app.main import app
from app.core.security import create_access_token


def pytest_collection_modifyitems(config, items):
    if os.getenv("RUN_INTEGRATION_TESTS") == "1":
        return

    skip_integration = pytest.mark.skip(
        reason="Integration tests require a configured test database. Set RUN_INTEGRATION_TESTS=1 to enable them."
    )

    for item in items:
        if "integration" in item.nodeid:
            item.add_marker(skip_integration)


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def test_token():
    return create_access_token(subject="11111111-1111-1111-1111-11111111111a", tenant_id="22222222-2222-2222-2222-22222222222b", role="super_admin")


@pytest.fixture
def test_headers(test_token):
    return {"Authorization": f"Bearer {test_token}"}
