# Manual de usuario de AgriMarket

AgriMarket es una página web que pone en contacto directo a productores agrícolas y consumidores. El productor publica lo que cosecha, el consumidor le envía una solicitud y ambos acuerdan el pago y la entrega por WhatsApp.

**Lo que AgriMarket no hace:** no cobra, no recibe pagos, no calcula envíos y no transporta productos.

## Contenido

1. [Antes de empezar](#1-antes-de-empezar)
2. [Guía para consumidores](#2-guía-para-consumidores)
3. [Guía para productores](#3-guía-para-productores)
4. [Estados e inventario](#4-estados-e-inventario)
5. [Problemas frecuentes](#5-problemas-frecuentes)
6. [Anexo técnico: instalación y puesta en marcha](#6-anexo-técnico-instalación-y-puesta-en-marcha)

---

## 1. Antes de empezar

Necesitas un navegador actualizado, en computador o celular. Entra a <https://agrimarket-web-production.up.railway.app>. Si instalaste la aplicación en tu propio computador, la dirección suele ser `http://127.0.0.1:8000`.

| Si eres… | ¿Necesitas cuenta? | Qué puedes hacer |
|---|---|---|
| **Consumidor** | No | Buscar productos, enviar solicitudes y consultar su estado |
| **Productor** | Sí, gratuita | Publicar productos, manejar tu inventario y responder solicitudes |

El menú superior está en todas las páginas:

- **Catálogo:** la página principal, con todos los productos.
- **Mis solicitudes:** el seguimiento de lo que has pedido.
- **Soy productor:** el ingreso de productores. Después de ingresar, se reemplaza por **Mi panel** y **Salir**.

> **Sobre las capturas.** Los nombres, celulares y precios que aparecen son datos de demostración.

---

## 2. Guía para consumidores

### 2.1 Conocer el catálogo

![Página principal con el buscador y las publicaciones de productores](img/01-catalogo.png)

El catálogo tiene dos secciones que conviene no confundir:

| Sección | Qué es | ¿Puedes pedir? |
|---|---|---|
| **Publicaciones de productores** | Ofertas reales, con precio, finca y cantidad disponible | Sí |
| **Catálogo de referencia** | Fichas informativas sobre productos agrícolas | No, solo simular |

### 2.2 Buscar y filtrar

1. Escribe una palabra en **Buscar producto**, por ejemplo `papa`.
2. Si quieres, elige una **Categoría** o un **Departamento**.
3. Marca **Solo disponibles** para ocultar las publicaciones agotadas o reservadas.
4. Presiona **Buscar**. Para empezar de nuevo, presiona **Limpiar**.

![Resultados de buscar papa en la categoría Tubérculos](img/02-filtros.png)

Ten en cuenta:

- **Escribe las tildes.** `café` encuentra resultados; `cafe` no.
- **Departamento** y **Solo disponibles** se aplican únicamente a las publicaciones de productores. Las fichas de referencia siguen apareciendo.

### 2.3 Enviar una solicitud

1. En una publicación de productor, presiona **Ver producto**.
2. Revisa el precio, la unidad de venta, la disponibilidad y los datos de la finca.
3. En **Enviar solicitud**, completa el formulario:

   | Campo | Qué escribir |
   |---|---|
   | **Tu nombre** | Tu nombre, para que el productor sepa quién escribe |
   | **Celular (WhatsApp)** | Celular colombiano de 10 dígitos que empiece por 3 |
   | **Cantidad solicitada** | Entre 1 y la cantidad disponible |
   | **Nota (opcional)** | Cualquier detalle útil, como el día de entrega |

4. Presiona **Enviar solicitud**.

![Detalle de un producto con el formulario de solicitud completo](img/04-enviar-solicitud.png)

Verás un aviso con el código de tu solicitud, por ejemplo **AG-1005**.

> **Guarda ese código.** Lo necesitarás, junto con tu celular, para consultar la solicitud desde otro dispositivo o cuando la lista del navegador se borre.

Enviar una solicitud no es pagar. Queda pendiente hasta que el productor responda.

### 2.4 Consultar tus solicitudes

Entra a **Mis solicitudes**. Verás las que enviaste desde ese navegador:

![Lista de solicitudes aceptadas y rechazadas](img/05-mis-solicitudes.png)

| Estado | Qué significa | Qué hacer |
|---|---|---|
| **Pendiente** | El productor aún no ha respondido | Esperar. El producto queda reservado para ti |
| **Aceptada** | El productor confirmó tu pedido | Presionar **Abrir WhatsApp del contacto registrado** y acordar pago y entrega |
| **Rechazada** | El productor no puede atenderlo | Leer el motivo y buscar otra opción |

La página no se actualiza sola ni envía avisos a tu celular: vuelve a entrar para ver si hay respuesta.

### 2.5 Recuperar una solicitud con su código

La lista es temporal. Se borra unas 12 horas después, como máximo, si cambias de navegador o si alguien ingresa o sale como productor en ese mismo navegador. La solicitud sigue existiendo; para verla:

1. Entra a **Mis solicitudes**.
2. Escribe el **Código de solicitud**, por ejemplo `AG-1005`.
3. Escribe el **Celular usado en la solicitud** con sus 10 dígitos y **sin +57**.
4. Presiona **Consultar código**.

Esta consulta muestra el estado, pero no el botón de WhatsApp. Si tu solicitud fue aceptada, el productor tiene tu número y puede escribirte.

### 2.6 Probar el simulador de compra

Las fichas del **Catálogo de referencia** incluyen un simulador para practicar:

1. Presiona la ficha de un producto.
2. Escribe una **Cantidad** entre 1 y 100.
3. Presiona **Simular compra** para ver un total aproximado.

![Ficha de referencia con el simulador de compra](img/03-referencia.png)

Los precios son ilustrativos. No se genera ningún pedido ni se contacta a nadie.

---

## 3. Guía para productores

### 3.1 Crear tu cuenta

1. Presiona **Soy productor** y luego **Crear cuenta de productor**.
2. Completa todos los campos:

   | Campo | Detalle |
   |---|---|
   | **Nombre completo** | Se muestra en tus publicaciones |
   | **Correo electrónico** | Con él ingresarás. Solo se permite una cuenta por correo |
   | **Contraseña** | Mínimo 6 caracteres y al menos un número |
   | **Nombre de finca o negocio** | Se muestra en tus publicaciones |
   | **Celular (WhatsApp)** | 10 dígitos, empieza por 3. Es tu contacto para quienes aceptes |
   | **Departamento** y **Municipio o vereda** | Ubicación de la finca |
   | **Tipo de producción** | Elige la opción más cercana |

3. Presiona **Crear mi cuenta**. Entrarás directamente a tu panel.

![Formulario de registro de productor](img/06-registro.png)

> **Revisa bien los datos antes de crear la cuenta y guarda tu contraseña.** Esta versión no permite editar el perfil ni recuperar una contraseña olvidada.

### 3.2 Ingresar y salir

1. Presiona **Soy productor**.
2. Escribe tu correo y tu contraseña.
3. Presiona **Ingresar a mi panel**.

![Pantalla de ingreso](img/07-ingreso.png)

Para terminar, presiona **Salir** en el menú. Hazlo siempre si usas un computador compartido. La sesión también vence sola, a más tardar unas 12 horas después.

### 3.3 Conocer tu panel

![Panel del productor con el resumen y la lista de productos](img/08-panel.png)

En la parte superior verás cuántas **Publicaciones**, **Solicitudes pendientes** y **Notificaciones sin leer** tienes. Debajo están, en este orden, **Mis productos**, **Solicitudes recibidas** y **Notificaciones**.

El panel no se actualiza solo. Recarga la página con frecuencia para ver solicitudes nuevas.

### 3.4 Publicar un producto

1. En el panel, presiona **＋ Nuevo producto**.
2. Completa el formulario:

   | Campo | Detalle |
   |---|---|
   | **Nombre del producto** | Claro y corto, como lo buscaría un cliente |
   | **Descripción** | Opcional. Frescura, variedad, presentación |
   | **Categoría** | Frutas, Hortalizas, Tubérculos, Granos, Café y cacao, o Lácteos y huevos |
   | **Unidad de venta** | Libra, kilo, arroba, bulto, unidad, docena, canastilla o atado |
   | **Precio en pesos colombianos** | Precio por unidad de venta, sin puntos ni decimales. Mínimo $50 |
   | **Cantidad disponible** | Número entero, mínimo 1 |
   | **Fotografía** | Opcional. JPG, PNG o WEBP de hasta 10 MB y 20 megapíxeles |

3. Presiona **Publicar producto**. Aparecerá de inmediato en el catálogo.

![Formulario para publicar un producto](img/09-nuevo-producto.png)

### 3.5 Administrar tus productos

![Tabla de productos con sus cantidades, estados y acciones](img/10-mis-productos.png)

En la columna **Cantidad** hay dos cifras: el **total** que tienes y lo que queda **disponible para solicitar**, una vez restadas las solicitudes pendientes.

| Quiero… | Acción |
|---|---|
| Cambiar precio, cantidad, texto o foto | **Editar**, hacer los cambios y **Guardar cambios**. Si no eliges otra foto, se conserva la actual |
| Dejar de vender por un tiempo | **Pausar**. El producto sale del catálogo |
| Volver a vender | **Reactivar** |
| Quitarlo para siempre | **Eliminar** y confirmar. No se puede deshacer |

Recomendaciones:

- Al editar la cantidad, escribe el **total que tienes**, incluido lo reservado por solicitudes pendientes.
- No se puede guardar una cantidad de 0. Si se te acabó el producto, **páusalo**.
- Cambiar el precio no afecta las solicitudes ya enviadas: conservan el precio que vio el cliente.
- **Responde las solicitudes pendientes antes de eliminar un producto.** Después de eliminarlo solo podrás rechazarlas.

### 3.6 Responder solicitudes

En **Solicitudes recibidas** aparecen primero las pendientes.

![Solicitud pendiente con las opciones de aceptar y rechazar](img/11-solicitud-recibida.png)

1. Revisa el producto, la cantidad, el total y la nota del cliente.
2. Si tienes dudas, presiona **Contactar consumidor por WhatsApp** antes de decidir.
3. Responde:
   - **Para aceptar:** presiona **Aceptar solicitud**. La cantidad se descuenta de tu inventario.
   - **Para rechazar:** elige un **Motivo de rechazo** y presiona **Rechazar**. Las unidades vuelven a quedar disponibles y el cliente verá el motivo.
4. Si aceptaste, escríbele al cliente para acordar el pago y la entrega.

> **La respuesta es definitiva.** No hay confirmación previa ni forma de cambiarla. Si una venta aceptada no se concreta, edita el producto y vuelve a sumar las unidades.

### 3.7 Revisar notificaciones

Cada solicitud nueva genera una notificación con el nombre, la cantidad y el celular del cliente. Las que no has leído aparecen resaltadas.

![Notificaciones sin leer](img/12-notificaciones.png)

Presiona **Marcar todas como leídas** para poner el contador en cero. Esto no responde las solicitudes. Las notificaciones solo se ven dentro del panel; no llegan por correo, SMS ni WhatsApp.

---

## 4. Estados e inventario

### Estados de una publicación

| Estado | ¿Aparece en el catálogo? | ¿Recibe solicitudes? |
|---|---|---|
| **Publicado** | Sí | Sí |
| **Agotado/reservado** | Sí, como «Agotado o reservado» | No, hasta que haya unidades disponibles |
| **Pausado** | No | No. Las que ya estaban pendientes se pueden responder |

### Cómo cambia la cantidad

Ejemplo con un productor que tiene 200 kilos de papa y recibe una solicitud de 5:

| Momento | Total | Disponible para solicitar |
|---|---:|---:|
| Antes de la solicitud | 200 | 200 |
| Solicitud **pendiente** | 200 | 195 |
| Si la **acepta** | 195 | 195 |
| Si la **rechaza** | 200 | 200 |

Así se evita prometer el mismo producto a dos personas.

---

## 5. Problemas frecuentes

### Consumidores

| Lo que ocurre | Por qué | Solución |
|---|---|---|
| No encuentro un producto que debería estar | Falta una tilde o hay un filtro activo | Escribe la tilde o presiona **Limpiar** |
| «El celular debe tener 10 dígitos y comenzar por 3.» | El número está incompleto o no es un celular colombiano | Escríbelo así: `3001234567` |
| «Solo quedan … disponibles, considerando las solicitudes pendientes.» | Otra persona reservó unidades antes | Pide una cantidad menor |
| «Este producto ya no está disponible.» | El productor lo pausó o eliminó | Busca otra publicación |
| «No encontramos una solicitud con ese código y celular.» | Un dato no coincide o escribiste +57 | Revisa el código y usa solo los 10 dígitos |
| Mi lista de solicitudes está vacía | La sesión venció o cambiaste de navegador | [Recupérala con el código](#25-recuperar-una-solicitud-con-su-código) |
| Quiero cancelar una solicitud | No existe esa opción | Si el productor te contacta, pídele que la rechace |

### Productores

| Lo que ocurre | Por qué | Solución |
|---|---|---|
| «El correo o la contraseña no coinciden.» | Hay un error en alguno de los dos | Revisa mayúsculas y vuelve a intentar |
| Olvidé mi contraseña | No hay recuperación automática | Consulta a quien administra la aplicación |
| «Este correo ya tiene una cuenta.» | Ya te registraste con ese correo | Ingresa con él o usa otro |
| «La contraseña debe tener al menos 6 caracteres e incluir un número.» | La contraseña es muy simple | Usa una más larga, con algún número |
| «La fotografía supera el tamaño máximo permitido de 10 MB.» | El archivo es muy pesado | Usa una foto de menor tamaño |
| «La fotografía supera las dimensiones máximas permitidas.» | La imagen tiene más de 20 megapíxeles, algo común en celulares recientes | Baja la resolución de la cámara o reduce la foto |
| «Utiliza una fotografía JPG, PNG o WEBP válida.» | El formato no se admite, por ejemplo HEIC | Convierte la foto a JPG |
| «No hay suficientes unidades para aceptar esta solicitud.» | Bajaste la cantidad después de recibirla | Corrige la cantidad o rechaza la solicitud |
| «Esta solicitud ya fue respondida.» | Se respondió en otra pestaña o dispositivo | Recarga el panel |
| «El producto asociado ya no existe.» | Eliminaste el producto con solicitudes pendientes | Rechaza la solicitud y avisa al cliente |

### Cualquier usuario

| Lo que ocurre | Solución |
|---|---|
| Aparece una página con solo texto que dice «La sesión del formulario expiró» | Vuelve atrás, recarga la página y envía el formulario de nuevo |
| «Página no encontrada» | La publicación fue pausada o eliminada, o la dirección está mal escrita. Presiona **Volver al catálogo** |
| «Ocurrió un error» | Inténtalo de nuevo. Si continúa, avisa a quien administra la aplicación |

### Consejos de seguridad

- No compartas tu contraseña. AgriMarket no la pide por WhatsApp.
- Confirma los datos de la otra persona antes de enviar dinero o producto.
- AgriMarket no interviene en los pagos ni puede devolver dinero.

---

## 6. Anexo técnico: instalación y puesta en marcha

Esta sección es para quien instala o administra la aplicación. La arquitectura se describe en el [README](../README.md).

### 6.1 Instalación local en Windows

Requisito: Python 3.12 o superior. En PowerShell, desde la carpeta del proyecto:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
$env:APP_ENV = "development"
$env:DATABASE_URL = "sqlite:///./agrimarket.db"
$env:SECRET_KEY = "clave-local-de-desarrollo-no-usar-en-produccion"
```

**La primera vez**, con la base de datos vacía, elige una de estas opciones antes de iniciar. Sin ella, la aplicación se detiene con el error `Define MARKETPLACE_PRODUCER_PASSWORD antes de crear el productor comercial`.

- **Opción A, con datos de demostración:** crea 6 productores, 17 productos y 4 solicitudes.

  ```powershell
  python -m agrimarket.seed_demo
  ```

  Puedes ingresar con `productor@demo.com` y la contraseña `demo123`.

- **Opción B, solo con el productor inicial:** define su contraseña (mínimo 6 caracteres y un número).

  ```powershell
  $env:MARKETPLACE_PRODUCER_PASSWORD = "escribe-una-clave-1"
  ```

  Se creará la cuenta `productor@demo.com` con esa contraseña.

Con ambas opciones, al iniciar se agregan además 5 ofertas de ese productor. La carga de demostración no hace nada si ya existen productores, por lo que no puede ejecutarse después de la opción B.

Inicia la aplicación:

```powershell
uvicorn main:app --reload
```

Abre `http://127.0.0.1:8000`. Para detenerla, presiona `Ctrl + C`. En los siguientes inicios basta con activar el entorno, definir las tres variables y ejecutar este último comando.

> **No uses los datos de demostración en un sitio público:** sus contraseñas son conocidas.

### 6.2 Despliegue en producción

La versión pública está en <https://agrimarket-web-production.up.railway.app>. Funciona en Railway, con PostgreSQL como base de datos y Cloudinary para guardar las fotografías.

Con `APP_ENV=production`, la aplicación no arranca si falta alguna de estas condiciones:

- `DATABASE_URL` apunta a PostgreSQL.
- `AUTO_CREATE_TABLES` está en `false`. Las tablas se crean con `alembic upgrade head`, que el contenedor ejecuta al iniciar.
- `IMAGE_STORAGE_BACKEND` es `cloudinary` y están definidas sus credenciales.
- `SECRET_KEY` es propia y tiene al menos 32 caracteres.

Para crear el productor inicial y sus 5 ofertas, define `INITIALIZE_MARKETPLACE=true` y `MARKETPLACE_PRODUCER_PASSWORD`. Si no lo activas, el catálogo solo muestra las fichas de referencia hasta que alguien se registre y publique.

Define los secretos en la plataforma de despliegue, nunca en archivos del repositorio.

### 6.3 Docker Compose

Ejecuta la aplicación junto con PostgreSQL en tu computador. También usa el modo de producción, por lo que necesita una cuenta de Cloudinary.

1. Copia `.env.example` como `.env`.
2. Reemplaza `SECRET_KEY`, `MARKETPLACE_PRODUCER_PASSWORD` y las credenciales de Cloudinary.
3. Agrega una línea con `POSTGRES_PASSWORD`, que no viene en el ejemplo. Usa solo letras y números, porque forma parte de la dirección de conexión. No necesitas cambiar `DATABASE_URL`: Compose la define.
4. Si vas a usarla sin HTTPS, cambia `SESSION_HTTPS_ONLY` a `false`. De lo contrario, los formularios y el ingreso pueden fallar.
5. Ejecuta:

   ```bash
   docker compose up --build -d
   docker compose ps
   ```

Abre `http://localhost:8000`.

### 6.4 Variables de configuración

| Variable | Para qué sirve | Valor por defecto |
|---|---|---|
| `APP_ENV` | `development` o `production` | `development` |
| `SECRET_KEY` | Firma las sesiones. Obligatoria en producción | Clave solo para desarrollo |
| `DATABASE_URL` | Conexión a la base de datos | SQLite, archivo `agrimarket.db` |
| `AUTO_CREATE_TABLES` | Crea las tablas y las ofertas iniciales al arrancar | Activa solo en desarrollo |
| `INITIALIZE_MARKETPLACE` | Crea las ofertas iniciales aunque las tablas se manejen con Alembic | `false` |
| `MARKETPLACE_PRODUCER_PASSWORD` | Contraseña del productor inicial. Solo se usa al crearlo | Sin valor |
| `SESSION_HTTPS_ONLY` | Limita la sesión a HTTPS | `false` |
| `SESSION_COOKIE` | Nombre de la cookie de sesión | `agrimarket_session` |
| `IMAGE_STORAGE_BACKEND` | Dónde se guardan las fotos: `local` o `cloudinary` | `local` |
| `CLOUDINARY_CLOUD_NAME`, `CLOUDINARY_API_KEY`, `CLOUDINARY_API_SECRET` | Credenciales de Cloudinary. Se pueden reemplazar por `CLOUDINARY_URL` | Sin valor |
| `CLOUDINARY_FOLDER` | Carpeta de las fotos en Cloudinary | `agrimarket/productos` |
| `UPLOAD_DIR` | Carpeta de las fotos en modo `local` | `static/uploads` |
| `MAX_UPLOAD_BYTES` | Tamaño máximo de cada foto | `10485760` (10 MB) |
| `PORT` | Puerto interno del contenedor. Railway lo asigna | `8000` |
| `APP_PORT` | Puerto publicado por Docker Compose | `8000` |
| `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD` | Base de datos en Docker Compose | `agrimarket`, `agrimarket`, sin valor (obligatoria) |

El límite de 20 megapíxeles solo se aplica cuando las fotos se guardan en Cloudinary.

### 6.5 Comprobación y mantenimiento

- **Estado:** abre `/health`. Debe responder `"status":"ok"`.
- **Registros en Docker Compose:** `docker compose logs -f web`.
- **Pruebas automatizadas:** `pytest -q`.
- **Copias de seguridad:** respalda la base de datos y las fotografías. En producción, las fotos están en Cloudinary. En modo `local`, están en `static/uploads`.
- **Contraseñas y cuentas:** no hay pantalla de administración. Restablecer una contraseña o desactivar una cuenta requiere intervenir la base de datos.
