from io import BytesIO
from pathlib import Path
from uuid import uuid4
from fastapi import UploadFile
from PIL import Image, ImageOps, UnidentifiedImageError
from PIL.Image import DecompressionBombError
from ..exceptions import ValidationError

_ALLOWED = {
    "image/jpeg": (".jpg", b"\xff\xd8\xff"),
    "image/png": (".png", b"\x89PNG\r\n\x1a\n"),
    "image/webp": (".webp", b"RIFF"),
}


class ImageStorageService:
    """Valida, redimensiona y comprime fotografías de productos."""

    def __init__(self, upload_dir: Path, max_bytes: int, max_side: int = 800, quality: int = 72):
        self.upload_dir = Path(upload_dir)
        self.max_bytes = max_bytes
        self.max_side = max_side
        self.quality = quality
        self.upload_dir.mkdir(parents=True, exist_ok=True)

    def _compress(self, content: bytes) -> bytes:
        try:
            with Image.open(BytesIO(content)) as check:
                check.verify()
            with Image.open(BytesIO(content)) as source:
                source = ImageOps.exif_transpose(source)
                source.thumbnail((self.max_side, self.max_side), Image.Resampling.LANCZOS)
                rgba = source.convert("RGBA")
                background = Image.new("RGB", rgba.size, "white")
                background.paste(rgba, mask=rgba.getchannel("A"))
                output = BytesIO()
                background.save(output, format="JPEG", quality=self.quality, optimize=True, progressive=True)
                return output.getvalue()
        except (UnidentifiedImageError, OSError, ValueError, DecompressionBombError):
            raise ValidationError("El archivo seleccionado no es una imagen válida o está dañado.")

    def save(self, upload: UploadFile | None) -> str | None:
        if not upload or not upload.filename:
            return None
        content = upload.file.read(self.max_bytes + 1)
        if len(content) > self.max_bytes:
            raise ValidationError("La fotografía supera el tamaño máximo permitido de 10 MB.")
        rule = _ALLOWED.get(upload.content_type or "")
        if not rule or not content.startswith(rule[1]):
            raise ValidationError("Utiliza una fotografía JPG, PNG o WEBP válida.")
        if rule[0] == ".webp" and content[8:12] != b"WEBP":
            raise ValidationError("El archivo WEBP no es válido.")
        compressed = self._compress(content)
        filename = f"{uuid4().hex}.jpg"
        (self.upload_dir / filename).write_bytes(compressed)
        return f"/static/uploads/{filename}"

    def delete(self, relative_path: str | None) -> None:
        if not relative_path or not relative_path.startswith("/static/uploads/"):
            return
        target = (self.upload_dir / Path(relative_path).name).resolve()
        if target.parent == self.upload_dir.resolve() and target.exists():
            target.unlink(missing_ok=True)
