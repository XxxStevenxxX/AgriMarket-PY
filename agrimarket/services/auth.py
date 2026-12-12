from sqlalchemy import select
from sqlalchemy.orm import Session
from ..models import Producer
from ..security import hash_password, normalize_email, validate_email, validate_phone, verify_password
from ..exceptions import ConflictError, ValidationError
from ..constants import DEPARTMENTS, PRODUCTION_TYPES


class AuthService:
    """Registro, autenticación y consulta de productores."""

    def register(self, db: Session, data: dict) -> Producer:
        name = (data.get("name") or "").strip()
        farm = (data.get("farm") or "").strip()
        municipality = (data.get("municipality") or "").strip()
        production_type = (data.get("production_type") or "").strip()
        department = (data.get("department") or "").strip()
        if not name or not farm or not municipality:
            raise ValidationError("Completa tu nombre, finca y municipio o vereda.")
        email = validate_email(data.get("email", ""))
        phone = validate_phone(data.get("phone", ""))
        if department not in DEPARTMENTS or production_type not in PRODUCTION_TYPES:
            raise ValidationError("Selecciona un departamento y un tipo de producción válidos.")
        if db.scalar(select(Producer).where(Producer.email == email)):
            raise ConflictError("Este correo ya tiene una cuenta. Ingresa o utiliza otro correo.")
        producer = Producer(
            name=name, email=email, password_hash=hash_password(data.get("password", "")), farm=farm,
            department=department, municipality=municipality, production_type=production_type, phone=phone,
        )
        db.add(producer)
        db.flush()
        return producer

    def authenticate(self, db: Session, email: str, password: str) -> Producer:
        producer = db.scalar(select(Producer).where(Producer.email == normalize_email(email), Producer.is_active.is_(True)))
        if not producer or not verify_password(producer.password_hash, password or ""):
            raise ValidationError("El correo o la contraseña no coinciden.")
        return producer

    def get(self, db: Session, producer_id: str | None) -> Producer | None:
        if not producer_id:
            return None
        return db.get(Producer, producer_id)
