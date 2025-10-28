# Scripts Documentation

Complete guide to all automation scripts in the `scripts/` directory.

## Supported Platforms

- **macOS** - Fully supported
- **Linux** - Fully supported
- **Windows** - Not supported (use WSL2 with Ubuntu)

## Setup Scripts

### setup.sh

**Purpose:** Complete one-time setup of the development environment

**What it does:**
1. Checks prerequisites (Python 3.11+, Docker)
2. Creates Python virtual environment
3. Installs all dependencies
4. Generates secure random secrets
5. Creates `.env` file from `.env.example`
6. Starts PostgreSQL and Redis containers
7. Initializes database and runs migrations
8. Seeds database with sample data

**Usage:**
```bash
./scripts/setup.sh
```

**Time:** ~3-5 minutes (depending on internet speed)

**When to use:** First time setting up the project, or after major updates

---

## Run Scripts

### run.sh

**Purpose:** Start the Flask application

**What it does:**
1. Activates virtual environment
2. Checks if Docker services are running (starts if needed)
3. Runs database migrations
4. Starts Flask development server

**Usage:**
```bash
./scripts/run.sh
```

**Access:** Application runs at `http://localhost:5000`

**Stop:** Press `Ctrl+C`

---

## Test Scripts

### test.sh

**Purpose:** Run the complete test suite

**What it does:**
1. Activates virtual environment
2. Ensures Docker services are running
3. Creates test database
4. Runs pytest with coverage
5. Generates HTML coverage report

**Usage:**
```bash
./scripts/test.sh
```

**Output:**
- Terminal: Coverage summary
- File: `htmlcov/index.html` - detailed coverage report

---

## Database Seeding

### seed_db.py

**Purpose:** Populate database with sample data for development/testing

**What it creates:**
- 3 sample users with passwords
- 6 sample items distributed among users

**Sample credentials:**
```
admin@example.com / admin123
john@example.com / password123
jane@example.com / password123
```

**Usage:**
```bash
# Activate venv first
source venv/bin/activate

python scripts/seed_db.py
```

**Note:** Automatically run by `setup.sh` during initial setup

---

## Cleanup Scripts

### clean.sh

**Purpose:** Reset project to clean state

**What it does:**
1. Stops and removes Docker containers
2. Removes Python cache files (`__pycache__`, `*.pyc`)
3. Removes test artifacts (`.pytest_cache`, `htmlcov`, `.coverage`)
4. Removes log files
5. Optionally removes virtual environment
6. Optionally removes `.env` file

**Usage:**
```bash
./scripts/clean.sh
```

**Interactive:** Prompts before removing venv and .env

---

## Development Helper

### dev.sh

**Purpose:** Common development tasks in one command

**Available commands:**

#### Database & Cache
```bash
./scripts/dev.sh db-shell       # Open PostgreSQL shell
./scripts/dev.sh redis-shell    # Open Redis CLI
./scripts/dev.sh restart-db     # Restart database
./scripts/dev.sh restart-redis  # Restart Redis
```

#### Logs
```bash
./scripts/dev.sh logs           # View application logs
./scripts/dev.sh logs-db        # View database logs
./scripts/dev.sh logs-redis     # View Redis logs
```

#### Database Operations
```bash
./scripts/dev.sh seed           # Seed database
./scripts/dev.sh migrate        # Create new migration
./scripts/dev.sh upgrade        # Apply migrations
./scripts/dev.sh downgrade      # Rollback migration
./scripts/dev.sh shell          # Python shell with app context
```

#### Code Quality
```bash
./scripts/dev.sh format         # Format code with Black
./scripts/dev.sh lint           # Run flake8 linting
./scripts/dev.sh test           # Run tests
```

#### Utilities
```bash
./scripts/dev.sh status         # Show status of all services
./scripts/dev.sh clean          # Clean project files
```

**Usage:**
```bash
./scripts/dev.sh [command]

# Example
./scripts/dev.sh db-shell
```

---

## Docker Helper

### docker-dev.sh

**Purpose:** Quick Docker operations

**Available commands:**

