# FinAgents – Plataforma Multiagente para Análisis Financiero

Plataforma de microservicios en Python que orquesta agentes de IA generativa para análisis de riesgo financiero, detección de anomalías y generación de informes ejecutivos.

```
┌─────────────────────────────────────────────────────────────┐
│                        API Gateway :8000                     │
│          (auth · rate-limit · reverse-proxy · logging)       │
└──────┬──────────┬──────────┬──────────┬──────────┬──────────┘
       │          │          │          │          │
  :8001│     :8002│     :8003│     :8004│     :8005│
┌──────┴──┐ ┌────┴────┐ ┌───┴─────┐ ┌─┴───────┐ ┌┴─────────┐
│ service │ │ service │ │ service │ │ service │ │ service  │
│  -auth  │ │-transac │ │  -risk  │ │ -llm-   │ │-reporting│
│         │ │ -tions  │ │ -engine │ │ agents  │ │          │
└────┬────┘ └────┬────┘ └────┬────┘ └────┬────┘ └────┬─────┘
     │           │           │           │            │
     └───────────┴───────────┴─────────  │  ──────────┘
                                         │
                              ┌──────────┴──────────┐
                              │   LangGraph Graph    │
                              │  DataCollector  →    │
                              │  RiskAnalyst    →    │
                              │  ExecutiveWriter     │
                              └──────────────────────┘
                                         │
                              ┌──────────┴──────────┐
                              │    MCP Server /mcp   │
                              │  (Model Context      │
                              │   Protocol tools)    │
                              └──────────────────────┘
     ┌───────────────────────────────────────────────┐
     │              PostgreSQL :5432                  │
     └───────────────────────────────────────────────┘
```

## Servicios

| Servicio | Puerto | Responsabilidad |
|---|---|---|
| `api-gateway` | 8000 | Punto de entrada. Auth, rate-limiting, proxy |
| `service-auth` | 8001 | Registro, login, JWT, refresh tokens |
| `service-transactions` | 8002 | CRUD de cuentas y transacciones |
| `service-risk-engine` | 8003 | Análisis de riesgo (Strategy pattern) |
| `service-llm-agents` | 8004 | Agentes LangGraph + servidor MCP |
| `service-reporting` | 8005 | Generación y almacenamiento de informes |
| `dashboard` | 8501 | Dashboard Streamlit (UI multi-página) |

## Tecnologías

- **Python 3.12** + **FastAPI** – Backend de cada microservicio
- **SQLAlchemy async** + **asyncpg** + **PostgreSQL** – Persistencia
- **LangChain** + **LangGraph** – Orquestación multiagente
- **MCP (Model Context Protocol)** – Exposición de herramientas a clientes LLM externos
- **Ollama** (o OpenAI) – Backend LLM local o en la nube
- **Docker + docker-compose** – Contenedores y orquestación local

## Arquitectura y Patrones de Diseño

### SOLID aplicado

| Principio | Dónde |
|---|---|
| **S** – Single Responsibility | Un router por dominio, un repositorio por entidad |
| **O** – Open/Closed | `RiskScoringStrategy` ABC → nuevas estrategias sin modificar código existente |
| **L** – Liskov Substitution | `OllamaBackend` y `OpenAIBackend` intercambiables vía `LLMBackend` |
| **I** – Interface Segregation | `BaseServiceClient` mínimo; clientes tipados para cada servicio |
| **D** – Dependency Inversion | FastAPI `Depends()` inyecta DB, servicios y LLM en todos los handlers |

### Patrones de Diseño

- **Strategy** – `RiskScoringStrategy` (velocity, amount, pattern)
- **Factory** – `LLMProviderFactory.create()` → Ollama o OpenAI según config
- **Facade** – `TransactionsServiceClient`, `RiskServiceClient` ocultan HTTP
- **Builder** – construcción de informes markdown por partes en `ReportService`
- **Repository** – capa de acceso a datos separada de la lógica de negocio

### Flujo LangGraph (service-llm-agents)

```
Input: user_message
   │
   ▼
[DataCollector] ──→ llama a service-transactions, obtiene transacciones
   │
   ▼
[RiskAnalyst] ──→ llama a service-risk-engine, genera análisis técnico con LLM
   │
   ▼
[ExecutiveWriter] ──→ transforma análisis técnico en resumen ejecutivo con LLM
   │
   ▼
Output: final_response (markdown con resumen ejecutivo + detalles técnicos)
```

### MCP Server

El `service-llm-agents` expone un servidor MCP en `/mcp` con las siguientes herramientas:

| Herramienta MCP | Descripción |
|---|---|
| `get_transactions` | Obtiene transacciones de una cuenta |
| `get_risk_summary` | Obtiene el score de riesgo de una entidad |
| `create_report` | Crea un informe financiero |
| `analyze_risk` | Ejecuta análisis de riesgo en tiempo real |

Cualquier cliente compatible con MCP (Claude Desktop, etc.) puede conectarse a `http://localhost:8004/mcp`.

