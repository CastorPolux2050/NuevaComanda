# COMANDA

Sistema de gestion de pedidos para restaurantes. Permite a clientes ordenar desde su celular y al staff gestionar pedidos en tiempo real.

## Levantar entorno de desarrollo

### 1. Base de datos (PostgreSQL via Docker)

```bash
docker compose up postgres
```

### 2. Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env        # editar variables si es necesario
uvicorn app.main:app --reload --port 8000
```

### 3. Frontends

```bash
# Desde la raiz del monorepo
npm install
npm run dev:client   # http://localhost:5173
npm run dev:staff    # http://localhost:5174
```

## Variables de entorno

- `backend/.env.example` — configuracion del backend (DB, JWT, Cloudflare R2)
- `.env.example` — configuracion de los frontends (URL del API)

## Estructura

```
NuevaComanda/
├── backend/          # FastAPI + SQLAlchemy
├── front-client/     # Next.js — app para clientes
├── front-staff/      # Next.js — app para staff
├── docs/             # Documentacion de referencia
└── docker-compose.yml
```
