# Smart Allergen Cartoonizer - ECS Fargate Deployment Guide

## Overview

This guide provides comprehensive instructions for deploying the Smart Allergen Cartoonizer application to AWS ECS Fargate. The deployment includes both frontend (Next.js applications) and backend (AgentCore services) components with Application Load Balancer, auto-scaling, and CloudWatch monitoring.

## Architecture

The ECS Fargate deployment consists of:

- **Frontend Services**: Patient app (port 3000) and Admin dashboard (port 3001)
- **Backend Services**: Patient Agent (port 8000) and Admin API (port 8001) - **UNCHANGED**
- **Application Load Balancer**: Routes traffic to appropriate services
- **Auto-scaling**: CPU and memory-based scaling for all services
- **CloudWatch**: Centralized logging and monitoring
- **ECR**: Container image registry

## Prerequisites

### Required Tools
- AWS CLI v2.x
- Docker Desktop
- Bash shell (Linux/macOS/WSL)

### AWS Permissions
Your AWS user/role needs the following permissions:
- ECS full access
- ECR full access
- Application Load Balancer management
- CloudFormation full access
- IAM role creation
- CloudWatch full access
- VPC and EC2 subnet access

### AWS Resources
- Default VPC with public and private subnets
- ECS Task Execution Role (`ecsTaskExecutionRole`)

## Quick Start

### 1. Clone and Navigate
```bash
cd smart-allergen-cartoonizer
```

### 2. Run Full Deployment
```bash
./infrastructure/scripts/deploy-full-stack.sh
```

This script will:
1. Deploy ECR repositories
2. Build and push Docker images
3. Deploy Application Load Balancer
4. Deploy ECS security groups
5. Deploy ECS services
6. Configure auto-scaling
7. Set up CloudWatch monitoring

### 3. Access Applications
After deployment completes:
- **Patient Frontend**: `http://<ALB-DNS>/`
- **Admin Dashboard**: `http://<ALB-DNS>/admin`
- **CloudWatch Dashboard**: Link provided in deployment output

## Manual Deployment Steps

If you prefer to deploy components individually:

### Step 1: Deploy ECR Repositories
```bash
aws cloudformation deploy \
  --template-file infrastructure/cloudformation/ecr-repositories.yaml \
  --stack-name smart-allergen-cartoonizer-ecr \
  --region us-west-2 \
  --parameter-overrides Environment=prod
```

### Step 2: Build and Push Images
```bash
./infrastructure/scripts/build-and-push-images.sh latest
```

### Step 3: Deploy Application Load Balancer
```bash
# Get VPC ID
VPC_ID=$(aws ec2 describe-vpcs --region us-west-2 --filters "Name=is-default,Values=true" --query 'Vpcs[0].VpcId' --output text)

# Get public subnets
PUBLIC_SUBNETS=$(aws ec2 describe-subnets --region us-west-2 \
  --filters "Name=vpc-id,Values=$VPC_ID" "Name=map-public-ip-on-launch,Values=true" \
  --query 'Subnets[].SubnetId' --output text | tr '\t' ',')

# Deploy ALB
aws cloudformation deploy \
  --template-file infrastructure/cloudformation/alb-template.yaml \
  --stack-name smart-allergen-cartoonizer-alb \
  --region us-west-2 \
  --parameter-overrides VpcId=$VPC_ID PublicSubnetIds=$PUBLIC_SUBNETS Environment=prod
```

### Step 4: Deploy Security Groups
```bash
# Get ALB security group ID
ALB_SG_ID=$(aws cloudformation describe-stacks \
  --stack-name smart-allergen-cartoonizer-alb \
  --region us-west-2 \
  --query 'Stacks[0].Outputs[?OutputKey==`ALBSecurityGroupId`].OutputValue' \
  --output text)

# Deploy security groups
aws cloudformation deploy \
  --template-file infrastructure/cloudformation/ecs-security-groups.yaml \
  --stack-name smart-allergen-cartoonizer-security-groups \
  --region us-west-2 \
  --parameter-overrides VpcId=$VPC_ID ALBSecurityGroupId=$ALB_SG_ID Environment=prod
```

