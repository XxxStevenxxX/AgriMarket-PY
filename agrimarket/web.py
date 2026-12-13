from pathlib import Path
import logging
from uuid import uuid4
from secrets import compare_digest
from fastapi import APIRouter, Depends, FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy import select, text
from sqlalchemy.orm import Session
from starlette.middleware.sessions import SessionMiddleware
from .config import Settings, BASE_DIR
from .database import Base, build_engine, build_session_factory, get_db
from .models import SequenceCounter, Product, PurchaseRequest
from .constants import CATEGORIES, UNITS, DEPARTMENTS, PRODUCTION_TYPES, REJECTION_REASONS
from .data.catalog import get_reference_products
from .exceptions import DomainError
from .security import csrf_value, normalize_phone
from .services.auth import AuthService
from .services.marketplace import MarketplaceService
from .services.catalog import CatalogService
from .services.images import ImageStorageService
from .services.notifications import NotificationService
from .services.products import ProductService
from .services.requests import PurchaseRequestService
from datetime import timezone
from zoneinfo import ZoneInfo


def flash(request: Request, message: str, kind: str = "success") -> None:
    request.session.setdefault("_flashes", []).append({"message": message, "kind": kind})


def csrf_token(request: Request) -> str:
    token = request.session.get("_csrf")
    if not token:
        token = csrf_value()
        request.session["_csrf"] = token
    return token


def verify_csrf(request: Request, supplied: str) -> None:
    expected = request.session.get("_csrf", "")
    if not expected or not compare_digest(expected, supplied or ""):
        raise HTTPException(status_code=403, detail="La sesiÃ³n del formulario expirÃ³. Recarga la pÃ¡gina e intÃ©ntalo de nuevo.")

BOGOTA_TZ = ZoneInfo("America/Bogota")


def format_local_datetime(value):
    """
    Convierte una fecha almacenada en UTC a la hora de Colombia.
    SQLite puede devolver fechas sin tzinfo, que aquÃ­ se interpretan como UTC.
    """
    if value is None:
        return ""

    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)

    return value.astimezone(BOGOTA_TZ).strftime("%d/%m/%Y %H:%M")


def render(request: Request, templates: Jinja2Templates, name: str, context: dict | None = None, status_code: int = 200):
    ctx = context or {}
    ctx.update({"request": request, "csrf_token": csrf_token(request), "flashes": request.session.pop("_flashes", [])})
    return templates.TemplateResponse(request=request, name=name, context=ctx, status_code=status_code)


def require_producer(request: Request, db: Session):
    producer_id = request.session.get("producer_id")
    if not producer_id:
        return None
    from .models import Producer
    producer = db.get(Producer, producer_id)
    if not producer or not producer.is_active:
        request.session.pop("producer_id", None)
        return None
    return producer

# Precios exclusivamente ilustrativos para el catÃ¡logo de referencia.
DEMO_PRICES = {
    "kilo": 5000,
    "libra": 3000,
    "unidad": 4000,
    "docena": 12000,
    "litro": 4500,
}


def get_demo_price(unit: str) -> int:
    """Obtiene un precio ilustrativo segÃºn la unidad del producto."""
    return DEMO_PRICES.get(unit.lower(), 0)


