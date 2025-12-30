#!/bin/bash

# Build and push frontend Docker images with Cognito configuration
set -e

# Configuration
REGION="us-west-2"
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
ECR_BASE_URI="${ACCOUNT_ID}.dkr.ecr.${REGION}.amazonaws.com"
IMAGE_TAG="${1:-latest}"

# Cognito Configuration
COGNITO_USER_POOL_ID="us-west-2_39oPizCrq"
COGNITO_CLIENT_ID="7hhcfo763om383tpu2phultv0o"
COGNITO_REGION="us-west-2"
MOCK_MODE="false"
API_URL="http://sac-prod-alb-1929108741.us-west-2.elb.amazonaws.com/api/admin"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${GREEN}🚀 Building frontend images with Cognito configuration${NC}"
echo "Account ID: $ACCOUNT_ID"
echo "Region: $REGION"
echo "Image Tag: $IMAGE_TAG"
echo "Cognito User Pool: $COGNITO_USER_POOL_ID"
echo ""

# Login to ECR
echo -e "${YELLOW}🔐 Logging in to Amazon ECR...${NC}"
aws ecr get-login-password --region $REGION | docker login --username AWS --password-stdin $ECR_BASE_URI

if [ $? -ne 0 ]; then
    echo -e "${RED}❌ Failed to login to ECR${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Successfully logged in to ECR${NC}"

# Build Patient Frontend with Cognito config
echo -e "${BLUE}📦 Building Patient Frontend with Cognito configuration...${NC}"
docker build \
    --platform linux/amd64 \
    --build-arg NEXT_PUBLIC_COGNITO_USER_POOL_ID=$COGNITO_USER_POOL_ID \
    --build-arg NEXT_PUBLIC_COGNITO_USER_POOL_CLIENT_ID=$COGNITO_CLIENT_ID \
    --build-arg NEXT_PUBLIC_COGNITO_REGION=$COGNITO_REGION \
    --build-arg NEXT_PUBLIC_MOCK_MODE=$MOCK_MODE \
    -t patient-frontend:$IMAGE_TAG \
    -f frontend/patient-app/Dockerfile \
    frontend/patient-app

if [ $? -ne 0 ]; then
    echo -e "${RED}❌ Failed to build patient frontend image${NC}"
    exit 1
fi

# Tag and push Patient Frontend
PATIENT_ECR_URI="${ECR_BASE_URI}/smart-allergen-cartoonizer-patient-frontend:${IMAGE_TAG}"
docker tag patient-frontend:$IMAGE_TAG $PATIENT_ECR_URI

echo -e "${BLUE}📤 Pushing Patient Frontend image to ECR...${NC}"
docker push $PATIENT_ECR_URI

if [ $? -ne 0 ]; then
    echo -e "${RED}❌ Failed to push patient frontend image${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Successfully pushed Patient Frontend: $PATIENT_ECR_URI${NC}"

# Build Admin Dashboard with Cognito config
echo -e "${BLUE}📦 Building Admin Dashboard with Cognito configuration...${NC}"
docker build \
    --platform linux/amd64 \
    --build-arg NEXT_PUBLIC_COGNITO_USER_POOL_ID=$COGNITO_USER_POOL_ID \
    --build-arg NEXT_PUBLIC_COGNITO_USER_POOL_CLIENT_ID=$COGNITO_CLIENT_ID \
    --build-arg NEXT_PUBLIC_COGNITO_REGION=$COGNITO_REGION \
    --build-arg NEXT_PUBLIC_MOCK_MODE=$MOCK_MODE \
    --build-arg NEXT_PUBLIC_API_URL=$API_URL \
    -t admin-dashboard:$IMAGE_TAG \
    -f frontend/admin-dashboard/Dockerfile \
    frontend/admin-dashboard

if [ $? -ne 0 ]; then
    echo -e "${RED}❌ Failed to build admin dashboard image${NC}"
    exit 1
fi

# Tag and push Admin Dashboard
ADMIN_ECR_URI="${ECR_BASE_URI}/smart-allergen-cartoonizer-admin-dashboard:${IMAGE_TAG}"
docker tag admin-dashboard:$IMAGE_TAG $ADMIN_ECR_URI

echo -e "${BLUE}📤 Pushing Admin Dashboard image to ECR...${NC}"
docker push $ADMIN_ECR_URI

if [ $? -ne 0 ]; then
    echo -e "${RED}❌ Failed to push admin dashboard image${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Successfully pushed Admin Dashboard: $ADMIN_ECR_URI${NC}"

# Clean up local images
docker rmi patient-frontend:$IMAGE_TAG $PATIENT_ECR_URI || true
docker rmi admin-dashboard:$IMAGE_TAG $ADMIN_ECR_URI || true

echo ""
echo -e "${GREEN}🎉 Frontend images built and pushed successfully with Cognito configuration!${NC}"
echo ""
echo -e "${YELLOW}📋 Image URIs:${NC}"
echo "Patient Frontend: $PATIENT_ECR_URI"
echo "Admin Dashboard:  $ADMIN_ECR_URI"
echo ""
echo -e "${YELLOW}📝 Next steps:${NC}"
echo "1. Update ECS services to use the new images"
echo "2. Wait for deployment to complete"
echo "3. Test authentication at: http://sac-prod-alb-1929108741.us-west-2.elb.amazonaws.com/"