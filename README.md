# TaskFlow

Gestor de tareas personal con autenticación por JWT. Cada usuario organiza sus tareas por **categorías**, **prioridad**, **estado** y **fecha límite**, y ve un resumen con estadísticas (pendientes, en progreso, completadas y vencidas).

- **Backend:** API REST con Django 5 + Django REST Framework, autenticación con SimpleJWT y base de datos MySQL.
- **Frontend:** HTML, CSS y JavaScript sin frameworks ni paso de compilación.

| Capa | Tecnología | Despliegue |
|------|------------|------------|
| Frontend | HTML5, CSS3, JavaScript (vanilla), Font Awesome, Google Fonts (Inter) | Vercel |
| Backend | Python 3.11, Django 5.2, DRF 3.16, SimpleJWT, django-filter, django-cors-headers | Render |
| Base de datos | MySQL (conexión SSL obligatoria) | Aiven |

## Funcionalidades

- Registro e inicio de sesión con tokens JWT (access de 1 hora, refresh de 7 días) y renovación automática del token.
- Crear, editar, eliminar y marcar tareas como completadas.
- Categorías con color propio y contador de tareas activas.
- Vistas rápidas: *Todas*, *Hoy*, *Pendientes*, *Completadas* y *Vencidas*.
- Búsqueda por título o descripción, filtro por prioridad y ordenación por fecha de creación, fecha límite o prioridad.
- Panel de estadísticas.
- Diseño adaptable con menú lateral desplegable en móvil y tableta.

## Estructura del proyecto

```
taskflow/
├── backend/
│   ├── manage.py
│   ├── requirements.txt
│   ├── .env.example        # Plantilla de variables de entorno
│   ├── taskflow/           # Configuración del proyecto Django (settings, urls, wsgi/asgi)
│   ├── tasks/              # App de tareas y categorías (modelos, serializers, viewsets)
│   └── users/              # App de usuarios (registro y perfil)
├── frontend/
│   ├── index.html          # Aplicación de una sola página
│   ├── css/styles.css
│   └── js/
│       ├── api.js          # Cliente HTTP de la API (tokens, refresh, endpoints)
│       ├── auth.js         # Login, registro, logout y perfil
│       └── app.js          # Tareas, categorías, filtros, estadísticas y UI
└── docs/
    ├── API.md              # Referencia de endpoints
    └── ARQUITECTURA.md     # Arquitectura, modelo de datos y despliegue
```

## Puesta en marcha local

### Requisitos

- Python 3.11
- Un servidor MySQL (local o remoto)
- Las cabeceras de cliente de MySQL que necesita `mysqlclient` (en Windows basta con la rueda precompilada de pip)

### 1. Backend

```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate
# Linux / macOS
source venv/bin/activate

pip install -r requirements.txt
```

Copia la plantilla de variables de entorno y rellénala con los datos de tu base de datos:

```bash
cp .env.example .env
```

| Variable | Descripción |
|----------|-------------|
| `DB_NAME` | Nombre de la base de datos |
| `DB_USER` | Usuario de MySQL |
| `DB_PASSWORD` | Contraseña de MySQL |
| `DB_HOST` | Host del servidor MySQL |
| `DB_PORT` | Puerto (normalmente `3306`) |

> La conexión exige SSL (`ssl_mode: REQUIRED`) porque producción usa Aiven. Si usas un MySQL local sin SSL, quita o comenta el bloque `ssl` de `OPTIONS` en [backend/taskflow/settings.py](backend/taskflow/settings.py) mientras trabajes en local.

Aplica las migraciones y arranca el servidor:

```bash
python manage.py migrate
python manage.py createsuperuser   # opcional, para entrar en /admin/
python manage.py runserver 8000
```

La API queda disponible en `http://localhost:8000/api/`.

### 2. Frontend

Indica en [frontend/js/api.js](frontend/js/api.js) a qué backend debe apuntar el frontend:

```js
// Desarrollo local
const API_URL = 'http://localhost:8000/api';

// Producción
// const API_URL = 'https://taskflow-backend-9n9s.onrender.com/api';
```

> La URL debe terminar en `/api`, porque todas las rutas del backend cuelgan de ese prefijo.

Sirve la carpeta `frontend/` con cualquier servidor estático, por ejemplo:

```bash
cd frontend
python -m http.server 5500
```

Y abre `http://localhost:5500`. También funciona con la extensión *Live Server* de VS Code.

## API

Todas las rutas, salvo el registro y la obtención de tokens, exigen la cabecera `Authorization: Bearer <access_token>`.

| Método | Ruta | Descripción |
|--------|------|-------------|
| POST | `/api/register/` | Crear cuenta |
| POST | `/api/token/` | Iniciar sesión (devuelve `access` y `refresh`) |
| POST | `/api/token/refresh/` | Renovar el token de acceso |
| GET, PUT, PATCH | `/api/profile/` | Ver o editar el perfil |
| GET, POST | `/api/tasks/` | Listar o crear tareas |
| GET, PUT, PATCH, DELETE | `/api/tasks/{id}/` | Ver, editar o eliminar una tarea |
| POST | `/api/tasks/{id}/toggle_status/` | Alternar entre completada y pendiente |
| GET | `/api/tasks/statistics/` | Estadísticas del usuario |
| GET, POST | `/api/categories/` | Listar o crear categorías |
| GET, PUT, PATCH, DELETE | `/api/categories/{id}/` | Ver, editar o eliminar una categoría |

La referencia completa, con cuerpos de petición, respuestas y filtros, está en [docs/API.md](docs/API.md).

## Más documentación

- [docs/API.md](docs/API.md): referencia completa de la API REST.
- [docs/ARQUITECTURA.md](docs/ARQUITECTURA.md): arquitectura, modelo de datos, flujo de autenticación, despliegue y pendientes.

## Autor

Kener Cartagena
