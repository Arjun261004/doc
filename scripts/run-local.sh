#!/bin/bash

# DocAI Local Development Runner (No Docker Required)
# Usage: ./scripts/run-local.sh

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

# Check if Python is installed
check_python() {
    if ! command -v python3 &> /dev/null; then
        log_error "Python 3 is not installed. Please install Python 3.11+ first."
        exit 1
    fi
    
    python_version=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1-2)
    log_info "Found Python $python_version"
}

# Check if Node.js is installed
check_node() {
    if ! command -v node &> /dev/null; then
        log_warning "Node.js is not installed. Frontend will not be available."
        return 1
    fi
    
    node_version=$(node --version)
    log_info "Found Node.js $node_version"
    return 0
}

# Setup Python backend
setup_backend() {
    log_info "Setting up Python backend..."
    
    cd backend
    
    # Create virtual environment if it doesn't exist
    if [ ! -d "venv" ]; then
        log_info "Creating Python virtual environment..."
        python3 -m venv venv
    fi
    
    # Activate virtual environment
    source venv/bin/activate
    
    # Upgrade pip and install dependencies
    log_info "Installing Python dependencies..."
    pip install --upgrade pip
    pip install -r requirements.txt
    
    log_success "Backend setup completed"
    cd ..
}

# Setup Node.js frontend
setup_frontend() {
    if ! check_node; then
        return 1
    fi
    
    log_info "Setting up Node.js frontend..."
    
    cd docai
    
    # Install dependencies
    if [ ! -d "node_modules" ]; then
        log_info "Installing Node.js dependencies..."
        npm install
    fi
    
    log_success "Frontend setup completed"
    cd ..
}

# Run backend server
run_backend() {
    log_info "Starting backend server..."
    
    cd backend
    source venv/bin/activate
    
    # Set environment variables
    export ENVIRONMENT=development
    export DEBUG=true
    export DATABASE_URL="sqlite:///./docai.db"  # Use SQLite for local development
    export SECRET_KEY="local-development-secret-key-change-in-production-minimum-32-characters-long"
    
    # Initialize database (create tables)
    log_info "Initializing database..."
    python -c "
from app.core.database import Base, engine
from app.models import User, Document, Analysis
Base.metadata.create_all(bind=engine)
print('Database tables created successfully')
"
    
    # Start the server
    log_info "Backend server starting at http://localhost:8000"
    log_info "API Documentation available at http://localhost:8000/docs"
    python run.py &
    BACKEND_PID=$!
    
    cd ..
    echo $BACKEND_PID > .backend_pid
}

# Run frontend server
run_frontend() {
    if ! check_node; then
        log_warning "Skipping frontend - Node.js not available"
        return 1
    fi
    
    log_info "Starting frontend server..."
    
    cd docai
    
    log_info "Frontend server starting at http://localhost:3000"
    npm run dev &
    FRONTEND_PID=$!
    
    cd ..
    echo $FRONTEND_PID > .frontend_pid
}

# Stop servers
stop_servers() {
    log_info "Stopping servers..."
    
    if [ -f .backend_pid ]; then
        kill $(cat .backend_pid) 2>/dev/null || true
        rm .backend_pid
    fi
    
    if [ -f .frontend_pid ]; then
        kill $(cat .frontend_pid) 2>/dev/null || true
        rm .frontend_pid
    fi
    
    log_success "Servers stopped"
}

# Cleanup on exit
cleanup() {
    stop_servers
    exit 0
}

# Trap signals
trap cleanup SIGINT SIGTERM

# Main execution
main() {
    log_info "Starting DocAI local development environment..."
    
    check_python
    setup_backend
    setup_frontend
    
    # Start servers
    run_backend
    sleep 3  # Give backend time to start
    
    if check_node; then
        run_frontend
    fi
    
    echo ""
    log_success "DocAI is now running locally!"
    echo ""
    echo "Access URLs:"
    echo "============"
    echo "Backend API: http://localhost:8000"
    echo "API Docs: http://localhost:8000/docs"
    if check_node; then
        echo "Frontend: http://localhost:3000"
    else
        echo "Frontend: Not available (Node.js not installed)"
    fi
    echo ""
    echo "Press Ctrl+C to stop all servers"
    echo ""
    
    # Wait for user to stop
    wait
}

# Handle command line arguments
case "${1:-}" in
    "stop")
        stop_servers
        ;;
    *)
        main
        ;;
esac