#!/bin/bash

# Full stack deployment script for Smart Allergen Cartoonizer ECS Fargate
set -e

# Configuration
REGION="us-west-2"
ENVIRONMENT="prod"
STACK_PREFIX="smart-allergen-cartoonizer"
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${GREEN}🚀 Smart Allergen Cartoonizer - Full Stack ECS Fargate Deployment${NC}"
echo "Region: $REGION"
echo "Environment: $ENVIRONMENT"
echo "Account ID: $ACCOUNT_ID"
echo ""

# Check prerequisites
check_prerequisites() {
    echo -e "${YELLOW}🔍 Checking prerequisites...${NC}"
    
    # Check AWS CLI
    if ! command -v aws &> /dev/null; then
        echo -e "${RED}❌ AWS CLI is not installed${NC}"
        exit 1
    fi
    
    # Check Docker
    if ! command -v docker &> /dev/null; then
        echo -e "${RED}❌ Docker is not installed${NC}"
        exit 1
    fi
    
    # Check AWS credentials
    if ! aws sts get-caller-identity &> /dev/null; then
        echo -e "${RED}❌ AWS credentials not configured${NC}"
        exit 1
    fi
    
    echo -e "${GREEN}✅ Prerequisites check passed${NC}"
}

# Deploy CloudFormation stack with better monitoring
deploy_stack() {
    local stack_name=$1
    local template_file=$2
    local parameters=$3
    
    echo -e "${BLUE}📦 Deploying stack: $stack_name${NC}"
    
    # Check if stack exists
    local stack_exists=false
    if aws cloudformation describe-stacks --stack-name "$stack_name" --region "$REGION" &>/dev/null; then
        stack_exists=true
        echo "Stack exists, updating..."
    else
        echo "Creating new stack..."
    fi
    
    # Deploy with no-fail-on-empty-changeset to handle updates gracefully
    aws cloudformation deploy \
        --template-file "$template_file" \
        --stack-name "$stack_name" \
        --region "$REGION" \
        --parameter-overrides $parameters \
        --capabilities CAPABILITY_IAM CAPABILITY_NAMED_IAM \
        --no-fail-on-empty-changeset
    
    local deploy_result=$?
    
    if [ $deploy_result -eq 0 ]; then
        echo -e "${GREEN}✅ Stack deployed successfully: $stack_name${NC}"
    else
        echo -e "${RED}❌ Failed to deploy stack: $stack_name${NC}"
        echo -e "${YELLOW}🔍 Checking stack events for errors...${NC}"
        
        # Show recent failed events
        aws cloudformation describe-stack-events \
            --stack-name "$stack_name" \
            --region "$REGION" \
            --query 'StackEvents[?ResourceStatus==`CREATE_FAILED` || ResourceStatus==`UPDATE_FAILED`].[Timestamp,LogicalResourceId,ResourceStatusReason]' \
            --output table
        
        exit 1
    fi
}

# Wait for stack operation to complete with faster polling
wait_for_stack() {
    local stack_name=$1
    local operation=$2  # CREATE or UPDATE
    
    echo -e "${YELLOW}⏳ Waiting for stack $operation to complete...${NC}"
    
    local max_attempts=60  # 5 minutes max
    local attempt=0
    
    while [ $attempt -lt $max_attempts ]; do
        local status=$(aws cloudformation describe-stacks \
            --stack-name "$stack_name" \
            --region "$REGION" \
            --query 'Stacks[0].StackStatus' \
            --output text 2>/dev/null)
        
        case $status in
            *_COMPLETE)
                echo -e "${GREEN}✅ Stack $operation completed successfully${NC}"
                return 0
                ;;
            *_FAILED | *_ROLLBACK_*)
                echo -e "${RED}❌ Stack $operation failed with status: $status${NC}"
                return 1
                ;;
            *_IN_PROGRESS)
                echo -n "."
                ;;
        esac
        
        sleep 5
        ((attempt++))
    done
    
    echo -e "${RED}❌ Timeout waiting for stack $operation${NC}"
    return 1
}

# Get stack output
get_stack_output() {
    local stack_name=$1
    local output_key=$2
    
    aws cloudformation describe-stacks \
        --stack-name "$stack_name" \
        --region "$REGION" \
        --query "Stacks[0].Outputs[?OutputKey=='$output_key'].OutputValue" \
        --output text
}

