
# Technical Debt Remediation Plan

Audit covered all services: `engine/`, `api/`, `agent/`, `ui/`, `client/`, `shared/`, `tests/`, and infra. Overall: the codebase is well-organized at the folder level, but it carries **several latent correctness bugs in the engine**, **near-zero test coverage outside `engine/trading/`**, **3x-duplicated API contracts** (api / client / ui types), and **architectural shortcuts** (API calling itself over HTTP, in-memory session state, prompts excluded from git).

## Critical bugs found (fix before anything else — all simple)

These are not "debt", they are live defects:

- **Engine: `RiskManager.update_open_orders` references undefined `self.max_orders_age`** → `AttributeError` on any cycle reaching open-order guardrails ([engine/trading/risk_manager.py](engine/trading/risk_manager.py) ~L248).
- **Engine: transfer funding check passes `get_balance(exchange, asset)` but signature is `get_balance(asset, exchange)`** — wrong balance checked; tests mock the method so it's never caught ([engine/trading/trading_manager.py](engine/trading/trading_manager.py) ~L322).
- **Engine: SELL orders `KeyError` when no open position exists** (BUY path has the guard, SELL doesn't; TODO acknowledges it) ([engine/trading/portfolio.py](engine/trading/portfolio.py) ~L106).
- **Engine: timestamp unit mismatch** — `TradingOperation.creation_ts` uses seconds, cycles/candles use milliseconds, making age comparisons meaningless ([engine/trading/trading_operation.py](engine/trading/trading_operation.py)).
- **Agent: `agent/prompts/` is gitignored** by the broad `prompts/` rule — a clean clone cannot start the agent service ([.gitignore](.gitignore) L66).
- **Agent: `validate_context_node` doesn't gate the graph** — validation failure still proceeds to the LLM call and gets overwritten by a later SUCCESS ([agent/graph.py](agent/graph.py) ~L98, L406).
- **UI: duplicate `next.config.ts` (empty stub) vs `next.config.js` (`output: 'standalone'`)** — risk the Docker standalone build silently breaks; plus compose sets `NEXT_PUBLIC_API_URL=http://api:8000`, unresolvable from the browser ([docker-compose.yml](docker-compose.yml)).
- **Engine: `load_strategy_class` swallows non-`NoSuchKey` S3 errors** and implicitly returns `None` ([engine/data_handlers/strategy_data_handler.py](engine/data_handlers/strategy_data_handler.py) ~L192).

## Tier 1 — Simple (low-hanging fruit)

Dead code and hygiene:
- Delete dead code: investment-committee prompts ([agent/prompts/investment_committee.py](agent/prompts/investment_committee.py)), disabled Anthropic integration + `langchain-anthropic` dep, unused `get_supported_models()`, unused engine exceptions/enums (`DataDownloadFailedException`, `State`, `BacktestingCycleStopSignal`), duplicate `datetime_to_unix`/`datetime_to_int_timestamp` in [engine/utils.py](engine/utils.py), stub [api/trials/requests_models.py](api/trials/requests_models.py), dead UI code (`getTrials`, unused prop types), `client/python/prompt.txt`.
- Remove unused deps: `pandas`/`pyyaml` from [api/requirements.txt](api/requirements.txt), `asyncpg`/`sqlalchemy[asyncio]` from engine, `@visx/visx` + `date-fns` from [ui/package.json](ui/package.json).
- Repo hygiene: add `.pytest_cache/` to `.gitignore`, commit a `.env.example`, fix root `prompts/` vs `agent/prompts/` confusion, write a real [ui/README.md](ui/README.md).
- Remove "PolyStrat" branding leftovers and doc drift (`gpt-4o` references, wrong test commands in [docs/architecture/overview.md](docs/architecture/overview.md)).

Small correctness/consistency fixes:
- Fail fast on missing `AGENT_SERVICE_URL`; Redis config `os.getenv` without defaults → crash-prone `int(None)` ([shared/redis/config.py](shared/redis/config.py)).
- Off-by-one in trial loop `range(1, max_backtesting_cycles)`; malformed tuple `ValueError` in `Trial._validate_data`; `Rebalancer` implicit `None` return for unknown strategies; remove unused `global_take_profit`/`global_stop_loss`.
- API consistency pass: uniform empty-result semantics (404 vs `[]`), shared S3-error → 404 helper (repeated ~8x), shared row→Pydantic list helper (repeated 5x), `response_model` on POST endpoints, stop mapping `ProgrammingError` to 404.
- Robust LLM markdown-fence stripping ([agent/graph.py](agent/graph.py) ~L227); cache `load_codebase_context()`; include `previous_codes` in prompts (currently plumbed but unused); truncate metrics in prompts.
- UI quick wins: remove `console.log` interceptors in [ui/src/services/api.ts](ui/src/services/api.ts), fix `py-1.5.5` typo, per-row accept-button disable, fix sidebar blur-on-subpages, raise the 10s axios timeout for agent runs.
- Docker: parametrize postgres healthcheck user, add `restart:` policies, add a `/health` endpoint to the API.

## Tier 2 — Medium

- **Kill the API self-HTTP loop**: [api/agent/endpoints.py](api/agent/endpoints.py) and `api/agent/utils.py` call `http://localhost:8000/...` to reach their own process. Extract shared service functions and call them directly. Breaks under Docker topology changes and hides failures.
- **Single DB engine per process**: `get_database_engine()` creates a new engine per call; 6+ module-level engines in the API alone, plus one per engine data handler. Centralize via app lifespan / one shared engine in `shared/postgres`.
- **Service layer for `run_agent`**: ~140-line god handler doing session mgmt, trial lookups, a 300s blocking HTTP call, and DB writes — all in a sync route. Extract orchestration, make it async or background-task based.
- **Align agent validation with engine loading**: agent's AST check is far weaker than the engine's `exec` + `issubclass` loading; generated code can pass the agent and fail at trial runtime. Share one validation path; also implement or delete the engine's no-op `validate()`.
- **LLM resilience**: timeout + retry/backoff around `llm.invoke`; split the 427-line [agent/graph.py](agent/graph.py) into nodes/prompting/validation modules.
- **UI data-fetching fixes**: add `GET /api/trials/{trial_id}` and a strategy-by-name endpoint (trial detail currently fans out across *all* experiments; strategy detail fetches the whole list); batch trial performance metrics (N+1 per expanded row); proper `useMutation` + error surface for agent runs.
- **UI dedupe**: shared `formatDate`, icon components, error/loading card, list shell; extract the 427-line launch-experiment page into components/hooks.
- **CI pipeline**: add GitHub Actions for ruff + unit tests + docker build. There is currently zero CI.
- **Validation at the boundary**: move engine business-rule validation of experiment configs (trial count vs param grid, candle-interval rules) into the API request models so users get synchronous errors instead of async engine rejections; validate Redis command payloads in the engine entrypoints.
- **Exception-handling policy**: replace broad `except Exception` swallowing at engine command/message boundaries, agent nodes, and API handlers (which leak `str(e)` to clients) with a consistent policy.
- **Shared log-format contract**: engine writes logs via `LogKey`, API re-parses with ad-hoc regex ([api/parsing_utils/](api/parsing_utils/)), and the UI string-splits run logs client-side. One shared parser module + contract tests. Related: agent already returns structured `agent_run_metadata` that the API ignores in favor of re-parsing MinIO logs — pick one path.
- **Docker hardening**: non-root users in Python images, app-service healthchecks, stop the agent Dockerfile hand-copying individual engine files into `/app/codebase` (build a proper shared artifact).
- **Performance pass (engine)**: vectorize benchmark performance loop and `.apply()` timestamp conversion; drop per-batch `deepcopy` in `TradingManager`; index-based windowing instead of per-cycle full-DataFrame `mask()` copies.

## Tier 3 — Large (refactorings)

- **Single source of truth for API contracts.** Today the same shapes live in `api/*/models`, `client/python/axiomara_client/models/` (byte-for-byte copies), and `ui/src/types/api-types.ts` (already drifted: missing fields, phantom `num_iterations`). Generate the TS types and Python client from FastAPI's OpenAPI schema; delete the hand-written copies.
- **Test pyramid.** Only `engine/trading/` has unit tests; `api/`, `agent/`, `shared/`, `ui/`, `engine/components/`, and data handlers have none — and the existing tests mock the exact methods containing the bugs found above. Priorities: engine components (`Trial`, `Experiment`, handlers, `RiskManager.update_open_orders`), API parsers + session manager + agent endpoints, agent graph routing/validation loop, then UI smoke tests. Also fill the hollow integration expected-results (2 of 3 strategies assert nothing).
- **Session state architecture.** [api/agent/session_manager.py](api/agent/session_manager.py) is an unbounded in-memory singleton updated before the DB — breaks with >1 worker, restarts, or concurrent runs. Make the DB the sole source of truth.
- **Decouple the engine's Redis loop from execution.** A single-threaded `pubsub.get_message` loop runs experiments synchronously, blocking all other commands for the experiment's duration. Move to a worker/queue model (even just a thread/process pool with an ack contract).
- **Unify Python packaging.** Three drifting `requirements.txt` files + a separate `setup.py` for the client + a root `pyproject.toml` with only tooling config. Move to a uv/poetry workspace with a lockfile and `shared/` as an editable package; removes the agent-Dockerfile file-copy hack too.
- **Schema migrations.** Table creation is scattered across engine and agent startup with `checkfirst=True`, no FK constraints (the Pydantic→SQLAlchemy bridge ignores `foreign_key`), and JSON stored as raw strings. Introduce Alembic; move the `agent_sessions` DDL out of the agent service.
- **Strategy `exec()` sandboxing.** User/LLM-supplied code runs via `exec()` with full builtins in the engine — and the API has no auth on any endpoint. If this ever runs beyond localhost, both need addressing (auth middleware + subprocess/restricted execution). Defer if strictly single-user local.
- **Engine trading-model completeness** (only if multi-asset/multi-exchange is a real goal): non-portfolio-currency quotes, same pair on multiple exchanges (currently last-write-wins in `get_current_market_prices`), fee tables as config instead of hardcoded dicts with casing mismatches (`"OKX"`), and decide the fate of the skeletal `RunningMode.LIVE` path.

## Bad patterns / not-fit-for-purpose assessment

- **HTTP as an internal function call** (API → itself, API → agent with no resilience) — the worst structural pattern; the system behaves like microservices but with monolith assumptions.
- **Validation theater**: engine `validate()` is `pass`, agent context validation doesn't gate, API accepts configs the engine rejects later. Multiple layers each *look* validated; none is authoritative.
- **Mocked-away bugs**: unit tests mock the very methods (`_has_sufficient_funding`) containing argument-order bugs — coverage that creates false confidence.
- **Triple-maintained contracts** with already-observed drift — guaranteed to produce production mismatch bugs.
- **State in the wrong place**: in-memory sessions in a stateless API, schema DDL in the agent service, observability rebuilt by re-parsing logs the agent already returns structured.

## Documentation follow-up

Per your rule, each tier should end with a docs pass: `docs/architecture/overview.md` (test commands, unit-test infra claims), `docs/getting_started/overview.md` (model names, client usage), `docs/strategy/overview.md` (validation behavior), and `docs/openAPI/openapi.json` (replace manual artifact with generated one once codegen lands).

## Suggested execution order

1. Critical bug fixes + tests that prove them (small, immediate value)
2. Tier 1 sweep (1–2 sessions of mechanical cleanup)
3. CI pipeline (so everything after is gated)
4. Tier 2 items in order: self-HTTP removal → DB engine centralization → boundary validation → UI fetch fixes
5. Tier 3, starting with OpenAPI codegen and the test pyramid
