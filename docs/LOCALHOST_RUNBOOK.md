# COMANDA - Runbook Localhost (Windows)

Este flujo levanta:
- PostgreSQL: `localhost:5432`
- Backend: `http://localhost:8000`
- Front staff: `http://localhost:3000`
- Front cliente: `http://localhost:3001`

## Prerequisitos

- Python 3.11 o 3.12 con `pip` (`python -m pip --version`)
- Node.js 18+ con `npm`
- PostgreSQL 16 (via Docker o instalacion local)

## 1) Base de datos

**Con Docker:**
```powershell
cd C:\Users\santi\Desktop\Comanda\NuevaComanda
docker compose up -d postgres
```

**Sin Docker (PostgreSQL local):**
```sql
-- Desde psql o pgAdmin
CREATE USER comanda WITH PASSWORD 'comanda';
CREATE DATABASE comanda_dev OWNER comanda;
```

## 2) Backend

```powershell
cd C:\Users\santi\Desktop\Comanda\NuevaComanda\backend

# Primera vez: crear venv e instalar
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

# Aplicar schema (Alembic)
alembic upgrade head

# Seed (idempotente)
python -m scripts.seed_db

# Arrancar
uvicorn app.main:app --reload --port 8000
```

## 3) Front Staff

```powershell
cd C:\Users\santi\Desktop\Comanda\NuevaComanda\front-staff
npm install
npm run dev
# -> http://localhost:3000
```

## 4) Front Cliente

```powershell
cd C:\Users\santi\Desktop\Comanda\NuevaComanda\front-client
npm install
npm run dev -- -p 3001
# -> http://localhost:3001
```

## 5) Verificaciones rapidas

- Health backend: http://localhost:8000/health
- Swagger UI: http://localhost:8000/docs
- Front staff: http://localhost:3000
- Front cliente: http://localhost:3001

## 6) Login staff para probar

Usuarios seed (`store_id=1`, PIN `1234`):

| Username | Sector |
|----------|--------|
| `admin` | ADMIN |
| `cocina1` | KITCHEN |
| `bar1` | BAR |
| `mozo1` | WAITER |

## 7) Test manual del flujo MVP

1. Abrir staff (`:3000`) y logear como `admin`.
2. Abrir cliente (`:3001`) y verificar que cargue menu.
3. Crear pedido desde cliente o via API:
   ```bash
   curl -X POST http://localhost:8000/orders \
     -H "Content-Type: application/json" \
     -d '{"tenant_id":1,"store_id":1,"table_code":"1","guest_count":2,"items":[{"product_id":1,"qty":2}]}'
   ```
4. En staff, ver pedido y mover estados por sector:
   `RECEIVED -> IN_PROGRESS -> DONE -> DELIVERED`
5. En cliente, ver tracking actualizado via SSE.

## 8) Problemas conocidos

- **passlib + bcrypt**: Si da error de bcrypt, instalar `pip install "bcrypt<4.1"`.
- **PowerShell policy**: Si `npm` falla, usar `npm.cmd` o `Set-ExecutionPolicy RemoteSigned -Scope CurrentUser`.
- **Python de Microsoft Store**: No funciona bien. Usar Python instalado desde python.org.
- **Puertos ocupados**: Si 8000 o 3000 estan en uso, cambiar con `--port XXXX`.
