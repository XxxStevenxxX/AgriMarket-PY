from io import BytesIO

import pytest
from PIL import Image
from agrimarket.exceptions import ValidationError
from starlette.datastructures import UploadFile

cloudinary_module = pytest.importorskip(
    "agrimarket.services.cloudinary_images",
    reason="El adaptador Cloudinary se implementar? posteriormente."
)

CloudinaryImageStorageService = cloudinary_module.CloudinaryImageStorageService
cloudinary_image_url = cloudinary_module.cloudinary_image_url


class FakeUploader:
    """Simula la API de carga y eliminación de Cloudinary."""

    def __init__(self):
        self.uploads = []
        self.deletions = []

    def upload(self, content, **options):
        data = content.read()
        self.uploads.append((data, options))
        return {
            "public_id": "agrimarket/productos/test-image"
        }

    def destroy(self, public_id, **options):
        self.deletions.append((public_id, options))
        return {"result": "ok"}


@pytest.fixture
def uploader():
    return FakeUploader()


@pytest.fixture
def service(uploader):
    return CloudinaryImageStorageService(
        max_bytes=10 * 1024 * 1024,
        folder="agrimarket/productos",
        uploader=uploader,
    )


def test_upload_compresses_image_and_returns_cloudinary_reference(service, uploader):
    image = Image.new("RGBA", (1600, 1000), (30, 130, 60, 180))
    source = BytesIO()
    image.save(source, format="PNG")
    source.seek(0)

    upload = UploadFile(
        filename="foto.png",
        file=source,
        headers={"content-type": "image/png"},
    )

    reference = service.save(upload)

    assert reference == "cloudinary:agrimarket/productos/test-image"
    assert len(uploader.uploads) == 1

    uploaded_content, options = uploader.uploads[0]

    with Image.open(BytesIO(uploaded_content)) as result:
        assert result.format == "JPEG"
        assert max(result.size) <= 800

    assert options["resource_type"] == "image"
    assert options["folder"] == "agrimarket/productos"


def test_rejects_invalid_image_without_calling_cloudinary(service, uploader):
    upload = UploadFile(
        filename="archivo.png",
        file=BytesIO(b"contenido falso"),
        headers={"content-type": "image/png"},
    )

    with pytest.raises(ValidationError):
        service.save(upload)

    assert uploader.uploads == []


def test_rejects_oversized_image_without_calling_cloudinary(uploader):
    service = CloudinaryImageStorageService(
        max_bytes=1000,
        folder="agrimarket/productos",
        uploader=uploader,
    )

    upload = UploadFile(
        filename="grande.jpg",
        file=BytesIO(b"\xff\xd8\xff" + b"x" * 1000),
        headers={"content-type": "image/jpeg"},
    )

    with pytest.raises(ValidationError):
        service.save(upload)

    assert uploader.uploads == []


def test_delete_removes_cloudinary_reference_and_ignores_local_paths(service, uploader):
    service.delete("cloudinary:agrimarket/productos/test-image")

    assert uploader.deletions == [
        (
            "agrimarket/productos/test-image",
            {"resource_type": "image"},
        )
    ]

    service.delete("/static/uploads/foto.jpg")
    service.delete(None)

    assert len(uploader.deletions) == 1

class FailingUploader:
    def upload(self, content, **options):
        raise OSError("Cloudinary unavailable")

    def destroy(self, public_id, **options):
        raise OSError("Cloudinary unavailable")


class InvalidResponseUploader(FakeUploader):
    def upload(self, content, **options):
        self.uploads.append((content.read(), options))
        return {}


def make_valid_upload():
    image = Image.new("RGB", (32, 32), "green")
    source = BytesIO()
    image.save(source, format="PNG")
    source.seek(0)
    return UploadFile(
        filename="foto.png",
        file=source,
        headers={"content-type": "image/png"},
    )


def test_upload_provider_failure_is_propagated():
    service = CloudinaryImageStorageService(
        max_bytes=10 * 1024 * 1024,
        uploader=FailingUploader(),
    )

    with pytest.raises(OSError, match="Cloudinary unavailable"):
        service.save(make_valid_upload())


def test_upload_rejects_provider_response_without_public_id():
    service = CloudinaryImageStorageService(
        max_bytes=10 * 1024 * 1024,
        uploader=InvalidResponseUploader(),
    )

    with pytest.raises(RuntimeError):
        service.save(make_valid_upload())


def test_delete_provider_failure_is_propagated():
    service = CloudinaryImageStorageService(
        max_bytes=10 * 1024 * 1024,
        uploader=FailingUploader(),
    )

    with pytest.raises(OSError, match="Cloudinary unavailable"):
        service.delete("cloudinary:agrimarket/productos/test-image")



class FakeCloudinaryImage:
    def __init__(self, public_id):
        self.public_id = public_id

    def build_url(self, **options):
        assert options == {"format": "jpg", "secure": True}
        return f"https://images.example/{self.public_id}.jpg"


def test_cloudinary_image_url_is_https():
    url = cloudinary_image_url(
        "cloudinary:agrimarket/productos/test-image",
        image_class=FakeCloudinaryImage,
    )
    assert url == "https://images.example/agrimarket/productos/test-image.jpg"


def test_cloudinary_image_url_preserves_local_paths():
    local_path = "/static/uploads/foto.jpg"
    assert cloudinary_image_url(local_path) == local_path
    assert cloudinary_image_url(None) is None


from agrimarket.services import cloudinary_images


def test_rejects_image_exceeding_pixel_limit_before_upload(service, uploader, monkeypatch):
    class OversizedImage:
        width = 5000
        height = 5000

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def verify(self):
            raise AssertionError("No debe decodificar una imagen que supera el límite.")

    monkeypatch.setattr(
        cloudinary_images.Image,
        "open",
        lambda *args, **kwargs: OversizedImage(),
    )

    upload = UploadFile(
        filename="imagen.png",
        file=BytesIO(b"\x89PNG\r\n\x1a\ncontenido"),
        headers={"content-type": "image/png"},
    )

    with pytest.raises(ValidationError, match="dimensiones máximas"):
        service.save(upload)

    assert uploader.uploads == []
