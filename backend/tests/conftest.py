import os

import pytest
from fastapi.testclient import TestClient


os.environ["AI_SECURITY_DATABASE_URL"] = "sqlite+pysqlite:///:memory:"
os.environ["AI_SECURITY_ENVIRONMENT"] = "test"

from app.db import Base, SessionLocal, engine  # noqa: E402
from app.main import app  # noqa: E402
from app.services.policy import seed_system_rules  # noqa: E402


Base.metadata.create_all(bind=engine)
with SessionLocal() as bootstrap_session:
    seed_system_rules(bootstrap_session)


@pytest.fixture()
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture()
def db():
    with SessionLocal() as session:
        yield session