### Step 5: Deploy ECS Services
```bash
# Get required parameters from previous stacks
FRONTEND_SG_ID=$(aws cloudformation describe-stacks \
  --stack-name smart-allergen-cartoonizer-security-groups \
  --region us-west-2 \
  --query 'Stacks[0].Outputs[?OutputKey==`FrontendSecurityGroupId`].OutputValue' \
  --output text)

PATIENT_FRONTEND_TG_ARN=$(aws cloudformation describe-stacks \
  --stack-name smart-allergen-cartoonizer-alb \
  --region us-west-2 \
  --query 'Stacks[0].Outputs[?OutputKey==`PatientFrontendTargetGroupArn`].OutputValue' \
  --output text)

# Deploy ECS services
aws cloudformation deploy \
  --template-file infrastructure/cloudformation/ecs-services.yaml \
  --stack-name smart-allergen-cartoonizer-ecs-services \
  --region us-west-2 \
  --parameter-overrides \
    ClusterName=smart-allergen-cartoonizer \
    VpcId=$VPC_ID \
    PrivateSubnetIds=$PRIVATE_SUBNETS \
    FrontendSecurityGroupId=$FRONTEND_SG_ID \
    PatientFrontendTargetGroupArn=$PATIENT_FRONTEND_TG_ARN \
    # ... additional parameters
```

## Configuration

### Environment Variables

Frontend applications use these environment variables (stored in AWS Secrets Manager):

**Patient Frontend:**
- `NEXT_PUBLIC_COGNITO_USER_POOL_ID`
- `NEXT_PUBLIC_COGNITO_USER_POOL_CLIENT_ID`
- `NEXT_PUBLIC_COGNITO_REGION`
- `NEXT_PUBLIC_AGENT_API_URL`

**Admin Dashboard:**
- `NEXT_PUBLIC_API_URL`
- `NEXT_PUBLIC_COGNITO_USER_POOL_ID`
- `NEXT_PUBLIC_COGNITO_USER_POOL_CLIENT_ID`
- `NEXT_PUBLIC_AWS_REGION`
- `NEXT_PUBLIC_MOCK_MODE`

### Auto-scaling Configuration

**Frontend Services:**
- Min tasks: 2, Max tasks: 10
- CPU threshold: 70%
- Memory threshold: 80%

**Backend Services (Unchanged):**
- Min tasks: 2, Max tasks: 5
- CPU threshold: 60%
- Memory threshold: 75%

### Health Checks

All services have health check endpoints:
- **Frontend**: `/api/health`
- **Patient Agent**: `/ping` (unchanged)
- **Admin API**: `/health` (unchanged)

## Monitoring and Logging

### CloudWatch Dashboard

The deployment creates a comprehensive dashboard showing:
- ECS service CPU and memory utilization
- Running task counts
- ALB request metrics and response times
- Target group health status

### CloudWatch Alarms

Configured alarms for:
- High CPU utilization (>85%)
- High memory utilization (>90%)
- Unhealthy hosts in target groups
- High 5XX error rates
- Cost monitoring

### Log Groups

Each service has its own CloudWatch log group:
- `/ecs/smart-allergen-cartoonizer/patient-frontend`
- `/ecs/smart-allergen-cartoonizer/admin-dashboard`
- `/ecs/smart-allergen-cartoonizer/patient-agent` (unchanged)
- `/ecs/smart-allergen-cartoonizer/admin-api` (unchanged)

## Troubleshooting

### Common Issues

#### 1. Service Won't Start
```bash
# Check service events
aws ecs describe-services \
  --cluster smart-allergen-cartoonizer \
  --services smart-allergen-cartoonizer-patient-frontend \
  --region us-west-2

# Check task definition
aws ecs describe-task-definition \
  --task-definition smart-allergen-cartoonizer-patient-frontend \
  --region us-west-2
```

#### 2. Health Check Failures
```bash
# Check target group health
aws elbv2 describe-target-health \
  --target-group-arn <TARGET_GROUP_ARN> \
  --region us-west-2

# Check container logs
aws logs get-log-events \
  --log-group-name /ecs/smart-allergen-cartoonizer/patient-frontend \
  --log-stream-name <LOG_STREAM_NAME> \
  --region us-west-2
```