# Main deployment process
main() {
    check_prerequisites
    
    echo -e "${YELLOW}📋 Starting deployment process...${NC}"
    
    # Step 1: Check existing ECR repositories or create new ones
    echo -e "${BLUE}1️⃣ Checking ECR repositories...${NC}"
    
    # Check if repositories exist, if not deploy them
    if ! aws ecr describe-repositories --repository-names smart-allergen-cartoonizer-patient-frontend --region $REGION &>/dev/null; then
        echo "Creating new ECR repositories..."
        deploy_stack \
            "${STACK_PREFIX}-ecr" \
            "infrastructure/cloudformation/ecr-repositories.yaml" \
            "Environment=$ENVIRONMENT"
    else
        echo "Using existing ECR repositories..."
    fi
    
    # Step 2: Build and push Docker images
    echo -e "${BLUE}2️⃣ Building and pushing Docker images...${NC}"
    ./infrastructure/scripts/build-and-push-images.sh latest
    
    # Step 3: Get VPC information
    echo -e "${BLUE}3️⃣ Getting VPC information...${NC}"
    VPC_ID=$(aws ec2 describe-vpcs --region $REGION --filters "Name=is-default,Values=true" --query 'Vpcs[0].VpcId' --output text)
    
    if [ "$VPC_ID" == "None" ] || [ -z "$VPC_ID" ]; then
        echo -e "${RED}❌ No default VPC found${NC}"
        exit 1
    fi
    
    # Get public subnets for ALB
    PUBLIC_SUBNETS=$(aws ec2 describe-subnets --region $REGION \
        --filters "Name=vpc-id,Values=$VPC_ID" "Name=map-public-ip-on-launch,Values=true" \
        --query 'Subnets[].SubnetId' --output text | tr '\t' ',')
    
    # Get private subnets for ECS services
    PRIVATE_SUBNETS=$(aws ec2 describe-subnets --region $REGION \
        --filters "Name=vpc-id,Values=$VPC_ID" "Name=map-public-ip-on-launch,Values=false" \
        --query 'Subnets[].SubnetId' --output text | tr '\t' ',')
    
    # If no private subnets, use public subnets
    if [ -z "$PRIVATE_SUBNETS" ]; then
        PRIVATE_SUBNETS=$PUBLIC_SUBNETS
        echo -e "${YELLOW}⚠️ No private subnets found, using public subnets for ECS services${NC}"
    fi
    
    echo "VPC ID: $VPC_ID"
    echo "Public Subnets: $PUBLIC_SUBNETS"
    echo "Private Subnets: $PRIVATE_SUBNETS"
    
    # Step 4: Deploy Application Load Balancer
    echo -e "${BLUE}4️⃣ Deploying Application Load Balancer...${NC}"
    deploy_stack \
        "${STACK_PREFIX}-alb" \
        "infrastructure/cloudformation/alb-template.yaml" \
        "VpcId=$VPC_ID PublicSubnetIds=$PUBLIC_SUBNETS Environment=$ENVIRONMENT"
    
    # Get ALB security group ID
    ALB_SG_ID=$(get_stack_output "${STACK_PREFIX}-alb" "ALBSecurityGroupId")
    
    # Step 5: Deploy ECS Security Groups
    echo -e "${BLUE}5️⃣ Deploying ECS Security Groups...${NC}"
    deploy_stack \
        "${STACK_PREFIX}-security-groups" \
        "infrastructure/cloudformation/ecs-security-groups.yaml" \
        "VpcId=$VPC_ID ALBSecurityGroupId=$ALB_SG_ID Environment=$ENVIRONMENT"
    
    # Get security group IDs
    FRONTEND_SG_ID=$(get_stack_output "${STACK_PREFIX}-security-groups" "FrontendSecurityGroupId")
    BACKEND_SG_ID=$(get_stack_output "${STACK_PREFIX}-security-groups" "BackendSecurityGroupId")
    
    # Get target group ARNs
    PATIENT_FRONTEND_TG_ARN=$(get_stack_output "${STACK_PREFIX}-alb" "PatientFrontendTargetGroupArn")
    ADMIN_DASHBOARD_TG_ARN=$(get_stack_output "${STACK_PREFIX}-alb" "AdminDashboardTargetGroupArn")
    
    # Get ECR repository URIs
    if aws cloudformation describe-stacks --stack-name "${STACK_PREFIX}-ecr" --region $REGION &>/dev/null; then
        PATIENT_FRONTEND_REPO_URI=$(get_stack_output "${STACK_PREFIX}-ecr" "PatientFrontendRepositoryUri")
        ADMIN_DASHBOARD_REPO_URI=$(get_stack_output "${STACK_PREFIX}-ecr" "AdminDashboardRepositoryUri")
    else
        # Use existing repositories
        PATIENT_FRONTEND_REPO_URI="${ACCOUNT_ID}.dkr.ecr.${REGION}.amazonaws.com/smart-allergen-cartoonizer-patient-frontend"
        ADMIN_DASHBOARD_REPO_URI="${ACCOUNT_ID}.dkr.ecr.${REGION}.amazonaws.com/smart-allergen-cartoonizer-admin-dashboard"
    fi
    
    # Step 6: Deploy ECS Services
    echo -e "${BLUE}6️⃣ Deploying ECS Services...${NC}"
    deploy_stack \
        "${STACK_PREFIX}-ecs-services" \
        "infrastructure/cloudformation/ecs-services.yaml" \
        "ClusterName=$STACK_PREFIX VpcId=$VPC_ID PrivateSubnetIds=$PRIVATE_SUBNETS FrontendSecurityGroupId=$FRONTEND_SG_ID PatientFrontendTargetGroupArn=$PATIENT_FRONTEND_TG_ARN AdminDashboardTargetGroupArn=$ADMIN_DASHBOARD_TG_ARN PatientFrontendImageUri=${PATIENT_FRONTEND_REPO_URI}:latest AdminDashboardImageUri=${ADMIN_DASHBOARD_REPO_URI}:latest ExecutionRoleArn=arn:aws:iam::${ACCOUNT_ID}:role/ecsTaskExecutionRole TaskRoleArn=arn:aws:iam::${ACCOUNT_ID}:role/ecsTaskExecutionRole Environment=$ENVIRONMENT"
    
    # Step 7: Deploy Auto-scaling
    echo -e "${BLUE}7️⃣ Deploying Auto-scaling policies...${NC}"
    deploy_stack \
        "${STACK_PREFIX}-autoscaling" \
        "infrastructure/cloudformation/ecs-autoscaling.yaml" \
        "ClusterName=$STACK_PREFIX Environment=$ENVIRONMENT"
    
    # Step 8: Deploy CloudWatch Monitoring
    echo -e "${BLUE}8️⃣ Deploying CloudWatch monitoring...${NC}"
    ALB_FULL_NAME=$(get_stack_output "${STACK_PREFIX}-alb" "LoadBalancerArn" | cut -d'/' -f2-)
    deploy_stack \
        "${STACK_PREFIX}-monitoring" \
        "infrastructure/cloudformation/cloudwatch-monitoring.yaml" \
        "ClusterName=$STACK_PREFIX LoadBalancerFullName=$ALB_FULL_NAME Environment=$ENVIRONMENT"
    
    # Get final outputs
    ALB_DNS=$(get_stack_output "${STACK_PREFIX}-alb" "LoadBalancerDNSName")
    DASHBOARD_URL=$(get_stack_output "${STACK_PREFIX}-monitoring" "DashboardURL")
    
    echo ""
    echo -e "${GREEN}🎉 Deployment completed successfully!${NC}"
    echo ""
    echo -e "${YELLOW}📋 Deployment Summary:${NC}"
    echo "Application Load Balancer: http://$ALB_DNS"
    echo "Patient Frontend: http://$ALB_DNS"
    echo "Admin Dashboard: http://$ALB_DNS/admin"
    echo "CloudWatch Dashboard: $DASHBOARD_URL"
    echo ""
    echo -e "${YELLOW}📝 Next Steps:${NC}"
    echo "1. Configure DNS records to point to the ALB"
    echo "2. Set up SSL certificate for HTTPS (optional)"
    echo "3. Configure environment variables in AWS Secrets Manager"
    echo "4. Monitor the deployment through CloudWatch dashboard"
    echo ""
    echo -e "${BLUE}🔍 To check service status:${NC}"
    echo "aws ecs describe-services --cluster $STACK_PREFIX --services ${STACK_PREFIX}-patient-frontend ${STACK_PREFIX}-admin-dashboard --region $REGION"
}

# Run main function
main "$@"