#!/bin/bash

# Complete ECS Fargate Deployment Validation Script
set -e

# Configuration
REGION="us-west-2"
CLUSTER_NAME="smart-allergen-cartoonizer"
STACK_PREFIX="smart-allergen-cartoonizer"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${GREEN}🔍 Smart Allergen Cartoonizer - ECS Fargate Deployment Validation${NC}"
echo "Region: $REGION"
echo "Cluster: $CLUSTER_NAME"
echo ""

# Validation results
VALIDATION_RESULTS=()
TOTAL_CHECKS=0
PASSED_CHECKS=0

# Function to log validation result
log_validation() {
    local check_name=$1
    local status=$2
    local message=$3
    
    TOTAL_CHECKS=$((TOTAL_CHECKS + 1))
    
    if [ "$status" = "PASS" ]; then
        echo -e "${GREEN}✅ $check_name: $message${NC}"
        PASSED_CHECKS=$((PASSED_CHECKS + 1))
        VALIDATION_RESULTS+=("PASS: $check_name - $message")
    else
        echo -e "${RED}❌ $check_name: $message${NC}"
        VALIDATION_RESULTS+=("FAIL: $check_name - $message")
    fi
}

# Function to get stack output
get_stack_output() {
    local stack_name=$1
    local output_key=$2
    
    aws cloudformation describe-stacks \
        --stack-name "$stack_name" \
        --region "$REGION" \
        --query "Stacks[0].Outputs[?OutputKey=='$output_key'].OutputValue" \
        --output text 2>/dev/null || echo ""
}

# Function to check if stack exists
stack_exists() {
    local stack_name=$1
    aws cloudformation describe-stacks --stack-name "$stack_name" --region "$REGION" &>/dev/null
}

echo -e "${YELLOW}📋 Validating CloudFormation Stacks...${NC}"

# Check ECR stack
if stack_exists "${STACK_PREFIX}-ecr"; then
    log_validation "ECR Stack" "PASS" "Stack exists and is deployed"
else
    log_validation "ECR Stack" "FAIL" "Stack not found"
fi

# Check ALB stack
if stack_exists "${STACK_PREFIX}-alb"; then
    ALB_DNS=$(get_stack_output "${STACK_PREFIX}-alb" "LoadBalancerDNSName")
    if [ -n "$ALB_DNS" ]; then
        log_validation "ALB Stack" "PASS" "Stack exists with DNS: $ALB_DNS"
    else
        log_validation "ALB Stack" "FAIL" "Stack exists but no DNS name found"
    fi
else
    log_validation "ALB Stack" "FAIL" "Stack not found"
fi

# Check Security Groups stack
if stack_exists "${STACK_PREFIX}-security-groups"; then
    log_validation "Security Groups Stack" "PASS" "Stack exists and is deployed"
else
    log_validation "Security Groups Stack" "FAIL" "Stack not found"
fi

# Check ECS Services stack
if stack_exists "${STACK_PREFIX}-ecs-services"; then
    log_validation "ECS Services Stack" "PASS" "Stack exists and is deployed"
else
    log_validation "ECS Services Stack" "FAIL" "Stack not found"
fi

# Check Auto-scaling stack
if stack_exists "${STACK_PREFIX}-autoscaling"; then
    log_validation "Auto-scaling Stack" "PASS" "Stack exists and is deployed"
else
    log_validation "Auto-scaling Stack" "FAIL" "Stack not found"
fi

# Check Monitoring stack
if stack_exists "${STACK_PREFIX}-monitoring"; then
    log_validation "Monitoring Stack" "PASS" "Stack exists and is deployed"
else
    log_validation "Monitoring Stack" "FAIL" "Stack not found"
fi

echo -e "\n${YELLOW}🏗️ Validating ECS Cluster and Services...${NC}"

# Check ECS cluster
CLUSTER_STATUS=$(aws ecs describe-clusters --clusters "$CLUSTER_NAME" --region "$REGION" --query 'clusters[0].status' --output text 2>/dev/null || echo "NOT_FOUND")

