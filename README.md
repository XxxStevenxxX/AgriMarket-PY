# AgriMarket Python

**Marketplace agrícola para conectar productores y consumidores.**

AgriMarket es una aplicación web académica que permite publicar productos agrícolas, consultar la oferta disponible y gestionar solicitudes de compra. Esta versión está desarrollada con Python y FastAPI, utiliza una base de datos relacional y cuenta con despliegue en Railway.

- **Aplicación:** https://agrimarket-web-production.up.railway.app
- **Repositorio:** https://github.com/XxxStevenxxX/AgriMarket-PY
- **Manual de usuario:** [docs/MANUAL_DE_USUARIO.md](docs/MANUAL_DE_USUARIO.md)
- **Documentación API:** `/api/docs`

## Funcionalidades principales

### Consumidores
- Consultar el catálogo público y filtrar publicaciones por palabra clave, categoría, departamento y disponibilidad.
- Ver el detalle de cada publicación y enviar una solicitud indicando cantidad, datos de contacto y una nota opcional.
- Consultar las solicitudes creadas durante la sesión del navegador.
- Recuperar una solicitud mediante su código —por ejemplo, `AG-1001`— y el celular registrado, sin necesidad de crear una cuenta.
- Consultar el estado de la solicitud y, cuando corresponda, el motivo de rechazo.

### Productores
- Registrarse e iniciar sesión en un panel privado.
- Crear, editar, pausar, reactivar y eliminar publicaciones.
- Administrar cantidades disponibles y fotografías de los productos.
- Consultar y gestionar las solicitudes recibidas, aceptándolas o rechazándolas con un motivo.
- Consultar las notificaciones generadas por la actividad de los consumidores.

### Catálogo e inventario
- El catálogo público distingue entre publicaciones reales de productores y productos de referencia informativos. Los precios mostrados para productos de referencia son ilustrativos y no representan ofertas de compra.
- Una solicitud pendiente reserva unidades de manera lógica, sin descontarlas todavía del inventario físico.
- Cuando el productor acepta la solicitud, se descuenta la cantidad correspondiente.
- Cuando la rechaza, la reserva se libera y las unidades vuelven a estar disponibles.
- La solicitud conserva una copia del nombre del producto, unidad y precio al momento de su creación, para mantener el valor histórico.

### Imágenes
- Admite fotografías JPG, PNG y WEBP, con validación del contenido y un tamaño máximo configurable —10 MB por defecto—.
- Las imágenes se optimizan antes de almacenarse: se ajustan a un máximo de 800 px por lado y se convierten a JPEG.
- En producción, las imágenes se guardan en **Cloudinary**; el proyecto también conserva un servicio de almacenamiento local para desarrollo.

## Tecnologías

| Área | Tecnología | Uso |
|---|---|---|
| Lenguaje | Python 3.12 | Lógica de aplicación y servicios |
| Backend | FastAPI y Uvicorn | Rutas HTTP, controladores y servidor ASGI |
| Interfaz | Jinja2, HTML y CSS | Plantillas y presentación web |
| Persistencia | SQLAlchemy 2 | ORM y acceso a datos |
| Base de datos | SQLite / PostgreSQL | SQLite para desarrollo y PostgreSQL en producción |
| Migraciones | Alembic | Control de cambios del esquema de base de datos |
| Imágenes | Pillow y Cloudinary | Validación, optimización y almacenamiento externo |
| Seguridad | Argon2, sesiones firmadas y CSRF | Protección de contraseñas y formularios |
| Contenedores | Docker | Empaquetado de la aplicación y dependencias |
| Despliegue | Railway | Ejecución de la aplicación y PostgreSQL administrado |
| Versionamiento | Git y GitHub | Ramas, commits y Pull Requests |

## Arquitectura

La aplicación utiliza una **arquitectura modular por capas**, organizada para separar la presentación, las reglas de negocio, la persistencia y los servicios externos.

```mermaid
flowchart TD
    A[Usuario / navegador] --> B[FastAPI - web.py]
    B --> C[Jinja2 - HTML - CSS]
    B --> D[Servicios de aplicación]
    D --> E[SQLAlchemy ORM]
    E --> F[(SQLite - desarrollo)]
    E --> G[(PostgreSQL - producción)]
    D --> H[Servicio de imágenes]
    H --> I[Cloudinary - producción]
    H --> J[Almacenamiento local - desarrollo]
```

Responsabilidades principales:
- **Presentación y rutas:** `agrimarket/web.py` recibe las solicitudes HTTP, valida formularios y prepara las respuestas.
- **Servicios:** `agrimarket/services/` concentra los procesos de autenticación, catálogo, productos, solicitudes, notificaciones e imágenes.
- **Modelos y persistencia:** `agrimarket/models.py` define las entidades y SQLAlchemy gestiona su relación con la base de datos.
- **Configuración y seguridad:** `config.py` centraliza variables de entorno; `security.py` contiene funciones de seguridad y validación.
- **Infraestructura:** Alembic administra las migraciones; Docker empaqueta la aplicación; Railway aloja la aplicación y PostgreSQL; Cloudinary almacena las imágenes.

## Seguridad y reglas de negocio

- Las contraseñas de los productores se almacenan mediante hash Argon2, nunca en texto plano.
- La aplicación utiliza sesiones firmadas en cookies `HttpOnly`, protección CSRF en los formularios y cookies `Secure` en producción.
- Las operaciones de solicitudes e inventario se procesan con transacciones para mantener la consistencia de los datos.
- En producción, las tablas se administran mediante migraciones Alembic; no se utiliza la creación automática de tablas.
- Las credenciales y claves se configuran mediante variables de entorno. No se deben incluir secretos reales en el repositorio.

