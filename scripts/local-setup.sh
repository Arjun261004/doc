#!/bin/bash

# DocAI Local Development Setup Script
# Usage: ./scripts/local-setup.sh

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Logging functions
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check prerequisites
check_prerequisites() {
    log_info "Checking prerequisites..."
    
    # Check Docker
    if ! command -v docker &> /dev/null; then
        log_error "Docker is not installed. Please install Docker first."
        exit 1
    fi
    
    # Check Docker Compose
    if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
        log_error "Docker Compose is not installed. Please install Docker Compose first."
        exit 1
    fi
    
    # Check Node.js
    if ! command -v node &> /dev/null; then
        log_warning "Node.js is not installed. Frontend development will require Node.js."
    fi
    
    # Check Python
    if ! command -v python3 &> /dev/null; then
        log_warning "Python 3 is not installed. Backend development will require Python 3.11+."
    fi
    
    log_success "Prerequisites check completed"
}

# Setup environment files
setup_environment() {
    log_info "Setting up environment files..."
    
    # Backend environment
    if [ ! -f backend/.env ]; then
        log_info "Creating backend .env file..."
        cp backend/.env.example backend/.env
        log_success "Backend .env file created from example"
    else
        log_info "Backend .env file already exists"
    fi
    
    # Frontend environment
    if [ ! -f docai/.env ]; then
        log_info "Creating frontend .env file..."
        cat > docai/.env << EOF
VITE_API_URL=http://localhost:8000
VITE_APP_NAME=DocAI
VITE_APP_VERSION=1.0.0
EOF
        log_success "Frontend .env file created"
    else
        log_info "Frontend .env file already exists"
    fi
}

# Setup Python virtual environment
setup_python_env() {
    log_info "Setting up Python virtual environment..."
    
    cd backend
    
    if [ ! -d "venv" ]; then
        log_info "Creating Python virtual environment..."
        python3 -m venv venv
        log_success "Virtual environment created"
    fi
    
    log_info "Activating virtual environment and installing dependencies..."
    source venv/bin/activate
    pip install --upgrade pip
    pip install -r requirements.txt
    
    log_success "Python dependencies installed"
    cd ..
}

# Setup Node.js dependencies
setup_node_env() {
    log_info "Setting up Node.js dependencies..."
    
    cd docai
    
    if [ ! -d "node_modules" ]; then
        log_info "Installing Node.js dependencies..."
        npm install
        log_success "Node.js dependencies installed"
    else
        log_info "Node.js dependencies already installed"
    fi
    
    cd ..
}

# Start services with Docker Compose
start_services() {
    log_info "Starting services with Docker Compose..."
    
    # Start database and cache services
    docker-compose up -d postgres redis
    
    # Wait for services to be ready
    log_info "Waiting for services to be ready..."
    sleep 10
    
    # Check if services are healthy
    if docker-compose ps postgres | grep -q "healthy"; then
        log_success "PostgreSQL is ready"
    else
        log_warning "PostgreSQL might not be ready yet"
    fi
    
    if docker-compose ps redis | grep -q "healthy"; then
        log_success "Redis is ready"
    else
        log_warning "Redis might not be ready yet"
    fi
}

# Initialize database
init_database() {
    log_info "Initializing database..."
    
    cd backend
    
    # Activate virtual environment
    source venv/bin/activate
    
    # Run database initialization
    python manage_db.py init
    
    # Create sample data
    python manage_db.py sample
    
    log_success "Database initialized with sample data"
    cd ..
}

# Display usage information
show_usage() {
    echo ""
    log_success "Local development setup completed!"
    echo ""
    echo "Usage Information:"
    echo "=================="
    echo ""
    echo "Start all services:"
    echo "  docker-compose up"
    echo ""
    echo "Start services in background:"
    echo "  docker-compose up -d"
    echo ""
    echo "Stop all services:"
    echo "  docker-compose down"
    echo ""
    echo "View logs:"
    echo "  docker-compose logs -f [service_name]"
    echo ""
    echo "Backend development (without Docker):"
    echo "  cd backend"
    echo "  source venv/bin/activate"
    echo "  python run.py"
    echo ""
    echo "Frontend development (without Docker):"
    echo "  cd docai"
    echo "  npm run dev"
    echo ""
    echo "Access URLs:"
    echo "  Frontend: http://localhost:3000"
    echo "  Backend API: http://localhost:8000"
    echo "  API Docs: http://localhost:8000/docs"
    echo "  Database: localhost:5432 (user: docai, password: password)"
    echo "  Redis: localhost:6379"
    echo ""
}

# Main setup function
main() {
    log_info "Starting DocAI local development setup..."
    
    check_prerequisites
    setup_environment
    
    # Only setup Python/Node if they're available
    if command -v python3 &> /dev/null; then
        setup_python_env
    fi
    
    if command -v node &> /dev/null; then
        setup_node_env
    fi
    
    start_services
    
    # Only initialize database if Python is available
    if command -v python3 &> /dev/null; then
        init_database
    fi
    
    show_usage
}

# Run main function
main "$@"