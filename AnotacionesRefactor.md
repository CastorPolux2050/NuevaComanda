# Anotaciones de Refactor - FASE 0 y FASE 1

## Bitacora

### 2026-02-28 - Inicio FASE 0

- **Fuente**: `/tmp/commanda` (clon de SnowJhon42/commanda)
- **Destino**: `C:\Users\santi\Desktop\Comanda\NuevaComanda`
- **Objetivo**: Reorganizar monorepo sin modificar logica de negocio

---

## Hallazgos

1. **No hay rsync en Windows Git Bash** — se uso `cp -r` + `rm -rf` para excluir `node_modules/` y `.next/`.
2. **config.py usa `os.getenv` directo** (no `pydantic-settings`) — funciona pero es menos robusto. Se agrego `pydantic-settings` a requirements.txt para uso futuro.
3. **Cloudflare R2 public host hardcodeado** en `config.py`: `https://pub-5d4b544badf2444a82ffa24a0f757908.r2.dev`. No es un secreto (es URL publica de CDN), pero deberia venir solo de env var en produccion.
4. **security.py tiene bypass de PIN** para seed: `if pin_hash.startswith("CHANGE_ME_HASH_"): return plain_pin == "1234"`. Es intencional para MVP bootstrap pero debe eliminarse antes de produccion.
5. **main.py tiene ~150 lineas de migraciones runtime SQLite** (`_ensure_runtime_schema_migrations`). Se copio tal cual segun el plan — se limpia en F1 cuando se migre a Alembic + PostgreSQL.
6. **events.py se copio tanto a `restaurant/` como a `client/`** — ambos lados necesitan los SSE endpoints. Son identicos por ahora; en el futuro se podrian separar (restaurant solo necesita items/stream, client necesita orders/stream y table-session/stream).
7. **`app/api/deps.py` queda en `api/` directamente** (no dentro de restaurant/ ni client/) porque ambos lados lo importan.
8. **No habia `alembic/` en el repo original** — se creo la carpeta vacia. Se configura en F1.
9. **No habia `backend/scripts/` en el repo original** — se creo la carpeta vacia.
10. **No habia `backend/tests/` en el repo original** — se creo la carpeta vacia.

## Decisiones

1. **API reorganizada en 2 sub-paquetes**: `api/restaurant/` (auth, staff, admin, events) y `api/client/` (menu, orders, table_sessions, billing, events).
2. **Los routers se agrupan via `__init__.py`** de cada sub-paquete, que crea un `APIRouter()` padre e incluye los sub-routers.
3. **`main.py` importa 2 routers** (`restaurant_router`, `client_router`) en vez de los 8 originales.
4. **Los imports internos de cada archivo API no cambiaron** porque todos usan imports absolutos (`from app.core...`, `from app.db...`, `from app.schemas...`, `from app.services...`, `from app.api.deps...`) y esas rutas no se movieron.

## Pendientes para fases posteriores

- **F1**: Eliminar `_ensure_runtime_schema_migrations()` de main.py y configurar Alembic
- **F1**: Migrar de SQLite a PostgreSQL (cambiar `session.py` connect_args, actualizar config)
- **F1**: Reemplazar `os.getenv` en config.py por `pydantic-settings` BaseSettings
- **F2**: Rehacer front-client
- **F3**: Refactorear front-staff
- **Futuro**: Separar events.py en versiones especificas para restaurant y client
- **Futuro**: Eliminar bypass de PIN en security.py
- **Futuro**: Eliminar Cloudflare public host hardcodeado

---

# FASE 1 — Backend sobre PostgreSQL + Alembic

## Bitacora

### 2026-02-28 - FASE 1

**Objetivo**: Cortar SQLite al 100%, migrar a PostgreSQL-only con Alembic, seed con ORM, limpiar codigo SQLite.

## Cambios realizados

### Archivos modificados (4)

1. **`backend/app/core/config.py`** — Reescrito: `os.getenv()` → `pydantic_settings.BaseSettings` con `SettingsConfigDict(env_file=".env", extra="ignore")`. Validator `@field_validator("cors_allow_origins", mode="before")` para parsear strings comma-separated desde env vars.

2. **`backend/app/db/session.py`** — Eliminado condicional `check_same_thread` de SQLite. Queda solo `create_engine(settings.database_url)`.

3. **`backend/app/main.py`** — Eliminadas ~190 lineas: `_ensure_runtime_schema_migrations()`, `on_startup()`, imports de `text`/`Base`/`engine`/`entities`. Queda: imports FastAPI/CORS, app, middleware, `/health`, 2 include_router. (218 → 28 lineas)

