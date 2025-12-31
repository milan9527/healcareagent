#!/bin/bash

# Build and push Docker images to ECR for Smart Allergen Cartoonizer
set -e

# Configuration
REGION="us-west-2"
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
ECR_BASE_URI="${ACCOUNT_ID}.dkr.ecr.${REGION}.amazonaws.com"
IMAGE_TAG="${1:-latest}"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${GREEN}🚀 Building and pushing Docker images to ECR${NC}"
echo "Account ID: $ACCOUNT_ID"
echo "Region: $REGION"
echo "Image Tag: $IMAGE_TAG"
echo ""

# Check if AWS CLI is installed
if ! command -v aws &> /dev/null; then
    echo -e "${RED}❌ AWS CLI is not installed. Please install it first.${NC}"
    exit 1
fi

# Check if Docker is running
if ! docker info &> /dev/null; then
    echo -e "${RED}❌ Docker is not running. Please start Docker first.${NC}"
    exit 1
fi

# Login to ECR
echo -e "${YELLOW}🔐 Logging in to Amazon ECR...${NC}"
aws ecr get-login-password --region $REGION | docker login --username AWS --password-stdin $ECR_BASE_URI

if [ $? -ne 0 ]; then
    echo -e "${RED}❌ Failed to login to ECR${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Successfully logged in to ECR${NC}"

# Function to build and push image
build_and_push() {
    local service_name=$1
    local dockerfile_path=$2
    local context_path=$3
    local repo_name=$4
    
    echo -e "${BLUE}📦 Building $service_name image...${NC}"
    
    # Build the image
    docker build -t $service_name:$IMAGE_TAG -f $dockerfile_path $context_path
    
    if [ $? -ne 0 ]; then
        echo -e "${RED}❌ Failed to build $service_name image${NC}"
        return 1
    fi
    
    # Tag for ECR
    local ecr_uri="${ECR_BASE_URI}/${repo_name}:${IMAGE_TAG}"
    docker tag $service_name:$IMAGE_TAG $ecr_uri
    
    echo -e "${BLUE}📤 Pushing $service_name image to ECR...${NC}"
    docker push $ecr_uri
    
    if [ $? -ne 0 ]; then
        echo -e "${RED}❌ Failed to push $service_name image${NC}"
        return 1
    fi
    
    echo -e "${GREEN}✅ Successfully pushed $service_name image: $ecr_uri${NC}"
    
    # Clean up local images to save space
    docker rmi $service_name:$IMAGE_TAG $ecr_uri || true
}

# Build and push Patient Frontend
echo -e "${YELLOW}🏥 Building Patient Frontend...${NC}"
build_and_push "patient-frontend" \
    "frontend/patient-app/Dockerfile" \
    "frontend/patient-app" \
    "smart-allergen-cartoonizer-patient-frontend"

# Build and push Admin Dashboard
echo -e "${YELLOW}👨‍💼 Building Admin Dashboard...${NC}"
build_and_push "admin-dashboard" \
    "frontend/admin-dashboard/Dockerfile" \
    "frontend/admin-dashboard" \
    "smart-allergen-cartoonizer-admin-dashboard"

# Build and push Patient Agent (Backend)
echo -e "${YELLOW}🤖 Building Patient Agent...${NC}"
build_and_push "patient-agent" \
    "Dockerfile.agent" \
    "." \
    "smart-allergen-cartoonizer-patient-agent"

# Build and push Admin API (Backend)
echo -e "${YELLOW}🔧 Building Admin API...${NC}"
build_and_push "admin-api" \
    "Dockerfile.admin" \
    "." \
    "smart-allergen-cartoonizer-admin-api"

echo ""
echo -e "${GREEN}🎉 All images built and pushed successfully!${NC}"
echo ""
echo -e "${YELLOW}📋 Image URIs:${NC}"
echo "Patient Frontend: ${ECR_BASE_URI}/smart-allergen-cartoonizer-patient-frontend:${IMAGE_TAG}"
echo "Admin Dashboard:  ${ECR_BASE_URI}/smart-allergen-cartoonizer-admin-dashboard:${IMAGE_TAG}"
echo "Patient Agent:    ${ECR_BASE_URI}/smart-allergen-cartoonizer-patient-agent:${IMAGE_TAG}"
echo "Admin API:        ${ECR_BASE_URI}/smart-allergen-cartoonizer-admin-api:${IMAGE_TAG}"
echo ""
echo -e "${YELLOW}📝 Next steps:${NC}"
echo "1. Update ECS task definitions with the new image URIs"
echo "2. Deploy or update ECS services"
echo "3. Verify deployment health through ALB health checks"