.PHONY: help setup run test lint format clean docker-up docker-down docker-logs status seed dev

help:
	@echo "Flask AWS Backend - Make Commands"
	@echo ""
	@echo "Quick Start:"
	@echo "  make setup         Complete initial setup"
	@echo "  make run           Start the application"
	@echo "  make test          Run tests with coverage"
	@echo ""
	@echo "Development:"
	@echo "  make dev           Show development helper commands"
	@echo "  make format        Format code with Black"
	@echo "  make lint          Run linting checks"
	@echo "  make seed          Seed database with sample data"
	@echo "  make status        Show status of all services"
	@echo ""
	@echo "Docker:"
	@echo "  make docker-up     Start Docker services"
	@echo "  make docker-down   Stop Docker services"
	@echo "  make docker-logs   View Docker logs"
	@echo ""
	@echo "Database:"
	@echo "  make db-shell      Open PostgreSQL shell"
	@echo "  make redis-shell   Open Redis CLI"
	@echo "  make migrate       Create new migration"
	@echo "  make upgrade       Apply migrations"
	@echo ""
	@echo "Maintenance:"
	@echo "  make clean         Clean project files"
	@echo ""

setup:
	@echo "Running setup script..."
	@./scripts/setup.sh

run:
	@echo "Starting application..."
	@./scripts/run.sh

test:
	@echo "Running tests..."
	@./scripts/test.sh

lint:
	@echo "Running linting..."
	@. venv/bin/activate && flake8 app tests
	@. venv/bin/activate && mypy app --ignore-missing-imports

format:
	@echo "Formatting code..."
	@. venv/bin/activate && black app tests
	@echo "Code formatted successfully"

clean:
	@echo "Cleaning project..."
	@./scripts/clean.sh

docker-up:
	@echo "Starting Docker services..."
	@docker-compose up -d
	@docker-compose ps

docker-down:
	@echo "Stopping Docker services..."
	@docker-compose down

docker-logs:
	@docker-compose logs -f

status:
	@./scripts/dev.sh status

seed:
	@echo "Seeding database..."
	@. venv/bin/activate && python scripts/seed_db.py

dev:
	@./scripts/dev.sh

db-shell:
	@docker-compose exec db psql -U postgres -d flask_aws_db

redis-shell:
	@docker-compose exec redis redis-cli

migrate:
	@. venv/bin/activate && export FLASK_APP=app.main:create_app && flask db migrate

upgrade:
	@. venv/bin/activate && export FLASK_APP=app.main:create_app && flask db upgrade

downgrade:
	@. venv/bin/activate && export FLASK_APP=app.main:create_app && flask db downgrade

install:
	@. venv/bin/activate && pip install -r requirements.txt

freeze:
	@. venv/bin/activate && pip freeze > requirements.txt
