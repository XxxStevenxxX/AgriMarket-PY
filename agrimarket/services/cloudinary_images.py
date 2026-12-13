from io import BytesIO
import os
from urllib.parse import quote, urlsplit

from fastapi import UploadFile
from PIL import Image, ImageOps, UnidentifiedImageError
from PIL.Image import DecompressionBombError

from ..exceptions import ValidationError


_ALLOWED = {
    "image/jpeg": (".jpg", b"\xff\xd8\xff"),
    "image/png": (".png", b"\x89PNG\r\n\x1a\n"),
    "image/webp": (".webp", b"RIFF"),
}

MAX_IMAGE_PIXELS = 20_000_000


def cloudinary_image_url(reference: str | None, image_class=None) -> str | None:
    """Convierte referencias Cloudinary en URLs HTTPS y conserva rutas locales."""
    if not reference or not isinstance(reference, str):
        return reference

    prefix = "cloudinary:"
    if not reference.startswith(prefix):
        return reference

    public_id = reference[len(prefix):].strip()
    if not public_id:
        return None

    # Permite inyectar una clase de imagen en pruebas unitarias.
    if image_class is not None:
        return image_class(public_id).build_url(format="jpg", secure=True)

    cloud_name = os.getenv("CLOUDINARY_CLOUD_NAME", "").strip()

    if not cloud_name:
        configured_url = os.getenv("CLOUDINARY_URL", "")
        cloud_name = urlsplit(configured_url).hostname or ""

    # En desarrollo y pruebas puede no existir una cuenta Cloudinary.
    if not cloud_name:
        return None

    encoded_id = "/".join(
        quote(segment, safe="") for segment in public_id.split("/")
    )
    return (
        f"https://res.cloudinary.com/{quote(cloud_name, safe='')}"
        f"/image/upload/{encoded_id}.jpg"
    )


class CloudinaryImageStorageService:
    """Valida, comprime y almacena fotografías en Cloudinary."""

    def __init__(
        self,
        max_bytes: int,
        folder: str = "agrimarket/productos",
        uploader=None,
        max_side: int = 800,
        quality: int = 72,
    ):
        self.max_bytes = max_bytes
        self.folder = folder
        self.max_side = max_side
        self.quality = quality

        if uploader is None:
            try:
                import cloudinary
                from cloudinary import uploader as cloudinary_uploader
            except ImportError as exc:
                raise RuntimeError(
                    "Instala el paquete cloudinary para utilizar "
                    "el almacenamiento remoto."
                ) from exc

            cloudinary.config(secure=True)
            uploader = cloudinary_uploader

        self.uploader = uploader

    def _compress(self, content: bytes) -> bytes:
        try:
            with Image.open(BytesIO(content)) as check:
                if check.width * check.height > MAX_IMAGE_PIXELS:
                    raise ValidationError(
                        "La fotografía supera las dimensiones máximas permitidas."
                    )
                check.verify()

            with Image.open(BytesIO(content)) as source:
                source = ImageOps.exif_transpose(source)
                source.thumbnail(
                    (self.max_side, self.max_side),
                    Image.Resampling.LANCZOS,
                )

                rgba = source.convert("RGBA")
                background = Image.new("RGB", rgba.size, "white")
                background.paste(rgba, mask=rgba.getchannel("A"))

                output = BytesIO()
                background.save(
                    output,
                    format="JPEG",
                    quality=self.quality,
                    optimize=True,
                    progressive=True,
                )
                return output.getvalue()

        except (
            UnidentifiedImageError,
            OSError,
            ValueError,
            DecompressionBombError,
        ) as exc:
            raise ValidationError(
                "El archivo seleccionado no es una imagen válida o está dañado."
            ) from exc

    def save(self, upload: UploadFile | None) -> str | None:
        if not upload or not upload.filename:
            return None

        content = upload.file.read(self.max_bytes + 1)

        if len(content) > self.max_bytes:
            raise ValidationError(
                "La fotografía supera el tamaño máximo permitido de 10 MB."
            )

        rule = _ALLOWED.get(upload.content_type or "")

        if not rule or not content.startswith(rule[1]):
            raise ValidationError(
                "Utiliza una fotografía JPG, PNG o WEBP válida."
            )

        if rule[0] == ".webp" and content[8:12] != b"WEBP":
            raise ValidationError("El archivo WEBP no es válido.")

        compressed = self._compress(content)

        result = self.uploader.upload(
            BytesIO(compressed),
            folder=self.folder,
            resource_type="image",
        )

        public_id = result.get("public_id") if isinstance(result, dict) else None

        if not isinstance(public_id, str) or not public_id.strip():
            raise RuntimeError(
                "Cloudinary no devolvió un identificador válido para la imagen."
            )

        return f"cloudinary:{public_id}"

    def delete(self, reference: str | None) -> None:
        if not isinstance(reference, str):
            return

        prefix = "cloudinary:"
        if not reference.startswith(prefix):
            return

        public_id = reference[len(prefix):].strip()

        if not public_id:
            return

        self.uploader.destroy(public_id, resource_type="image")