#### 3. Load Balancer Issues
```bash
# Check ALB listeners
aws elbv2 describe-listeners \
  --load-balancer-arn <ALB_ARN> \
  --region us-west-2

# Check listener rules
aws elbv2 describe-rules \
  --listener-arn <LISTENER_ARN> \
  --region us-west-2
```

### Debugging Commands

```bash
# List all ECS services
aws ecs list-services --cluster smart-allergen-cartoonizer --region us-west-2

# Get service details
aws ecs describe-services \
  --cluster smart-allergen-cartoonizer \
  --services smart-allergen-cartoonizer-patient-frontend \
  --region us-west-2

# List running tasks
aws ecs list-tasks \
  --cluster smart-allergen-cartoonizer \
  --service-name smart-allergen-cartoonizer-patient-frontend \
  --region us-west-2

# Execute command in running container
aws ecs execute-command \
  --cluster smart-allergen-cartoonizer \
  --task <TASK_ARN> \
  --container patient-frontend \
  --interactive \
  --command "/bin/sh"
```

## Scaling and Performance

### Manual Scaling
```bash
# Scale service manually
aws ecs update-service \
  --cluster smart-allergen-cartoonizer \
  --service smart-allergen-cartoonizer-patient-frontend \
  --desired-count 5 \
  --region us-west-2
```

### Performance Optimization

1. **Resource Allocation**: Adjust CPU and memory in task definitions
2. **Auto-scaling Thresholds**: Modify scaling policies based on usage patterns
3. **Image Optimization**: Use multi-stage Docker builds (already implemented)
4. **CDN**: Consider CloudFront for static assets

## Security

### Network Security
- Services run in private subnets (when available)
- Security groups restrict traffic to necessary ports
- ALB handles SSL termination

### Container Security
- Images scanned for vulnerabilities in ECR
- Non-root user in containers
- Minimal base images (Alpine Linux)

### Access Control
- IAM roles for ECS tasks
- Secrets stored in AWS Secrets Manager
- CloudWatch logs encrypted at rest

## Maintenance

### Updating Applications

1. **Build new images**:
   ```bash
   ./infrastructure/scripts/build-and-push-images.sh v1.1.0
   ```

2. **Update task definitions** with new image URIs

3. **Deploy updated services**:
   ```bash
   aws ecs update-service \
     --cluster smart-allergen-cartoonizer \
     --service smart-allergen-cartoonizer-patient-frontend \
     --force-new-deployment \
     --region us-west-2
   ```

### Backup and Recovery

- **Database**: Aurora PostgreSQL automated backups (unchanged)
- **Images**: ECR lifecycle policies manage image retention
- **Configuration**: CloudFormation templates in version control

## Cost Optimization

### Fargate Spot
- Services configured to use Fargate Spot for cost savings
- 80% Spot, 20% On-Demand capacity

### Resource Right-sizing
- Monitor CloudWatch metrics to optimize CPU/memory allocation
- Use AWS Compute Optimizer recommendations

### Lifecycle Management
- ECR lifecycle policies automatically clean up old images
- CloudWatch log retention set to 30 days

## Support and Monitoring

### Key Metrics to Monitor
- Service CPU and memory utilization
- Task count and scaling events
- ALB response times and error rates
- Target group health status

### Alerting
- SNS topic configured for critical alerts
- Subscribe email/SMS endpoints to receive notifications

### Regular Maintenance Tasks
- Review and update security groups
- Monitor and optimize resource allocation
- Update container images regularly
- Review CloudWatch logs for errors

## AgentCore Preservation

**IMPORTANT**: This deployment preserves all existing AgentCore functionality:
- Patient Agent service remains completely unchanged
- Admin API service remains completely unchanged
- All existing API endpoints work identically
- AgentCore Memory and session management unchanged
- All backend processing logic preserved

The deployment only adds containerization and load balancing without modifying any AgentCore code or functionality.