import pytest
from sqlalchemy import select
from agrimarket.exceptions import NotFoundError, ValidationError
from agrimarket.models import Product
from agrimarket.services.auth import AuthService
from agrimarket.services.catalog import CatalogService
from agrimarket.services.products import ProductService
from agrimarket.services.requests import PurchaseRequestService
from agrimarket.constants import PRODUCTION_TYPES


def make_producer(db, email="farmer@example.com"):
    return AuthService().register(db, {
        "name": "Productor", "email": email, "password": "campo123", "farm": "Finca Verde",
        "department": "Boyacá", "municipality": "Tunja", "production_type": PRODUCTION_TYPES[0],
        "phone": "3101234567",
    })


def test_product_crud_and_pause_status(app):
    db = app.state.session_factory()
    try:
        producer = make_producer(db)
        service = ProductService()
        product = service.create(db, producer.id, {
            "name": "Tomate", "description": "Rojo", "category": "hortalizas", "unit": "kilo",
            "price": 6200, "quantity": 15,
        })
        db.flush()
        service.update(db, product, {
            "name": "Tomate campesino", "description": "Cosecha nueva", "category": "hortalizas",
            "unit": "kilo", "price": 6500, "quantity": 20,
        })
        assert product.name == "Tomate campesino" and product.quantity == 20
        service.change_status(product, "pausado")
        db.flush()
        assert product.status == "pausado"
        assert CatalogService().search(db) == []
        service.change_status(product, "publicado")
        db.flush()
        assert len(CatalogService().search(db, q="campesino", department="Boyacá")) == 1
        service.delete(db, product)
        db.commit()
        assert db.get(Product, product.id) is None
    finally:
        db.close()


def test_product_validation_and_ownership(app):
    db = app.state.session_factory()
    try:
        producer = make_producer(db)
        service = ProductService()
        with pytest.raises(ValidationError):
            service.create(db, producer.id, {
                "name": "", "category": "hortalizas", "unit": "kilo", "price": 10, "quantity": 0,
            })
        product = service.create(db, producer.id, {
            "name": "Yuca", "category": "tuberculos", "unit": "libra", "price": 1500, "quantity": 8,
        })
        with pytest.raises(NotFoundError):
            service.owned(db, product.id, "another-producer-id")
    finally:
        db.close()


def test_availability_map_counts_pending_reservations(app):
    db = app.state.session_factory()
    try:
        producer = make_producer(db)
        service = ProductService()
        product = service.create(db, producer.id, {
            "name": "Zanahoria", "category": "hortalizas", "unit": "kilo", "price": 3000, "quantity": 9,
        })
        PurchaseRequestService().create(db, product.id, "consumer-one", {
            "name": "Comprador", "phone": "3000000001", "quantity": 4,
        })
        db.flush()
        assert service.availability_map(db, [product])[product.id] == 5
    finally:
        db.close()
