from dataclasses import dataclass
from pathlib import Path
import os

BASE_DIR = Path(__file__).resolve().parent.parent


def _bool(name: str, default: bool = False) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    """Configuración centralizada; no contiene secretos codificados."""
    app_name: str = "AgriMarket"
    environment: str = os.getenv("APP_ENV", "development")
    database_url: str = os.getenv("DATABASE_URL", f"sqlite:///{BASE_DIR / 'agrimarket.db'}")
    secret_key: str = os.getenv("SECRET_KEY", "dev-only-change-this-key")
    session_cookie: str = os.getenv("SESSION_COOKIE", "agrimarket_session")
    secure_cookies: bool = _bool("SESSION_HTTPS_ONLY", False)
    upload_dir: Path = Path(os.getenv("UPLOAD_DIR", str(BASE_DIR / "static" / "uploads")))
    max_upload_bytes: int = int(os.getenv("MAX_UPLOAD_BYTES", str(10 * 1024 * 1024)))
    auto_create_tables: bool = _bool("AUTO_CREATE_TABLES", os.getenv("APP_ENV", "development") == "development")

    def validate(self) -> None:
        if self.environment == "production" and self.secret_key == "dev-only-change-this-key":
            raise RuntimeError("Define SECRET_KEY antes de ejecutar AgriMarket en producción.")
        if len(self.secret_key) < 32 and self.environment == "production":
            raise RuntimeError("SECRET_KEY debe tener al menos 32 caracteres en producción.")
