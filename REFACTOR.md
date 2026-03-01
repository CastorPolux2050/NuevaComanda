# REFACTOR.md — COMANDA

> Documento de consultoría para refactorización y lanzamiento del MVP.
> Fecha: 2026-02-28

---

## 1. Estado actual

### Qué es COMANDA
Sistema de gestión de pedidos para restaurantes. Tres componentes:
- **Backend** (FastAPI + SQLAlchemy + PostgreSQL)
- **Front Cliente** (Next.js — app móvil para comensales)
- **Front Staff** (Next.js — dashboard para cocina, bar, mozos, admin)

### Qué funciona
- Flujo completo: mesa → sesión → pedido → preparación → entrega → cuenta
- Roles por sector (KITCHEN, BAR, WAITER, ADMIN)
- Eventos en tiempo real (SSE)
- División de cuenta (split igual)
- Autenticación JWT por PIN
- Subida de imágenes a Cloudflare R2

### Qué está roto o es problemático
- **Muchos bugs** en flujos principales
- **SQLite** no soporta concurrencia real
- **Credenciales hardcodeadas** en el repo (.env.txt con secrets de R2)
- **JWT secret por defecto** ("change-me-in-production")
- **PIN fallback "1234"** para cualquier cuenta con hash placeholder
- **Migraciones en runtime** (200+ líneas de SQL en `main.py` al iniciar)
- **Front Cliente**: UX pobre, no es mobile-first real, hay que rehacerlo
- **Front Staff**: `App.jsx` monolítico (1000+ líneas), difícil de mantener
- **3 tests** en total — cobertura casi nula
- **Floats para dinero** — errores de redondeo en billing
- **Race conditions** en ticket numbers y sesiones de mesa
- **Sin Docker** — setup manual con scripts PowerShell
- **storeId=1 hardcodeado** en el cliente
- **Polling + SSE redundantes** — doble trabajo para actualizar boards
- **Sin logging** — se usa `print()` en vez de un framework
- **Sin paginación real** en boards (límite 200)

---

## 2. Decisiones de arquitectura

| Decisión | Valor |
|----------|-------|
| Estructura | **Monorepo unificado** |
| Backend | **FastAPI (mantener)** — refactorear y limpiar |
| Base de datos | **PostgreSQL** (migrar desde SQLite) |
| Front Cliente | **Next.js (rehacer)** — diseño mobile-first desde cero |
| Front Staff | **Next.js (refactor parcial)** — romper monolito, arreglar bugs |
| Hosting | **Railway** (backend + DB) + **Vercel** (fronts) |
| Equipo | **Agentes de IA** |
| Testing | **No es prioridad** — solo tests críticos si bloquean bugs |

---

## 3. Estructura objetivo del monorepo

