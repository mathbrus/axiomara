#!/bin/bash

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"

echo -e "${YELLOW}Building docker-compose services...${NC}"
cd "$PROJECT_ROOT"
docker-compose build

echo -e "${YELLOW}Starting docker-compose services...${NC}"
cd "$PROJECT_ROOT"
docker-compose up -d postgres redis minio api trading_engine

echo -e "${YELLOW}Waiting for services to be ready...${NC}"
# Wait for postgres
until docker-compose exec -T postgres pg_isready -U postgres > /dev/null 2>&1; do
    echo "Waiting for postgres..."
    sleep 2
done

# Wait for redis
until docker-compose exec -T redis redis-cli ping > /dev/null 2>&1; do
    echo "Waiting for redis..."
    sleep 2
done

# Wait for API to be ready (check if it responds)
echo "Waiting for API to be ready..."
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

echo -e "${YELLOW}Running integration tests...${NC}"
cd "$PROJECT_ROOT"
pytest tests/integration/ -v "$@"
TEST_EXIT_CODE=$?

if [ $TEST_EXIT_CODE -eq 0 ]; then
    echo -e "${GREEN}Tests passed!${NC}"
else
    echo -e "${RED}Tests failed with exit code: $TEST_EXIT_CODE${NC}"
fi

echo -e "${YELLOW}Stopping docker-compose services and removing volumes...${NC}"
cd "$PROJECT_ROOT"
docker-compose down -v

if [ $TEST_EXIT_CODE -eq 0 ]; then
    echo -e "${GREEN}All done!${NC}"
    exit 0
else
    echo -e "${RED}Tests failed.${NC}"
    exit $TEST_EXIT_CODE
fi