```bash
./scripts/docker-dev.sh start         # Start all services
./scripts/docker-dev.sh stop          # Stop all services
./scripts/docker-dev.sh restart       # Restart all services
./scripts/docker-dev.sh status        # Show service status
./scripts/docker-dev.sh logs          # View all logs
./scripts/docker-dev.sh logs-app      # View app logs only
./scripts/docker-dev.sh logs-db       # View DB logs only
./scripts/docker-dev.sh logs-redis    # View Redis logs only
./scripts/docker-dev.sh ps            # List containers
./scripts/docker-dev.sh clean         # Stop and remove containers
./scripts/docker-dev.sh rebuild       # Rebuild from scratch
./scripts/docker-dev.sh shell-db      # Database shell
./scripts/docker-dev.sh shell-redis   # Redis CLI
```

**Usage:**
```bash
./scripts/docker-dev.sh [command]

# Example
./scripts/docker-dev.sh logs-db
```

---

## Makefile Commands

Alternative to running scripts directly. Use `make` for common tasks:

```bash
make help          # Show all commands
make setup         # Run setup
make run           # Start app
make test          # Run tests
make format        # Format code
make lint          # Lint code
make docker-up     # Start Docker
make docker-down   # Stop Docker
make db-shell      # PostgreSQL shell
make redis-shell   # Redis CLI
make clean         # Clean project
```

---

## Quick Reference

### First Time Setup
```bash
./scripts/setup.sh
```

### Daily Development
```bash
./scripts/run.sh           # Start app
./scripts/dev.sh db-shell  # Database work
./scripts/dev.sh test      # Run tests
```

### Testing
```bash
./scripts/test.sh          # Full test suite
make test                  # Alternative
```

### Docker Operations
```bash
./scripts/docker-dev.sh start  # Start services
./scripts/docker-dev.sh logs   # View logs
./scripts/docker-dev.sh stop   # Stop services
```

### Code Quality
```bash
./scripts/dev.sh format    # Format code
./scripts/dev.sh lint      # Check code
```

### Cleanup
```bash
./scripts/clean.sh         # Clean everything
```

---

## Tips

### Activate Virtual Environment Manually
```bash
source venv/bin/activate
```

### View Real-time Logs
```bash
# Application logs
tail -f logs/app.log

# Docker logs
docker-compose logs -f

# Specific service
docker-compose logs -f db
```

### Database Operations
```bash
# Create migration
flask db migrate -m "Description"

# Apply migrations
flask db upgrade

# Rollback
flask db downgrade
```

### Check Service Status
```bash
docker-compose ps
./scripts/dev.sh status
make status
```

---

## Troubleshooting Scripts

### Setup fails
1. Ensure Python 3.11+ is installed: `python3 --version`
2. Ensure Docker is running: `docker info`
3. Check permissions: Run with `sudo` if needed

### Run fails
1. Check if setup was completed: `./scripts/setup.sh`
2. Verify Docker services: `docker-compose ps`
3. Check ports not in use: `lsof -i :5000,5432,6379`

### Test fails
1. Ensure test database exists
2. Check Docker services running
3. Verify venv activated

### Clean doesn't work
1. Stop all services first: `docker-compose down`
2. Check file permissions
3. Run with elevated privileges if needed

---

## Environment Variables

All scripts respect these environment variables:

```bash
FLASK_ENV          # development, testing, production
FLASK_APP          # app.main:create_app
DATABASE_URL       # PostgreSQL connection string
REDIS_URL          # Redis connection string
SECRET_KEY         # App secret (auto-generated)
JWT_SECRET_KEY     # JWT secret (auto-generated)
```

Set in `.env` file (created by `setup.sh`)

---

## Script Dependencies

```
setup.sh
  ├── Requires: Python 3.11+, Docker
  └── Creates: venv/, .env, Docker containers

run.sh
  ├── Requires: venv/, .env, Docker running
  └── Starts: Flask application

test.sh
  ├── Requires: venv/, .env, Docker running
  └── Generates: htmlcov/

clean.sh
  └── Removes: Cache, artifacts, optionally venv
```

---

For more information, see:
- [QUICKSTART.md](QUICKSTART.md) - Getting started guide
- [README.md](README.md) - Full project documentation
- [docs/API.md](docs/API.md) - API documentation
- [docs/GITHUB_ACTIONS.md](docs/GITHUB_ACTIONS.md) - CI/CD workflows