if [ "$CLUSTER_STATUS" = "ACTIVE" ]; then
    log_validation "ECS Cluster" "PASS" "Cluster is active"
    
    # Get cluster statistics
    ACTIVE_SERVICES=$(aws ecs describe-clusters --clusters "$CLUSTER_NAME" --region "$REGION" --query 'clusters[0].activeServicesCount' --output text)
    RUNNING_TASKS=$(aws ecs describe-clusters --clusters "$CLUSTER_NAME" --region "$REGION" --query 'clusters[0].runningTasksCount' --output text)
    
    echo -e "${BLUE}    Active Services: $ACTIVE_SERVICES${NC}"
    echo -e "${BLUE}    Running Tasks: $RUNNING_TASKS${NC}"
else
    log_validation "ECS Cluster" "FAIL" "Cluster not found or not active"
fi

# Check individual services
SERVICES=("${CLUSTER_NAME}-patient-frontend" "${CLUSTER_NAME}-admin-dashboard")

for service in "${SERVICES[@]}"; do
    SERVICE_STATUS=$(aws ecs describe-services --cluster "$CLUSTER_NAME" --services "$service" --region "$REGION" --query 'services[0].status' --output text 2>/dev/null || echo "NOT_FOUND")
    
    if [ "$SERVICE_STATUS" = "ACTIVE" ]; then
        DESIRED_COUNT=$(aws ecs describe-services --cluster "$CLUSTER_NAME" --services "$service" --region "$REGION" --query 'services[0].desiredCount' --output text)
        RUNNING_COUNT=$(aws ecs describe-services --cluster "$CLUSTER_NAME" --services "$service" --region "$REGION" --query 'services[0].runningCount' --output text)
        
        if [ "$DESIRED_COUNT" = "$RUNNING_COUNT" ] && [ "$RUNNING_COUNT" -gt 0 ]; then
            log_validation "Service: $service" "PASS" "Service active with $RUNNING_COUNT/$DESIRED_COUNT tasks running"
        else
            log_validation "Service: $service" "FAIL" "Service active but task count mismatch: $RUNNING_COUNT/$DESIRED_COUNT"
        fi
    else
        log_validation "Service: $service" "FAIL" "Service not found or not active"
    fi
done

echo -e "\n${YELLOW}🎯 Validating Target Groups and Health Checks...${NC}"

# Get target group ARNs
PATIENT_TG_ARN=$(get_stack_output "${STACK_PREFIX}-alb" "PatientFrontendTargetGroupArn")
ADMIN_TG_ARN=$(get_stack_output "${STACK_PREFIX}-alb" "AdminDashboardTargetGroupArn")

# Check target group health
check_target_group_health() {
    local tg_arn=$1
    local tg_name=$2
    
    if [ -n "$tg_arn" ]; then
        HEALTHY_TARGETS=$(aws elbv2 describe-target-health --target-group-arn "$tg_arn" --region "$REGION" --query 'TargetHealthDescriptions[?TargetHealth.State==`healthy`]' --output json | jq length 2>/dev/null || echo "0")
        TOTAL_TARGETS=$(aws elbv2 describe-target-health --target-group-arn "$tg_arn" --region "$REGION" --query 'TargetHealthDescriptions' --output json | jq length 2>/dev/null || echo "0")
        
        if [ "$HEALTHY_TARGETS" -gt 0 ] && [ "$HEALTHY_TARGETS" = "$TOTAL_TARGETS" ]; then
            log_validation "Target Group: $tg_name" "PASS" "$HEALTHY_TARGETS/$TOTAL_TARGETS targets healthy"
        elif [ "$TOTAL_TARGETS" -gt 0 ]; then
            log_validation "Target Group: $tg_name" "FAIL" "Only $HEALTHY_TARGETS/$TOTAL_TARGETS targets healthy"
        else
            log_validation "Target Group: $tg_name" "FAIL" "No targets registered"
        fi
    else
        log_validation "Target Group: $tg_name" "FAIL" "Target group ARN not found"
    fi
}

