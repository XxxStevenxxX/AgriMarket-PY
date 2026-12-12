import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool
from agrimarket.config import Settings
from agrimarket.database import Base
from agrimarket.web import create_app


@pytest.fixture
def app(tmp_path):
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    settings = Settings(
        environment="test", database_url="sqlite://", secret_key="test-secret-key-long-enough-for-session-signing",
        upload_dir=tmp_path / "uploads", auto_create_tables=False,
    )
    application = create_app(settings=settings, engine=engine, create_tables=False)
    Base.metadata.create_all(engine)
    application.state.session_factory().close()
    yield application
    Base.metadata.drop_all(engine)
    engine.dispose()


@pytest.fixture
def client(app):
    with TestClient(app) as test_client:
        yield test_client


def csrf_from(html: str) -> str:
    import re
    match = re.search(r'name="csrf" value="([^"]+)"', html)
    assert match, "No se encontró el token CSRF en el formulario"
    return match.group(1)