def create_app(settings: Settings | None = None, engine=None, create_tables: bool | None = None) -> FastAPI:
    logger = logging.getLogger("agrimarket")
    settings = settings or Settings()
    settings.validate()
    engine = engine or build_engine(settings.database_url)
    factory = build_session_factory(engine)
    app = FastAPI(title=settings.app_name, version="3.0.0", docs_url="/api/docs", redoc_url=None)
    app.state.settings = settings
    app.state.engine = engine
    app.state.session_factory = factory
    app.state.auth = AuthService()
    app.state.catalog = CatalogService()
    app.state.products = ProductService()
    app.state.requests = PurchaseRequestService()
    app.state.notifications = NotificationService()
    app.state.images = ImageStorageService(settings.upload_dir, settings.max_upload_bytes)
    app.add_middleware(
        SessionMiddleware, secret_key=settings.secret_key, session_cookie=settings.session_cookie,
        same_site="lax", https_only=settings.secure_cookies, max_age=60 * 60 * 12,
    )
    static_dir = BASE_DIR / "static"
    app.mount("/static", StaticFiles(directory=static_dir), name="static")
    templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

    templates.env.filters["local_datetime"] = format_local_datetime

    templates.env.globals.update(
        categories=CATEGORIES,
        units=UNITS,
        departments=DEPARTMENTS,
        production_types=PRODUCTION_TYPES,
        rejection_reasons=REJECTION_REASONS
    )

    should_create = settings.auto_create_tables if create_tables is None else create_tables
    if should_create:
        Base.metadata.create_all(bind=engine)
        with factory() as db:
            try:
                counter = db.get(SequenceCounter, "purchase_request")
                if counter is None:
                    db.add(SequenceCounter(key="purchase_request", value=1000))
                    db.flush()

                MarketplaceService().initialize(db)

            except Exception:
                db.rollback()
                raise

    @app.get("/health", include_in_schema=False)
    def health(db: Session = Depends(get_db)):
        db.execute(text("SELECT 1"))
        return {"status": "ok", "database": "ok", "application": settings.app_name}

    @app.get("/api/v1/health", tags=["sistema"])
    def api_health(db: Session = Depends(get_db)):
        db.execute(text("SELECT 1"))
        return {"status": "ok", "database": "ok", "version": app.version}

    @app.get("/", response_class=HTMLResponse, name="catalog")
    def catalog_page(
        request: Request,
        q: str = "",
        category: str = "",
        department: str = "",
        available: bool = False,
        db: Session = Depends(get_db)
        ):
        # Publicaciones reales realizadas por los productores.
        products = app.state.catalog.search(
            db, q, category, department, available
        )

        # Productos informativos del catÃ¡logo maestro.
        # No dependen de la base de datos ni representan ofertas de compra.
        term = q.strip().casefold()
        reference_products = []

        for reference in get_reference_products():
            search_text = " ".join([
                reference["name"],
                reference["description"],
                CATEGORIES.get(
                    reference["category"],
                    reference["category"]
                ),
                reference["unit"],
            ]).casefold()

            if term and term not in search_text:
                continue

            if category and reference["category"] != category:
                continue

            reference_products.append(reference)

        return render(request, templates, "catalog.html", {
            "products": products,
            "reference_products": reference_products,
            "q": q,
            "selected_category": category,
            "selected_department": department,
            "available_only": available,
            "availability": app.state.products.availability_map(
                db, products
            ),
        })

    @app.get(
        "/catalogo/referencia/{product_id}",
        response_class=HTMLResponse,
        name="reference_product_detail",
    )
    def reference_product_detail(request: Request, product_id: str):
        reference_products = get_reference_products()

        product = next(
            (item for item in reference_products if item["id"] == product_id),
            None,
        )

        if not product:
            raise HTTPException(
                status_code=404,
                detail="Producto de referencia no encontrado.",
            )

        return render(
        request,
        templates,
        "reference_detail.html",{
        "product": product,
        "demo_price": get_demo_price(product["unit"]),
      },
    )

    @app.get("/productos/{product_id}", response_class=HTMLResponse, name="product_detail")
    def product_detail(request: Request, product_id: str, db: Session = Depends(get_db)):
        product = app.state.catalog.get_public(db, product_id)
        if not product:
            raise HTTPException(status_code=404, detail="Producto no encontrado.")
        stock = app.state.products.available_for_request(db, product)
        return render(request, templates, "product_detail.html", {"product": product, "available_stock": stock})

    @app.post("/productos/{product_id}/solicitudes", name="create_request")
    def create_request(request: Request, product_id: str, csrf: str = Form(...), name: str = Form(...),
                       phone: str = Form(...), quantity: int = Form(...), note: str = Form(""),
                       db: Session = Depends(get_db)):
        verify_csrf(request, csrf)
        consumer_id = request.session.setdefault("consumer_id", uuid4().hex)
        try:
            created = app.state.requests.create(db, product_id, consumer_id, {
                "name": name, "phone": phone, "quantity": quantity, "note": note,
            })
            db.commit()
            flash(request, f"Solicitud {created.code} enviada. El productor recibiÃ³ una notificaciÃ³n.")
            return RedirectResponse("/mis-solicitudes", status_code=303)
        except DomainError as exc:
            db.rollback()
            flash(request, str(exc), "error")
            return RedirectResponse(f"/productos/{product_id}", status_code=303)

    @app.get("/mis-solicitudes", response_class=HTMLResponse, name="my_requests")
    def my_requests(request: Request, db: Session = Depends(get_db)):
        consumer_id = request.session.get("consumer_id")
        items = app.state.requests.list_for_consumer_session(db, consumer_id) if consumer_id else []
        return render(request, templates, "my_requests.html", {"requests": items, "lookup_request": None})

    @app.post("/mis-solicitudes/consultar", response_class=HTMLResponse, name="lookup_request")
    def lookup_request(request: Request, csrf: str = Form(...), code: str = Form(...), phone: str = Form(...),
                       db: Session = Depends(get_db)):
        verify_csrf(request, csrf)
        found = app.state.requests.find_by_code_and_phone(db, code, phone)
        if not found:
            flash(request, "No encontramos una solicitud con ese cÃ³digo y celular.", "error")
        elif found.consumer_session_id != request.session.get("consumer_id"):
            # La consulta por cÃ³digo + celular permite recuperar el estado sin exponer una lista de terceros.
            return render(request, templates, "my_requests.html", {"requests": [], "lookup_request": found})
        return RedirectResponse("/mis-solicitudes", status_code=303)

    @app.get("/productores/registro", response_class=HTMLResponse, name="register")
    def register_page(request: Request):
        if request.session.get("producer_id"):
            return RedirectResponse("/panel", status_code=303)
        return render(request, templates, "register.html", {"values": {}})

    @app.post("/productores/registro", name="register_submit")
    def register_submit(request: Request, csrf: str = Form(...), name: str = Form(...), email: str = Form(...),
                        password: str = Form(...), farm: str = Form(...), department: str = Form(...),
                        municipality: str = Form(...), production_type: str = Form(...), phone: str = Form(...),
                        db: Session = Depends(get_db)):
        verify_csrf(request, csrf)
        try:
            producer = app.state.auth.register(db, {
                "name": name, "email": email, "password": password, "farm": farm,
                "department": department, "municipality": municipality,
                "production_type": production_type, "phone": phone,
            })
            db.commit()
            request.session.clear()
            request.session["producer_id"] = producer.id
            csrf_token(request)
            flash(request, f"Â¡Bienvenido(a), {producer.name}! Tu cuenta estÃ¡ lista.")
            return RedirectResponse("/panel", status_code=303)
        except DomainError as exc:
            db.rollback()
            flash(request, str(exc), "error")
            return render(request, templates, "register.html", {"values": {"name": name, "email": email, "farm": farm,
                "department": department, "municipality": municipality, "production_type": production_type, "phone": phone}}, 400)

    @app.get("/productores/ingresar", response_class=HTMLResponse, name="login")
    def login_page(request: Request):
        if request.session.get("producer_id"):
            return RedirectResponse("/panel", status_code=303)
        return render(request, templates, "login.html", {})

    @app.post("/productores/ingresar", name="login_submit")
    def login_submit(request: Request, csrf: str = Form(...), email: str = Form(...), password: str = Form(...),
                     db: Session = Depends(get_db)):
        verify_csrf(request, csrf)
        try:
            producer = app.state.auth.authenticate(db, email, password)
            request.session.clear()
            request.session["producer_id"] = producer.id
            csrf_token(request)
            flash(request, f"Bienvenido(a), {producer.name}.")
            return RedirectResponse("/panel", status_code=303)
        except DomainError as exc:
            flash(request, str(exc), "error")
            return render(request, templates, "login.html", {"email": email}, 400)

    @app.post("/productores/salir", name="logout")
    def logout(request: Request, csrf: str = Form(...)):
        verify_csrf(request, csrf)
        request.session.clear()
        flash(request, "La sesiÃ³n se cerrÃ³ correctamente.")
        return RedirectResponse("/", status_code=303)

    @app.get("/panel", response_class=HTMLResponse, name="dashboard")
    def dashboard(request: Request, db: Session = Depends(get_db)):
        producer = require_producer(request, db)
        if not producer:
            return RedirectResponse("/productores/ingresar", status_code=303)
        products = app.state.products.list_for_producer(db, producer.id)
        requests = app.state.requests.list_for_producer(db, producer.id)
        notifications = app.state.notifications.list_for_producer(db, producer.id)
        return render(request, templates, "dashboard.html", {
            "producer": producer, "products": products, "availability": app.state.products.availability_map(db, products), "requests": requests,
            "notifications": notifications,
            "unread_count": sum(not n.is_read for n in notifications),
            "pending_count": sum(r.status == "pendiente" for r in requests),
        })

    @app.get("/panel/productos/nuevo", response_class=HTMLResponse, name="new_product")
    def new_product_page(request: Request, db: Session = Depends(get_db)):
        producer = require_producer(request, db)
        if not producer:
            return RedirectResponse("/productores/ingresar", status_code=303)
        return render(request, templates, "product_form.html", {"product": None, "values": {}})

    @app.post("/panel/productos/nuevo", name="new_product_submit")
    def new_product_submit(request: Request, csrf: str = Form(...), name: str = Form(...), description: str = Form(""),
                           category: str = Form(...), unit: str = Form(...), price: int = Form(...), quantity: int = Form(...),
                           photo: UploadFile | None = File(None), db: Session = Depends(get_db)):
        verify_csrf(request, csrf)
        producer = require_producer(request, db)
        if not producer:
            return RedirectResponse("/productores/ingresar", status_code=303)
        try:
            data = {"name": name, "description": description, "category": category, "unit": unit,
                    "price": price, "quantity": quantity}
            app.state.products.validate(data)
            photo_path = app.state.images.save(photo)
            product = app.state.products.create(db, producer.id, data, photo_path)
            db.commit()
            flash(request, f"{product.name} quedÃ³ publicado en el catÃ¡logo.")
            return RedirectResponse("/panel", status_code=303)
        except DomainError as exc:
            db.rollback()
            flash(request, str(exc), "error")
            return render(request, templates, "product_form.html", {"product": None, "values": locals()}, 400)

    @app.get("/panel/productos/{product_id}/editar", response_class=HTMLResponse, name="edit_product")
    def edit_product_page(request: Request, product_id: str, db: Session = Depends(get_db)):
        producer = require_producer(request, db)
        if not producer:
            return RedirectResponse("/productores/ingresar", status_code=303)
        try:
            product = app.state.products.owned(db, product_id, producer.id)
            return render(request, templates, "product_form.html", {"product": product, "values": {}})
        except DomainError as exc:
            flash(request, str(exc), "error")
            return RedirectResponse("/panel", status_code=303)

    @app.post("/panel/productos/{product_id}/editar", name="edit_product_submit")
    def edit_product_submit(request: Request, product_id: str, csrf: str = Form(...), name: str = Form(...),
                            description: str = Form(""), category: str = Form(...), unit: str = Form(...),
                            price: int = Form(...), quantity: int = Form(...), photo: UploadFile | None = File(None),
                            db: Session = Depends(get_db)):
        verify_csrf(request, csrf)
        producer = require_producer(request, db)
        if not producer:
            return RedirectResponse("/productores/ingresar", status_code=303)
        try:
            product = app.state.products.owned(db, product_id, producer.id, lock=True)
            old_photo = product.photo_path
            data = {"name": name, "description": description, "category": category, "unit": unit,
                    "price": price, "quantity": quantity}
            app.state.products.validate(data)
            photo_path = app.state.images.save(photo)
            app.state.products.update(db, product, data, photo_path)
            db.commit()
            if photo_path and old_photo:
                app.state.images.delete(old_photo)
            flash(request, "La publicaciÃ³n se actualizÃ³ correctamente.")
            return RedirectResponse("/panel", status_code=303)
        except DomainError as exc:
            db.rollback()
            flash(request, str(exc), "error")
            return RedirectResponse(f"/panel/productos/{product_id}/editar", status_code=303)

    @app.post("/panel/productos/{product_id}/estado", name="product_status")
    def product_status(request: Request, product_id: str, csrf: str = Form(...), status: str = Form(...),
                       db: Session = Depends(get_db)):
        verify_csrf(request, csrf)
        producer = require_producer(request, db)
        if not producer:
            return RedirectResponse("/productores/ingresar", status_code=303)
        try:
            product = app.state.products.owned(db, product_id, producer.id, lock=True)
            app.state.products.change_status(product, status)
            db.commit()
            flash(request, "El estado de la publicaciÃ³n se actualizÃ³.")
        except DomainError as exc:
            db.rollback()
            flash(request, str(exc), "error")
        return RedirectResponse("/panel", status_code=303)

    @app.post("/panel/productos/{product_id}/eliminar", name="delete_product")
    def delete_product(request: Request, product_id: str, csrf: str = Form(...), db: Session = Depends(get_db)):
        verify_csrf(request, csrf)
        producer = require_producer(request, db)
        if not producer:
            return RedirectResponse("/productores/ingresar", status_code=303)
        try:
            product = app.state.products.owned(db, product_id, producer.id, lock=True)
            old_photo = product.photo_path
            app.state.products.delete(db, product)
            db.commit()
            app.state.images.delete(old_photo)
            flash(request, "La publicaciÃ³n se eliminÃ³.")
        except DomainError as exc:
            db.rollback()
            flash(request, str(exc), "error")
        return RedirectResponse("/panel", status_code=303)

    @app.post("/panel/solicitudes/{request_id}/aceptar", name="accept_request")
    def accept_request(request: Request, request_id: str, csrf: str = Form(...), db: Session = Depends(get_db)):
        verify_csrf(request, csrf)
        producer = require_producer(request, db)
        if not producer:
            return RedirectResponse("/productores/ingresar", status_code=303)
        try:
            item = app.state.requests.accept(db, request_id, producer.id)
            db.commit()
            flash(request, f"La solicitud {item.code} fue aceptada y el inventario se actualizÃ³.")
        except DomainError as exc:
            db.rollback()
            flash(request, str(exc), "error")
        return RedirectResponse("/panel", status_code=303)

    @app.post("/panel/solicitudes/{request_id}/rechazar", name="reject_request")
    def reject_request(request: Request, request_id: str, csrf: str = Form(...), reason: str = Form(...),
                       db: Session = Depends(get_db)):
        verify_csrf(request, csrf)
        producer = require_producer(request, db)
        if not producer:
            return RedirectResponse("/productores/ingresar", status_code=303)
        try:
            item = app.state.requests.reject(db, request_id, producer.id, reason)
            db.commit()
            flash(request, f"La solicitud {item.code} fue rechazada. Las unidades reservadas quedaron liberadas.")
        except DomainError as exc:
            db.rollback()
            flash(request, str(exc), "error")
        return RedirectResponse("/panel", status_code=303)

    @app.post("/panel/notificaciones/leidas", name="read_notifications")
    def read_notifications(request: Request, csrf: str = Form(...), db: Session = Depends(get_db)):
        verify_csrf(request, csrf)
        producer = require_producer(request, db)
        if not producer:
            return RedirectResponse("/productores/ingresar", status_code=303)
        app.state.notifications.mark_all_read(db, producer.id)
        db.commit()
        flash(request, "Notificaciones marcadas como leÃ­das.")
        return RedirectResponse("/panel", status_code=303)

    @app.exception_handler(HTTPException)
    async def http_exception_handler(request: Request, exc: HTTPException):
        if exc.status_code == 404:
            return render(request, templates, "error.html", {"title": "PÃ¡gina no encontrada", "message": "El recurso solicitado no existe."}, 404)
        return JSONResponse({"detail": exc.detail}, status_code=exc.status_code, headers=exc.headers)

    @app.exception_handler(Exception)
    async def unexpected_exception_handler(request: Request, exc: Exception):
        # Registrar el detalle en servidor sin exponer trazas al navegador.
        logger.exception("Error no controlado durante una peticiÃ³n", exc_info=exc)
        return render(request, templates, "error.html", {
            "title": "OcurriÃ³ un error", "message": "No fue posible completar la operaciÃ³n. IntÃ©ntalo nuevamente."
        }, 500)

    return app
