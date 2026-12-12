# AgriMarket Python · versión integrada POO

Aplicación web en Python que reconstruye el MVP AgriMarket 2.1 con arquitectura orientada a objetos, persistencia relacional y una interfaz web servida por FastAPI/Jinja2.

## 1. Alcance funcional integrado

| Módulo del MVP original | Implementación Python |
|---|---|
| Catálogos y datos de referencia | `agrimarket/constants.py`: categorías, unidades, departamentos, tipos de producción y motivos de rechazo. |
| Registro e ingreso del productor | `services/auth.py`, entidad `Producer`, sesiones firmadas y hash de contraseña Argon2. |
| Catálogo, búsqueda y filtros | `services/catalog.py`: palabra clave, categoría, departamento y disponibilidad. |
| Publicación y mantenimiento de productos | `services/products.py`: crear, editar, pausar, reactivar, eliminar y cargar fotografías. |
| Disponibilidad e inventario | Reserva lógica a partir de solicitudes pendientes; aceptación descuenta inventario; rechazo libera la reserva. |
| Solicitudes del consumidor | `services/requests.py`: datos de contacto, cantidad, nota, código AG-1001, precio histórico y consulta de estado. |
| Notificaciones del productor | `services/notifications.py`: avisos, contador y marcación como leídos. |
| Validaciones y seguridad | Validación de correo, contraseña y celular colombiano; Argon2; CSRF; sesión HttpOnly firmada. |
| Persistencia | SQLAlchemy con SQLite para desarrollo y PostgreSQL para despliegue. |
| Imágenes | Validación de tipo/contenido y tamaño máximo de 10 MB; nombres aleatorios en almacenamiento persistente. Las fotos se redimensionan a un máximo de 800 px y se comprimen como JPEG. |
| Interfaz | Catálogo público, detalle, solicitud, seguimiento, registro, ingreso, panel del productor y formularios. |

El consumidor no necesita crear una cuenta. Puede ver sus solicitudes desde el navegador donde las generó o recuperarlas con el código de solicitud y el celular usado. Las notificaciones se almacenan en PostgreSQL y se muestran al cargar el panel; esta versión no incorpora notificaciones push ni WebSocket en tiempo real. El productor administra las publicaciones y responde las solicitudes desde un panel privado.

## 2. Arquitectura POO

```text
HTTP / Jinja2
    │
    ▼
agrimarket/web.py                 Controladores y composición de la aplicación
    │
    ├── AuthService                Registro e inicio de sesión
    ├── CatalogService             Catálogo y filtros
    ├── ProductService             Publicaciones, propiedad e inventario
    ├── PurchaseRequestService     Solicitudes y reglas transaccionales
    ├── NotificationService        Notificaciones del productor
    └── ImageStorageService        Validación y almacenamiento de fotografías
    │
    ▼
SQLAlchemy ORM / modelos
    ├── Producer
    ├── Product
    ├── PurchaseRequest
    ├── Notification
    └── SequenceCounter
    │
    ▼
SQLite (desarrollo) / PostgreSQL (despliegue)
```

Los servicios concentran reglas de negocio; los modelos representan entidades; la capa web recibe y responde solicitudes HTTP. La aplicación no guarda contraseñas en texto plano ni depende de `localStorage` para persistir la información comercial.

## 3. Requisitos

- Python 3.11 o superior (la imagen Docker usa Python 3.12).
- Para desarrollo: SQLite, incluido en Python.
- Para despliegue: Docker y Docker Compose, que ejecutan PostgreSQL.

## 4. Ejecutar localmente en Windows (PowerShell)

```powershell
cd AgriMarket-PY
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements-dev.txt
$env:APP_ENV = "development"
$env:DATABASE_URL = "sqlite:///./agrimarket.db"
$env:SECRET_KEY = "clave-local-de-desarrollo-no-usar-en-produccion"
uvicorn main:app --reload
```

Abre `http://127.0.0.1:8000`. La documentación OpenAPI está en `http://127.0.0.1:8000/api/docs` y el health check en `/health`.

En desarrollo, las tablas se crean automáticamente. Para cargar el catálogo y las cuentas ficticias del prototipo original, detén la aplicación y ejecuta:

```powershell
python -m agrimarket.seed_demo
```

Todas las cuentas de demostración usan `demo123`; la cuenta principal es `productor@demo.com`. **Estos datos son exclusivamente para desarrollo y no deben cargarse ni conservarse en producción.**

## 5. Pruebas automatizadas

```powershell
pytest -q
```

La suite cubre registro y hash de contraseña, catálogo y filtros, ciclo CRUD de productos, permisos de propietario, reservas y aceptación/rechazo de solicitudes, notificaciones, procesamiento de imágenes, consulta privada por código y celular, flujo web y health check.