check_target_group_health "$PATIENT_TG_ARN" "Patient Frontend"
check_target_group_health "$ADMIN_TG_ARN" "Admin Dashboard"

echo -e "\n${YELLOW}🔍 Validating ECR Repositories...${NC}"

# Check ECR repositories
REPOSITORIES=("smart-allergen-cartoonizer/patient-frontend" "smart-allergen-cartoonizer/admin-dashboard")

for repo in "${REPOSITORIES[@]}"; do
    REPO_EXISTS=$(aws ecr describe-repositories --repository-names "$repo" --region "$REGION" --query 'repositories[0].repositoryName' --output text 2>/dev/null || echo "NOT_FOUND")
    
    if [ "$REPO_EXISTS" = "$repo" ]; then
        IMAGE_COUNT=$(aws ecr describe-images --repository-name "$repo" --region "$REGION" --query 'imageDetails' --output json | jq length 2>/dev/null || echo "0")
        log_validation "ECR Repository: $repo" "PASS" "Repository exists with $IMAGE_COUNT images"
    else
        log_validation "ECR Repository: $repo" "FAIL" "Repository not found"
    fi
done

echo -e "\n${YELLOW}📊 Validating Auto-scaling Configuration...${NC}"

# Check auto-scaling targets
SCALABLE_TARGETS=$(aws application-autoscaling describe-scalable-targets --service-namespace ecs --region "$REGION" --query "ScalableTargets[?contains(ResourceId, '$CLUSTER_NAME')]" --output json | jq length 2>/dev/null || echo "0")

if [ "$SCALABLE_TARGETS" -gt 0 ]; then
    log_validation "Auto-scaling Targets" "PASS" "$SCALABLE_TARGETS scalable targets configured"
else
    log_validation "Auto-scaling Targets" "FAIL" "No auto-scaling targets found"
fi

# Check scaling policies
SCALING_POLICIES=$(aws application-autoscaling describe-scaling-policies --service-namespace ecs --region "$REGION" --query "ScalingPolicies[?contains(ResourceId, '$CLUSTER_NAME')]" --output json | jq length 2>/dev/null || echo "0")

if [ "$SCALING_POLICIES" -gt 0 ]; then
    log_validation "Scaling Policies" "PASS" "$SCALING_POLICIES scaling policies configured"
else
    log_validation "Scaling Policies" "FAIL" "No scaling policies found"
fi

echo -e "\n${YELLOW}📈 Validating CloudWatch Monitoring...${NC}"

# Check CloudWatch dashboard
DASHBOARD_EXISTS=$(aws cloudwatch list-dashboards --region "$REGION" --query "DashboardEntries[?DashboardName=='${CLUSTER_NAME}-monitoring'].DashboardName" --output text 2>/dev/null || echo "")

if [ -n "$DASHBOARD_EXISTS" ]; then
    log_validation "CloudWatch Dashboard" "PASS" "Dashboard exists: ${CLUSTER_NAME}-monitoring"
else
    log_validation "CloudWatch Dashboard" "FAIL" "Dashboard not found"
fi

# Check CloudWatch alarms
ALARMS_COUNT=$(aws cloudwatch describe-alarms --region "$REGION" --query "MetricAlarms[?contains(AlarmName, '$CLUSTER_NAME')]" --output json | jq length 2>/dev/null || echo "0")

if [ "$ALARMS_COUNT" -gt 0 ]; then
    log_validation "CloudWatch Alarms" "PASS" "$ALARMS_COUNT alarms configured"
else
    log_validation "CloudWatch Alarms" "FAIL" "No alarms found"
fi

# Check log groups
LOG_GROUPS_COUNT=$(aws logs describe-log-groups --region "$REGION" --log-group-name-prefix "/ecs/$CLUSTER_NAME" --query 'logGroups' --output json | jq length 2>/dev/null || echo "0")

if [ "$LOG_GROUPS_COUNT" -gt 0 ]; then
    log_validation "CloudWatch Log Groups" "PASS" "$LOG_GROUPS_COUNT log groups found"
