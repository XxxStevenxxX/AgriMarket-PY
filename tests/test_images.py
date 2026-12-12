from io import BytesIO
from PIL import Image
from starlette.datastructures import UploadFile
from agrimarket.exceptions import ValidationError
from agrimarket.services.images import ImageStorageService


def test_image_is_validated_and_compressed_to_jpeg(tmp_path):
    image = Image.new("RGBA", (1600, 1000), (30, 130, 60, 180))
    source = BytesIO()
    image.save(source, format="PNG")
    source.seek(0)
    upload = UploadFile(filename="foto.png", file=source, headers={"content-type": "image/png"})
    service = ImageStorageService(tmp_path, max_bytes=10 * 1024 * 1024)
    path = service.save(upload)
    stored = tmp_path / path.rsplit("/", 1)[1]
    with Image.open(stored) as output:
        assert output.format == "JPEG"
        assert max(output.size) <= 800
    service.delete(path)
    assert not stored.exists()


def test_rejects_file_with_fake_image_mime_type(tmp_path):
    upload = UploadFile(filename="not-image.png", file=BytesIO(b"not an image"), headers={"content-type": "image/png"})
    service = ImageStorageService(tmp_path, max_bytes=1000)
    try:
        service.save(upload)
        assert False, "Expected an invalid image to be rejected"
    except ValidationError:
        assert list(tmp_path.iterdir()) == []
