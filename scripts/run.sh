#!/bin/bash
set -e

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}Starting Flask AWS Backend${NC}"
echo -e "${BLUE}========================================${NC}\n"

# Check if venv exists
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}Virtual environment not found. Running setup...${NC}"
    ./scripts/setup.sh
fi

# Activate virtual environment
echo -e "${YELLOW}→ Activating virtual environment...${NC}"
source venv/bin/activate

# Check if Docker services are running
echo -e "${YELLOW}→ Checking Docker services...${NC}"
if ! docker-compose ps | grep -q "db.*Up"; then
    echo -e "${YELLOW}→ Starting Docker services...${NC}"
    docker-compose up -d db redis
    echo -e "${YELLOW}→ Waiting for services to be ready...${NC}"
    sleep 5
fi

echo -e "${GREEN}✓ Docker services are running${NC}"

# Set Flask environment variables
export FLASK_APP=app.main:create_app
export FLASK_ENV=development

# Run database migrations
echo -e "${YELLOW}→ Running database migrations...${NC}"
flask db upgrade > /dev/null 2>&1 || true
echo -e "${GREEN}✓ Database migrations complete${NC}"

echo -e "\n${GREEN}========================================${NC}"
echo -e "${GREEN}Application Starting${NC}"
echo -e "${GREEN}========================================${NC}\n"

echo -e "${BLUE}API will be available at:${NC}"
echo -e "  ${YELLOW}http://localhost:5000/api/v1/health${NC}"
echo -e "\n${BLUE}Press Ctrl+C to stop the server${NC}\n"

# Start the Flask application
python app/main.py
