from sqlalchemy import select, func
from sqlalchemy.orm import Session, joinedload
from ..models import Product, Producer, PurchaseRequest


class CatalogService:
    """Consulta pública y filtrado del catálogo agrícola."""

    def search(self, db: Session, q: str = "", category: str = "", department: str = "", available: bool = False):
        stmt = select(Product).options(joinedload(Product.producer)).where(Product.status == "publicado").order_by(Product.created_at.desc())
        if q.strip():
            term = f"%{q.strip()}%"
            stmt = stmt.where((Product.name.ilike(term)) | (Product.description.ilike(term)))
        if category:
            stmt = stmt.where(Product.category == category)
        if department:
            stmt = stmt.join(Producer).where(Producer.department == department)
        if available:
            pending = select(func.coalesce(func.sum(PurchaseRequest.quantity), 0)).where(
                PurchaseRequest.product_id == Product.id, PurchaseRequest.status == "pendiente"
            ).correlate(Product).scalar_subquery()
            stmt = stmt.where(Product.quantity - pending > 0)
        return list(db.scalars(stmt).unique())

    def get_public(self, db: Session, product_id: str) -> Product | None:
        stmt = select(Product).options(joinedload(Product.producer)).where(
            Product.id == product_id, Product.status == "publicado"
        )
        return db.scalar(stmt)
