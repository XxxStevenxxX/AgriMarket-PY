import pytest
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from agrimarket.config import Settings
from agrimarket.database import Base
from agrimarket.models import Producer, Product
from agrimarket.web import create_app


@pytest.fixture
def marketplace_engine():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    yield engine
    engine.dispose()


def make_settings(tmp_path, initialize_marketplace):
    return Settings(
        environment="test",
        database_url="sqlite://",
        secret_key="test-secret-key-long-enough-for-session-signing",
        upload_dir=tmp_path / "uploads",
        auto_create_tables=False,
        initialize_marketplace=initialize_marketplace,
    )


def count_records(engine, model):
    with Session(engine) as db:
        return db.scalar(select(func.count()).select_from(model))


def test_initializes_marketplace_on_existing_tables(
    tmp_path, marketplace_engine, monkeypatch
):
    monkeypatch.setenv("MARKETPLACE_PRODUCER_PASSWORD", "TestPassword123")

    create_app(
        settings=make_settings(tmp_path, initialize_marketplace=True),
        engine=marketplace_engine,
    )

    with Session(marketplace_engine) as db:
        producer = db.get(Producer, "prd-esperanza")
        products = db.scalars(select(Product)).all()

        assert producer is not None
        assert producer.email == "productor@demo.com"
        assert producer.password_hash != "TestPassword123"
        assert len(products) == 5
        assert {product.id for product in products} == {
            "market-papa",
            "market-tomate",
            "market-cebolla",
            "market-mango",
            "market-huevos",
        }


def test_reinitialization_does_not_duplicate_or_reset_inventory(
    tmp_path, marketplace_engine, monkeypatch
):
    monkeypatch.setenv("MARKETPLACE_PRODUCER_PASSWORD", "TestPassword123")
    settings = make_settings(tmp_path, initialize_marketplace=True)

    create_app(settings=settings, engine=marketplace_engine)

    with Session(marketplace_engine) as db:
        product = db.get(Product, "market-papa")
        product.quantity = 37
        db.commit()

    monkeypatch.delenv("MARKETPLACE_PRODUCER_PASSWORD", raising=False)

    create_app(settings=settings, engine=marketplace_engine)

    assert count_records(marketplace_engine, Producer) == 1
    assert count_records(marketplace_engine, Product) == 5

    with Session(marketplace_engine) as db:
        assert db.get(Product, "market-papa").quantity == 37


def test_marketplace_is_not_initialized_when_disabled(
    tmp_path, marketplace_engine, monkeypatch
):
    monkeypatch.delenv("MARKETPLACE_PRODUCER_PASSWORD", raising=False)

    create_app(
        settings=make_settings(tmp_path, initialize_marketplace=False),
        engine=marketplace_engine,
    )

    assert count_records(marketplace_engine, Producer) == 0
    assert count_records(marketplace_engine, Product) == 0


def test_missing_password_rolls_back_initialization(
    tmp_path, marketplace_engine, monkeypatch
):
    monkeypatch.delenv("MARKETPLACE_PRODUCER_PASSWORD", raising=False)

    with pytest.raises(RuntimeError, match="MARKETPLACE_PRODUCER_PASSWORD"):
        create_app(
            settings=make_settings(tmp_path, initialize_marketplace=True),
            engine=marketplace_engine,
        )

    assert count_records(marketplace_engine, Producer) == 0
    assert count_records(marketplace_engine, Product) == 0
