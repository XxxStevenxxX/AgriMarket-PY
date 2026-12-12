from .conftest import csrf_from


def test_register_login_and_producer_dashboard(client):
    response = client.get("/productores/registro")
    csrf = csrf_from(response.text)
    response = client.post("/productores/registro", data={
        "csrf": csrf, "name": "Rosa Gómez", "email": "rosa@example.com", "password": "campo123",
        "farm": "Finca La Esperanza", "department": "Cundinamarca", "municipality": "La Mesa",
        "production_type": "Frutas y hortalizas", "phone": "3101234567",
    }, follow_redirects=True)
    assert response.status_code == 200
    assert "Panel del productor" in response.text
    assert "Rosa Gómez" in response.text


def test_catalog_and_create_product_request(client):
    page = client.get("/productores/registro")
    client.post("/productores/registro", data={
        "csrf": csrf_from(page.text), "name": "Rosa Gómez", "email": "rosa@example.com", "password": "campo123",
        "farm": "Finca La Esperanza", "department": "Cundinamarca", "municipality": "La Mesa",
        "production_type": "Frutas y hortalizas", "phone": "3101234567",
    })
    page = client.get("/panel/productos/nuevo")
    response = client.post("/panel/productos/nuevo", data={
        "csrf": csrf_from(page.text), "name": "Papa criolla", "description": "Papa fresca",
        "category": "tuberculos", "unit": "libra", "price": "4800", "quantity": "12",
    }, follow_redirects=True)
    assert response.status_code == 200
    assert "Papa criolla" in response.text
    catalog = client.get("/")
    assert "Papa criolla" in catalog.text
    product_id = catalog.text.split('/productos/')[1].split('"')[0]
    detail = client.get(f"/productos/{product_id}")
    req_csrf = csrf_from(detail.text)
    sent = client.post(f"/productos/{product_id}/solicitudes", data={
        "csrf": req_csrf, "name": "Carlos Pérez", "phone": "3112223344", "quantity": "3", "note": "Sin bolsa",
    }, follow_redirects=True)
    assert sent.status_code == 200
    assert "AG-1001" in sent.text
    assert "Pendiente" in sent.text or "pendiente" in sent.text


def test_protected_panel_redirects_without_login(client):
    response = client.get("/panel", follow_redirects=False)
    assert response.status_code == 303
    assert response.headers["location"] == "/productores/ingresar"


def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
