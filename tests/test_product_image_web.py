import pytest
from sqlalchemy import select

from agrimarket.exceptions import ValidationError
from agrimarket.models import Producer, Product
from .conftest import csrf_from


class FakeImageStorage:
    def __init__(self, reference="cloudinary:agrimarket/productos/new-image",
                 fail_delete=False):
        self.reference = reference
        self.fail_delete = fail_delete
        self.saved = []
        self.deleted = []

    def save(self, upload):
        if upload is None or not upload.filename:
            return None
        self.saved.append(self.reference)
        return self.reference

    def delete(self, reference):
        self.deleted.append(reference)
        if self.fail_delete:
            raise OSError("Simulated Cloudinary failure")


def register_producer(client):
    page = client.get("/productores/registro")
    response = client.post("/productores/registro", data={
        "csrf": csrf_from(page.text),
        "name": "Productor de Prueba",
        "email": "images@example.com",
        "password": "campo123",
        "farm": "Finca de Prueba",
        "department": "Cundinamarca",
        "municipality": "La Mesa",
        "production_type": "Frutas y hortalizas",
        "phone": "3101234567",
    }, follow_redirects=True)

    assert response.status_code == 200
    assert "Panel del productor" in response.text


def create_product(app, photo_path=None, name="Producto de prueba"):
    with app.state.session_factory() as db:
        producer = db.scalar(
            select(Producer).where(Producer.email == "images@example.com")
        )
        product = app.state.products.create(db, producer.id, {
            "name": name,
            "description": "Producto para pruebas",
            "category": "hortalizas",
            "unit": "kilo",
            "price": 3500,
            "quantity": 20,
        }, photo_path)
        db.commit()
        return product.id


def get_product_photo(app, product_id):
    with app.state.session_factory() as db:
        product = db.get(Product, product_id)
        return product.photo_path if product else None


def product_form_data(csrf, name="Tomate de prueba"):
    return {
        "csrf": csrf,
        "name": name,
        "description": "Cosecha de prueba",
        "category": "hortalizas",
        "unit": "kilo",
        "price": "3500",
        "quantity": "20",
    }


def test_create_product_saves_cloudinary_reference(client, app):
    register_producer(client)
    storage = FakeImageStorage()
    app.state.images = storage

    page = client.get("/panel/productos/nuevo")
    response = client.post(
        "/panel/productos/nuevo",
        data=product_form_data(csrf_from(page.text)),
        files={"photo": ("foto.png", b"fake image", "image/png")},
    )

    assert response.status_code == 200, response.text
    assert storage.saved == [storage.reference]
    assert get_product_photo_by_name(app, "Tomate de prueba") == storage.reference
    assert storage.deleted == []


def get_product_photo_by_name(app, name):
    with app.state.session_factory() as db:
        product = db.scalar(select(Product).where(Product.name == name))
        return product.photo_path if product else None


def test_create_failure_cleans_uploaded_photo(client, app, monkeypatch):
    register_producer(client)
    storage = FakeImageStorage()
    app.state.images = storage

    def fail_create(*args, **kwargs):
        raise ValidationError("Simulated product creation failure")

    monkeypatch.setattr(app.state.products, "create", fail_create)

    page = client.get("/panel/productos/nuevo")
    response = client.post(
        "/panel/productos/nuevo",
        data=product_form_data(csrf_from(page.text), "Producto fallido"),
        files={"photo": ("foto.png", b"fake image", "image/png")},
    )

    assert response.status_code == 400
    assert storage.saved == [storage.reference]
    assert storage.deleted == [storage.reference]
    assert get_product_photo_by_name(app, "Producto fallido") is None


def test_edit_preserves_photo_without_upload_and_replaces_it_after_commit(
    client, app
):
    register_producer(client)
    old_photo = "cloudinary:agrimarket/productos/old-image"
    product_id = create_product(app, old_photo)
    storage = FakeImageStorage()
    app.state.images = storage

    page = client.get(f"/panel/productos/{product_id}/editar")
    response = client.post(
        f"/panel/productos/{product_id}/editar",
        data=product_form_data(csrf_from(page.text)),
    )

    assert response.status_code == 200
    assert get_product_photo(app, product_id) == old_photo
    assert storage.deleted == []

    page = client.get(f"/panel/productos/{product_id}/editar")
    response = client.post(
        f"/panel/productos/{product_id}/editar",
        data=product_form_data(csrf_from(page.text)),
        files={"photo": ("nueva.png", b"fake image", "image/png")},
    )

    assert response.status_code == 200
    assert get_product_photo(app, product_id) == storage.reference
    assert storage.deleted == [old_photo]


def test_edit_failure_cleans_new_photo_and_preserves_old_photo(
    client, app, monkeypatch
):
    register_producer(client)
    old_photo = "cloudinary:agrimarket/productos/old-image"
    product_id = create_product(app, old_photo)
    storage = FakeImageStorage()
    app.state.images = storage

    def fail_update(*args, **kwargs):
        raise ValidationError("Simulated product update failure")

    monkeypatch.setattr(app.state.products, "update", fail_update)

    page = client.get(f"/panel/productos/{product_id}/editar")
    response = client.post(
        f"/panel/productos/{product_id}/editar",
        data=product_form_data(csrf_from(page.text)),
        files={"photo": ("nueva.png", b"fake image", "image/png")},
    )

    assert response.status_code == 200
    assert storage.deleted == [storage.reference]
    assert get_product_photo(app, product_id) == old_photo


def test_delete_product_succeeds_when_cloudinary_delete_fails(client, app):
    register_producer(client)
    old_photo = "cloudinary:agrimarket/productos/old-image"
    product_id = create_product(app, old_photo)
    storage = FakeImageStorage(fail_delete=True)
    app.state.images = storage

    page = client.get(f"/panel/productos/{product_id}/editar")
    response = client.post(
        f"/panel/productos/{product_id}/eliminar",
        data={"csrf": csrf_from(page.text)},
    )

    assert response.status_code == 200
    assert storage.deleted == [old_photo]
    assert get_product_photo(app, product_id) is None