## Inicio Rápido

### Requisitos

- Docker y docker-compose
- (Opcional) Ollama instalado localmente para LLM local

### 1. Clonar con submodules

```bash
git clone --recurse-submodules https://github.com/luisforni/fin-agents.git
cd fin-agents
```

### 2. Configurar entorno

```bash
make init-env      # copia .env.example → .env
# edita .env si quieres cambiar LLM_BACKEND=openai y añadir OPENAI_API_KEY
```

### 3. Arrancar todos los servicios

```bash
make up            # sin Ollama
make up-ollama     # con Ollama (descarga modelo automáticamente)
```

### 4. Verificar que todo funciona

```bash
make health
# → cada servicio responde {"status": "ok", ...}
```

### 5. Explorar la API

| URL | Descripción |
|---|---|
| http://localhost:9006 | **Dashboard** – Streamlit UI |
| http://localhost:9000/docs | API Gateway – Swagger UI |
| http://localhost:9001/docs | Auth Service – Swagger |
| http://localhost:9002/docs | Transactions – Swagger |
| http://localhost:9003/docs | Risk Engine – Swagger |
| http://localhost:9004/docs | LLM Agents – Swagger |
| http://localhost:9005/docs | Reporting – Swagger |
| http://localhost:9050 | pgAdmin (admin@example.com / admin) |

### Ejemplo de flujo completo

```bash
# 1. Registrar usuario
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email": "analyst@finagents.local", "password": "secret123", "full_name": "Ana Analyst"}'

# 2. Login
TOKEN=$(curl -s -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "analyst@finagents.local", "password": "secret123"}' | jq -r .access_token)

# 3. Crear cuenta
curl -X POST http://localhost:8000/accounts \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"user_id": "<user_id>", "account_type": "checking", "currency": "EUR"}'

# 4. Ejecutar análisis con agente IA
curl -X POST http://localhost:8000/agents/runs \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"session_id": "<session_id>", "user_message": "¿Cuál es el riesgo de esta cuenta este mes?"}'
```

## Desarrollo

```bash
make build         # reconstruir imágenes
make logs          # ver logs en tiempo real
make migrate       # ejecutar migraciones Alembic
make test          # ejecutar tests en todos los servicios
make lint          # ruff + mypy
make fmt           # formatear con ruff
make down          # parar contenedores
make clean         # parar + borrar volúmenes
```

## Estructura del Monorepo

```
fin-agents/
├── docker-compose.yml       # orquestación completa
├── Makefile                 # comandos de desarrollo
├── .env.example             # plantilla de variables de entorno
├── libs/
│   └── fin_shared/          # librería compartida entre servicios
│       ├── schemas/         # Pydantic schemas comunes
│       ├── clients/         # clientes HTTP tipados (Facade)
│       └── middleware/      # CorrelationIdMiddleware
├── api-gateway/             # [submodule] proxy + auth
├── service-auth/            # [submodule] JWT auth
├── service-transactions/    # [submodule] cuentas y transacciones
├── service-risk-engine/     # [submodule] motor de riesgo
├── service-llm-agents/      # [submodule] LangGraph + MCP
├── service-reporting/       # [submodule] informes
└── dashboard/               # [submodule] Streamlit UI
```

## Roadmap

- [x] **Fase 1** – Esqueleto técnico (todos los servicios con /health)
- [x] **Fase 2** – Dominio financiero (modelos, repositorios, servicios)
- [x] **Fase 3** – Multiagente LangGraph (DataCollector → RiskAnalyst → ExecutiveWriter)
- [x] **Fase 4** – MCP Server con herramientas financieras
- [x] **Fase 5** – Dashboard Streamlit (login, transacciones, riesgo, agente IA, informes)
- [ ] **Fase 6** – Hardening: logging JSON estructurado, retries, circuit breakers
- [ ] **Fase 6** – Observabilidad: Prometheus + Grafana
- [ ] **Fase 7** – Kubernetes local con k3d/minikube

## Decisiones Técnicas

**¿Por qué microservicios?** Cada servicio tiene una responsabilidad clara, se puede escalar, desplegar y testear de forma independiente. Refleja entornos financieros reales donde distintos equipos gestionan distintos dominios.

**¿Por qué LangGraph sobre LangChain básico?** LangGraph permite definir flujos de agentes con estado compartido y edges condicionales. Ideal para flujos multi-paso donde el resultado de un agente alimenta al siguiente.

**¿Por qué MCP?** Model Context Protocol es el estándar emergente para exponer herramientas a LLMs de forma agnóstica al proveedor. Implementarlo permite que Claude Desktop, Continue.dev u otros clientes usen las herramientas financieras directamente.

**¿Por qué Ollama?** Permite correr LLMs (Llama 3, Mistral, etc.) en local sin coste, sin enviar datos financieros a terceros. OpenAI se soporta como alternativa vía la misma interfaz.
