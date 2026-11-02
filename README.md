# GameVault UCN - Backend

API REST de **GameVault UCN**, una plataforma de distribución digital de videojuegos. Permite explorar un catálogo, comprar títulos, administrar una biblioteca personal, publicar reseñas y mantener una lista de deseados. Incluye un backoffice para administradores.

Taller 1 - Introducción al Desarrollo Web y Móvil, Universidad Católica del Norte.

## Tecnologías

| Tecnología | Uso |
|---|---|
| Python 3.12+ y FastAPI | Framework de la API y documentación con Swagger UI |
| SQLite + SQLModel | Base de datos y ORM |
| Alembic | Migraciones de la base de datos |
| PyJWT + bcrypt | Autenticación con JWT (HS256) y contraseñas hasheadas |
| slowapi | Rate limiting en los endpoints de autenticación |
| APScheduler | Tareas programadas de mantenimiento |
| Resend | Correos de verificación y de confirmación de compra |
| Cloudinary | Almacenamiento y transformación de imágenes del catálogo |
| ReportLab | Generación de la boleta en PDF |
| pre-commit + Ruff | Formato del código y validación de Conventional Commits |

## Arquitectura

El proyecto está organizado por capas: **router → servicio → repositorio → base de datos**.

```
app/
├── main.py              # Crea la app, registra middleware, errores, routers, seeder y jobs
├── configuracion/       # Variables de entorno, errores, manejador central, logging, rate limiting
├── base_datos/          # Conexión a SQLite, sesión por petición y seeder
├── modelos/             # Tablas SQLModel
├── esquemas/            # DTOs de entrada y salida (Pydantic)
├── repositorios/        # Acceso a datos (única capa que consulta la base de datos)
├── servicios/           # Reglas de negocio
├── dependencias/        # Dependencias de FastAPI: sesión, usuario actual, rol admin
├── routers/             # Endpoints
├── utilidades/          # JWT, bcrypt, correo, Cloudinary, boleta PDF
└── tareas/              # Jobs programados
alembic/                 # Migraciones
```

## Instalación

Requisitos: **Python 3.12 o superior** y **Git**.

```bash
# 1. Clonar el repositorio
git clone https://github.com/Feralixer/gamevault_ucn_backend.git
cd gamevault_ucn_backend

# 2. Crear y activar el entorno virtual
python -m venv venv
venv\Scripts\activate          # Windows (PowerShell)
source venv/bin/activate       # macOS / Linux

# 3. Instalar las dependencias
pip install -r requirements.txt
```

## Configuración del `.env`

Copia la plantilla y completa los valores:

```bash
copy .env.example .env         # Windows
cp .env.example .env           # macOS / Linux
```

Genera una clave secreta para firmar los JWT y pégala en `JWT_CLAVE_SECRETA`:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

