#!/bin/bash

# DocAI Production Configuration Helper
# Usage: ./scripts/configure-production.sh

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

# Generate secure secret key
generate_secret_key() {
    python3 -c 'import secrets; print(secrets.token_urlsafe(32))'
}

# Interactive configuration
configure_production() {
    log_info "DocAI Production Configuration Helper"
    echo ""
    
    # Create production config file
    PROD_CONFIG="config/production.env"
    
    log_info "Creating production configuration file..."
    
    echo "# DocAI Production Environment Configuration" > $PROD_CONFIG
    echo "# Generated on $(date)" >> $PROD_CONFIG
    echo "" >> $PROD_CONFIG
    
    # Environment settings
    echo "# Environment Settings" >> $PROD_CONFIG
    echo "ENVIRONMENT=production" >> $PROD_CONFIG
    echo "DEBUG=false" >> $PROD_CONFIG
    echo "" >> $PROD_CONFIG
    
    # Database configuration
    log_info "Database Configuration (RDS PostgreSQL)"
    echo "# Database Configuration (RDS PostgreSQL)" >> $PROD_CONFIG
    
    read -p "Enter RDS Endpoint URL: " rds_host
    read -p "Enter Database Name [docai]: " db_name
    db_name=${db_name:-docai}
    read -p "Enter Database Username: " db_user
    read -s -p "Enter Database Password: " db_password
    echo ""
    
    echo "POSTGRES_HOST=$rds_host" >> $PROD_CONFIG
    echo "POSTGRES_DB=$db_name" >> $PROD_CONFIG
    echo "POSTGRES_USER=$db_user" >> $PROD_CONFIG
    echo "POSTGRES_PASSWORD=$db_password" >> $PROD_CONFIG
    echo "DATABASE_URL=postgresql://$db_user:$db_password@$rds_host:5432/$db_name" >> $PROD_CONFIG
    echo "" >> $PROD_CONFIG
    
    # Security configuration
    log_info "Generating secure SECRET_KEY..."
    secret_key=$(generate_secret_key)
    
    echo "# Security Configuration" >> $PROD_CONFIG
    echo "SECRET_KEY=$secret_key" >> $PROD_CONFIG
    echo "JWT_ALGORITHM=HS256" >> $PROD_CONFIG
    echo "ACCESS_TOKEN_EXPIRE_MINUTES=15" >> $PROD_CONFIG
    echo "REFRESH_TOKEN_EXPIRE_DAYS=7" >> $PROD_CONFIG
    echo "" >> $PROD_CONFIG
    
    # AWS configuration
    log_info "AWS Configuration"
    echo "# AWS Configuration" >> $PROD_CONFIG
    echo "AWS_REGION=us-east-1" >> $PROD_CONFIG
    
    read -p "Enter S3 Bucket Name for documents: " s3_bucket
    echo "S3_BUCKET_NAME=$s3_bucket" >> $PROD_CONFIG
    echo "" >> $PROD_CONFIG
    
    # CORS configuration
    log_info "CORS Configuration"
    echo "# CORS Configuration" >> $PROD_CONFIG
    
    read -p "Enter CloudFront Domain (e.g., d1234567890.cloudfront.net): " cloudfront_domain
    read -p "Enter Custom Domain (optional, press enter to skip): " custom_domain
    
    if [ -n "$custom_domain" ]; then
        cors_origins="[\"https://$cloudfront_domain\",\"https://$custom_domain\"]"
    else
        cors_origins="[\"https://$cloudfront_domain\"]"
    fi
    
    echo "ALLOWED_ORIGINS=$cors_origins" >> $PROD_CONFIG
    echo "" >> $PROD_CONFIG
    
    # Optional services
    echo "# Optional Services" >> $PROD_CONFIG
    
    read -p "Enter Redis/ElastiCache URL (optional, press enter to skip): " redis_url
    if [ -n "$redis_url" ]; then
        echo "REDIS_URL=$redis_url" >> $PROD_CONFIG
    fi
    
    read -p "Enter OpenAI API Key (optional, press enter to skip): " openai_key
    if [ -n "$openai_key" ]; then
        echo "OPENAI_API_KEY=$openai_key" >> $PROD_CONFIG
    fi
    echo "" >> $PROD_CONFIG
    
    # Performance settings
    echo "# Performance and Logging" >> $PROD_CONFIG
    echo "LOG_LEVEL=WARNING" >> $PROD_CONFIG
    echo "WORKERS=4" >> $PROD_CONFIG
    echo "MAX_CONNECTIONS=100" >> $PROD_CONFIG
    echo "S3_UPLOAD_MAX_SIZE=52428800" >> $PROD_CONFIG
    echo "PYTHONUNBUFFERED=1" >> $PROD_CONFIG
    echo "PYTHONDONTWRITEBYTECODE=1" >> $PROD_CONFIG
    
    log_success "Production configuration created: $PROD_CONFIG"
    echo ""
    
    # Security recommendations
    log_warning "SECURITY RECOMMENDATIONS:"
    echo "1. Never commit this file to version control"
    echo "2. Consider using AWS Secrets Manager for sensitive data"
    echo "3. Regularly rotate your SECRET_KEY and database passwords"
    echo "4. Review and test all configuration before deployment"
    echo ""
    
    # Show next steps
    log_info "NEXT STEPS:"
    echo "1. Review the generated configuration file"
    echo "2. Test the configuration in a staging environment"
    echo "3. Deploy using: ./scripts/deploy.sh production us-east-1"
    echo "4. Monitor logs and health endpoints after deployment"
}

# Validate configuration
validate_config() {
    local config_file="config/production.env"
    
    if [ ! -f "$config_file" ]; then
        log_error "Production config file not found: $config_file"
        return 1
    fi
    
    log_info "Validating production configuration..."
    
    # Check required variables
    local required_vars=(
        "ENVIRONMENT"
        "DEBUG"
        "POSTGRES_HOST"
        "DATABASE_URL"
        "SECRET_KEY"
        "S3_BUCKET_NAME"
        "ALLOWED_ORIGINS"
    )
    
    local missing_vars=()
    
    for var in "${required_vars[@]}"; do
        if ! grep -q "^$var=" "$config_file"; then
            missing_vars+=("$var")
        fi
    done
    
    if [ ${#missing_vars[@]} -gt 0 ]; then
        log_error "Missing required variables:"
        for var in "${missing_vars[@]}"; do
            echo "  - $var"
        done
        return 1
    fi
    
    # Check for placeholder values
    local placeholders=(
        "YOUR_RDS_ENDPOINT"
        "YOUR_UNIQUE_ID"
        "YOUR_CLOUDFRONT_DOMAIN"
        "GENERATE_NEW"
    )
    
    local found_placeholders=()
    
    for placeholder in "${placeholders[@]}"; do
        if grep -q "$placeholder" "$config_file"; then
            found_placeholders+=("$placeholder")
        fi
    done
    
    if [ ${#found_placeholders[@]} -gt 0 ]; then
        log_warning "Found placeholder values that need to be replaced:"
        for placeholder in "${found_placeholders[@]}"; do
            echo "  - $placeholder"
        done
        return 1
    fi
    
    log_success "Configuration validation passed!"
    return 0
}

# Main function
main() {
    case "${1:-}" in
        "validate")
            validate_config
            ;;
        "configure"|"")
            configure_production
            ;;
        *)
            echo "Usage: $0 [configure|validate]"
            echo ""
            echo "Commands:"
            echo "  configure  - Interactive configuration setup (default)"
            echo "  validate   - Validate existing production configuration"
            exit 1
            ;;
    esac
}

main "$@"