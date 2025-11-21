## DeepAlphaResearch.ai — Architecture Overview

This document provides a high‑level view of the system architecture for technical readers. It focuses on the major components and how they interact, the storage layers, code organization, and how the system is composed and run with Docker and Docker Compose.

### System at a Glance

```mermaid
flowchart LR
  subgraph Client
    UI[Next.js Frontend]
  end

  subgraph Platform
    API[FastAPI Backend]
    TE[Trading Engine Service]
    R[(Redis)]
    PG[(PostgreSQL)]
    MINIO[(MinIO Object Store)]
  end

  UI <--> API
  API <--> PG
  API <--> MINIO
  API <--> R
  TE <--> PG
  TE <--> R
  TE <--> MINIO
```

---

## High‑Level Software Architecture

### Trading engine
The trading engine is a Python service that executes strategies, manages positions and orders, and produces trial‑level logs and events. It communicates with Redis for fast coordination, uses PostgreSQL for durable state, and interacts with MinIO to load strategies and persist trial logs. The engine exposes no public HTTP API; it is orchestrated by the backend and internal queues/state.

### Backend
The backend is a FastAPI application. It exposes REST endpoints to:
- manage strategies, experiments, and trials
- coordinate runs with the trading engine
- index and serve metadata from PostgreSQL
- store and retrieve artifacts (strategies, datasets, trial logs) from MinIO

It also parses trial‑level logs to reconstruct events and surface them to clients.

### Frontend
The frontend is a Next.js application. It calls the backend API to manage strategies/experiments, view trial runs, and inspect performance metrics. It does not connect directly to the trading engine or the databases.

Note: Details of engine internals, backend endpoint specifics, and frontend inner workings are intentionally not covered here.

---

## Storage Layers

### Database (PostgreSQL)
Primary system of record for metadata: strategies, experiments, trials, run states, and other relational data required by the backend and engine. The DB is provisioned as a Docker service and exposes port 5432 within the compose network.

### Object storage (MinIO)
S3‑compatible object store. Used to persist:
- strategy sources/bundles
- experiment datasets and artifacts
- trial‑level logs and outputs

The backend and trading engine access MinIO using shared bucket and directory conventions (e.g., `OBJECT_STORE_STRATEGIES_DIR`, `OBJECT_STORE_TRIAL_LOGS_DIR`).

### Logs (trial‑level)
The trading engine emits structured logs per trial. Logs are shipped to object storage so the backend can parse them to reconstruct events, statuses, and performance snapshots without tight coupling to the engine. Backend jobs periodically/optimistically parse new logs and update DB metadata.

---

## Code Organization

### Trading engine (`deepalpharesearch/`)
Contains the engine core (execution, risk, positions), components to manage trials and experiments, and utilities. It also includes an entrypoint for containerized execution and a `requirements.txt` for dependency isolation.

### Backend (`api/`)
FastAPI application with endpoints organized by domain: market data, strategies, experiments, and trials. Request/response models are colocated per domain for clarity.

### Frontend (`ui/`)
Next.js app with pages and components for managing strategies/experiments and visualizing trial outcomes.

### Shared code (`shared/`)
Reusable modules for logging, PostgreSQL access, Redis operations, MinIO access, and shared types. This code is baked into both the backend and engine images to avoid duplication.

---

## Docker and Docker Compose

### Services
- API (`api`): Built from `api/Dockerfile`. Runs the FastAPI app via Uvicorn on port 8000.
- Frontend (`ui`): Built from `ui/Dockerfile`. Serves the Next.js app on port 3000. Points to the API via `NEXT_PUBLIC_API_URL`.
- Trading engine (`trading_engine`): Built from `deepalpharesearch/Dockerfile`. Runs the engine via `entrypoint.sh` and has access to Redis, PostgreSQL, and MinIO.
- Redis (`redis`): In‑memory data store and coordination layer.
- PostgreSQL (`postgres`): Primary relational database with a named volume for durability.
- MinIO (`minio`): S3‑compatible object storage with a named volume and health checks.

### Networking and environment
All services share a Docker Compose network, enabling them to reference one another by service name (e.g., `postgres`, `redis`, `minio`, `api`). Environment variables are injected to:
- point services at `postgres`, `redis`, and `minio`
- configure authentication for MinIO
- configure object store bucket and directory layout

### Lifecycle and health checks
The API and engine depend on `postgres`, `redis`, and `minio` health, ensuring services come up in a safe order. Redis and MinIO have explicit health checks; PostgreSQL is checked with `pg_isready`.

### Images and build context
Each service has its own Dockerfile optimized for layer caching:
- Backend and engine copy `shared/` into the image to reuse infrastructure clients and types.
- The frontend uses a multi‑stage build (deps → builder → runner) and runs as a non‑root user.

---

## Operational Notes

- Secrets: Default credentials are development‑only. For production, supply secrets via a secure mechanism (e.g., Docker secrets or an external secret manager) and disable default admin users.
- Observability: Ensure container logs are shipped to your centralized log system. Trial‑level logs should continue to be written to object storage for backend parsing.
- Data durability: PostgreSQL and MinIO use named volumes. Back up volumes regularly and test restoration.

---

## Appendix: Key Env Vars (selected)

- `POSTGRES_*`: DB connectivity for API and engine
- `REDIS_HOST`, `REDIS_PORT`: Redis endpoint
- `MINIO_*`: MinIO credentials and endpoint
- `OBJECT_STORE_BUCKET_NAME`: shared bucket name
- `OBJECT_STORE_STRATEGIES_DIR`, `OBJECT_STORE_TRIAL_LOGS_DIR`: directory layout in bucket
