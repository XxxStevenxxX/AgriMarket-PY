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
    environment: str = os.getenv("APP_ENV", "development").strip().lower()
    database_url: str = os.getenv("DATABASE_URL", f"sqlite:///{BASE_DIR / 'agrimarket.db'}").strip()
    secret_key: str = os.getenv("SECRET_KEY", "dev-only-change-this-key")
    session_cookie: str = os.getenv("SESSION_COOKIE", "agrimarket_session")
    secure_cookies: bool = _bool("SESSION_HTTPS_ONLY", False)
    upload_dir: Path = Path(os.getenv("UPLOAD_DIR", str(BASE_DIR / "static" / "uploads")))
    max_upload_bytes: int = int(os.getenv("MAX_UPLOAD_BYTES", str(10 * 1024 * 1024)))
    image_storage_backend: str = os.getenv("IMAGE_STORAGE_BACKEND", "local").strip().lower()
    cloudinary_folder: str = os.getenv("CLOUDINARY_FOLDER", "agrimarket/productos").strip("/")
    auto_create_tables: bool = _bool("AUTO_CREATE_TABLES", os.getenv("APP_ENV", "development") == "development")
    initialize_marketplace: bool = _bool("INITIALIZE_MARKETPLACE", False)

    def validate(self) -> None:
        if self.image_storage_backend not in {"local", "cloudinary"}:
            raise RuntimeError("IMAGE_STORAGE_BACKEND debe ser local o cloudinary.")

        if not self.cloudinary_folder:
            raise RuntimeError("CLOUDINARY_FOLDER no puede estar vacía.")

        if self.environment == "production":
            allowed_database_schemes = (
                "postgres://",
                "postgresql://",
                "postgresql+psycopg://",
                "postgresql+psycopg2://",
            )

            if not self.database_url.startswith(allowed_database_schemes):
                raise RuntimeError(
                    "En produccion debes configurar DATABASE_URL de PostgreSQL."
                )

            if self.auto_create_tables:
                raise RuntimeError(
                    "AUTO_CREATE_TABLES debe estar desactivado en produccion; utiliza Alembic."
                )

        if self.environment == "production" and self.image_storage_backend != "cloudinary":
            raise RuntimeError("En producción debes configurar IMAGE_STORAGE_BACKEND=cloudinary.")

        if self.image_storage_backend == "cloudinary":
            individual_credentials = {
                name: os.getenv(name, "").strip()
                for name in (
                    "CLOUDINARY_CLOUD_NAME",
                    "CLOUDINARY_API_KEY",
                    "CLOUDINARY_API_SECRET",
                )
            }

            has_individual_credentials = (
                all(individual_credentials.values())
                and not any(
                    "your_api_key" in value.lower()
                    or "your_api_secret" in value.lower()
                    for value in individual_credentials.values()
                )
            )

            cloudinary_url = os.getenv("CLOUDINARY_URL", "").strip()
            has_url_credentials = (
                cloudinary_url.startswith("cloudinary://")
                and "@" in cloudinary_url
                and ":" in cloudinary_url.split("@", 1)[0]
                and "your_api_key" not in cloudinary_url.lower()
                and "your_api_secret" not in cloudinary_url.lower()
            )

            if not (has_individual_credentials or has_url_credentials):
                raise RuntimeError(
                    "Configura CLOUDINARY_CLOUD_NAME, CLOUDINARY_API_KEY y "
                    "CLOUDINARY_API_SECRET, o proporciona una CLOUDINARY_URL válida."
                )

        if self.environment == "production" and self.secret_key == "dev-only-change-this-key":
            raise RuntimeError("Define SECRET_KEY antes de ejecutar AgriMarket en producción.")
        if len(self.secret_key) < 32 and self.environment == "production":
            raise RuntimeError("SECRET_KEY debe tener al menos 32 caracteres en producción.")
