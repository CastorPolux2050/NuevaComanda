# COMANDA

Sistema de gestion de pedidos para restaurantes. Permite a clientes ordenar desde su celular y al staff gestionar pedidos en tiempo real.

## Stack

- **Backend**: FastAPI + SQLAlchemy + Alembic + Pydantic
- **DB**: PostgreSQL 16
- **Frontends**: Next.js (client mobile-first, staff desktop-first)
- **Realtime**: Server-Sent Events (SSE)

## Levantar entorno de desarrollo

### 1. Base de datos (PostgreSQL)

**Opcion A — Docker:**
```bash
docker compose up -d postgres
```

**Opcion B — PostgreSQL local:**
```sql
CREATE USER comanda WITH PASSWORD 'comanda';
CREATE DATABASE comanda_dev OWNER comanda;
```

### 2. Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Aplicar schema
alembic upgrade head

# Seed (idempotente, se puede correr multiples veces)
python -m scripts.seed_db

# Arrancar
uvicorn app.main:app --reload --port 8000
```

**Swagger UI**: http://localhost:8000/docs

### 3. Frontends

```bash
cd front-staff
npm install && npm run dev          # http://localhost:3000

cd front-client
npm install && npm run dev -- -p 3001  # http://localhost:3001
```

## Verificacion rapida

```bash
# Health check
curl http://localhost:8000/health

# Login (usuarios seed: admin, cocina1, bar1, mozo1 — PIN: 1234)
curl -X POST http://localhost:8000/auth/sector-login \
  -H "Content-Type: application/json" \
  -d '{"store_id":1,"username":"admin","pin":"1234"}'
```

## Estructura

```
NuevaComanda/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── restaurant/   # auth, admin, staff, events
│   │   │   └── client/       # menu, orders, table_sessions, billing, events
│   │   ├── core/             # config (pydantic-settings), security (JWT + bcrypt)
│   │   ├── db/               # base, session, models (24 modelos ORM)
│   │   ├── schemas/          # Pydantic request/response
│   │   └── services/         # logica de negocio
│   ├── alembic/              # migraciones de schema
│   ├── scripts/              # seed_db.py
│   └── requirements.txt
├── front-client/             # Next.js — app para clientes (mobile-first)
├── front-staff/              # Next.js — app para staff (desktop-first)
├── docs/                     # documentacion de referencia
└── docker-compose.yml
```

## Variables de entorno

El backend usa `pydantic-settings` y lee de variables de entorno o archivo `.env` en `backend/`.

| Variable | Default | Descripcion |
|----------|---------|-------------|
| `DATABASE_URL` | `postgresql://comanda:comanda@localhost:5432/comanda_dev` | URL de conexion a PostgreSQL |
| `JWT_SECRET_KEY` | `change-me-in-production` | Clave para firmar JWT |
| `ENVIRONMENT` | `dev` | Entorno de ejecucion |
| `CORS_ALLOW_ORIGINS` | `http://localhost:5173,...` | Origins permitidos (comma-separated) |
| `CLOUDFLARE_ACCOUNT_ID` | — | Para upload de imagenes a R2 |
| `CLOUDFLARE_R2_BUCKET` | — | Bucket de R2 |
| `CLOUDFLARE_API_TOKEN` | — | Token de API Cloudflare |

## API (31 endpoints)

La documentacion completa esta en Swagger: http://localhost:8000/docs

| Tag | Endpoints | Descripcion |
|-----|-----------|-------------|
| auth | 1 | Login de staff por PIN + JWT |
| admin | 9 | Gestion de menu, productos, imagenes, ordenes |
| staff | 5 | Tablero de items por sector, cambio de estado, cierre de mesa |
| menu | 1 | Menu publico para clientes |
| orders | 2 | Creacion y consulta de ordenes |
| table-session | 5 | Sesiones de mesa, join, feedback |
| billing | 4 | Division de cuenta y pagos |
| events | 6 | Streams SSE en tiempo real |

## Datos de seed

| Dato | Cantidad |
|------|----------|
| Tenant | 1 (Demo) |
| Store | 1 (Sucursal Centro) |
| Mesas | 20 (codigos 1-20) |
| Staff | 4 (admin, cocina1, bar1, mozo1 — PIN: 1234) |
| Categorias | 9 |
| Productos | 10 |
| Variantes | 4 |