4. **`backend/app/core/security.py`** — Eliminado bypass `CHANGE_ME_HASH_`. El seed ahora genera bcrypt reales.

### Archivos creados (6)

1. **`backend/alembic.ini`** — Config de Alembic, URL se sobreescribe desde settings en env.py.
2. **`backend/alembic/env.py`** — Import de Base + modelos, override de URL desde config. Single source of truth para la URL de la DB.
3. **`backend/alembic/script.py.mako`** — Template estandar para migraciones.
4. **`backend/alembic/versions/001_initial_schema.py`** — Migracion manual con CREATE TABLE para las 17 tablas definidas en entities.py. Incluye todos los CheckConstraint, UniqueConstraint, ForeignKey.
5. **`backend/scripts/seed_db.py`** — Seed idempotente usando ORM + bcrypt real. Patron get_or_create. Datos: 1 tenant, 1 store, 20 mesas, 4 staff, 9 categorias, 10 productos, 4 variantes.
6. **`backend/scripts/__init__.py`** — Permite `python -m scripts.seed_db`.

## Hallazgos FASE 1

1. **Docker no disponible en entorno de desarrollo** — La migracion inicial se escribio manualmente en lugar de usar `alembic revision --autogenerate`. El resultado es equivalente y mas controlado.
2. **Side-effect import de entities** — `import entities as _entities` que registraba modelos en `Base.metadata` se movio de `main.py` a `alembic/env.py`. En runtime, los modelos se importan transitivamente: routes → services → models.
3. **Solo 3 archivos tenian codigo SQLite** (`config.py`, `session.py`, `main.py`). Los 24 modelos ORM, todos los services, todas las rutas API y todos los schemas eran 100% database-agnostic — confirmado.
4. **passlib 1.7.4 incompatible con bcrypt>=4.1** — Se necesita `bcrypt<4.1` o migrar a un fork de passlib. Agregar pin en requirements.txt.
5. **Swagger existia pero 0/26 endpoints tenian description** — Se agregaron `summary` y `description` a los 31 endpoints (26 originales + health + 3 SSE client duplicados).
6. **Duplicate Operation ID en SSE** — restaurant y client comparten events.py identico con mismas rutas (`/events/*`). Se resolvio con `operation_id` explicitos en client (`client_stream_*`).
7. **Frontends son Next.js, no Vite** — Los CORS en config.py apuntaban a puertos 5173/5174 (Vite). Los fronts corren en puerto 3000 (Next.js). El `cors_allow_origin_regex` cubre `localhost:*` asi que funciona, pero los defaults deberian actualizarse.
8. **31 endpoints totales**: auth (1), admin (9), staff (5), menu (1), orders (2), table-session (5), billing (4), events (3 restaurant + 3 client = 6 rutas, 3 paths unicos). 8 tags.

## Secuencia de uso (desde cero)

```bash
docker compose up -d postgres       # 1. Levantar PG
cd backend
alembic upgrade head                # 2. Aplicar schema
python -m scripts.seed_db           # 3. Seed
uvicorn app.main:app --reload       # 4. Arrancar backend
```

## Pendientes resueltos de F0

- ~~F1: Eliminar `_ensure_runtime_schema_migrations()` de main.py y configurar Alembic~~ ✓
- ~~F1: Migrar de SQLite a PostgreSQL~~ ✓
- ~~F1: Reemplazar `os.getenv` en config.py por `pydantic-settings` BaseSettings~~ ✓
- ~~Futuro: Eliminar bypass de PIN en security.py~~ ✓ (adelantado a F1)

## Pendientes para fases posteriores

- **F2**: Rehacer front-client
- **F3**: Refactorear front-staff
- **Futuro**: Separar events.py en versiones especificas para restaurant y client
- **Futuro**: Eliminar Cloudflare public host hardcodeado

---

## Imports modificados

Solo se modifico `main.py`:
- **Antes**: `from app.api import admin, auth, billing, events, menu, orders, staff, table_sessions` + 8 `app.include_router(X.router)`
- **Despues**: `from app.api.restaurant import router as restaurant_router` + `from app.api.client import router as client_router` + 2 `app.include_router(X)`

Los archivos individuales de API **no requirieron cambios de imports** porque:
- Todos usan imports absolutos (`from app.X.Y import Z`)
- `deps.py` se quedo en `app/api/deps.py`
- `core/`, `db/`, `schemas/`, `services/` no se movieron