| Variable | Obligatoria | Descripción | Valor por defecto |
|---|---|---|---|
| `NOMBRE_APP` | No | Nombre de la API que se muestra en Swagger | `GameVault UCN` |
| `URL_BASE_DATOS` | No | Cadena de conexión de SQLite | `sqlite:///./gamevault.db` |
| `JWT_CLAVE_SECRETA` | **Sí** | Clave para firmar los JWT. Usa la generada con el comando anterior | — |
| `JWT_ALGORITMO` | No | Algoritmo de firma del JWT | `HS256` |
| `JWT_MINUTOS_EXPIRACION` | No | Duración del token de acceso, en minutos | `60` |
| `CODIGO_MINUTOS_EXPIRACION` | No | Duración del código de verificación por correo, en minutos | `15` |
| `CODIGO_MAX_INTENTOS` | No | Intentos fallidos permitidos antes de bloquear la verificación | `5` |
| `HORAS_ELIMINAR_NO_VERIFICADOS` | No | Horas tras las que se eliminan las cuentas sin verificar | `24` |
| `LIMITE_PETICIONES_AUTH` | No | Rate limiting por IP en los endpoints de autenticación | `5/minute` |
| `MINUTOS_INTERVALO_TAREAS` | No | Cada cuántos minutos se ejecutan los jobs de mantenimiento | `60` |
| `RESEND_API_KEY` | Para correos reales | API key de [Resend](https://resend.com). Si se deja vacía, los correos se muestran en la terminal | vacío |
| `CORREO_REMITENTE` | No | Remitente de los correos | `onboarding@resend.dev` |
| `CLOUDINARY_CLOUD_NAME` | Para imágenes | *Cloud name* de [Cloudinary](https://cloudinary.com) | vacío |
| `CLOUDINARY_API_KEY` | Para imágenes | *API Key* de Cloudinary | vacío |
| `CLOUDINARY_API_SECRET` | Para imágenes | *API Secret* de Cloudinary | vacío |

**Notas:**
- Sin `RESEND_API_KEY` el proyecto funciona igual: el correo (con el código de verificación o la boleta) se imprime en la terminal.
- Con el remitente de prueba `onboarding@resend.dev`, Resend solo entrega correos a la dirección dueña de la cuenta de Resend.
- Sin las variables de Cloudinary todo funciona salvo la subida de imágenes, que responde con un error descriptivo.
- El archivo `.env` es local y está excluido por `.gitignore`. Nunca subas credenciales reales al repositorio.

## Migraciones

Crea las tablas de la base de datos:

```bash
alembic upgrade head
```

Otros comandos útiles:

```bash
alembic current      # migración aplicada
alembic history      # historial de migraciones
```

## Ejecución

```bash
uvicorn app.main:app --reload
```

- API: http://127.0.0.1:8000
- Swagger UI: http://127.0.0.1:8000/docs

Al iniciar, la aplicación:
1. Ejecuta el **seeder** si la base de datos está vacía.
2. Inicia los **jobs programados**: elimina cuentas no verificadas y purga los tokens expirados de la blacklist.

Para reiniciar la base de datos desde cero, detén el servidor, borra `gamevault.db` y vuelve a ejecutar `alembic upgrade head`.

## Datos de prueba (seeder)

| Rol | Correo | Contraseña |
|---|---|---|
| Administrador | `admin@ucn.cl` | `admin123` |
| Usuario | `jugador1@ucn.cl` | `jugador123` |
| Usuario | `jugador2@ucn.cl` | `jugador123` |

También crea las clasificaciones *RPG* y *Accion*, tres títulos, dos pedidos con sus títulos en la biblioteca y algunos deseados. `jugador1` tiene *Elden Vault* y *Cyber Attack*, así que puede reseñarlos; *Farm Simulator UCN* sirve para probar una compra.

## Uso de Swagger UI y autenticación

1. Abre http://127.0.0.1:8000/docs.
2. Ejecuta `POST /auth/login` con un usuario de prueba:
   ```json
   {"correo": "jugador1@ucn.cl", "contrasena": "jugador123"}
   ```
3. Copia el valor de `token_acceso` de la respuesta.
4. Haz clic en **Authorize** (arriba a la derecha), pega el token y confirma.
5. Las rutas con candado ya se pueden probar. Para las rutas de administración, inicia sesión con `admin@ucn.cl`.

El campo `id_invitado` del login es opcional. Solo se usa para fusionar un carrito de invitado (ver más abajo).

### Registro y verificación de una cuenta nueva

1. `POST /auth/registro` con nombre, correo y contraseña (mínimo 8 caracteres, con mayúscula, minúscula y número).
2. El código de 6 dígitos llega por correo, o aparece en la terminal si no hay `RESEND_API_KEY`.
3. `POST /auth/verificar` con el correo y el código. Tras 5 intentos fallidos la verificación se bloquea y hay que pedir un nuevo código con `POST /auth/reenviar-codigo`.

### Carrito de invitado

Sin iniciar sesión, envía el header **`X-Id-Invitado`** con un identificador propio (por ejemplo un UUID) en las rutas de `/carrito`. Al hacer login, envía ese mismo valor en el campo `id_invitado` y el carrito de invitado se fusiona con el del usuario.

### Compra idempotente

`POST /pedidos/confirmar` recibe una `clave_idempotencia`. Si se reintenta con la misma clave, se devuelve el mismo pedido (200) sin crear otro ni reenviar la boleta.

## Endpoints

| Método | Ruta | Descripción | |
|---|---|---|---|
| POST | `/auth/registro` | Registrar usuario y enviar código de verificación | |
| POST | `/auth/verificar` | Verificar la cuenta con el código | |
| POST | `/auth/reenviar-codigo` | Generar y enviar un nuevo código | |
| POST | `/auth/login` | Iniciar sesión (JWT) y fusionar carrito de invitado | |
| POST | `/auth/logout` | Cerrar sesión (agrega el token a la blacklist) | requiere token |
| GET | `/auth/perfil` | Datos del usuario autenticado | requiere token |
| GET | `/catalogo/titulos` | Catálogo con paginación, búsqueda, filtros y ofertas vigentes | |
| GET | `/catalogo/titulos/{titulo_id}` | Detalle de un título activo | |
| GET | `/catalogo/clasificaciones` | Clasificaciones activas | |
| GET | `/carrito` | Ver carrito (usuario o invitado) | |
| POST | `/carrito/items` | Agregar título al carrito | |
| DELETE | `/carrito/items/{titulo_id}` | Quitar título del carrito | |
| DELETE | `/carrito` | Vaciar carrito | |
| POST | `/pedidos/confirmar` | Confirmar compra (idempotente, boleta PDF por correo) | requiere token |
| GET | `/pedidos` | Historial de compras | requiere token |
| GET | `/pedidos/{codigo}` | Detalle de una compra | requiere token |
| POST | `/titulos/{titulo_id}/resenas` | Reseñar un título de la biblioteca | requiere token |
| POST | `/titulos/{titulo_id}/deseados` | Agregar a la lista de deseados | requiere token |
| DELETE | `/titulos/{titulo_id}/deseados` | Quitar de la lista de deseados | requiere token |
| GET | `/perfil/deseados` | Lista de deseados del usuario | requiere token |
| GET | `/admin/usuarios` | Listar usuarios | requiere rol administrador |
| GET | `/admin/usuarios/{usuario_id}` | Detalle de un usuario | requiere rol administrador |
| PATCH | `/admin/usuarios/{usuario_id}/banear` | Suspender cuenta | requiere rol administrador |
| PATCH | `/admin/usuarios/{usuario_id}/desbanear` | Reactivar cuenta | requiere rol administrador |
| GET | `/admin/clasificaciones` | Listar clasificaciones | requiere rol administrador |
| POST | `/admin/clasificaciones` | Crear clasificación | requiere rol administrador |
| PUT | `/admin/clasificaciones/{clasificacion_id}` | Actualizar clasificación | requiere rol administrador |
| DELETE | `/admin/clasificaciones/{clasificacion_id}` | Eliminar clasificación (soft delete) | requiere rol administrador |
| GET | `/admin/titulos` | Listar títulos (opcionalmente inactivos) | requiere rol administrador |
| POST | `/admin/titulos` | Crear título con imagen (multipart/form-data) | requiere rol administrador |
| PUT | `/admin/titulos/{titulo_id}` | Actualizar título e imagen | requiere rol administrador |
| DELETE | `/admin/titulos/{titulo_id}` | Eliminar título (soft delete) | requiere rol administrador |
| DELETE | `/admin/titulos/{titulo_id}/imagen` | Eliminar la imagen en Cloudinary | requiere rol administrador |
| GET | `/admin/panel-popularidad` | Títulos más deseados y más comprados en un período | requiere rol administrador |

Las rutas de `/carrito` aceptan un token **o** el header `X-Id-Invitado`.

## Formato de errores

Todas las respuestas de error tienen el mismo formato:

```json
{"error": {"tipo": "no_encontrado", "mensaje": "No existe el titulo con id 99"}}
```

| Código | Uso |
|---|---|
| 400 | Solicitud inválida (por ejemplo, código de verificación incorrecto) |
| 401 | Sin token, token inválido, expirado o en la blacklist |
| 403 | Sin permisos, cuenta suspendida, cuenta sin verificar o verificación bloqueada |
| 404 | Recurso inexistente |
| 409 | Conflicto (correo duplicado, reseña repetida, título ya en el carrito) |
| 422 | Datos inválidos o regla de negocio incumplida |
| 429 | Límite de peticiones excedido |
| 500 | Error interno (sin exponer detalles) |

## Flujo de trabajo y pre-commit

- Ramas `feature/<descripcion>`, `fix/<descripcion>` o `docs/<descripcion>` creadas desde `develop`, integradas mediante Pull Request revisado por otro integrante.
- Commits con [Conventional Commits](https://www.conventionalcommits.org/es/v1.0.0/): `tipo(alcance): descripcion`, con los tipos `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `build`, `ci` y `chore`.

Activar los hooks de pre-commit (una vez, con el entorno virtual activo):

```bash
pre-commit install
pre-commit install --hook-type commit-msg
```

Los hooks formatean el código con Ruff, detectan claves privadas y rechazan los mensajes de commit que no siguen Conventional Commits. Para ejecutarlos sobre todo el proyecto:

```bash
pre-commit run --all-files
```