## 6. Despliegue con Docker y PostgreSQL

1. Copia `.env.example` como `.env`.
2. Sustituye `SECRET_KEY` por un secreto aleatorio largo y `POSTGRES_PASSWORD` por una clave fuerte. No reutilices los valores de ejemplo.
3. Para una publicación pública, configura HTTPS mediante un proxy inverso (por ejemplo, Caddy, Nginx o el balanceador de tu proveedor) y cambia `SESSION_HTTPS_ONLY=true`.
4. Ejecuta:

```bash
docker compose up --build -d
```

El contenedor web espera a que PostgreSQL esté saludable, ejecuta `alembic upgrade head` y levanta Uvicorn. La aplicación escucha en el puerto configurado por `APP_PORT` (8000 por defecto).

Comprobar:

```bash
docker compose ps
docker compose logs -f web
curl http://localhost:8000/health
```

Los volúmenes `agrimarket_db` y `agrimarket_uploads` conservan la base de datos y las fotografías al recrear los contenedores. Configura copias de seguridad periódicas para PostgreSQL y el volumen de imágenes.

## 7. Reglas de inventario


## 7. Reglas de inventario y concurrencia

- Al crear una solicitud, se comprueba que el producto esté publicado y que existan unidades suficientes, considerando las solicitudes pendientes.
- En SQLite, la creación adquiere un bloqueo de escritura mediante una actualización que conserva la cantidad del producto, antes de consultar la disponibilidad. En motores que soportan bloqueos de fila se utiliza `SELECT FOR UPDATE`.
- Una solicitud pendiente reserva unidades, pero no descuenta el inventario físico.
- Al aceptar una solicitud, se valida que continúe pendiente y se vuelve a comprobar la disponibilidad. La operación descuenta las unidades y cambia el estado a `aceptada` dentro de la misma transacción.
- Al rechazar una solicitud, cambia el estado a `rechazada`; al dejar de estar pendiente, sus unidades quedan liberadas.
- En SQLite, las respuestas de solicitudes también adquieren un bloqueo de escritura antes de consultar su estado. Esto serializa las operaciones de escritura concurrentes.
- Las notificaciones y las solicitudes se guardan utilizando la misma sesión transaccional.
- Las solicitudes conservan una copia del nombre, unidad, precio y total para mantener el valor histórico aunque luego cambie la publicación.

Las pruebas automatizadas incluyen escenarios de creación y aceptación simultánea de solicitudes. En el entorno evaluado con SQLite, ambos escenarios finalizaron sin sobreventa.

Para un despliegue multiusuario en producción se recomienda PostgreSQL, que ofrece bloqueos de fila y un comportamiento transaccional más adecuado para este escenario. SQLite se utiliza principalmente para desarrollo local y pruebas.


## 8. Diferencias respecto al MVP Vue 2.1 y límites

Esta entrega es una **reimplementación Python** del alcance funcional documentado; no es una conversión automática ni comparte base de datos con la aplicación Vue. La interfaz visual reproduce la estructura y las tareas principales, pero no copia cada componente visual ni cada detalle de animación de Vue.

Se incorporan infraestructura y controles que el prototipo local no tenía: PostgreSQL, sesiones de servidor, Argon2, CSRF, transacciones y almacenamiento de imágenes en volumen persistente. En cambio, continúan fuera del alcance: pasarela de pagos, cálculo/cobro de envíos, logística, seguimiento de entregas, administración de usuarios, recuperación/verificación de correo y modo offline.

Antes de una operación comercial real todavía se debe realizar una revisión de seguridad independiente, desplegar detrás de HTTPS, configurar backups/monitorización, revisar privacidad y tratamiento de datos personales, y ejecutar pruebas de carga, accesibilidad y usabilidad con productores y consumidores reales. El proyecto incluye una configuración Docker ejecutable; esto no equivale a una certificación de seguridad ni a una validación de disponibilidad productiva.

## 9. Estructura del código

```text
AgriMarket_Python/
├── agrimarket/
│   ├── config.py, database.py, models.py, security.py, web.py
│   ├── constants.py, exceptions.py
│   ├── services/ (auth, catalog, products, requests, notifications, images)
│   └── seed_demo.py
├── templates/                    Plantillas HTML Jinja2
├── static/css/                   Estilos responsivos
├── static/uploads/               Fotografías persistentes
├── migrations/                   Migración inicial Alembic
├── tests/                        Pruebas automatizadas
├── Dockerfile, docker-compose.yml
├── requirements.txt, requirements-dev.txt
├── .env.example, alembic.ini
└── main.py
```
