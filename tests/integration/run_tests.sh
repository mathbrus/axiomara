#!/bin/bash

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"

# Track whether services were started (for cleanup)
SERVICES_STARTED=false
TEST_EXIT_CODE=0

# Cleanup function - always runs on exit
cleanup() {
    local exit_code=$?
    if [ "$SERVICES_STARTED" = true ]; then
        echo -e "${YELLOW}Stopping docker compose services and removing volumes...${NC}"
        cd "$PROJECT_ROOT"
        # Disable set -e temporarily to ensure cleanup always completes
        set +e
        docker compose down -v
        set -e
    fi
    # Exit with the original exit code (or test exit code)
    exit ${TEST_EXIT_CODE:-$exit_code}
}

# Register cleanup function to run on any exit
trap cleanup EXIT

# Parse script arguments (separate from pytest arguments)
BUILD_FLAGS=""
PYTEST_ARGS=()
PRINT_LOGS=false

for arg in "$@"; do
    case $arg in
        --no-cache)
            BUILD_FLAGS="--no-cache"
            echo -e "${YELLOW}Building without cache (--no-cache flag detected)...${NC}"
            ;;
        --print-logs)
            PRINT_LOGS=true
            echo -e "${YELLOW}Print logs flag enabled - experiment logs will be printed after completion${NC}"
            ;;
        *)
            PYTEST_ARGS+=("$arg")
            ;;
    esac
done

echo -e "${YELLOW}Building docker compose services...${NC}"
cd "$PROJECT_ROOT"
docker compose build $BUILD_FLAGS api trading_engine
echo -e "${YELLOW}Building test_integration service...${NC}"
docker compose --profile test_integration build $BUILD_FLAGS test_integration

echo -e "${YELLOW}Starting docker compose services and waiting for health checks...${NC}"
cd "$PROJECT_ROOT"
# Use --wait to automatically wait for health checks to pass
docker compose up -d --wait postgres redis minio api trading_engine
SERVICES_STARTED=true

# Note: --wait handles health check waiting for postgres, redis, and minio
# For API readiness, we still need a brief check since it doesn't have a healthcheck
# but depends_on with service_started ensures it's at least started
echo -e "${YELLOW}Verifying API is responding...${NC}"
for i in {1..30}; do
    if curl -s http://localhost:8000/api/experiments/ > /dev/null 2>&1; then
        break
    fi
    if [ $i -eq 30 ]; then
        echo -e "${RED}API did not become ready in time${NC}"
        exit 1
    fi
    sleep 2
done

echo -e "${GREEN}Services are ready!${NC}"

echo -e "${YELLOW}Running integration tests in container...${NC}"
cd "$PROJECT_ROOT"
# Temporarily disable set -e to capture test exit code without exiting
set +e
if [ "$PRINT_LOGS" = true ]; then
    docker compose --profile test_integration run --rm -e PRINT_EXPERIMENT_LOGS=true test_integration pytest tests/integration/ -v "${PYTEST_ARGS[@]}"
else
    docker compose --profile test_integration run --rm test_integration pytest tests/integration/ -v "${PYTEST_ARGS[@]}"
fi
TEST_EXIT_CODE=$?
set -e

if [ $TEST_EXIT_CODE -eq 0 ]; then
    echo -e "${GREEN}Tests passed!${NC}"
else
    echo -e "${RED}Tests failed with exit code: $TEST_EXIT_CODE${NC}"
fi

# Cleanup will run automatically via trap, but we can exit explicitly here
# The trap will handle the cleanup and exit with the correct code
exit $TEST_EXIT_CODE
