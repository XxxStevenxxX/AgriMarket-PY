"""Carga opcional de los datos de demostración del MVP original.

Ejecutar únicamente en desarrollo: python -m agrimarket.seed_demo
No crear cuentas demo123 en un entorno público.
"""
from datetime import datetime, timedelta, timezone
from sqlalchemy import select
from agrimarket.config import Settings
from agrimarket.database import Base, build_engine, build_session_factory
from agrimarket.models import Producer, Product, PurchaseRequest, Notification, SequenceCounter
from agrimarket.security import hash_password


def ago(hours: int):
    return datetime.now(timezone.utc) - timedelta(hours=hours)


def seed() -> None:
    settings = Settings()
    if settings.environment == "production":
        raise RuntimeError("La carga de datos demo está bloqueada en producción.")
    engine = build_engine(settings.database_url)
    Base.metadata.create_all(engine)
    factory = build_session_factory(engine)
    with factory() as db:
        if db.scalar(select(Producer.id).limit(1)):
            print("La base de datos ya contiene productores; no se modificó.")
            return
        producer_rows = [
            ("prd-esperanza", "Juan Pérez", "productor@demo.com", "Finca La Esperanza", "Boyacá", "Ventaquemada", "Frutas y hortalizas", "3108854796"),
            ("prd-mirador", "Rosa Cárdenas", "rosa@demo.com", "Huerta El Mirador", "Cundinamarca", "Fusagasugá", "Frutas y hortalizas", "3124567788"),
            ("prd-sanjose", "Hernán Gil", "hernan@demo.com", "Granja San José", "Antioquia", "Rionegro", "Producción mixta", "3157782233"),
            ("prd-naranjos", "Marleny Ortiz", "marleny@demo.com", "Hacienda Los Naranjos", "Santander", "Lebrija", "Frutas y hortalizas", "3176651020"),
            ("prd-cafetal", "Asociación Cafetal del Sur", "cafetal@demo.com", "Cafetal del Sur", "Huila", "Pitalito", "Café y cacao", "3209981122"),
            ("prd-lecheria", "Pedro Rincón", "pedro@demo.com", "Lechería Santa Inés", "Boyacá", "Tibasosa", "Lácteos y huevos", "3134402211"),
        ]
        producers = {}
        for i, row in enumerate(producer_rows):
            pid, name, email, farm, department, municipality, ptype, phone = row
            p = Producer(id=pid, name=name, email=email, password_hash=hash_password("demo123"), farm=farm,
                         department=department, municipality=municipality, production_type=ptype, phone=phone,
                         created_at=ago(24 * (90 - i * 7)))
            db.add(p); producers[pid] = p
        product_rows = [
            ("prod-papa", "prd-esperanza", "Papa criolla", "Papa criolla fresca, cosechada esta semana y seleccionada a mano.", "tuberculos", "libra", 4800, 35, 30),
            ("prod-tomate", "prd-esperanza", "Tomate campesino", "Tomate chonto maduro en mata, ideal para guisos y ensaladas.", "hortalizas", "kilo", 6200, 22, 28),
            ("prod-frijol", "prd-esperanza", "Frijol rojo", "Frijol cargamanto rojo seco, de cosecha anterior.", "granos", "libra", 8900, 0, 26),
            ("prod-fresas", "prd-esperanza", "Fresas", "Fresas dulces cultivadas sin químicos, en canastilla de 2 libras.", "frutas", "canastilla", 9500, 18, 20),
            ("prod-mora", "prd-mirador", "Mora de Castilla", "Mora para jugos y postres, recogida en la madrugada.", "frutas", "libra", 5200, 40, 18),
            ("prod-lechuga", "prd-mirador", "Lechuga crespa", "Lechuga hidropónica, crocante y lavada.", "hortalizas", "unidad", 2500, 60, 16),
            ("prod-cilantro", "prd-mirador", "Cilantro", "Atado de cilantro fresco y aromático.", "hortalizas", "atado", 1500, 45, 15),
            ("prod-aguacate", "prd-sanjose", "Aguacate Hass", "Aguacate Hass de exportación, listo para comer en 2 o 3 días.", "frutas", "kilo", 9800, 50, 14),
            ("prod-platano", "prd-sanjose", "Plátano hartón", "Plátano verde de buen tamaño, ideal para patacones.", "frutas", "unidad", 900, 120, 12),
            ("prod-huevos-sj", "prd-sanjose", "Huevos campesinos", "Huevos de gallinas libres, tamaño AA.", "lacteos-huevos", "docena", 9000, 25, 11),
            ("prod-naranja", "prd-naranjos", "Naranja valencia", "Naranja jugosa para exprimir, bulto de 50 kilos.", "frutas", "bulto", 95000, 8, 10),
            ("prod-mandarina", "prd-naranjos", "Mandarina arrayana", "Mandarina dulce y fácil de pelar.", "frutas", "kilo", 4200, 70, 9),
            ("prod-cafe", "prd-cafetal", "Café especial tostado", "Café de altura tostado medio, notas a panela y cítricos. Bolsa de 500 g.", "cafe-cacao", "unidad", 28000, 30, 8),
            ("prod-cacao", "prd-cafetal", "Cacao en grano", "Cacao fermentado y seco al sol, para chocolate de mesa.", "cafe-cacao", "kilo", 18000, 15, 7),
            ("prod-queso", "prd-lecheria", "Queso campesino", "Queso fresco hecho con leche del día, bloque de una libra.", "lacteos-huevos", "libra", 12000, 20, 6),
            ("prod-cuajada", "prd-lecheria", "Cuajada", "Cuajada fresca, perfecta con melao o arequipe.", "lacteos-huevos", "libra", 9000, 0, 5),
            ("prod-arveja", "prd-esperanza", "Arveja verde", "Arveja desgranada, lista para cocinar.", "granos", "libra", 5600, 14, 3),
        ]
        products = {}
        for pid, owner, name, desc, cat, unit, price, qty, hours in product_rows:
            product = Product(id=pid, producer_id=owner, name=name, description=desc, category=cat, unit=unit,
                              price=price, quantity=qty, status="publicado", created_at=ago(hours), updated_at=ago(hours))
            db.add(product); products[pid] = product
        db.flush()
        request_rows = [
            ("AG-1001", "prod-fresas", "Luisa Fernanda", "3005550189", 6, "aceptada", "", 20),
            ("AG-1002", "prod-papa", "Susana Rojas", "3112655992", 10, "pendiente", "", 3),
            ("AG-1003", "prod-tomate", "Carlos Medina", "3201256430", 5, "pendiente", "", 1),
            ("AG-1004", "prod-arveja", "Andrea Gómez", "3159871234", 4, "rechazada", "No hago envíos a esa zona", 30),
        ]
        created_requests = []
        for code, product_id, consumer, phone, qty, status, reason, hours in request_rows:
            product = products[product_id]
            req = PurchaseRequest(
                code=code, product_id=product.id, producer_id=product.producer_id,
                consumer_session_id="seed-demo-session", product_name=product.name, unit=product.unit,
                consumer_name=consumer, consumer_phone=phone, producer_phone=producers[product.producer_id].phone,
                quantity=qty, unit_price=product.price, total=product.price * qty, status=status,
                rejection_reason=reason, created_at=ago(hours), responded_at=ago(hours - 1) if status != "pendiente" else None,
            )
            db.add(req); created_requests.append(req)
        db.flush()
        for req in created_requests:
            if req.status == "pendiente":
                db.add(Notification(
                    producer_id=req.producer_id, request_id=req.id, title=f"Nueva solicitud: {req.product_name}",
                    message=f"{req.consumer_name} solicita {req.quantity} {req.unit}(s). Contacto: {req.consumer_phone}.",
                    is_read=False, created_at=req.created_at,
                ))
        counter = db.get(SequenceCounter, "purchase_request")
        if counter is None:
            db.add(SequenceCounter(key="purchase_request", value=1004))
        else:
            counter.value = 1004
        db.commit()
        print("Datos de demostración cargados: 6 productores, 17 productos y 4 solicitudes.")
        print("Contraseña demo para todas las cuentas: demo123")
        print("Cuenta principal: productor@demo.com")
    engine.dispose()


if __name__ == "__main__":
    seed()
