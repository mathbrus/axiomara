# Changelog

## [Unreleased]
### Fixed
- `RiskManager`: defined the missing `max_orders_age` attribute (new optional strategy parameter, in milliseconds); age-based order cancellation is disabled when unset
- `TradingManager`: transfer funding checks now query the correct balance (`get_balance` arguments were swapped)
- `Portfolio`: SELL orders without an existing open position now raise a clear `TradingOperationError` instead of crashing
- `TradingOperation`: default creation/termination timestamps are now in milliseconds, consistent with market data and cycle timestamps
- Engine: non-`NoSuchKey` object-store errors during strategy loading are no longer silently swallowed
- Agent: context validation now stops the run before any LLM call when the input combination is invalid
- Agent: `agent/prompts/` is no longer excluded from version control (the `.gitignore` rule only targets the repo-root `prompts/` directory)
- UI: removed the conflicting `next.config.ts` stub that could break the standalone Docker build
- Docker Compose: `NEXT_PUBLIC_API_URL` now points to a browser-reachable URL

## [0.1.0-rc3] - 2026-03-10
### Renamings
- Changed name of engine directory
- Renamed project to Axiomara

## [0.1.0-rc2] - 2026-02-21
### Fixed
- Fixed OpenAPI schema generation error caused by non-serializable SQLAlchemyConfig in json_schema_extra
- Added openapi.json to /docs

## [0.1.0-rc1] - 2026-02-21
### Added
- Complete working engine
- UI
- Basic coding agent
