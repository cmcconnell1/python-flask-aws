#!/bin/bash

# Docker development helper
# Quick commands for Docker operations

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m'

show_help() {
    echo -e "${BLUE}Docker Development Helper${NC}\n"
    echo "Usage: ./scripts/docker-dev.sh [command]"
    echo ""
    echo "Commands:"
    echo "  start          Start all services"
    echo "  stop           Stop all services"
    echo "  restart        Restart all services"
    echo "  status         Show service status"
    echo "  logs           View all logs"
    echo "  logs-app       View application logs"
    echo "  logs-db        View database logs"
    echo "  logs-redis     View Redis logs"
    echo "  ps             List running containers"
    echo "  clean          Stop and remove all containers"
    echo "  rebuild        Rebuild and restart services"
    echo "  shell-db       Open database shell"
    echo "  shell-redis    Open Redis CLI"
    echo ""
}

case "$1" in
    start)
        echo -e "${YELLOW}Starting Docker services...${NC}"
        docker-compose up -d
        echo -e "${GREEN}✓ Services started${NC}"
        docker-compose ps
        ;;
    stop)
        echo -e "${YELLOW}Stopping Docker services...${NC}"
        docker-compose stop
        echo -e "${GREEN}✓ Services stopped${NC}"
        ;;
    restart)
        echo -e "${YELLOW}Restarting Docker services...${NC}"
        docker-compose restart
        echo -e "${GREEN}✓ Services restarted${NC}"
        ;;
    status)
        echo -e "${BLUE}Docker Service Status:${NC}\n"
        docker-compose ps
        ;;
    logs)
        echo -e "${BLUE}Viewing all logs (Ctrl+C to exit)...${NC}\n"
        docker-compose logs -f
        ;;
    logs-app)
        echo -e "${BLUE}Viewing application logs (Ctrl+C to exit)...${NC}\n"
        docker-compose logs -f app
        ;;
    logs-db)
        echo -e "${BLUE}Viewing database logs (Ctrl+C to exit)...${NC}\n"
        docker-compose logs -f db
        ;;
    logs-redis)
        echo -e "${BLUE}Viewing Redis logs (Ctrl+C to exit)...${NC}\n"
        docker-compose logs -f redis
        ;;
    ps)
        echo -e "${BLUE}Running containers:${NC}\n"
        docker-compose ps
        ;;
    clean)
        echo -e "${YELLOW}Stopping and removing all containers...${NC}"
        docker-compose down -v
        echo -e "${GREEN}✓ Containers removed${NC}"
        ;;
    rebuild)
        echo -e "${YELLOW}Rebuilding services...${NC}"
        docker-compose down
        docker-compose build --no-cache
        docker-compose up -d
        echo -e "${GREEN}✓ Services rebuilt and started${NC}"
        ;;
    shell-db)
        echo -e "${BLUE}Opening database shell...${NC}"
        docker-compose exec db psql -U postgres -d flask_aws_db
        ;;
    shell-redis)
        echo -e "${BLUE}Opening Redis CLI...${NC}"
        docker-compose exec redis redis-cli
        ;;
    *)
        show_help
        ;;
esac
