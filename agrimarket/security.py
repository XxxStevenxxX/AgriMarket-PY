import re
import secrets
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError, VerificationError
from .exceptions import ValidationError

_PASSWORDS = PasswordHasher(time_cost=3, memory_cost=65536, parallelism=2)
_EMAIL = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]{2,}$")


def normalize_email(email: str) -> str:
    return (email or "").strip().lower()


def normalize_phone(phone: str) -> str:
    digits = re.sub(r"\D", "", phone or "")
    if digits.startswith("57") and len(digits) == 12:
        digits = digits[2:]
    return digits


def validate_phone(phone: str) -> str:
    digits = normalize_phone(phone)
    if not re.fullmatch(r"3\d{9}", digits):
        raise ValidationError("El celular debe tener 10 dígitos y comenzar por 3.")
    return digits


def hash_password(password: str) -> str:
    if not password or len(password) < 6 or not re.search(r"\d", password):
        raise ValidationError("La contraseña debe tener al menos 6 caracteres e incluir un número.")
    return _PASSWORDS.hash(password)


def verify_password(password_hash: str, password: str) -> bool:
    try:
        return _PASSWORDS.verify(password_hash, password)
    except (VerifyMismatchError, VerificationError, TypeError):
        return False


def validate_email(email: str) -> str:
    value = normalize_email(email)
    if not _EMAIL.fullmatch(value):
        raise ValidationError("El correo debe tener un formato válido.")
    return value


def csrf_value() -> str:
    return secrets.token_urlsafe(32)
