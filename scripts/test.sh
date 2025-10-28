#!/bin/bash
set -e

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}Running Tests${NC}"
echo -e "${BLUE}========================================${NC}\n"

# Activate virtual environment
if [ -d "venv" ]; then
    source venv/bin/activate
else
    echo -e "${YELLOW}Virtual environment not found. Please run setup.sh first.${NC}"
    exit 1
fi

# Check if Docker services are running
echo -e "${YELLOW}→ Checking Docker services...${NC}"
if ! docker-compose ps | grep -q "db.*Up"; then
    echo -e "${YELLOW}→ Starting Docker services for testing...${NC}"
    docker-compose up -d db redis
    sleep 5
fi

# Set test environment variables
export FLASK_ENV=testing
export DATABASE_URL=postgresql://postgres:postgres@localhost:5432/flask_aws_test_db
export REDIS_URL=redis://localhost:6379/0
export SECRET_KEY=test-secret-key
export JWT_SECRET_KEY=test-jwt-secret-key

# Create test database if it doesn't exist
echo -e "${YELLOW}→ Setting up test database...${NC}"
docker-compose exec -T db psql -U postgres -c "CREATE DATABASE flask_aws_test_db;" 2>/dev/null || true

# Run tests
echo -e "${YELLOW}→ Running tests with coverage...${NC}\n"
pytest --cov=app --cov-report=term --cov-report=html tests/ -v

echo -e "\n${GREEN}========================================${NC}"
echo -e "${GREEN}Tests Complete${NC}"
echo -e "${GREEN}========================================${NC}\n"

echo -e "${BLUE}Coverage report generated at:${NC}"
echo -e "  ${YELLOW}htmlcov/index.html${NC}"
echo -e "\n${BLUE}To view the coverage report:${NC}"
echo -e "  ${YELLOW}open htmlcov/index.html${NC}  (macOS)"
echo -e "  ${YELLOW}xdg-open htmlcov/index.html${NC}  (Linux)"
echo ""
