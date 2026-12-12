from agrimarket.models import Notification
from agrimarket.services.auth import AuthService
from agrimarket.services.notifications import NotificationService
from agrimarket.constants import PRODUCTION_TYPES


def test_notifications_list_and_mark_read(app):
    db = app.state.session_factory()
    try:
        producer = AuthService().register(db, {
            "name": "Pedro", "email": "pedro@example.com", "password": "cosecha123", "farm": "Finca Norte",
            "department": "Boyacá", "municipality": "Tunja", "production_type": PRODUCTION_TYPES[0], "phone": "3101234567",
        })
        service = NotificationService()
        service.create_for_request(db, producer.id, "request-1", "Nueva solicitud", "Hay un nuevo pedido")
        db.flush()
        assert service.unread_count(db, producer.id) == 1
        service.mark_all_read(db, producer.id)
        db.commit()
        assert service.unread_count(db, producer.id) == 0
        assert service.list_for_producer(db, producer.id)[0].is_read is True
    finally:
        db.close()
