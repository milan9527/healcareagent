# Smart Allergen Cartoonizer - ECS Fargate Infrastructure

## Overview

This directory contains all the infrastructure code and deployment scripts for deploying the Smart Allergen Cartoonizer application to AWS ECS Fargate. The deployment preserves all existing AgentCore functionality while adding containerization, load balancing, auto-scaling, and comprehensive monitoring.

## 🏗️ Architecture

```
Internet → ALB → ECS Fargate Services → AgentCore (Unchanged)
                     ↓
                CloudWatch Monitoring
```

### Components Deployed

- **Frontend Services** (NEW):
  - Patient Frontend (Next.js) - Port 3000
  - Admin Dashboard (Next.js) - Port 3001

- **Backend Services** (UNCHANGED):
  - Patient Agent (AgentCore) - Port 8000
  - Admin API - Port 8001

- **Infrastructure**:
  - Application Load Balancer with SSL termination
  - ECS Fargate cluster with auto-scaling
  - ECR repositories for container images
  - CloudWatch monitoring and alerting
  - Security groups and networking

## 📁 Directory Structure

```
infrastructure/
├── cloudformation/           # CloudFormation templates
│   ├── alb-template.yaml            # Application Load Balancer
│   ├── ecs-services.yaml            # ECS services and cluster
│   ├── ecs-security-groups.yaml     # Security groups
│   ├── ecs-autoscaling.yaml         # Auto-scaling policies
│   ├── ecr-repositories.yaml        # ECR repositories
│   └── cloudwatch-monitoring.yaml   # Monitoring and dashboards
├── ecs/                     # ECS task definitions
│   ├── task-definition.json         # Backend services (existing)
│   └── frontend-task-definitions.json # Frontend services (new)
├── scripts/                 # Deployment scripts
│   ├── deploy-full-stack.sh         # Complete deployment
│   ├── deploy-alb.sh                # ALB deployment only
│   ├── build-and-push-images.sh     # Build and push to ECR
│   └── validate-deployment.sh       # Deployment validation
└── docs/                    # Documentation
    └── ECS_FARGATE_DEPLOYMENT.md    # Detailed deployment guide
```

## 🚀 Quick Deployment

### Prerequisites
- AWS CLI v2.x configured
- Docker Desktop running
- Bash shell (Linux/macOS/WSL)

### One-Command Deployment
```bash
./infrastructure/scripts/deploy-full-stack.sh
```

This will deploy the entire stack including:
1. ECR repositories
2. Docker image builds and pushes
3. Application Load Balancer
4. ECS services with auto-scaling
5. CloudWatch monitoring

### Validation
```bash
./infrastructure/scripts/validate-deployment.sh
```

## 🔧 Manual Deployment

For step-by-step deployment, see [ECS_FARGATE_DEPLOYMENT.md](docs/ECS_FARGATE_DEPLOYMENT.md).

## 📊 Monitoring

### CloudWatch Dashboard
- ECS service metrics (CPU, memory, task count)
- ALB metrics (requests, response times, errors)
- Target group health status

### Alarms Configured
- High CPU utilization (>85%)
- High memory utilization (>90%)
- Unhealthy targets
- High error rates (5XX)
- Cost monitoring

### Log Groups
- `/ecs/smart-allergen-cartoonizer/patient-frontend`
- `/ecs/smart-allergen-cartoonizer/admin-dashboard`
- `/ecs/smart-allergen-cartoonizer/patient-agent` (unchanged)
- `/ecs/smart-allergen-cartoonizer/admin-api` (unchanged)

## 🔒 Security

### Network Security
- Services in private subnets (when available)
- Security groups restrict traffic to necessary ports
- ALB handles public internet access

### Container Security
- Non-root user in containers
- Minimal Alpine Linux base images
- ECR vulnerability scanning enabled

### Access Control
- IAM roles for ECS tasks
- Secrets stored in AWS Secrets Manager
- CloudWatch logs encrypted at rest

## 📈 Auto-scaling

