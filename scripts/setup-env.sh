#!/bin/bash

# DocAI Environment Setup Script
# Usage: ./scripts/setup-env.sh [local|production] [ec2-ip]

set -e

ENVIRONMENT=${1:-local}
EC2_IP=${2:-""}

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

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

setup_local_environment() {
    log_info "Setting up local development environment..."
    
    # Backend local environment
    if [ ! -f backend/.env ]; then
        log_info "Creating backend .env file..."
        cp backend/.env.example backend/.env 2>/dev/null || echo "# Backend .env file created" > backend/.env
        log_success "Backend .env file created"
    else
        log_info "Backend .env file already exists"
    fi
    
    # Frontend local environment
    if [ ! -f docai/.env ]; then
        log_info "Creating frontend .env file..."
        cat > docai/.env << EOF
VITE_API_URL=http://localhost:8000
VITE_APP_NAME=DocAI
VITE_APP_VERSION=1.0.0
VITE_ENVIRONMENT=development
EOF
        log_success "Frontend .env file created"
    else
        log_info "Frontend .env file already exists"
    fi
    
    log_success "Local environment setup completed!"
    echo ""
    echo "Next steps:"
    echo "1. Update backend/.env with your AWS credentials"
    echo "2. Update backend/.env with your OpenAI API key"
    echo "3. Start the backend: cd backend && python run.py"
    echo "4. Start the frontend: cd docai && npm run dev"
}

setup_production_environment() {
    if [ -z "$EC2_IP" ]; then
        log_error "EC2 IP address is required for production setup"
        echo "Usage: ./scripts/setup-env.sh production YOUR_EC2_PUBLIC_IP"
        exit 1
    fi
    
    log_info "Setting up production environment for EC2 IP: $EC2_IP"
    
    # Update frontend production environment
    log_info "Updating frontend production environment..."
    cat > docai/.env.production << EOF
VITE_API_URL=http://$EC2_IP:8000
VITE_APP_NAME=DocAI
VITE_APP_VERSION=1.0.0
VITE_ENVIRONMENT=production
EOF
    
    # Create production build script
    cat > scripts/build-production.sh << EOF
#!/bin/bash
# Production build script

set -e

log_info() {
    echo -e "\033[0;34m[INFO]\033[0m \$1"
}

log_success() {
    echo -e "\033[0;32m[SUCCESS]\033[0m \$1"
}

log_info "Building frontend for production..."
cd docai

# Install dependencies
npm install

# Build for production
npm run build

log_success "Frontend build completed!"
log_info "Build files are in docai/dist/"

cd ..
EOF
    
    chmod +x scripts/build-production.sh
    
    log_success "Production environment setup completed!"
    echo ""
    echo "Configuration Summary:"
    echo "====================="
    echo "Frontend API URL: http://$EC2_IP:8000"
    echo ""
    echo "Next steps:"
    echo "1. Update backend/production.env with your live database credentials"
    echo "2. Update backend/production.env with your AWS S3 credentials"
    echo "3. Update backend/production.env with your OpenAI API key"
    echo "4. Build frontend: ./scripts/build-production.sh"
    echo "5. Deploy to your EC2 instance"
}

show_configuration_checklist() {
    echo ""
    log_info "Configuration Checklist:"
    echo "========================"
    echo ""
    echo "Backend Configuration (backend/.env or backend/production.env):"
    echo "□ DATABASE_URL - PostgreSQL connection string"
    echo "□ SECRET_KEY - JWT signing key (32+ characters)"
    echo "□ AWS_ACCESS_KEY_ID - AWS access key"
    echo "□ AWS_SECRET_ACCESS_KEY - AWS secret key"
    echo "□ S3_BUCKET_NAME - S3 bucket for file storage"
    echo "□ OPENAI_API_KEY - OpenAI API key for AI features"
    echo ""
    echo "Frontend Configuration (docai/.env or docai/.env.production):"
    echo "□ VITE_API_URL - Backend API URL"
    echo ""
    echo "Required Services:"
    echo "□ PostgreSQL database running"
    echo "□ Redis cache running (optional)"
    echo "□ AWS S3 bucket created"
    echo "□ OpenAI API account (optional)"
    echo ""
}

# Main execution
case $ENVIRONMENT in
    "local")
        setup_local_environment
        ;;
    "production")
        setup_production_environment
        ;;
    *)
        log_error "Invalid environment. Use 'local' or 'production'"
        echo "Usage: ./scripts/setup-env.sh [local|production] [ec2-ip]"
        exit 1
        ;;
esac

show_configuration_checklist