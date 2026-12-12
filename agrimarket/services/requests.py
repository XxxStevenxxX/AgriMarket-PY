
import re
from datetime import datetime, timezone
from sqlalchemy import select, text
from sqlalchemy.orm import Session
from ..exceptions import ConflictError, NotFoundError, PermissionDenied, ValidationError
from ..models import Product, Producer, PurchaseRequest, SequenceCounter
from ..security import validate_phone
from .notifications import NotificationService
from .products import ProductService


class PurchaseRequestService:
    """Ciclo de solicitud con reservas de inventario y actualización transaccional."""

    def __init__(self):
        self.products = ProductService()
        self.notifications = NotificationService()

    def _lock_product_for_request(self, db: Session, product_id: str) -> None:
        """
        Serializa la creación de solicitudes en SQLite.
        En otras bases de datos se utiliza SELECT FOR UPDATE.
        """
        if db.get_bind().dialect.name == "sqlite":
            db.execute(
                text("""
                    UPDATE products
                    SET quantity = quantity
                    WHERE id = :product_id
                """),
                {"product_id": product_id},
            )

    def _lock_request_for_response(
        self,
        db: Session,
        request_id: str
    ) -> None:
        """
        Serializa las respuestas de solicitudes en SQLite.
        En otras bases de datos se conserva SELECT FOR UPDATE.
        """
        if db.get_bind().dialect.name == "sqlite":
            db.execute(
                text("""
                    UPDATE purchase_requests
                    SET status = status
                    WHERE id = :request_id
                """),
                {"request_id": request_id},
            )


    def _next_code(self, db: Session) -> str:
        counter = db.scalar(
            select(SequenceCounter)
            .where(SequenceCounter.key == "purchase_request")
            .with_for_update()
        )
        if counter is None:
            counter = SequenceCounter(key="purchase_request", value=1000)
            db.add(counter)
            db.flush()
        counter.value += 1
        db.flush()
        return f"AG-{counter.value}"

    def create(self, db: Session, product_id: str, consumer_session_id: str, data: dict) -> PurchaseRequest:
        # En SQLite se obtiene el bloqueo de escritura antes
        # de consultar la disponibilidad del inventario.
        self._lock_product_for_request(db, product_id)

        product = db.scalar(
            select(Product)
            .where(Product.id == product_id)
            .with_for_update()
        )

        if not product or product.status != "publicado":
            raise NotFoundError("Este producto ya no está disponible.")
        if product.quantity <= 0:
            raise ConflictError("Este producto está agotado por ahora.")

        name = (data.get("name") or "").strip()
        if not name:
            raise ValidationError("Escribe tu nombre.")

        phone = validate_phone(data.get("phone", ""))

        try:
            quantity = int(data.get("quantity"))
        except (TypeError, ValueError):
            raise ValidationError("Selecciona una cantidad válida.")

        if quantity < 1:
            raise ValidationError("Elige al menos una unidad.")

        available = self.products.available_for_request(db, product)

        if quantity > available:
            raise ConflictError(
                f"Solo quedan {available} {product.unit}(s) disponibles, "
                "considerando las solicitudes pendientes."
            )

        code = self._next_code(db)
        producer = db.get(Producer, product.producer_id)

        request = PurchaseRequest(
            code=code,
            product_id=product.id,
            producer_id=product.producer_id,
            consumer_session_id=consumer_session_id,
            product_name=product.name,
            unit=product.unit,
            consumer_name=name,
            consumer_phone=phone,
            producer_phone=producer.phone,
            quantity=quantity,
            unit_price=product.price,
            total=product.price * quantity,
            note=(data.get("note") or "").strip(),
            status="pendiente",
        )

        db.add(request)
        db.flush()

        self.notifications.create_for_request(
            db,
            product.producer_id,
            request.id,
            f"Nueva solicitud: {product.name}",
            f"{name} solicita {quantity} {product.unit}(s). "
            f"Contacto: {phone}. Código: {code}.",
        )

        db.flush()
        return request

    def list_for_producer(self, db: Session, producer_id: str) -> list[PurchaseRequest]:
        requests = list(
            db.scalars(
                select(PurchaseRequest).where(
                    PurchaseRequest.producer_id == producer_id
                )
            )
        )
        order = {"pendiente": 0, "aceptada": 1, "rechazada": 2}

        return sorted(
            requests,
            key=lambda item: (
                order.get(item.status, 9),
                -item.created_at.timestamp()
            )
        )

    def list_for_consumer_session(
        self,
        db: Session,
        session_id: str
    ) -> list[PurchaseRequest]:
        return list(
            db.scalars(
                select(PurchaseRequest)
                .where(PurchaseRequest.consumer_session_id == session_id)
                .order_by(PurchaseRequest.created_at.desc())
            )
        )


    def owned_pending(
        self,
        db: Session,
        request_id: str,
        producer_id: str
        ) -> PurchaseRequest:
        # En SQLite se adquiere el bloqueo antes de leer el estado.
        self._lock_request_for_response(db, request_id)

        request = db.scalar(
            select(PurchaseRequest)
            .where(PurchaseRequest.id == request_id)
            .with_for_update()
        )

        if not request or request.producer_id != producer_id:
            raise PermissionDenied(
                "Esta solicitud no existe o no pertenece a tu cuenta."
            )

        if request.status != "pendiente":
            raise ConflictError("Esta solicitud ya fue respondida.")

        return request

    def accept(
        self,
        db: Session,
        request_id: str,
        producer_id: str
    ) -> PurchaseRequest:
        request = self.owned_pending(db, request_id, producer_id)

        if not request.product_id:
            raise ConflictError("El producto asociado ya no existe.")

        product = db.scalar(
            select(Product)
            .where(Product.id == request.product_id)
            .with_for_update()
        )

        if not product:
            raise NotFoundError("El producto asociado ya no existe.")

        available_for_this = max(
            0,
            product.quantity
            - self.products.pending_quantity(db, product.id, request.id)
        )

        if request.quantity > available_for_this:
            raise ConflictError(
                "No hay suficientes unidades para aceptar esta solicitud. "
                "Actualiza el inventario o recházala."
            )

        product.quantity -= request.quantity
        product.updated_at = datetime.now(timezone.utc)

        request.status = "aceptada"
        request.responded_at = datetime.now(timezone.utc)

        db.flush()
        return request

    def reject(
        self,
        db: Session,
        request_id: str,
        producer_id: str,
        reason: str
    ) -> PurchaseRequest:
        request = self.owned_pending(db, request_id, producer_id)

        reason = (reason or "").strip()

        if not reason:
            raise ValidationError("Selecciona el motivo del rechazo.")

        if len(reason) > 240:
            raise ValidationError(
                "El motivo no puede superar 240 caracteres."
            )

        request.status = "rechazada"
        request.rejection_reason = reason
        request.responded_at = datetime.now(timezone.utc)

        db.flush()
        return request

    def find_by_code_and_phone(
        self,
        db: Session,
        code: str,
        phone: str
    ) -> PurchaseRequest | None:
        normalized_code = (code or "").strip().upper()
        normalized_phone = re.sub(r"\D", "", phone or "")

        if not normalized_code or not normalized_phone:
            return None

        return db.scalar(
            select(PurchaseRequest).where(
                PurchaseRequest.code == normalized_code,
                PurchaseRequest.consumer_phone == normalized_phone
            )
        )
