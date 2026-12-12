import pytest
from sqlalchemy import select
from agrimarket.constants import DEPARTMENTS, PRODUCTION_TYPES
from agrimarket.exceptions import ConflictError, PermissionDenied, ValidationError
from agrimarket.models import Notification, Producer, Product, PurchaseRequest
from agrimarket.services.auth import AuthService
from agrimarket.services.products import ProductService
from agrimarket.services.requests import PurchaseRequestService


def session_for(app):
    return app.state.session_factory()


def create_producer(db):
    return AuthService().register(db, {
        "name": "Rosa Gómez", "email": "rosa@example.com", "password": "campo123",
        "farm": "Finca La Esperanza", "department": "Cundinamarca", "municipality": "La Mesa",
        "production_type": PRODUCTION_TYPES[0], "phone": "3101234567",
    })


def create_product(db, producer, quantity=10):
    return ProductService().create(db, producer.id, {
        "name": "Papa criolla", "description": "Cosecha fresca", "category": "tuberculos",
        "unit": "libra", "price": 4800, "quantity": quantity,
    })


def test_register_hashes_password_and_rejects_duplicate_email(app):
    db = session_for(app)
    try:
        producer = create_producer(db)
        db.commit()
        assert producer.password_hash != "campo123"
        assert AuthService().authenticate(db, "ROSA@example.com", "campo123").id == producer.id
        with pytest.raises(ConflictError):
            create_producer(db)
    finally:
        db.close()


def test_pending_request_reserves_stock_and_creates_notification(app):
    db = session_for(app)
    try:
        producer = create_producer(db)
        product = create_product(db, producer, 10)
        service = PurchaseRequestService()
        created = service.create(db, product.id, "consumer-session-1", {
            "name": "Carlos Pérez", "phone": "3112223344", "quantity": 6, "note": "Entregar en la tarde",
        })
        db.commit()
        assert created.code == "AG-1001"
        assert ProductService().available_for_request(db, product) == 4
        assert db.scalar(select(Notification).where(Notification.request_id == created.id)) is not None
        with pytest.raises(ConflictError):
            service.create(db, product.id, "consumer-session-2", {
                "name": "Ana Ruiz", "phone": "3001234567", "quantity": 5,
            })
    finally:
        db.close()


def test_rejection_releases_reserved_stock(app):
    db = session_for(app)
    try:
        producer = create_producer(db)
        product = create_product(db, producer, 8)
        service = PurchaseRequestService()
        created = service.create(db, product.id, "consumer-session", {
            "name": "Juan Pérez", "phone": "3101234567", "quantity": 5,
        })
        db.flush()
        assert ProductService().available_for_request(db, product) == 3
        service.reject(db, created.id, producer.id, "No hago envíos a esa zona")
        db.commit()
        assert ProductService().available_for_request(db, product) == 8
        assert created.status == "rechazada"
    finally:
        db.close()


def test_acceptance_deducts_stock_and_is_not_repeatable(app):
    db = session_for(app)
    try:
        producer = create_producer(db)
        product = create_product(db, producer, 10)
        service = PurchaseRequestService()
        created = service.create(db, product.id, "consumer-session", {
            "name": "Luisa Fernanda", "phone": "3005550189", "quantity": 4,
        })
        db.flush()
        service.accept(db, created.id, producer.id)
        db.commit()
        db.refresh(product)
        assert product.quantity == 6
        assert created.status == "aceptada"
        with pytest.raises(ConflictError):
            service.accept(db, created.id, producer.id)
    finally:
        db.close()


def test_request_cannot_be_accepted_by_another_producer(app):
    db = session_for(app)
    try:
        producer = create_producer(db)
        product = create_product(db, producer, 10)
        service = PurchaseRequestService()
        created = service.create(db, product.id, "consumer-session", {
            "name": "Luisa", "phone": "3005550189", "quantity": 1,
        })
        other = AuthService().register(db, {
            "name": "Pedro", "email": "pedro@example.com", "password": "cosecha123",
            "farm": "Finca El Roble", "department": "Boyacá", "municipality": "Tunja",
            "production_type": PRODUCTION_TYPES[1], "phone": "3111234567",
        })
        db.flush()
        with pytest.raises(PermissionDenied):
            service.accept(db, created.id, other.id)
    finally:
        db.close()


def test_code_lookup_requires_matching_consumer_phone(app):
    db = session_for(app)
    try:
        producer = create_producer(db)
        product = create_product(db, producer, 5)
        service = PurchaseRequestService()
        created = service.create(db, product.id, "private-consumer-session", {
            "name": "María", "phone": "3005550189", "quantity": 2,
        })
        db.commit()
        assert service.find_by_code_and_phone(db, created.code, "3005550189").id == created.id
        assert service.find_by_code_and_phone(db, created.code, "3000000000") is None
        assert created.producer_phone == producer.phone
    finally:
        db.close()


def test_two_reserved_requests_can_be_accepted_without_overselling(app):
    db = session_for(app)
    try:
        producer = create_producer(db)
        product = create_product(db, producer, 10)
        service = PurchaseRequestService()
        first = service.create(db, product.id, "consumer-1", {
            "name": "Consumidor Uno", "phone": "3001111111", "quantity": 6,
        })
        second = service.create(db, product.id, "consumer-2", {
            "name": "Consumidor Dos", "phone": "3002222222", "quantity": 4,
        })
        db.flush()
        service.accept(db, first.id, producer.id)
        service.accept(db, second.id, producer.id)
        db.commit()
        db.refresh(product)
        assert product.quantity == 0
        assert first.status == "aceptada" and second.status == "aceptada"
    finally:
        db.close()