## Ejecutar localmente

### Requisitos
- Python 3.12 o superior.
- Git.
- Para el modo local predeterminado se utiliza SQLite, incluido con Python.

### Windows PowerShell

```powershell
git clone https://github.com/XxxStevenxxX/AgriMarket-PY.git
cd AgriMarket-PY
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements-dev.txt
$env:APP_ENV = 'development'
$env:DATABASE_URL = 'sqlite:///./agrimarket.db'
$env:SECRET_KEY = 'clave-local-de-desarrollo-cambiar-antes-de-produccion'
uvicorn main:app --reload
```

Abre `http://127.0.0.1:8000`. La documentación OpenAPI está disponible en `http://127.0.0.1:8000/api/docs` y el estado de salud en `http://127.0.0.1:8000/health`.

En desarrollo, las tablas se crean automáticamente. Para cargar los datos ficticios del prototipo local, detén el servidor y ejecuta:

```powershell
python -m agrimarket.seed_demo
```

Las cuentas y contraseñas creadas por `seed_demo` son exclusivamente para desarrollo y no deben reutilizarse en producción.

## Pruebas automatizadas

Ejecuta la suite con:

```powershell
pytest -q
```

La última ejecución registrada durante la preparación de esta versión completó **38 pruebas aprobadas**. La suite cubre flujos de negocio, autenticación, productos, inventario, concurrencia, solicitudes, notificaciones, inicialización del catálogo, imágenes y endpoints web.

## Despliegue

### Railway

La versión publicada se encuentra en:

**https://agrimarket-web-production.up.railway.app**

El entorno de producción utiliza:
- Un servicio web construido a partir del `Dockerfile`.
- PostgreSQL como base de datos.
- Cloudinary para almacenar las fotografías.
- Variables de entorno de Railway para la configuración y los secretos.

Durante el inicio del contenedor, el `Dockerfile` ejecuta `alembic upgrade head` y después inicia Uvicorn utilizando el puerto proporcionado por la plataforma (`PORT`).

Variables principales de producción:

| Variable | Propósito |
|---|---|
| `APP_ENV` | Debe ser `production`. |
| `DATABASE_URL` | URL de conexión de PostgreSQL. |
| `SECRET_KEY` | Secreto aleatorio de al menos 32 caracteres. |
| `SESSION_HTTPS_ONLY` | Debe estar en `true` para producción HTTPS. |
| `AUTO_CREATE_TABLES` | Debe estar en `false`; el esquema se gestiona con Alembic. |
| `IMAGE_STORAGE_BACKEND` | Debe ser `cloudinary` en producción. |
| `CLOUDINARY_CLOUD_NAME` | Nombre del espacio de Cloudinary. |
| `CLOUDINARY_API_KEY` / `CLOUDINARY_API_SECRET` | Credenciales de Cloudinary. |
| `CLOUDINARY_FOLDER` | Carpeta de destino de las imágenes. |
| `MAX_UPLOAD_BYTES` | Tamaño máximo permitido para las cargas. |
| `INITIALIZE_MARKETPLACE` | Activa la inicialización controlada del catálogo inicial. |
| `MARKETPLACE_PRODUCER_PASSWORD` | Contraseña configurada para el productor inicial; se establece como secreto. |

Consulta `.env.example` como referencia de configuración. **No copies secretos reales a ese archivo ni los publiques en GitHub.** La contraseña del productor inicial debe configurarse directamente en el entorno de despliegue.

### Comprobación del servicio

- Health check de la aplicación: `https://agrimarket-web-production.up.railway.app/health`.
- Health check de la API: `https://agrimarket-web-production.up.railway.app/api/v1/health`.

### Docker Compose

El repositorio incluye `docker-compose.yml` para ejecutar la aplicación junto con PostgreSQL en un entorno local. Para utilizarlo, crea un archivo `.env` basado en `.env.example`, define además `POSTGRES_PASSWORD` y configura una `SECRET_KEY`, las credenciales de Cloudinary y `MARKETPLACE_PRODUCER_PASSWORD`. Después ejecuta:

```bash
docker compose up --build -d
```

## Estructura del proyecto

```text
AgriMarket-PY/
├── agrimarket/
│   ├── config.py              # Configuración y variables de entorno
│   ├── database.py            # Motor y sesiones de base de datos
│   ├── models.py              # Entidades ORM
│   ├── security.py            # Funciones de seguridad
│   ├── web.py                 # Aplicación FastAPI y rutas web
│   ├── constants.py           # Catálogos y constantes
│   ├── data/                  # Datos iniciales y catálogo de referencia
│   └── services/              # Reglas de negocio y servicios
├── migrations/                # Migraciones Alembic
├── templates/                 # Plantillas Jinja2
├── static/                    # CSS y recursos estáticos
├── tests/                     # Pruebas automatizadas
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── requirements-dev.txt
├── .env.example
└── main.py                    # Punto de entrada ASGI
```

## Alcance y limitaciones

AgriMarket es un proyecto académico funcional y no una plataforma comercial certificada. Esta versión no incluye pasarela de pagos, cálculo ni cobro de envíos, logística, seguimiento de entregas, recuperación o verificación de correo ni notificaciones push en tiempo real. Las notificaciones del productor se consultan desde el panel de la aplicación.

Antes de utilizar la plataforma en una operación comercial real se requieren, entre otras tareas, una auditoría de seguridad independiente, políticas de privacidad y tratamiento de datos, copias de seguridad verificadas, monitorización y pruebas de carga, accesibilidad y usabilidad.

## Licencia y uso

Proyecto desarrollado con fines académicos. Las funcionalidades, datos de referencia y precios ilustrativos se proporcionan para demostración y evaluación.