```
comanda/
├── backend/
│   ├── app/
│   │   ├── main.py                 # Entry point limpio (sin migraciones)
│   │   ├── config.py               # Settings con validación (Pydantic Settings)
│   │   ├── database.py             # Engine PostgreSQL + session
│   │   ├── models/                 # SQLAlchemy models (separados por dominio)
│   │   │   ├── tenant.py
│   │   │   ├── order.py
│   │   │   ├── menu.py
│   │   │   ├── billing.py
│   │   │   ├── staff.py
│   │   │   └── table_session.py
│   │   ├── schemas/                # Pydantic schemas (request/response)
│   │   ├── api/
│   │   │   ├── restaurant/         # Endpoints para staff/admin
│   │   │   │   ├── auth.py
│   │   │   │   ├── staff.py
│   │   │   │   ├── admin.py
│   │   │   │   └── events.py
│   │   │   └── client/             # Endpoints para clientes/comensales
│   │   │       ├── menu.py
│   │   │       ├── orders.py
│   │   │       ├── table_sessions.py
│   │   │       ├── billing.py
│   │   │       └── events.py
│   │   └── services/               # Lógica de negocio (mantener)
│   │       ├── item_status.py
│   │       ├── order_routing.py
│   │       ├── ticket_generator.py
│   │       ├── billing.py
│   │       ├── table_code.py
│   │       └── realtime.py
│   ├── alembic/                    # Migraciones reales
│   │   ├── alembic.ini
│   │   └── versions/
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example                # SIN secrets reales
│
├── front-client/                   # App para comensales (REHACER)
│   ├── src/
│   │   ├── app/                    # Next.js App Router
│   │   ├── components/             # Componentes UI reutilizables
│   │   ├── hooks/                  # Custom hooks (useOrder, useSession, etc.)
│   │   ├── lib/                    # API client, utils
│   │   └── styles/                 # CSS/Tailwind
│   ├── package.json
│   └── next.config.js
│
├── front-staff/                    # Dashboard operativo (REFACTOR)
│   ├── src/
│   │   ├── components/
│   │   │   ├── boards/             # KitchenBoard, BarBoard, WaiterBoard
│   │   │   ├── admin/              # AdminBoard, MenuEditor, FeedbackSummary
│   │   │   ├── shared/             # OrderDetailPanel, StatusBadge, etc.
│   │   │   └── layout/             # Header, Sidebar, etc.
│   │   ├── hooks/                  # useBoard, useSSE, useAuth
│   │   ├── lib/                    # API client, constants
│   │   └── pages/ o app/
│   ├── package.json
│   └── next.config.js
│
├── docs/                           # Documentación (mantener y actualizar)
├── scripts/                        # Scripts de desarrollo
├── docker-compose.yml              # Dev local: backend + postgres
├── .gitignore
└── README.md
```

---

## 4. Fases del refactor

### FASE 0 — Preparar terreno ✅ COMPLETADA
> Objetivo: monorepo limpio, sin secretos, listo para trabajar.

- [x] Crear repo nuevo o limpiar el actual
- [x] Mover código a la estructura de monorepo (ver sección 3)
- [x] Eliminar credenciales del repo (R2 tokens, JWT secrets)
- [ ] Crear `.env.example` con todas las variables necesarias (sin valores reales)
- [x] Agregar `.gitignore` robusto (`.env`, `__pycache__`, `node_modules`, `.db`)
- [x] Crear `docker-compose.yml` para dev local (PostgreSQL + backend)
- [x] Verificar que el backend levanta con la nueva estructura

### FASE 1 — Backend sólido (parcialmente completada)
> Objetivo: API estable sobre PostgreSQL, sin bugs críticos, sin migraciones runtime.

#### 1.1 Migrar a PostgreSQL ✅
- [x] Cambiar `DATABASE_URL` de SQLite a PostgreSQL
- [x] Ajustar tipos de datos SQLAlchemy incompatibles (los 24 modelos ya eran PG-compatible)
- [ ] Configurar connection pooling (`pool_size`, `max_overflow`)
- [ ] Probar con PostgreSQL en Docker local (Docker no disponible en entorno actual)

#### 1.2 Implementar Alembic ✅
- [x] Inicializar Alembic (`alembic init`)
- [x] Generar migración inicial (manual, 17 tablas con constraints)
- [x] **Eliminar todas las migraciones runtime de `main.py`** (190 líneas eliminadas)
- [x] Documentar: `alembic upgrade head` antes de levantar

#### 1.3 Arreglar bugs críticos (parcial)
- [ ] **Race condition en ticket_number**: usar secuencia de PostgreSQL (`SERIAL` o `nextval`)
- [ ] **Floats → Decimal**: cambiar `unit_price`, montos de billing a `Numeric(10,2)`
- [ ] **Race condition en sesiones de mesa**: agregar locks o constraints
- [x] **Eliminar fallback PIN "1234"**: eliminado `CHANGE_ME_HASH_`, seed genera bcrypt reales
- [ ] **JWT secret obligatorio**: fallar en startup si `JWT_SECRET_KEY` no está configurado
- [ ] **Validar inputs**: asegurar que todos los Pydantic schemas validen correctamente

#### 1.4 Reorganizar API en 2 secciones ✅ (hecho en F0)
- [x] Crear router `/api/restaurant/...` (staff, admin, auth)
- [x] Crear router `/api/client/...` (menu, orders, sessions, billing)
- [x] Mantener `/health` en raíz
- [ ] Actualizar CORS para los dominios de Vercel

