# Quick Start Guide

Get the Flask AWS Backend up and running in 5 minutes.

## Supported Platforms

- **macOS** - Fully supported for local development
- **Linux** - Fully supported for local development and CI/CD
- **Windows** - Not supported (use WSL2 with Ubuntu)

## Prerequisites

- **Python 3.11+** - [Download](https://www.python.org/downloads/)
- **Docker Desktop** - [Download](https://www.docker.com/products/docker-desktop)

That's it! The setup script handles everything else.

## Setup (First Time Only)

```bash
./scripts/setup.sh
```

This script will:
- Create and configure Python virtual environment
- Install all dependencies
- Generate secure random secrets
- Start PostgreSQL and Redis containers
- Initialize the database
- Seed sample data

**Time: ~3-5 minutes** (depending on internet speed)

## Run the Application

```bash
./scripts/run.sh
```

The API will be available at: `http://localhost:5000`

## Test the API

Open your browser or use curl:

```bash
# Health check
curl http://localhost:5000/api/v1/health

# Login with sample user
curl -X POST http://localhost:5000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@example.com","password":"admin123"}'
```

## Sample Credentials

The database is seeded with these test accounts:

```
Admin User:
  Email: admin@example.com
  Password: admin123

Regular Users:
  Email: john@example.com
  Password: password123

  Email: jane@example.com
  Password: password123
```

## Run Tests

```bash
./scripts/test.sh
```

## Stop the Application

Press `Ctrl+C` in the terminal where the app is running.

To stop Docker services:

```bash
docker-compose down
```

## Clean Everything

To reset the project to a fresh state:

```bash
./scripts/clean.sh
```

## Common Commands

```bash
# Start just the databases
docker-compose up -d db redis

# View logs
docker-compose logs -f

# Access Python shell with app context
source venv/bin/activate
flask shell

# Run database migrations
flask db upgrade

# Create a new migration
flask db migrate -m "Description"

# Development helper commands
./scripts/dev.sh           # Show all available commands
./scripts/dev.sh db-shell  # PostgreSQL shell
./scripts/dev.sh status    # Check service status
```

## Project Structure

```
app/
  ├── api/v1/          # API endpoints
  ├── models/          # Database models
  ├── services/        # Business logic
  └── utils/           # Helper functions

scripts/               # Setup and run scripts
tests/                 # Test suite
terraform/             # AWS infrastructure
lambda/                # Serverless functions
```

## Next Steps

- Check out the [API Documentation](docs/API.md)
- Review the [Full README](README.md) for detailed information
- See [Deployment Guide](docs/DEPLOYMENT.md) for AWS deployment

## Troubleshooting

### Docker not running

Make sure Docker Desktop is running before setup.

### Port already in use

If port 5000, 5432, or 6379 is already in use:

```bash
# Stop other services using these ports
docker-compose down

# Or change ports in docker-compose.yml
```

### Virtual environment issues

```bash
# Remove and recreate
rm -rf venv
./scripts/setup.sh
```

### Database connection errors

```bash
# Restart database
docker-compose restart db

# Check if it's running
docker-compose ps
```

## Need Help?

- Check the logs: `docker-compose logs -f`
- View app logs: `logs/` directory
- Review error messages in the terminal

## Development Workflow

1. **Make changes** to code
2. **Run tests**: `./scripts/test.sh`
3. **Check formatting**: `black app tests`
4. **Run linting**: `flake8 app tests`
5. **Restart app** if needed (Ctrl+C and run again)

That's it! You're ready to develop.
