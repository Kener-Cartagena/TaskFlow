# Arquitectura de TaskFlow

## Visión general

```
┌──────────────────────┐     HTTPS + JWT      ┌───────────────────────┐      SSL      ┌──────────────┐
│  Frontend (Vercel)   │ ───────────────────► │   Backend (Render)    │ ────────────► │ MySQL (Aiven)│
│  HTML / CSS / JS     │ ◄─────────────────── │  Django + DRF + JWT   │ ◄──────────── │              │
└──────────────────────┘        JSON          └───────────────────────┘               └──────────────┘
```

El frontend es una página única estática que llama a la API REST con `fetch`. El backend no sirve HTML de la aplicación: solo expone la API en `/api/` y el panel de administración en `/admin/`.

## Backend

Proyecto Django `taskflow` con dos apps:

| App | Responsabilidad |
|-----|-----------------|
| `users` | Registro (`RegisterView`) y perfil (`ProfileView`). Usa el modelo `User` estándar de Django |
| `tasks` | Modelos `Task` y `Category`, sus serializers y los viewsets `TaskViewSet` y `CategoryViewSet` registrados en un `DefaultRouter` |

### Configuración relevante ([backend/taskflow/settings.py](../backend/taskflow/settings.py))

- **Autenticación por defecto:** `JWTAuthentication`. **Permiso por defecto:** `IsAuthenticated`, así que todo exige login salvo lo que se abre explícitamente (`RegisterView` usa `AllowAny`).
- **Paginación:** `PageNumberPagination` de 10 elementos.
- **JWT:** access de 1 hora y refresh de 7 días.
- **CORS:** se permiten todos los orígenes (`CORS_ALLOW_ALL_ORIGINS = True`).
- **Idioma y zona horaria:** `es-es` y `America/Tegucigalpa`, con `USE_TZ = True`.
- **Base de datos:** MySQL leído de las variables `DB_*` del `.env`, con SSL obligatorio y `connect_timeout` de 10 segundos.

### Aislamiento por usuario

Los viewsets filtran el `queryset` por `request.user`, y `perform_create` asigna el usuario autenticado. Así un usuario no puede ver ni modificar datos ajenos: los ids de otros usuarios responden `404`.

## Modelo de datos

```
User (django.contrib.auth)
 ├── 1:N ── Category
 │           • name        CharField(50)
 │           • color       CharField(7), por defecto #3B82F6
 │           • created_at
 │
 └── 1:N ── Task
             • title        CharField(200)
             • description  TextField (opcional)
             • priority     low | medium | high       (por defecto medium)
             • status       pending | in_progress | completed (por defecto pending)
             • due_date     DateTime (opcional)
             • completed_at DateTime (opcional)
             • category     FK → Category (opcional, SET_NULL)
             • created_at / updated_at
```

- Si se elimina un usuario, se eliminan en cascada sus tareas y categorías.
- Si se elimina una categoría, sus tareas se conservan con `category = NULL`.
- Las tareas se ordenan por `-created_at`; las categorías por `name`.

## Frontend

| Archivo | Responsabilidad |
|---------|-----------------|
| [index.html](../frontend/index.html) | Estructura: pantalla de login y registro, barra lateral, tarjetas de estadísticas, lista de tareas y modales |
| [js/api.js](../frontend/js/api.js) | Clase `API`: construye las peticiones, adjunta el token, renueva el access token ante un `401` y expone un método por endpoint |
| [js/auth.js](../frontend/js/auth.js) | Login, registro, logout, carga del perfil y elección de pantalla al cargar la página |
| [js/app.js](../frontend/js/app.js) | Carga y pintado de tareas, categorías y estadísticas; filtros, búsqueda, modales y notificaciones |
| [css/styles.css](../frontend/css/styles.css) | Estilos y diseño adaptable |

### Flujo de autenticación

1. El usuario inicia sesión y `POST /api/token/` devuelve `access` y `refresh`, que se guardan en `localStorage`.
2. Cada petición lleva `Authorization: Bearer <access>`.
3. Si una petición responde `401`, `api.js` llama a `POST /api/token/refresh/`, guarda el nuevo `access` y reintenta la petición.
4. Si el refresh también falla, se borran los tokens y el usuario vuelve a la pantalla de login.
5. Al recargar la página, si hay `access_token` en `localStorage` se muestra directamente la aplicación.

### Filtros de la barra lateral

| Vista | Parámetro enviado a `GET /api/tasks/` |
|-------|----------------------------------------|
| Todas | ninguno |
| Hoy | `status_filter=today` |
| Pendientes | `status=pending` |
| Completadas | `status=completed` |
| Vencidas | `status_filter=overdue` |

La búsqueda envía `search`, el selector de prioridad envía `priority` y el de orden envía `ordering`.

## Despliegue

### Base de datos (Aiven)

1. Crear un servicio MySQL en Aiven.
2. Copiar host, puerto, usuario, contraseña y nombre de la base de datos.
3. Aiven exige SSL, que ya está configurado en `settings.py`.

### Backend (Render)

Configuración recomendada:

1. Crear un *Web Service* apuntando a este repositorio con directorio raíz `backend`.
2. **Build command:** `pip install -r requirements.txt && python manage.py migrate`
3. **Start command:** `gunicorn taskflow.wsgi:application`
4. Definir las variables de entorno `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST` y `DB_PORT` con los datos de Aiven.

### Frontend (Vercel)

1. Importar el repositorio con directorio raíz `frontend` y sin comando de build (sitio estático).
2. Antes de desplegar, comprobar que `API_URL` en `frontend/js/api.js` apunte a `https://taskflow-backend-9n9s.onrender.com/api`.

> En el plan gratuito de Render el servicio se suspende tras un rato sin tráfico, así que la primera petición después de una pausa puede tardar unos segundos.

## Pendientes conocidos

Puntos a resolver antes de considerar el proyecto listo para producción:

- **`SECRET_KEY` fija en el código** y **`DEBUG = True`**: conviene leer ambos del entorno y desactivar `DEBUG` en producción.
- **`ALLOWED_HOSTS = ['*']` y `CORS_ALLOW_ALL_ORIGINS = True`**: conviene limitarlos al dominio de Render y al de Vercel.
- **`API_URL` del frontend se cambia a mano** entre local y producción; se podría elegir según `window.location.hostname`.
- **Sin pruebas automatizadas:** `tasks/tests.py` y `users/tests.py` están vacíos.
- **`requirements.txt`** está guardado en UTF-16 e incluye paquetes que el proyecto no usa (FastAPI, pandas, pymongo, boto3, etc.); conviene regenerarlo en UTF-8 solo con las dependencias reales.
- **Admin:** `Task` y `Category` no están registrados en Django Admin.
- **Edición de tareas con `PUT`:** al cambiar el estado a `completed` desde el formulario de edición no se rellena `completed_at`; solo lo hace `toggle_status` o la creación directa como completada.
