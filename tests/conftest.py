import os
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient

os.environ["DATABASE_URL"] = "sqlite://"

from app.database import Base, get_db
from app.main import app
from app import tasks as tasks_module

# In-memory SQLite shared across connections via StaticPool — avoids the
# file-locking / stale-handle issues that come with deleting a file-based
# test DB between tests.
engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function", autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(autouse=True)
def mock_celery_tasks(monkeypatch):
    """Prevent tests from requiring a live Redis/Celery worker."""
    class FakeAsyncResult:
        def __init__(self, *a, **kw):
            pass

    monkeypatch.setattr(tasks_module.send_verification_email, "delay", lambda *a, **kw: FakeAsyncResult())
    monkeypatch.setattr(tasks_module.process_resume_upload, "delay", lambda *a, **kw: FakeAsyncResult())


@pytest.fixture(autouse=True)
def mock_cache(monkeypatch):
    """Redis is best-effort in the app already, but stub it so CI never needs a live Redis."""
    import app.routers.jobs as jobs_module
    monkeypatch.setattr(jobs_module, "cache_get", lambda key: None)
    monkeypatch.setattr(jobs_module, "cache_set", lambda key, value, ttl_seconds=60: None)
    monkeypatch.setattr(jobs_module, "cache_invalidate", lambda key: None)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture
def client():
    return TestClient(app)
