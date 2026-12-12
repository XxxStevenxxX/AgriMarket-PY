
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier, Lock

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from agrimarket.constants import PRODUCTION_TYPES
from agrimarket.database import Base
from agrimarket.exceptions import ConflictError
from agrimarket.models import Product
from agrimarket.services.auth import AuthService
from agrimarket.services.products import ProductService
from agrimarket.services.requests import PurchaseRequestService
from agrimarket.models import Product, PurchaseRequest
from sqlalchemy import create_engine, select


def test_simultaneous_requests_do_not_oversell(tmp_path, monkeypatch):
    # Base de datos temporal con conexiones independientes.
    database_file = tmp_path / "concurrency.sqlite3"

    engine = create_engine(
        f"sqlite:///{database_file.as_posix()}",
        connect_args={
            "check_same_thread": False,
            "timeout": 10,
        },
    )

    Base.metadata.create_all(engine)

    SessionFactory = sessionmaker(
        bind=engine,
        autoflush=False,
        expire_on_commit=False,
    )

    barrier = Barrier(2)
    code_lock = Lock()
    codes = iter(["AG-9001", "AG-9002"])

    try:
        # Crear productor y producto para la prueba.
        db = SessionFactory()

        try:
            producer = AuthService().register(db, {
                "name": "Productor de prueba",
                "email": "concurrency@example.com",
                "password": "campo123",
                "farm": "Finca de prueba",
                "department": "Cundinamarca",
                "municipality": "La Mesa",
                "production_type": PRODUCTION_TYPES[0],
                "phone": "3101234567",
            })

            product = ProductService().create(db, producer.id, {
                "name": "Papa criolla",
                "description": "Producto para prueba concurrente",
                "category": "tuberculos",
                "unit": "libra",
                "price": 4800,
                "quantity": 10,
            })

            db.commit()
            product_id = product.id

        finally:
            db.close()

        # Sincronizar los dos hilos ANTES de solicitar
        # el bloqueo de escritura de SQLite.
        original_lock = PurchaseRequestService._lock_product_for_request

        def synchronized_lock(self, db, product_id):
            barrier.wait(timeout=10)
            return original_lock(self, db, product_id)

        monkeypatch.setattr(
            PurchaseRequestService,
            "_lock_product_for_request",
            synchronized_lock,
        )

        # Evitar depender del contador global de solicitudes.
        def unique_code(self, db):
            with code_lock:
                return next(codes)

        monkeypatch.setattr(
            PurchaseRequestService,
            "_next_code",
            unique_code,
        )

        # Cada consumidor utiliza una sesión independiente.
        def submit_request(number):
            db = SessionFactory()

            try:
                created = PurchaseRequestService().create(
                    db,
                    product_id,
                    f"consumer-{number}",
                    {
                        "name": f"Consumidor {number}",
                        "phone": f"310123456{number}",
                        "quantity": 7,
                        "note": "Prueba de concurrencia",
                    },
                )

                db.commit()
                return ("created", created.code)

            except Exception as exc:
                db.rollback()
                return ("error", type(exc).__name__, str(exc))

            finally:
                db.close()

        # Ejecutar ambas solicitudes simultáneamente.
        with ThreadPoolExecutor(max_workers=2) as executor:
            results = list(
                executor.map(submit_request, [1, 2])
            )

        # Verificar el resultado desde otra sesión.
        verify_db = SessionFactory()

        try:
            product = verify_db.get(Product, product_id)

            pending = ProductService().pending_quantity(
                verify_db,
                product_id,
            )

            inventory = product.quantity

        finally:
            verify_db.close()

        created_count = sum(
            result[0] == "created"
            for result in results
        )

        errors = [
            result for result in results
            if result[0] == "error"
        ]

        # Una solicitud debe crearse correctamente.
        assert created_count == 1, (
            f"Se esperaba una solicitud creada. Resultados: {results}"
        )

        # La segunda debe rechazarse por disponibilidad insuficiente.
        assert len(errors) == 1 and errors[0][1] == "ConflictError", (
            f"Se esperaba ConflictError. Resultados: {results}"
        )

        # Verificar que no se haya superado el inventario.
        assert inventory == 10
        assert pending == 7
        assert pending <= inventory


    finally:
        Base.metadata.drop_all(engine)
        engine.dispose()

