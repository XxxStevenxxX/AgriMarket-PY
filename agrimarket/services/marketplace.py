import os

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..data.marketplace import MARKETPLACE_PRODUCER, MARKETPLACE_PRODUCTS
from ..models import Producer, Product
from ..security import hash_password, normalize_email


class MarketplaceService:
    """Inicializa las ofertas comerciales permanentes de AgriMarket."""

    def initialize(self, db: Session) -> None:
        producer_data = MARKETPLACE_PRODUCER
        email = normalize_email(producer_data["email"])

        producer_by_id = db.get(Producer, producer_data["id"])
        producer_by_email = db.scalar(
            select(Producer).where(Producer.email == email)
        )

        if producer_by_id and producer_by_id.email != email:
            raise RuntimeError(
                "El identificador del productor comercial ya pertenece "
                "a otra cuenta."
            )

        if producer_by_email and producer_by_email.id != producer_data["id"]:
            raise RuntimeError(
                "El correo del productor comercial ya pertenece "
                "a otro identificador."
            )

        producer = producer_by_id or producer_by_email

        if producer is None:
            password = os.getenv("MARKETPLACE_PRODUCER_PASSWORD", "")

            if not password:
                raise RuntimeError(
                    "Define MARKETPLACE_PRODUCER_PASSWORD antes de "
                    "crear el productor comercial."
                )

            producer = Producer(
                id=producer_data["id"],
                name=producer_data["name"],
                email=email,
                password_hash=hash_password(password),
                farm=producer_data["farm"],
                department=producer_data["department"],
                municipality=producer_data["municipality"],
                production_type=producer_data["production_type"],
                phone=producer_data["phone"],
                is_active=True,
            )
            db.add(producer)
            db.flush()

        if not producer.is_active:
            raise RuntimeError(
                "La cuenta del productor comercial está inactiva. "
                "Actívala de forma explícita antes de inicializar el catálogo."
            )

        for product_data in MARKETPLACE_PRODUCTS:
            product_id = product_data["id"]
            existing = db.get(Product, product_id)

            if existing is not None:
                if existing.producer_id != producer.id:
                    raise RuntimeError(
                        f"El identificador {product_id} ya pertenece "
                        "a otro productor."
                    )
                continue

            db.add(
                Product(
                    id=product_id,
                    producer_id=producer.id,
                    name=product_data["name"],
                    description=product_data["description"],
                    category=product_data["category"],
                    unit=product_data["unit"],
                    price=product_data["price"],
                    quantity=product_data["quantity"],
                    photo_path=product_data["photo_path"],
                    status="publicado",
                )
            )

        db.commit()
