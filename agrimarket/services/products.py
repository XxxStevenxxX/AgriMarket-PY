from datetime import datetime, timezone
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from ..constants import CATEGORIES, UNITS
from ..exceptions import NotFoundError, PermissionDenied, ValidationError
from ..models import Product, PurchaseRequest


class ProductService:
    """Reglas de publicación, edición, estado y disponibilidad de productos."""

    def validate(self, data: dict) -> dict:
        name = (data.get("name") or "").strip()
        category = (data.get("category") or "").strip()
        unit = (data.get("unit") or "").strip()
        description = (data.get("description") or "").strip()
        try:
            price = int(data.get("price"))
            quantity = int(data.get("quantity"))
        except (TypeError, ValueError):
            raise ValidationError("El precio y la cantidad deben ser números enteros.")
        if not name:
            raise ValidationError("Escribe el nombre del producto.")
        if category not in CATEGORIES or unit not in UNITS:
            raise ValidationError("Selecciona una categoría y una unidad de venta válidas.")
        if price < 50:
            raise ValidationError("El precio debe ser igual o superior a $50.")
        if quantity < 1:
            raise ValidationError("La cantidad disponible debe ser al menos 1.")
        return {"name": name, "description": description, "category": category, "unit": unit,
                "price": price, "quantity": quantity}

    def create(self, db: Session, producer_id: str, data: dict, photo_path: str | None = None) -> Product:
        clean = self.validate(data)
        product = Product(producer_id=producer_id, **clean, photo_path=photo_path, status="publicado")
        db.add(product)
        db.flush()
        return product

    def owned(self, db: Session, product_id: str, producer_id: str, lock: bool = False) -> Product:
        stmt = select(Product).where(Product.id == product_id, Product.producer_id == producer_id)
        if lock:
            stmt = stmt.with_for_update()
        product = db.scalar(stmt)
        if not product:
            raise NotFoundError("No se encontró el producto o no tienes permiso para modificarlo.")
        return product

    def update(self, db: Session, product: Product, data: dict, photo_path: str | None = None) -> Product:
        clean = self.validate(data)
        for key, value in clean.items():
            setattr(product, key, value)
        if photo_path:
            product.photo_path = photo_path
        product.updated_at = datetime.now(timezone.utc)
        db.flush()
        return product

    def change_status(self, product: Product, status: str) -> None:
        if status not in {"publicado", "pausado"}:
            raise ValidationError("El estado solicitado no es válido.")
        product.status = status
        product.updated_at = datetime.now(timezone.utc)

    def delete(self, db: Session, product: Product) -> None:
        db.delete(product)
        db.flush()

    def pending_quantity(self, db: Session, product_id: str, exclude_request_id: str | None = None) -> int:
        stmt = select(func.coalesce(func.sum(PurchaseRequest.quantity), 0)).where(
            PurchaseRequest.product_id == product_id, PurchaseRequest.status == "pendiente"
        )
        if exclude_request_id:
            stmt = stmt.where(PurchaseRequest.id != exclude_request_id)
        return int(db.scalar(stmt) or 0)

    def available_for_request(self, db: Session, product: Product) -> int:
        return max(0, product.quantity - self.pending_quantity(db, product.id))

    def list_for_producer(self, db: Session, producer_id: str) -> list[Product]:
        return list(db.scalars(select(Product).where(Product.producer_id == producer_id).order_by(Product.created_at.desc())))

    def availability_map(self, db: Session, products: list[Product]) -> dict[str, int]:
        product_ids = [product.id for product in products]
        if not product_ids:
            return {}
        rows = db.execute(
            select(PurchaseRequest.product_id, func.sum(PurchaseRequest.quantity))
            .where(PurchaseRequest.product_id.in_(product_ids), PurchaseRequest.status == "pendiente")
            .group_by(PurchaseRequest.product_id)
        ).all()
        reserved = {product_id: int(total or 0) for product_id, total in rows}
        return {product.id: max(0, product.quantity - reserved.get(product.id, 0)) for product in products}
