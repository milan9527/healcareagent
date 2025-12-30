#!/bin/bash

# Update ECS task definitions with Cognito configuration
set -e

# Configuration
REGION="us-west-2"
CLUSTER_NAME="smart-allergen-cartoonizer"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${GREEN}🔧 Updating ECS Task Definitions with Cognito Configuration${NC}"
echo "Region: $REGION"
echo "Cluster: $CLUSTER_NAME"
echo ""

# Function to register task definition and update service
update_service() {
    local task_def_file=$1
    local service_name=$2
    
    echo -e "${BLUE}📝 Registering new task definition from $task_def_file${NC}"
    
    # Register new task definition
    local task_def_arn=$(aws ecs register-task-definition \
        --cli-input-json file://$task_def_file \
        --region $REGION \
        --query 'taskDefinition.taskDefinitionArn' \
        --output text)
    
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}✅ Task definition registered: $task_def_arn${NC}"
        
        # Update service to use new task definition
        echo -e "${BLUE}🔄 Updating service $service_name${NC}"
        
        aws ecs update-service \
            --cluster $CLUSTER_NAME \
            --service $service_name \
            --task-definition $task_def_arn \
            --region $REGION \
            --query 'service.serviceName' \
            --output text
        
        if [ $? -eq 0 ]; then
            echo -e "${GREEN}✅ Service $service_name updated successfully${NC}"
            
            # Wait for service to stabilize
            echo -e "${YELLOW}⏳ Waiting for service to stabilize...${NC}"
            aws ecs wait services-stable \
                --cluster $CLUSTER_NAME \
                --services $service_name \
                --region $REGION
            
            if [ $? -eq 0 ]; then
                echo -e "${GREEN}✅ Service $service_name is now stable${NC}"
            else
                echo -e "${YELLOW}⚠️ Service update may still be in progress${NC}"
            fi
        else
            echo -e "${RED}❌ Failed to update service $service_name${NC}"
            return 1
        fi
    else
        echo -e "${RED}❌ Failed to register task definition from $task_def_file${NC}"
        return 1
    fi
}

# Check if services exist
check_service_exists() {
    local service_name=$1
    
    aws ecs describe-services \
        --cluster $CLUSTER_NAME \
        --services $service_name \
        --region $REGION \
        --query 'services[0].serviceName' \
        --output text 2>/dev/null
}

# Main execution
main() {
    echo -e "${YELLOW}🔍 Checking if services exist...${NC}"
    
    # Update patient frontend service
    if [ "$(check_service_exists "${CLUSTER_NAME}-patient-frontend")" != "None" ]; then
        echo -e "${BLUE}1️⃣ Updating Patient Frontend Service${NC}"
        update_service "patient-frontend-task-def.json" "${CLUSTER_NAME}-patient-frontend"
    else
        echo -e "${YELLOW}⚠️ Patient frontend service not found, skipping...${NC}"
    fi
    
    echo ""
    
    # Update admin dashboard service
    if [ "$(check_service_exists "${CLUSTER_NAME}-admin-dashboard")" != "None" ]; then
        echo -e "${BLUE}2️⃣ Updating Admin Dashboard Service${NC}"
        update_service "admin-dashboard-task-def.json" "${CLUSTER_NAME}-admin-dashboard"
    else
        echo -e "${YELLOW}⚠️ Admin dashboard service not found, skipping...${NC}"
    fi
    
    echo ""
    echo -e "${GREEN}🎉 Task definition updates completed!${NC}"
    echo ""
    echo -e "${YELLOW}📋 Summary:${NC}"
    echo "- Added Cognito environment variables to frontend containers"
    echo "- Updated ECS services to use new task definitions"
    echo "- Services should now have proper authentication configuration"
    echo ""
    echo -e "${BLUE}🔍 To check service status:${NC}"
    echo "aws ecs describe-services --cluster $CLUSTER_NAME --services ${CLUSTER_NAME}-patient-frontend ${CLUSTER_NAME}-admin-dashboard --region $REGION"
    echo ""
    echo -e "${BLUE}🌐 Your application should now be accessible at:${NC}"
    echo "http://sac-prod-alb-1929108741.us-west-2.elb.amazonaws.com/"
}

# Run main function
main "$@"