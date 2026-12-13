"""
Catálogo maestro de ofertas comerciales de AgriMarket.

Estos productos son ofertas reales de demostración:
tienen precio, inventario y permiten generar solicitudes
de compra gestionadas desde el panel del productor.

Los datos de este archivo son la fuente inicial.
El inventario operativo se conserva en la base de datos.
"""

MARKETPLACE_PRODUCER = {
    "id": "prd-esperanza",
    "name": "Juan Pérez",
    "email": "productor@demo.com",
    "farm": "Finca La Esperanza",
    "department": "Boyacá",
    "municipality": "Ventaquemada",
    "production_type": "Producción mixta",
    "phone": "3108854796",
}

MARKETPLACE_PRODUCTS = [
    {
        "id": "market-papa",
        "name": "Papa",
        "description": (
            "Papa fresca de la Finca La Esperanza, "
            "cultivada en Ventaquemada, Boyacá."
        ),
        "category": "tuberculos",
        "unit": "kilo",
        "price": 2500,
        "quantity": 200,
        "photo_path": "/static/catalog/papa.webp",
    },
    {
        "id": "market-tomate",
        "name": "Tomate",
        "description": (
            "Tomate fresco seleccionado para consumo y "
            "comercialización directa."
        ),
        "category": "hortalizas",
        "unit": "kilo",
        "price": 3500,
        "quantity": 100,
        "photo_path": "/static/catalog/tomate.webp",
    },
    {
        "id": "market-cebolla",
        "name": "Cebolla cabezona",
        "description": (
            "Cebolla cabezona fresca de la Finca La Esperanza."
        ),
        "category": "hortalizas",
        "unit": "kilo",
        "price": 3000,
        "quantity": 100,
        "photo_path": "/static/catalog/cebolla.webp",
    },
    {
        "id": "market-mango",
        "name": "Mango",
        "description": (
            "Mango fresco, de pulpa dulce y jugosa, "
            "seleccionado para venta directa."
        ),
        "category": "frutas",
        "unit": "kilo",
        "price": 4000,
        "quantity": 80,
        "photo_path": "/static/catalog/mango.webp",
    },
    {
        "id": "market-huevos",
        "name": "Huevos campesinos",
        "description": (
            "Huevos campesinos comercializados por docena."
        ),
        "category": "lacteos-huevos",
        "unit": "docena",
        "price": 12000,
        "quantity": 50,
        "photo_path": "/static/catalog/huevos.webp",
    },
]
