<p align="center">
  <img src="resources/logo.svg" alt="DeepAlphaResearch.ai" width="140" />
</p>

<h1 align="center">DeepAlphaResearch.ai</h1>

<p align="center">
  A containerised platform for designing, backtesting, and analysing quantitative trading strategies — powered by AI.
</p>

---

DeepAlphaResearch.ai combines a Python trading engine, a FastAPI backend, a Next.js frontend, and an LLM-powered agent into a single Docker Compose stack. The agent service leverages large language models to generate and refine trading strategy code, while the engine backtests those strategies against historical market data across configurable trials. Results — including per-trial logs, performance metrics, and portfolio snapshots — are stored in PostgreSQL and MinIO, and surfaced through a web UI for inspection and comparison.

## Architecture at a Glance

| Service | Role |
|---|---|
| **Trading Engine** | Subscribes to Redis for backtest commands; executes strategy trials and persists results |
| **Backend API** (FastAPI) | REST API that orchestrates experiments, serves data to the UI, and delegates work via Redis |
| **Frontend** (Next.js) | Web interface for managing strategies, launching experiments, and inspecting outcomes |
| **Agent Service** (LangGraph) | LLM-based agent that generates and refines trading strategy code on demand |
| **PostgreSQL** | Primary data store for strategies, experiments, trials, market data, and agent sessions |
| **Redis** | Pub/sub message bus between the API and the trading engine |
| **MinIO** | S3-compatible object store for strategy source code, trial logs, and agent logs |

For a deeper dive, see the [Architecture Overview](docs/architecture/overview.md), [Trading Documentation](docs/trading/overview.md), and [Strategy Documentation](docs/strategy/overview.md).

## Getting Started

### Prerequisites

- [Docker](https://docs.docker.com/get-docker/) and [Docker Compose](https://docs.docker.com/compose/install/) (v2+)
- An **OpenAI API key** (required by the agent service)

### 1. Clone the Repository

```bash
git clone https://github.com/<your-org>/DeepAlphaResearch.ai.git
cd DeepAlphaResearch.ai
```

### 2. Configure Environment Variables

Create a `.env` file at the repository root with the following variables:

```dotenv
# PostgreSQL
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=deepalpharesearch

# MinIO
MINIO_ROOT_USER=minioadmin
MINIO_ROOT_PASSWORD=minioadmin

# OpenAI (required by the agent service)
OPENAI_API_KEY=sk-...
```

### 3. Start the Platform

```bash
docker compose up --build
```

This brings up all application and infrastructure services. Docker Compose health checks ensure the correct startup order — infrastructure services (PostgreSQL, Redis, MinIO) become healthy first, then the application services follow.

Once running, the services are available at:

| Service | URL |
|---|---|
| Frontend (UI) | [http://localhost:3000](http://localhost:3000) |
| Backend API | [http://localhost:8000](http://localhost:8000) |
| Agent Service | [http://localhost:8001](http://localhost:8001) |
| MinIO Console | [http://localhost:9001](http://localhost:9001) |

### 4. Stop the Platform

```bash
docker compose down
```

To also remove persisted data (database and object store volumes):

```bash
docker compose down -v
```

### Pre-Commit Hooks

The repository uses `pre-commit` hooks to enforce code quality (Black, Ruff, trailing whitespace, YAML validation). Install them with:

```bash
pre-commit install
```

## Project Structure

```
DeepAlphaResearch.ai/
├── agent/                  # LLM-powered agent service (LangGraph)
├── api/                    # FastAPI backend
├── client/python/          # Python client library
├── deepalpharesearch/      # Trading engine
├── docs/                   # Technical documentation
├── resources/              # Logo, example configs
├── shared/                 # Shared utilities (DB, object store, logging, Redis)
├── tests/                  # Unit and integration tests
├── ui/                     # Next.js frontend
├── docker-compose.yml      # Full platform definition
└── pyproject.toml          # Python tooling config (Black, Ruff, pytest)
```

## Disclaimer

> **This project is intended for research and testing purposes only.** It is not production-grade financial software and must not be used for real trading or investment decisions. Backtest results do not guarantee future performance and should not be relied upon as financial advice.
>
> **Security notice:** The agent service generates and executes AI-produced Python code as part of the strategy creation workflow. Running AI-generated code carries inherent security risks — it may behave unpredictably, or contain vulnerabilities. Always review generated strategies before use and run the platform in an isolated, sandboxed environment. Do not expose the platform to untrusted users or networks without appropriate safeguards.