def test_simultaneous_acceptances_preserve_inventory(tmp_path, monkeypatch):
    database_file = tmp_path / "acceptance_concurrency.sqlite3"

    engine = create_engine(
        f"sqlite:///{database_file.as_posix()}",
        connect_args={
            "check_same_thread": False,
            "timeout": 10,
        },
    )

    Base.metadata.create_all(engine)

    SessionFactory = sessionmaker(
        bind=engine,
        autoflush=False,
        expire_on_commit=False,
    )

    barrier = Barrier(2)

    try:
        # Crear productor, producto y dos solicitudes pendientes.
        db = SessionFactory()

        try:
            producer = AuthService().register(db, {
                "name": "Productor aceptación",
                "email": "acceptance@example.com",
                "password": "campo123",
                "farm": "Finca de prueba",
                "department": "Cundinamarca",
                "municipality": "La Mesa",
                "production_type": PRODUCTION_TYPES[0],
                "phone": "3101234567",
            })

            product = ProductService().create(db, producer.id, {
                "name": "Papa criolla",
                "description": "Prueba de aceptación simultánea",
                "category": "tuberculos",
                "unit": "libra",
                "price": 4800,
                "quantity": 10,
            })

            service = PurchaseRequestService()

            first = service.create(
                db, product.id, "consumer-1",
                {
                    "name": "Consumidor Uno",
                    "phone": "3101234561",
                    "quantity": 6,
                },
            )

            second = service.create(
                db, product.id, "consumer-2",
                {
                    "name": "Consumidor Dos",
                    "phone": "3101234562",
                    "quantity": 4,
                },
            )

            db.commit()

            product_id = product.id
            producer_id = producer.id
            request_ids = [first.id, second.id]

        finally:
            db.close()

        # Sincronizar los dos hilos antes del bloqueo.
        original_lock = PurchaseRequestService._lock_request_for_response

        def synchronized_lock(self, db, request_id):
            barrier.wait(timeout=10)
            return original_lock(self, db, request_id)

        monkeypatch.setattr(
            PurchaseRequestService,
            "_lock_request_for_response",
            synchronized_lock,
        )

        # Cada aceptación utiliza su propia sesión.
        def accept_request(request_id):
            db = SessionFactory()

            try:
                item = PurchaseRequestService().accept(
                    db,
                    request_id,
                    producer_id,
                )

                db.commit()
                return ("accepted", item.id)

            except Exception as exc:
                db.rollback()
                return ("error", type(exc).__name__, str(exc))

            finally:
                db.close()

        with ThreadPoolExecutor(max_workers=2) as executor:
            results = list(
                executor.map(accept_request, request_ids)
            )

        # Verificar el resultado final.
        verify_db = SessionFactory()

        try:
            product = verify_db.get(Product, product_id)

            requests = list(
                verify_db.scalars(
                    select(PurchaseRequest).where(
                        PurchaseRequest.id.in_(request_ids)
                    )
                )
            )

            pending = ProductService().pending_quantity(
                verify_db,
                product_id,
            )

            final_quantity = product.quantity
            statuses = [item.status for item in requests]

        finally:
            verify_db.close()

        assert all(result[0] == "accepted" for result in results), (
            f"Las dos aceptaciones debían completarse: {results}"
        )

        assert len(requests) == 2
        assert statuses == ["aceptada", "aceptada"] or (
            set(statuses) == {"aceptada"}
        )

        assert final_quantity == 0
        assert pending == 0

    finally:
        Base.metadata.drop_all(engine)
        engine.dispose()
