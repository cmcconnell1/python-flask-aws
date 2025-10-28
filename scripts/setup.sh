#!/bin/bash
set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}Flask AWS Backend - Setup Script${NC}"
echo -e "${BLUE}========================================${NC}\n"

# Function to print colored messages
print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

print_info() {
    echo -e "${YELLOW}→ $1${NC}"
}

# Check if Python 3.11+ is installed
print_info "Checking Python version..."
if ! command -v python3 &> /dev/null; then
    print_error "Python 3 is not installed. Please install Python 3.11 or higher."
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1,2)
REQUIRED_VERSION="3.11"

if [ "$(printf '%s\n' "$REQUIRED_VERSION" "$PYTHON_VERSION" | sort -V | head -n1)" != "$REQUIRED_VERSION" ]; then
    print_error "Python 3.11 or higher is required. Found: $PYTHON_VERSION"
    exit 1
fi

print_success "Python version: $PYTHON_VERSION"

# Check if Docker is installed
print_info "Checking Docker installation..."
if ! command -v docker &> /dev/null; then
    print_error "Docker is not installed. Please install Docker Desktop."
    echo -e "${YELLOW}Visit: https://www.docker.com/products/docker-desktop${NC}"
    exit 1
fi

if ! docker info &> /dev/null; then
    print_error "Docker is not running. Please start Docker Desktop."
    exit 1
fi

print_success "Docker is installed and running"

# Check if Docker Compose is installed
print_info "Checking Docker Compose installation..."
if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
    print_error "Docker Compose is not installed."
    exit 1
fi

print_success "Docker Compose is installed"

# Create virtual environment
print_info "Creating Python virtual environment..."
if [ -d "venv" ]; then
    print_info "Virtual environment already exists. Removing old one..."
    rm -rf venv
fi

python3 -m venv venv
print_success "Virtual environment created"

# Activate virtual environment
print_info "Activating virtual environment..."
source venv/bin/activate
print_success "Virtual environment activated"

# Upgrade pip
print_info "Upgrading pip..."
pip install --upgrade pip > /dev/null 2>&1
print_success "Pip upgraded"

# Install dependencies
print_info "Installing Python dependencies (this may take a few minutes)..."
pip install -r requirements.txt > /dev/null 2>&1
print_success "Dependencies installed"

# Create .env file if it doesn't exist
print_info "Setting up environment variables..."
if [ ! -f ".env" ]; then
    cp .env.example .env

    # Generate random secrets
    SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_urlsafe(32))")
    JWT_SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_urlsafe(32))")

    # Update .env with generated secrets
    if [[ "$OSTYPE" == "darwin"* ]]; then
        # macOS
        sed -i '' "s/your-secret-key-change-this/$SECRET_KEY/" .env
        sed -i '' "s/your-jwt-secret-key-change-this/$JWT_SECRET_KEY/" .env
    else
        # Linux
        sed -i "s/your-secret-key-change-this/$SECRET_KEY/" .env
        sed -i "s/your-jwt-secret-key-change-this/$JWT_SECRET_KEY/" .env
    fi

    print_success "Environment file created with secure random secrets"
else
    print_info ".env file already exists, skipping..."
fi

# Create necessary directories
print_info "Creating necessary directories..."
mkdir -p logs
mkdir -p data
print_success "Directories created"

# Pull Docker images
print_info "Pulling Docker images..."
docker-compose pull > /dev/null 2>&1
print_success "Docker images pulled"

# Start Docker services
print_info "Starting Docker services (PostgreSQL and Redis)..."
docker-compose up -d db redis
print_success "Docker services started"

# Wait for database to be ready
print_info "Waiting for database to be ready..."
sleep 5

# Check if database is ready
for i in {1..30}; do
    if docker-compose exec -T db pg_isready -U postgres > /dev/null 2>&1; then
        print_success "Database is ready"
        break
    fi
    if [ $i -eq 30 ]; then
        print_error "Database failed to start in time"
        exit 1
    fi
    sleep 1
done

# Run database migrations
print_info "Initializing database..."
export FLASK_APP=app.main:create_app
flask db init > /dev/null 2>&1 || true
flask db migrate -m "Initial migration" > /dev/null 2>&1 || true
flask db upgrade > /dev/null 2>&1
print_success "Database initialized"

# Run seed script if it exists
if [ -f "scripts/seed_db.py" ]; then
    print_info "Seeding database with sample data..."
    python scripts/seed_db.py
    print_success "Database seeded"
fi

echo -e "\n${GREEN}========================================${NC}"
echo -e "${GREEN}Setup completed successfully!${NC}"
echo -e "${GREEN}========================================${NC}\n"

echo -e "${BLUE}Quick Start:${NC}"
echo -e "  1. Start the application:"
echo -e "     ${YELLOW}./scripts/run.sh${NC}"
echo -e "\n  2. Or start all services with Docker:"
echo -e "     ${YELLOW}docker-compose up${NC}"
echo -e "\n  3. Access the API:"
echo -e "     ${YELLOW}http://localhost:5000/api/v1/health${NC}"
echo -e "\n  4. Run tests:"
echo -e "     ${YELLOW}./scripts/test.sh${NC}"
echo -e "\n${BLUE}Useful commands:${NC}"
echo -e "  - Activate venv: ${YELLOW}source venv/bin/activate${NC}"
echo -e "  - Stop services: ${YELLOW}docker-compose down${NC}"
echo -e "  - View logs:     ${YELLOW}docker-compose logs -f${NC}"
echo -e "  - Run tests:     ${YELLOW}pytest${NC}"
echo ""
