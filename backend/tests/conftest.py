"""Test setup: a throw-away SQLite database migrated with Alembic."""

import os
import tempfile
from pathlib import Path

import pytest

_DB_DIR = tempfile.mkdtemp(prefix="docs-appointment-tests-")
os.environ["DATABASE_URL"] = f"sqlite:///{Path(_DB_DIR, 'test.db').as_posix()}"
os.environ["APP_ENV"] = "Development"

from alembic import command  # noqa: E402
from alembic.config import Config  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import text  # noqa: E402

from app.data.database import Base, engine  # noqa: E402
from app.main import app  # noqa: E402

BACKEND_DIR = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="session", autouse=True)
def _migrate_database():
    config = Config(str(BACKEND_DIR / "alembic.ini"))
    config.set_main_option("script_location", str(BACKEND_DIR / "alembic"))
    command.upgrade(config, "head")
    yield
    engine.dispose()


@pytest.fixture(autouse=True)
def _clean_tables():
    yield
    with engine.begin() as conn:
        for table in reversed(Base.metadata.sorted_tables):
            conn.execute(text(f'DELETE FROM "{table.name}"'))


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


def register_and_login(client: TestClient, role: str, name: str | None = None) -> dict:
    email = f"{role.lower()}{len(name or '')}@test.com" if name else f"{role.lower()}@test.com"
    name = name or f"{role} User"
    response = client.post(
        "/api/auth/register",
        json={"email": email, "password": "Secret@123", "name": name, "role": role},
    )
    assert response.status_code == 201, response.text
    response = client.post("/api/auth/login", json={"email": email, "password": "Secret@123"})
    assert response.status_code == 200, response.text
    body = response.json()
    return {"headers": {"Authorization": f"Bearer {body['token']}"}, "user": body["user"]}