else
    log_validation "CloudWatch Log Groups" "FAIL" "No log groups found"
fi

echo -e "\n${YELLOW}🌐 Running API Compatibility Tests...${NC}"

# Run compatibility tests if ALB DNS is available
if [ -n "$ALB_DNS" ]; then
    echo -e "${BLUE}Running compatibility tests against: $ALB_DNS${NC}"
    
    if [ -f "test_ecs_deployment_compatibility.py" ]; then
        if python3 test_ecs_deployment_compatibility.py "$ALB_DNS"; then
            log_validation "API Compatibility Tests" "PASS" "All compatibility tests passed"
        else
            log_validation "API Compatibility Tests" "FAIL" "Some compatibility tests failed"
        fi
    else
        log_validation "API Compatibility Tests" "FAIL" "Compatibility test script not found"
    fi
else
    log_validation "API Compatibility Tests" "FAIL" "ALB DNS not available for testing"
fi

echo -e "\n${YELLOW}💰 Validating Cost Optimization...${NC}"

# Check Fargate capacity providers
CAPACITY_PROVIDERS=$(aws ecs describe-clusters --clusters "$CLUSTER_NAME" --region "$REGION" --query 'clusters[0].capacityProviders' --output json 2>/dev/null || echo "[]")

if echo "$CAPACITY_PROVIDERS" | jq -r '.[]' | grep -q "FARGATE_SPOT"; then
    log_validation "Fargate Spot Configuration" "PASS" "Fargate Spot enabled for cost optimization"
else
    log_validation "Fargate Spot Configuration" "FAIL" "Fargate Spot not configured"
fi

# Summary
echo -e "\n" + "=" * 80
echo -e "${BLUE}📊 Validation Summary${NC}"
echo "=" * 80

SUCCESS_RATE=$((PASSED_CHECKS * 100 / TOTAL_CHECKS))

echo -e "Total Checks: $TOTAL_CHECKS"
echo -e "Passed: ${GREEN}$PASSED_CHECKS ✅${NC}"
echo -e "Failed: ${RED}$((TOTAL_CHECKS - PASSED_CHECKS)) ❌${NC}"
echo -e "Success Rate: ${SUCCESS_RATE}%"

if [ $SUCCESS_RATE -ge 90 ]; then
    echo -e "\n${GREEN}🎉 ECS Fargate deployment validation PASSED!${NC}"
    echo -e "${GREEN}The system is ready for production use.${NC}"
    
    if [ -n "$ALB_DNS" ]; then
        echo -e "\n${YELLOW}🌐 Access URLs:${NC}"
        echo -e "Patient Frontend: ${BLUE}http://$ALB_DNS/${NC}"
        echo -e "Admin Dashboard: ${BLUE}http://$ALB_DNS/admin${NC}"
        
        if stack_exists "${STACK_PREFIX}-monitoring"; then
            DASHBOARD_URL=$(get_stack_output "${STACK_PREFIX}-monitoring" "DashboardURL")
            if [ -n "$DASHBOARD_URL" ]; then
                echo -e "CloudWatch Dashboard: ${BLUE}$DASHBOARD_URL${NC}"
            fi
        fi
    fi
    
    exit 0
elif [ $SUCCESS_RATE -ge 70 ]; then
    echo -e "\n${YELLOW}⚠️ ECS Fargate deployment validation completed with warnings.${NC}"
    echo -e "${YELLOW}Some non-critical checks failed. Review the results above.${NC}"
    exit 1
else
    echo -e "\n${RED}❌ ECS Fargate deployment validation FAILED!${NC}"
    echo -e "${RED}Critical issues found. Please review and fix the failed checks.${NC}"
    
    echo -e "\n${RED}Failed Checks:${NC}"
    for result in "${VALIDATION_RESULTS[@]}"; do
        if [[ $result == FAIL:* ]]; then
            echo -e "${RED}  - ${result#FAIL: }${NC}"
        fi
    done
    
    exit 2
fi