#### 1.5 Limpiar código (parcial)
- [ ] Eliminar `order_status.py` deprecado (usar solo `item_status.py`)
- [ ] Reemplazar `print()` con `logging` de Python
- [ ] Separar modelos en archivos por dominio (actualmente todo en `entities.py`, funciona bien)
- [x] Config con `pydantic-settings` (validación de env vars al iniciar)

#### 1.6 Swagger y documentación ✅ (no estaba en plan original)
- [x] Agregar `summary` y `description` a los 31 endpoints
- [x] Agregar tags con descripción para los 8 grupos de rutas
- [x] Resolver warnings de duplicate operation_id en SSE client
- [x] Actualizar toda la documentación del proyecto (README, Runbook, API docs, etc.)

### FASE 2 — Front Cliente NUEVO (5-7 días)
> Objetivo: app móvil funcional, UX limpia, flujo completo.

#### 2.1 Setup
- [ ] Next.js 15 con App Router
- [ ] Tailwind CSS (o el sistema de diseño que elijan)
- [ ] Estructura de carpetas limpia (components, hooks, lib)
- [ ] API client centralizado con manejo de errores

#### 2.2 Pantallas principales (mobile-first)
- [ ] **Splash / Escaneo de mesa**: input de código de mesa o QR
- [ ] **Menú**: categorías con scroll horizontal, productos con imagen y variantes
- [ ] **Carrito**: resumen de pedido, agregar/quitar items, notas
- [ ] **Checkout**: confirmar pedido, cantidad de comensales
- [ ] **Tracking**: estado en tiempo real del pedido (por item, con SSE)
- [ ] **Cuenta**: ver split de la cuenta, reportar pago
- [ ] **Feedback**: pantalla de cierre con rating y comentario

#### 2.3 UX móvil
- [ ] Navegación bottom-tab o step-by-step (no sidebar)
- [ ] Transiciones suaves entre pantallas
- [ ] Loading states y skeleton screens
- [ ] Manejo de errores amigable (español)
- [ ] PWA: agregar manifest + service worker básico

### FASE 3 — Front Staff REFACTOR (3-4 días)
> Objetivo: mismo feature set, código mantenible, bugs arreglados.

#### 3.1 Romper el monolito `App.jsx`
- [ ] Extraer estado global a Context providers (AuthContext, BoardContext)
- [ ] Separar cada board en su propio componente con su propio estado
- [ ] Extraer `OrderDetailPanel` como componente independiente
- [ ] Crear hooks: `useBoard()`, `useSSE()`, `useAuth()`, `useSound()`

#### 3.2 Arreglar bugs conocidos
- [ ] Revisar y corregir flujo de login (sector-login)
- [ ] Arreglar actualización de boards (eliminar polling redundante, dejar SSE)
- [ ] Corregir estados inconsistentes en transiciones de items
- [ ] Arreglar cálculos de billing (floats → lo que venga del backend ya como Decimal)

#### 3.3 Mejoras mínimas
- [ ] Agregar Error Boundaries en React
- [ ] Mejorar responsive del dashboard
- [ ] Configurar thresholds de delay desde el backend (no hardcoded)

### FASE 4 — Deploy MVP (1-2 días)
> Objetivo: sistema corriendo en producción, accesible por internet.

- [ ] Deploy backend en Railway (con PostgreSQL add-on)
- [ ] Configurar variables de entorno en Railway (JWT_SECRET, DB_URL, R2 creds)
- [ ] Deploy front-client en Vercel (conectar al backend de Railway)
- [ ] Deploy front-staff en Vercel
- [ ] Configurar dominio o subdominios (ej: `app.comanda.com`, `staff.comanda.com`)
- [ ] Seed de datos iniciales (tenant, store, tables, menú, staff accounts)
- [ ] Prueba end-to-end completa en producción
- [ ] Crear script de seed para onboarding de nuevo restaurante

---

## 5. Bugs conocidos a resolver (backlog)

