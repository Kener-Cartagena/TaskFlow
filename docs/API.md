# Referencia de la API de TaskFlow

URL base:

- Local: `http://localhost:8000/api`
- Producción: `https://taskflow-backend-9n9s.onrender.com/api`

Todas las peticiones y respuestas usan JSON (`Content-Type: application/json`).

## Autenticación

La API usa JWT (SimpleJWT). Salvo `/register/`, `/token/` y `/token/refresh/`, todas las rutas exigen la cabecera:

```
Authorization: Bearer <access_token>
```

| Token | Duración |
|-------|----------|
| `access` | 1 hora |
| `refresh` | 7 días |

Si el token falta o ha caducado, la API responde `401 Unauthorized`.

### Registrar usuario

`POST /register/`

```json
{
  "username": "kener",
  "email": "kener@example.com",
  "password": "secreto123",
  "password_confirm": "secreto123"
}
```

- `password` y `password_confirm` deben coincidir y tener al menos 6 caracteres.
- Respuesta `201 Created`: `{ "username": "kener", "email": "kener@example.com" }`
- Respuesta `400 Bad Request` si las contraseñas no coinciden o el usuario ya existe.

### Iniciar sesión

`POST /token/`

```json
{ "username": "kener", "password": "secreto123" }
```

Respuesta `200 OK`:

```json
{ "refresh": "<refresh_token>", "access": "<access_token>" }
```

### Renovar el token de acceso

`POST /token/refresh/`

```json
{ "refresh": "<refresh_token>" }
```

Respuesta `200 OK`: `{ "access": "<nuevo_access_token>" }`

### Perfil

`GET /profile/`: devuelve el usuario autenticado.

```json
{
  "id": 1,
  "username": "kener",
  "email": "kener@example.com",
  "first_name": "",
  "last_name": ""
}
```

`PUT /profile/` o `PATCH /profile/`: actualiza `username`, `email`, `first_name` o `last_name`.

## Paginación

Los listados están paginados de 10 en 10 (`PageNumberPagination`). Usa `?page=N` para pedir otra página.

```json
{
  "count": 23,
  "next": "http://localhost:8000/api/tasks/?page=2",
  "previous": null,
  "results": [ ... ]
}
```

## Tareas

Cada usuario solo ve y modifica sus propias tareas. Pedir una tarea de otro usuario devuelve `404 Not Found`.

### Objeto tarea

| Campo | Tipo | Notas |
|-------|------|-------|
| `id` | entero | Solo lectura |
| `title` | texto (máx. 200) | Obligatorio |
| `description` | texto | Opcional |
| `priority` | `low` \| `medium` \| `high` | Por defecto `medium` |
| `status` | `pending` \| `in_progress` \| `completed` | Por defecto `pending` |
| `due_date` | fecha y hora ISO 8601 | Opcional |
| `completed_at` | fecha y hora ISO 8601 | Solo lectura; se rellena al completar |
| `category` | entero (id) | Opcional |
| `category_name` | texto | Solo lectura |
| `category_color` | texto (hex) | Solo lectura |
| `created_at` | fecha y hora | Solo lectura |
| `updated_at` | fecha y hora | Solo lectura |

Ejemplo:

```json
{
  "id": 7,
  "title": "Preparar presentación",
  "description": "Diapositivas del sprint",
  "priority": "high",
  "status": "in_progress",
  "due_date": "2026-12-10T17:00:00-06:00",
  "completed_at": null,
  "category": 2,
  "category_name": "Trabajo",
  "category_color": "#3B82F6",
  "created_at": "2026-12-08T09:12:44-06:00",
  "updated_at": "2026-12-08T09:12:44-06:00"
}
```

### Listar tareas

`GET /tasks/`

Por defecto se ordenan de la más reciente a la más antigua. Parámetros opcionales, combinables entre sí:

| Parámetro | Ejemplo | Descripción |
|-----------|---------|-------------|
| `status` | `?status=pending` | Filtra por estado |
| `priority` | `?priority=high` | Filtra por prioridad |
| `category` | `?category=2` | Filtra por id de categoría |
| `search` | `?search=informe` | Busca en título y descripción |
| `ordering` | `?ordering=-due_date` | Ordena por `created_at`, `due_date` o `priority` (prefijo `-` para orden descendente) |
| `status_filter` | `?status_filter=today` | `today`: vencen hoy. `overdue`: fecha límite pasada y no completadas |
| `page` | `?page=2` | Página de resultados |

### Crear tarea

`POST /tasks/`

```json
{
  "title": "Comprar víveres",
  "priority": "low",
  "due_date": "2026-12-09T18:00:00-06:00",
  "category": 3
}
```

Respuesta `201 Created` con el objeto tarea. Si se crea directamente con `"status": "completed"`, `completed_at` se rellena con la hora actual.

### Ver, editar y eliminar

| Método | Ruta | Respuesta |
|--------|------|-----------|
| GET | `/tasks/{id}/` | `200` con la tarea |
| PUT | `/tasks/{id}/` | `200`; requiere todos los campos obligatorios |
| PATCH | `/tasks/{id}/` | `200`; actualización parcial |
| DELETE | `/tasks/{id}/` | `204 No Content` |

### Alternar estado

`POST /tasks/{id}/toggle_status/`

- Si la tarea estaba `completed`, pasa a `pending` y se borra `completed_at`.
- En cualquier otro caso pasa a `completed` y `completed_at` toma la hora actual.

Respuesta `200 OK` con la tarea actualizada.

### Estadísticas

`GET /tasks/statistics/`

```json
{
  "total": 12,
  "pending": 5,
  "in_progress": 2,
  "completed": 5,
  "overdue": 1
}
```

`overdue` cuenta las tareas pendientes o en progreso cuya fecha límite ya pasó.

## Categorías

Cada usuario solo ve y modifica sus propias categorías.

### Objeto categoría

| Campo | Tipo | Notas |
|-------|------|-------|
| `id` | entero | Solo lectura |
| `name` | texto (máx. 50) | Obligatorio |
| `color` | texto hex (`#RRGGBB`) | Por defecto `#3B82F6` |
| `task_count` | entero | Solo lectura; tareas pendientes o en progreso |
| `created_at` | fecha y hora | Solo lectura |

Las categorías se listan por nombre, en orden alfabético.

### Endpoints

| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/categories/` | Listar (paginado) |
| POST | `/categories/` | Crear: `{ "name": "Trabajo", "color": "#10B981" }` |
| GET | `/categories/{id}/` | Ver |
| PUT / PATCH | `/categories/{id}/` | Editar |
| DELETE | `/categories/{id}/` | Eliminar (`204`). Las tareas de esa categoría se conservan sin categoría |

## Errores

| Código | Cuándo |
|--------|--------|
| `400 Bad Request` | Datos inválidos; el cuerpo indica el error por campo |
| `401 Unauthorized` | Falta el token, es inválido o ha caducado |
| `404 Not Found` | El recurso no existe o pertenece a otro usuario |

Ejemplo de error de validación:

```json
{ "title": ["Este campo es requerido."] }
```

## Panel de administración

Django Admin está disponible en `/admin/` (fuera del prefijo `/api`). Para entrar crea un superusuario con `python manage.py createsuperuser`. Por ahora los modelos `Task` y `Category` no están registrados en el admin.
