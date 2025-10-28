#!/bin/bash

# Development helper script
# Provides common development commands

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

show_help() {
    echo -e "${BLUE}Development Helper Commands${NC}\n"
    echo "Usage: ./scripts/dev.sh [command]"
    echo ""
    echo "Commands:"
    echo "  db-shell       Open PostgreSQL shell"
    echo "  redis-shell    Open Redis CLI"
    echo "  logs           View application logs"
    echo "  logs-db        View database logs"
    echo "  logs-redis     View Redis logs"
    echo "  restart-db     Restart database"
    echo "  restart-redis  Restart Redis"
    echo "  restart-all    Restart all services"
    echo "  seed           Seed database with sample data"
    echo "  migrate        Create a new migration"
    echo "  upgrade        Apply database migrations"
    echo "  downgrade      Rollback last migration"
    echo "  shell          Open Python shell with app context"
    echo "  format         Format code with Black"
    echo "  lint           Run linting checks"
    echo "  test           Run tests"
    echo "  clean          Clean project files"
    echo "  status         Show status of all services"
    echo ""
}

check_docker() {
    if ! docker-compose ps | grep -q "Up"; then
        echo -e "${YELLOW}Starting Docker services...${NC}"
        docker-compose up -d
        sleep 3
    fi
}

case "$1" in
    db-shell)
        echo -e "${BLUE}Opening PostgreSQL shell...${NC}"
        docker-compose exec db psql -U postgres -d flask_aws_db
        ;;
    redis-shell)
        echo -e "${BLUE}Opening Redis CLI...${NC}"
        docker-compose exec redis redis-cli
        ;;
    logs)
        echo -e "${BLUE}Viewing application logs...${NC}"
        tail -f logs/app.log 2>/dev/null || echo "No logs yet. Start the application first."
        ;;
    logs-db)
        echo -e "${BLUE}Viewing database logs...${NC}"
        docker-compose logs -f db
        ;;
    logs-redis)
        echo -e "${BLUE}Viewing Redis logs...${NC}"
        docker-compose logs -f redis
        ;;
    restart-db)
        echo -e "${YELLOW}Restarting database...${NC}"
        docker-compose restart db
        echo -e "${GREEN}✓ Database restarted${NC}"
        ;;
    restart-redis)
        echo -e "${YELLOW}Restarting Redis...${NC}"
        docker-compose restart redis
        echo -e "${GREEN}✓ Redis restarted${NC}"
        ;;
    restart-all)
        echo -e "${YELLOW}Restarting all services...${NC}"
        docker-compose restart
        echo -e "${GREEN}✓ All services restarted${NC}"
        ;;
    seed)
        echo -e "${YELLOW}Seeding database...${NC}"
        source venv/bin/activate 2>/dev/null
        python scripts/seed_db.py
        ;;
    migrate)
        echo -e "${YELLOW}Creating new migration...${NC}"
        source venv/bin/activate 2>/dev/null
        export FLASK_APP=app.main:create_app
        read -p "Migration message: " message
        flask db migrate -m "$message"
        ;;
    upgrade)
        echo -e "${YELLOW}Applying migrations...${NC}"
        source venv/bin/activate 2>/dev/null
        export FLASK_APP=app.main:create_app
        flask db upgrade
        echo -e "${GREEN}✓ Migrations applied${NC}"
        ;;
    downgrade)
        echo -e "${YELLOW}Rolling back migration...${NC}"
        source venv/bin/activate 2>/dev/null
        export FLASK_APP=app.main:create_app
        flask db downgrade
        echo -e "${GREEN}✓ Migration rolled back${NC}"
        ;;
    shell)
        echo -e "${BLUE}Opening Python shell...${NC}"
        source venv/bin/activate 2>/dev/null
        export FLASK_APP=app.main:create_app
        flask shell
        ;;
    format)
        echo -e "${YELLOW}Formatting code...${NC}"
        source venv/bin/activate 2>/dev/null
        black app tests
        echo -e "${GREEN}✓ Code formatted${NC}"
        ;;
    lint)
        echo -e "${YELLOW}Running linting...${NC}"
        source venv/bin/activate 2>/dev/null
        flake8 app tests
        echo -e "${GREEN}✓ Linting complete${NC}"
        ;;
    test)
        echo -e "${YELLOW}Running tests...${NC}"
        ./scripts/test.sh
        ;;
    clean)
        echo -e "${YELLOW}Cleaning project...${NC}"
        ./scripts/clean.sh
        ;;
    status)
        echo -e "${BLUE}Service Status:${NC}\n"
        docker-compose ps
        echo ""
        if [ -d "venv" ]; then
            echo -e "${GREEN}✓ Virtual environment exists${NC}"
        else
            echo -e "${YELLOW}✗ Virtual environment not found${NC}"
        fi
        if [ -f ".env" ]; then
            echo -e "${GREEN}✓ .env file exists${NC}"
        else
            echo -e "${YELLOW}✗ .env file not found${NC}"
        fi
        ;;
    *)
        show_help
        ;;
esac