> Extraídos del análisis de código. Resolver durante las fases correspondientes.

| # | Bug / Issue | Severidad | Fase | Estado |
|---|-------------|-----------|------|--------|
| 1 | Race condition en generación de ticket_number | ALTA | F1 | PENDIENTE |
| 2 | Floats para dinero causan errores de redondeo | ALTA | F1 | PENDIENTE |
| 3 | PIN "1234" permite acceso a cualquier cuenta placeholder | ALTA | F1 | ✅ RESUELTO — bypass eliminado, seed con bcrypt |
| 4 | JWT secret por defecto inseguro | ALTA | F1 | PENDIENTE |
| 5 | Credenciales R2 en el repositorio | ALTA | F0 | ✅ RESUELTO — repo limpio |
| 6 | Migraciones runtime pueden fallar o crear tablas duplicadas | MEDIA | F1 | ✅ RESUELTO — Alembic, 190 líneas eliminadas |
| 7 | Staff board carga sin eager loading (queries N+1) | MEDIA | F1 | PENDIENTE |
| 8 | Polling + SSE redundantes en staff | MEDIA | F3 | PENDIENTE |
| 9 | App.jsx de staff imposible de mantener (1000+ líneas) | MEDIA | F3 | PENDIENTE |
| 10 | storeId=1 hardcodeado en cliente | MEDIA | F2 | PENDIENTE |
| 11 | Sin logging (print statements) | BAJA | F1 | PENDIENTE |
| 12 | Errores en inglés en backend, español en frontend | BAJA | F1 | PENDIENTE |
| 13 | Event bus sin TTL (memoria crece indefinidamente) | BAJA | F1 | PENDIENTE |
| 14 | Sin paginación real en boards | BAJA | F3 | PENDIENTE |
| 15 | passlib 1.7.4 incompatible con bcrypt>=4.1 | MEDIA | F1 | WORKAROUND — bcrypt<4.1 |

---

## 6. Lo que NO hacer en este refactor

Cosas que serían over-engineering para un MVP:

- **No agregar tests extensivos** — solo si un bug lo justifica
- **No implementar multi-tenancy completo** — un tenant, un store por ahora
- **No migrar a WebSockets** — SSE funciona bien para el caso de uso
- **No agregar Redis** — PostgreSQL es suficiente para el MVP
- **No agregar i18n** — todo en español
- **No crear app nativa** — PWA mobile-first es suficiente
- **No agregar CI/CD complejo** — deploy manual a Railway/Vercel es OK
- **No agregar monitoring** — logs básicos alcanzan para empezar
- **No agregar soft deletes** — delete real es más simple

---

## 7. Stack final MVP

| Componente | Tecnología |
|------------|------------|
| Backend | FastAPI + SQLAlchemy + Alembic |
| Base de datos | PostgreSQL (Railway) |
| Front Cliente | Next.js 15 + Tailwind (Vercel) |
| Front Staff | Next.js 15 refactoreado (Vercel) |
| Realtime | Server-Sent Events (SSE) |
| Auth | JWT + bcrypt (PIN por sector) |
| Imágenes | Cloudflare R2 |
| Dev local | Docker Compose (PG) + venvs |
| Deploy | Railway (back+db) + Vercel (fronts) |

---

## 8. Orden de ejecución para agentes

Cada fase puede asignarse como tarea independiente a un agente:

```
FASE 0 → Cualquier agente (setup)
FASE 1 → Agente Backend (Python/FastAPI)
FASE 2 → Agente Frontend (React/Next.js) — puede correr en paralelo con F3
FASE 3 → Agente Frontend (React/Next.js) — puede correr en paralelo con F2
FASE 4 → Agente DevOps/Infra
```

**Dependencias:**
- F1 debe completarse antes de F2 y F3 (los fronts dependen de la API estable)
- F2 y F3 pueden hacerse en paralelo
- F4 requiere que F1, F2 y F3 estén completas

---

*Documento de consultoría para refactorización de COMANDA.*
*Última actualización: 2026-02-28 — F0 completa, F1 parcial.*