### Frontend Services
- Min: 2 tasks, Max: 10 tasks
- CPU threshold: 70%
- Memory threshold: 80%

### Backend Services (Unchanged)
- Min: 2 tasks, Max: 5 tasks
- CPU threshold: 60%
- Memory threshold: 75%

## 💰 Cost Optimization

- **Fargate Spot**: 80% Spot, 20% On-Demand capacity
- **ECR Lifecycle**: Automatic cleanup of old images
- **Log Retention**: 30 days for CloudWatch logs
- **Cost Alarms**: Alert when daily costs exceed thresholds

## 🧪 Testing

### Compatibility Tests
```bash
python3 test_ecs_deployment_compatibility.py <ALB_DNS_NAME>
```

Tests validate:
- All AgentCore endpoints unchanged
- Frontend health endpoints working
- Load balancer routing correct
- Response formats consistent
- Performance within acceptable ranges

### Load Testing
```bash
# Example using Apache Bench
ab -n 1000 -c 10 http://<ALB_DNS>/api/health
```

## 🔄 CI/CD Integration

### Build and Deploy New Images
```bash
# Build with version tag
./infrastructure/scripts/build-and-push-images.sh v1.2.0

# Update ECS services to use new images
aws ecs update-service \
  --cluster smart-allergen-cartoonizer \
  --service smart-allergen-cartoonizer-patient-frontend \
  --force-new-deployment
```

### Blue-Green Deployment
The ECS services are configured with:
- `MaximumPercent: 200`
- `MinimumHealthyPercent: 50`
- `DeploymentCircuitBreaker` enabled

This allows for zero-downtime deployments.

## 🛠️ Troubleshooting

### Common Issues

#### Service Won't Start
```bash
# Check service events
aws ecs describe-services \
  --cluster smart-allergen-cartoonizer \
  --services smart-allergen-cartoonizer-patient-frontend

# Check task logs
aws logs get-log-events \
  --log-group-name /ecs/smart-allergen-cartoonizer/patient-frontend \
  --log-stream-name <stream-name>
```

#### Health Check Failures
```bash
# Check target group health
aws elbv2 describe-target-health \
  --target-group-arn <target-group-arn>
```

#### Load Balancer Issues
```bash
# Test ALB directly
curl -v http://<ALB_DNS>/api/health
```

### Debug Commands
```bash
# Execute command in running container
aws ecs execute-command \
  --cluster smart-allergen-cartoonizer \
  --task <task-arn> \
  --container patient-frontend \
  --interactive \
  --command "/bin/sh"
```

## 📝 Maintenance

### Regular Tasks
- Monitor CloudWatch dashboards
- Review and rotate secrets
- Update container images
- Review cost optimization opportunities
- Update security groups as needed

### Backup Strategy
- **Database**: Aurora PostgreSQL automated backups (unchanged)
- **Images**: ECR with lifecycle policies
- **Configuration**: Infrastructure as Code in Git

## 🎯 AgentCore Preservation

**CRITICAL**: This deployment preserves all existing AgentCore functionality:

✅ **Unchanged Components**:
- Patient Agent service code
- Admin API service code
- AgentCore Memory and sessions
- All API endpoints and responses
- Database schema and data
- Authentication flows

✅ **What's New**:
- Frontend applications containerized
- Load balancer for traffic routing
- Auto-scaling for all services
- Centralized monitoring
- Container image management

## 📞 Support

### Monitoring URLs
- **Application**: `http://<ALB_DNS>`
- **Admin**: `http://<ALB_DNS>/admin`
- **CloudWatch**: AWS Console → CloudWatch → Dashboards

### Key Metrics to Watch
- Service CPU/Memory utilization
- Task count and scaling events
- ALB response times and error rates
- Target group health status

### Alerting
Configure SNS subscriptions to receive alerts for:
- Service health issues
- High resource utilization
- Cost threshold breaches
- Security events

---

For detailed deployment instructions, see [ECS_FARGATE_DEPLOYMENT.md](docs/ECS_FARGATE_DEPLOYMENT.md).