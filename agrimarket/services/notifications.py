from sqlalchemy import select
from sqlalchemy.orm import Session
from ..models import Notification


class NotificationService:
    """Notificaciones internas recibidas por el productor."""

    def create_for_request(self, db: Session, producer_id: str, request_id: str, title: str, message: str) -> Notification:
        notification = Notification(producer_id=producer_id, request_id=request_id, title=title, message=message)
        db.add(notification)
        db.flush()
        return notification

    def list_for_producer(self, db: Session, producer_id: str) -> list[Notification]:
        return list(db.scalars(select(Notification).where(Notification.producer_id == producer_id).order_by(Notification.created_at.desc())))

    def unread_count(self, db: Session, producer_id: str) -> int:
        return len(list(db.scalars(select(Notification.id).where(Notification.producer_id == producer_id, Notification.is_read.is_(False)))))

    def mark_all_read(self, db: Session, producer_id: str) -> None:
        for notification in self.list_for_producer(db, producer_id):
            notification.is_read = True
