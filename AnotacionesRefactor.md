# Anotaciones de Refactor - FASE 0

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

## Imports modificados

Solo se modifico `main.py`:
- **Antes**: `from app.api import admin, auth, billing, events, menu, orders, staff, table_sessions` + 8 `app.include_router(X.router)`
- **Despues**: `from app.api.restaurant import router as restaurant_router` + `from app.api.client import router as client_router` + 2 `app.include_router(X)`

Los archivos individuales de API **no requirieron cambios de imports** porque:
- Todos usan imports absolutos (`from app.X.Y import Z`)
- `deps.py` se quedo en `app/api/deps.py`
- `core/`, `db/`, `schemas/`, `services/` no se movieron
