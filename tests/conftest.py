"""Configuration de test : aucune base distante, aucun secret réel."""
import os

os.environ.update(
    DATABASE_URL="sqlite://",
    AZURE_LANGUAGE_ENDPOINT="https://example.invalid/",
    AZURE_LANGUAGE_KEY="test",
    SECRET_KEY="cle-de-test-uniquement-0123456789abcdef",
)

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import create_engine  # noqa: E402
from sqlalchemy.orm import sessionmaker  # noqa: E402
from sqlalchemy.pool import StaticPool  # noqa: E402

from backend.app.database import database  # noqa: E402


@pytest.fixture
def client(monkeypatch):
    """API complète sur une base SQLite en mémoire, neuve pour chaque test."""
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    monkeypatch.setattr(database, "engine", engine)
    monkeypatch.setattr(
        database, "SessionLocal", sessionmaker(autoflush=False, bind=engine)
    )
    from backend.app.main import app

    with TestClient(app) as test_client:
        yield test_client
    engine.dispose()
