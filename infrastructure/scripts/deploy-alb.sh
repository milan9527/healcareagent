#!/bin/bash

# Deploy Application Load Balancer for Smart Allergen Cartoonizer
set -e

# Configuration
STACK_NAME="smart-allergen-cartoonizer-alb"
TEMPLATE_FILE="infrastructure/cloudformation/alb-template.yaml"
REGION="us-west-2"
ENVIRONMENT="prod"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}🚀 Deploying Application Load Balancer for Smart Allergen Cartoonizer${NC}"
echo "Stack Name: $STACK_NAME"
echo "Region: $REGION"
echo "Environment: $ENVIRONMENT"
echo ""

# Check if AWS CLI is installed
if ! command -v aws &> /dev/null; then
    echo -e "${RED}❌ AWS CLI is not installed. Please install it first.${NC}"
    exit 1
fi

# Check if template file exists
if [ ! -f "$TEMPLATE_FILE" ]; then
    echo -e "${RED}❌ Template file not found: $TEMPLATE_FILE${NC}"
    exit 1
fi

# Get VPC ID (assuming default VPC for now)
echo -e "${YELLOW}📋 Getting VPC information...${NC}"
VPC_ID=$(aws ec2 describe-vpcs --region $REGION --filters "Name=is-default,Values=true" --query 'Vpcs[0].VpcId' --output text)

if [ "$VPC_ID" == "None" ] || [ -z "$VPC_ID" ]; then
    echo -e "${RED}❌ No default VPC found. Please specify VPC ID manually.${NC}"
    exit 1
fi

echo "Using VPC: $VPC_ID"

# Get public subnet IDs
echo -e "${YELLOW}📋 Getting public subnet information...${NC}"
SUBNET_IDS=$(aws ec2 describe-subnets --region $REGION \
    --filters "Name=vpc-id,Values=$VPC_ID" "Name=map-public-ip-on-launch,Values=true" \
    --query 'Subnets[].SubnetId' --output text | tr '\t' ',')

if [ -z "$SUBNET_IDS" ]; then
    echo -e "${RED}❌ No public subnets found in VPC $VPC_ID${NC}"
    exit 1
fi

echo "Using subnets: $SUBNET_IDS"

# Deploy the stack
echo -e "${YELLOW}🔧 Deploying CloudFormation stack...${NC}"

aws cloudformation deploy \
    --template-file "$TEMPLATE_FILE" \
    --stack-name "$STACK_NAME" \
    --region "$REGION" \
    --parameter-overrides \
        VpcId="$VPC_ID" \
        PublicSubnetIds="$SUBNET_IDS" \
        Environment="$ENVIRONMENT" \
    --capabilities CAPABILITY_IAM \
    --no-fail-on-empty-changeset

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ Application Load Balancer deployed successfully!${NC}"
    
    # Get stack outputs
    echo -e "${YELLOW}📋 Stack Outputs:${NC}"
    aws cloudformation describe-stacks \
        --stack-name "$STACK_NAME" \
        --region "$REGION" \
        --query 'Stacks[0].Outputs[*].[OutputKey,OutputValue]' \
        --output table
    
    # Get ALB DNS name
    ALB_DNS=$(aws cloudformation describe-stacks \
        --stack-name "$STACK_NAME" \
        --region "$REGION" \
        --query 'Stacks[0].Outputs[?OutputKey==`LoadBalancerDNSName`].OutputValue' \
        --output text)
    
    echo ""
    echo -e "${GREEN}🌐 Application Load Balancer URL: http://$ALB_DNS${NC}"
    echo -e "${GREEN}🔗 Admin Dashboard URL: http://$ALB_DNS/admin${NC}"
    echo ""
    echo -e "${YELLOW}📝 Next steps:${NC}"
    echo "1. Deploy ECS services and associate them with the target groups"
    echo "2. Configure SSL certificate for HTTPS (optional)"
    echo "3. Update DNS records to point to the ALB"
    
else
    echo -e "${RED}❌ Failed to deploy Application Load Balancer${NC}"
    exit 1
fi