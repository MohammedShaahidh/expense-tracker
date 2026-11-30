from collections.abc import Generator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.database import Base, attach_sqlite_foreign_keys, get_db
from app.main import app

@pytest.fixture()
def test_db_session_factory(tmp_path: Path) -> Generator[sessionmaker[Session], None, None]:
    db_file = tmp_path / "test_expense_tracker.db"
    test_engine = create_engine(f"sqlite:///{db_file}", connect_args={"check_same_thread": False})
    attach_sqlite_foreign_keys(test_engine)
    Base.metadata.create_all(bind=test_engine)

    TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
    try:
        yield TestSessionLocal
    finally:
        Base.metadata.drop_all(bind=test_engine)
        test_engine.dispose()

@pytest.fixture()
def db_session(test_db_sesion_factory: sessionmaker[Session]) -> Generator[Session, None, None]:
    db = test_db_sesion_factory()
    try:
        yield db
    finally:
        db.close()

@pytest.fixture()
def client(
    test_db_session_factory: sessionmaker[Session],
) -> Generator[TestClient, None, None]:
    """Provide a FastAPI TestClient whose get_db dependency points to the test DB."""

    def override_get_db() -> Generator[Session, None, None]:
        db = test_db_session_factory()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    try:
        yield TestClient(app)
    finally:
        app.dependency_overrides.clear()


