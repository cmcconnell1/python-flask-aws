#!/bin/bash

# Colors for output
YELLOW='\033[1;33m'
GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m'

echo -e "${YELLOW}Cleaning project...${NC}\n"

# Stop Docker containers
echo -e "${YELLOW}→ Stopping Docker containers...${NC}"
docker-compose down -v 2>/dev/null || true
echo -e "${GREEN}✓ Docker containers stopped${NC}"

# Remove Python cache
echo -e "${YELLOW}→ Removing Python cache files...${NC}"
find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
find . -type f -name "*.pyc" -delete 2>/dev/null || true
find . -type f -name "*.pyo" -delete 2>/dev/null || true
find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
echo -e "${GREEN}✓ Python cache removed${NC}"

# Remove test artifacts
echo -e "${YELLOW}→ Removing test artifacts...${NC}"
rm -rf .pytest_cache 2>/dev/null || true
rm -rf htmlcov 2>/dev/null || true
rm -f .coverage 2>/dev/null || true
echo -e "${GREEN}✓ Test artifacts removed${NC}"

# Remove logs
echo -e "${YELLOW}→ Removing logs...${NC}"
rm -rf logs/*.log 2>/dev/null || true
echo -e "${GREEN}✓ Logs removed${NC}"

# Optional: Remove virtual environment
read -p "Do you want to remove the virtual environment? (y/N): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo -e "${YELLOW}→ Removing virtual environment...${NC}"
    rm -rf venv 2>/dev/null || true
    echo -e "${GREEN}✓ Virtual environment removed${NC}"
fi

# Optional: Remove .env file
read -p "Do you want to remove the .env file? (y/N): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo -e "${YELLOW}→ Removing .env file...${NC}"
    rm -f .env 2>/dev/null || true
    echo -e "${GREEN}✓ .env file removed${NC}"
fi

echo -e "\n${GREEN}========================================${NC}"
echo -e "${GREEN}Cleanup complete!${NC}"
echo -e "${GREEN}========================================${NC}\n"

echo -e "${YELLOW}To start fresh, run:${NC}"
echo -e "  ${GREEN}./scripts/setup.sh${NC}"
echo ""
