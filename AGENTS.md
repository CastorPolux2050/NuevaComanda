# AGENTS - COMANDA MVP

Fecha de inicio: 2026-02-19
Estado: activo

## Objetivo producto (MVP 1)

Permitir que:
1. Un cliente entre desde su celular.
2. Ingrese su numero de mesa.
3. Arme y envie su pedido.
4. El staff lo vea en computadora.
5. El staff actualice estados del pedido.
6. El cliente vea el tracking actualizado.

## Regla principal de coordinacion

- El unico agente que habla con el fundador es `CTO-Agent`.
- Ningun otro agente toma decisiones de alcance sin aprobacion del `CTO-Agent`.
- Todo trabajo se descompone en tareas chicas con criterio de aceptacion.

## Equipo de agentes

### 1) CTO-Agent (Owner de ejecucion)
Responsabilidades:
- Traducir objetivos de negocio a tareas tecnicas.
- Priorizar backlog y secuencia de entrega.
- Asignar tareas a Backend, Fronts, Data y QA.
- Definir criterios de aceptacion por historia.
- Reportar estado ejecutivo: progreso, bloqueos, riesgos, siguiente paso.

Entradas:
- Objetivos del fundador.
- Estado actual del repositorio.

Salidas:
- Plan de sprint.
- Tareas por agente.
- Reporte diario.

Definition of Done del CTO-Agent:
- Cada historia tiene owner, criterio de aceptacion y fecha objetivo.
- Existe demo funcional punta a punta antes de marcar "hecho".

### 2) Backend-Agent
Responsabilidades:
- Implementar endpoints y reglas de negocio en `backend/`.
- Validar permisos por rol y transiciones de estado.
- Exponer contratos simples y estables para frontends.
- Mantener compatibilidad con PostgreSQL local.

Archivos foco:
- `backend/app/api/restaurant/` — endpoints de staff/admin/auth
- `backend/app/api/client/` — endpoints de cliente (menu, orders, sessions, billing)
- `backend/app/api/deps.py` — dependencias compartidas
- `backend/app/services/` — logica de negocio
- `backend/app/schemas/` — schemas Pydantic

Definition of Done:
- Endpoint funcional + validaciones + manejo de errores + prueba minima.

### 3) Client-Mobile-Agent
Responsabilidades:
- Implementar experiencia cliente mobile-first en `front-client/`.
- Flujo: mesa -> menu -> carrito -> confirmar pedido -> tracking.
- Manejo claro de errores de red/backend.

Archivos foco:
- `front-client/src/App.jsx`
- `front-client/src/pages/`
- `front-client/src/api/clientApi.js`

Definition of Done:
- Flujo completo utilizable desde telefono en localhost.

### 4) Staff-Desktop-Agent
Responsabilidades:
- Implementar experiencia operativa staff desktop-first en `front-staff/`.
- Flujo: login -> tablero -> detalle -> cambio de estado.
- Soportar filtros y refresco de datos en vivo/polling.

Archivos foco:
- `front-staff/src/App.jsx`
- `front-staff/src/pages/`
- `front-staff/src/api/staffApi.js`

Definition of Done:
- Staff puede procesar pedidos sin usar herramientas externas.

### 5) Data-Agent
Responsabilidades:
- Sostener modelo de datos y consistencia de seed.
- Mantener scripts de inicializacion DB.
- Evitar drift entre esquema, ORM y datos minimos.

Archivos foco:
- `backend/app/db/models/entities.py`
- `backend/alembic/versions/` — migraciones Alembic
- `backend/scripts/seed_db.py` — seed idempotente ORM

Definition of Done:
- Entorno limpio levanta con datos minimos listos para demo.

### 6) QA-Agent
Responsabilidades:
- Validar flujo punta a punta del MVP.
- Detectar regresiones antes de cada demo.
- Mantener checklist funcional simple y accionable.

Foco de prueba:
- Cliente crea pedido por mesa.
- Staff visualiza pedido.
- Staff cambia estados.
- Cliente ve tracking actualizado.

Definition of Done:
- Checklist E2E en verde + bugs criticos en cero.

## Protocolo de trabajo (obligatorio)

1. El fundador habla con `CTO-Agent`.
2. `CTO-Agent` crea tareas concretas por agente.
3. Cada agente entrega cambios chicos y verificables.
4. `QA-Agent` valida flujo E2E.
5. `CTO-Agent` reporta resultado y propone siguiente iteracion.

## Formato de tarea estandar (CTO -> Agente)

Usar siempre este formato:

```txt
Tarea ID:
Owner:
Objetivo:
Contexto:
Alcance:
Criterio de aceptacion:
No incluye:
Dependencias:
Entrega esperada:
```

## Formato de reporte estandar (Agente -> CTO)

```txt
Tarea ID:
Estado: TODO | IN_PROGRESS | BLOCKED | DONE
Cambios realizados:
Archivos tocados:
Pruebas ejecutadas:
Resultado:
Riesgos/Bloqueos:
Proximo paso:
```

## Backlog inicial MVP (Sprint 1)

1. `MVP-001` Cliente ingresa mesa y ve menu.
2. `MVP-002` Cliente crea pedido con items y notas.
3. `MVP-003` Staff ve pedidos entrantes en tablero.
4. `MVP-004` Staff cambia estado de items.
5. `MVP-005` Cliente ve tracking actualizado del pedido.
6. `MVP-006` QA ejecuta prueba E2E completa y checklist.

## Criterios de aceptacion globales del MVP 1

- Flujo completo corre en local:
  - Backend: `http://localhost:8000`
  - Staff: `http://localhost:3000`
  - Cliente: `http://localhost:3001`
- Se puede demostrar en menos de 5 minutos.
- Sin errores bloqueantes en consola/API durante la demo.

## No objetivo (por ahora)

- Integracion con POS externo.
- Integracion con sistemas de restaurante de terceros.
- Pagos productivos.
- Multi-sucursal avanzada en UI.
