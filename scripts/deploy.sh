#!/bin/bash

# DocAI Deployment Script
# Usage: ./scripts/deploy.sh [environment] [region]

set -e

# Configuration
ENVIRONMENT=${1:-development}
AWS_REGION=${2:-us-east-1}
PROJECT_NAME="docai"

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
    
    # Check AWS CLI
    if ! command -v aws &> /dev/null; then
        log_error "AWS CLI is not installed"
        exit 1
    fi
    
    # Check Docker
    if ! command -v docker &> /dev/null; then
        log_error "Docker is not installed"
        exit 1
    fi
    
    # Check AWS credentials
    if ! aws sts get-caller-identity &> /dev/null; then
        log_error "AWS credentials not configured"
        exit 1
    fi
    
    log_success "Prerequisites check passed"
}

# Deploy infrastructure
deploy_infrastructure() {
    log_info "Deploying infrastructure for environment: $ENVIRONMENT"
    
    # Deploy VPC infrastructure
    log_info "Deploying VPC infrastructure..."
    aws cloudformation deploy \
        --template-file aws/cloudformation/vpc-infrastructure.yaml \
        --stack-name "${PROJECT_NAME}-${ENVIRONMENT}-vpc" \
        --parameter-overrides \
            Environment=$ENVIRONMENT \
            ProjectName=$PROJECT_NAME \
        --capabilities CAPABILITY_IAM \
        --region $AWS_REGION
    
    # Deploy S3 storage
    log_info "Deploying S3 storage..."
    aws cloudformation deploy \
        --template-file aws/cloudformation/s3-storage.yaml \
        --stack-name "${PROJECT_NAME}-${ENVIRONMENT}-s3" \
        --parameter-overrides \
            Environment=$ENVIRONMENT \
            ProjectName=$PROJECT_NAME \
        --capabilities CAPABILITY_IAM \
        --region $AWS_REGION
    
    # Deploy RDS database
    log_info "Deploying RDS database..."
    aws cloudformation deploy \
        --template-file aws/cloudformation/rds-database.yaml \
        --stack-name "${PROJECT_NAME}-${ENVIRONMENT}-rds" \
        --parameter-overrides \
            Environment=$ENVIRONMENT \
            ProjectName=$PROJECT_NAME \
            DBPassword=$(openssl rand -base64 32) \
        --capabilities CAPABILITY_IAM \
        --region $AWS_REGION
    
    log_success "Infrastructure deployment completed"
}

# Build and push Docker image
build_and_push_image() {
    log_info "Building and pushing Docker image..."
    
    # Get AWS account ID
    AWS_ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
    
    # ECR repository name
    ECR_REPO="${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com/${PROJECT_NAME}-${ENVIRONMENT}"
    
    # Create ECR repository if it doesn't exist
    aws ecr describe-repositories --repository-names "${PROJECT_NAME}-${ENVIRONMENT}" --region $AWS_REGION 2>/dev/null || \
    aws ecr create-repository --repository-name "${PROJECT_NAME}-${ENVIRONMENT}" --region $AWS_REGION
    
    # Login to ECR
    aws ecr get-login-password --region $AWS_REGION | docker login --username AWS --password-stdin $ECR_REPO
    
    # Build Docker image
    log_info "Building Docker image..."
    docker build -t "${PROJECT_NAME}-${ENVIRONMENT}" ./backend/
    
    # Tag image
    docker tag "${PROJECT_NAME}-${ENVIRONMENT}:latest" "${ECR_REPO}:latest"
    docker tag "${PROJECT_NAME}-${ENVIRONMENT}:latest" "${ECR_REPO}:$(git rev-parse --short HEAD)"
    
    # Push image
    log_info "Pushing Docker image to ECR..."
    docker push "${ECR_REPO}:latest"
    docker push "${ECR_REPO}:$(git rev-parse --short HEAD)"
    
    # Export image URI for ECS deployment
    export IMAGE_URI="${ECR_REPO}:latest"
    
    log_success "Docker image built and pushed successfully"
}

# Deploy ECS service
deploy_ecs_service() {
    log_info "Deploying ECS service..."
    
    aws cloudformation deploy \
        --template-file aws/cloudformation/ecs-backend.yaml \
        --stack-name "${PROJECT_NAME}-${ENVIRONMENT}-ecs" \
        --parameter-overrides \
            Environment=$ENVIRONMENT \
            ProjectName=$PROJECT_NAME \
            ImageURI=$IMAGE_URI \
            DesiredCount=1 \
        --capabilities CAPABILITY_IAM \
        --region $AWS_REGION
    
    log_success "ECS service deployment completed"
}

# Deploy frontend to S3
deploy_frontend() {
    log_info "Building and deploying frontend..."
    
    # Get S3 bucket name from CloudFormation
    FRONTEND_BUCKET=$(aws cloudformation describe-stacks \
        --stack-name "${PROJECT_NAME}-${ENVIRONMENT}-s3" \
        --query 'Stacks[0].Outputs[?OutputKey==`FrontendBucketName`].OutputValue' \
        --output text \
        --region $AWS_REGION)
    
    # Build frontend
    cd docai
    npm install
    npm run build
    cd ..
    
    # Upload to S3
    aws s3 sync docai/dist/ s3://$FRONTEND_BUCKET/ --delete --region $AWS_REGION
    
    log_success "Frontend deployment completed"
}

# Get deployment information
get_deployment_info() {
    log_info "Getting deployment information..."
    
    # Get ALB URL
    ALB_URL=$(aws cloudformation describe-stacks \
        --stack-name "${PROJECT_NAME}-${ENVIRONMENT}-ecs" \
        --query 'Stacks[0].Outputs[?OutputKey==`LoadBalancerURL`].OutputValue' \
        --output text \
        --region $AWS_REGION)
    
    # Get Frontend URL
    FRONTEND_URL=$(aws cloudformation describe-stacks \
        --stack-name "${PROJECT_NAME}-${ENVIRONMENT}-s3" \
        --query 'Stacks[0].Outputs[?OutputKey==`FrontendBucketWebsiteURL`].OutputValue' \
        --output text \
        --region $AWS_REGION)
    
    echo ""
    log_success "Deployment completed successfully!"
    echo ""
    echo "Deployment Information:"
    echo "======================"
    echo "Environment: $ENVIRONMENT"
    echo "Region: $AWS_REGION"
    echo "Backend API: $ALB_URL"
    echo "Frontend: $FRONTEND_URL"
    echo ""
}

# Main deployment function
main() {
    log_info "Starting DocAI deployment..."
    log_info "Environment: $ENVIRONMENT"
    log_info "Region: $AWS_REGION"
    
    check_prerequisites
    deploy_infrastructure
    build_and_push_image
    deploy_ecs_service
    deploy_frontend
    get_deployment_info
}

# Run main function
main "$@"