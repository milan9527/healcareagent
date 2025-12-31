# Production Deployment Guide

This guide explains how to deploy the Smart Allergen Cartoonizer system to production on AWS.

## Prerequisites

1. **AWS CLI** configured with appropriate permissions
2. **Docker** installed for container builds
3. **Python 3.9+** for deployment scripts
4. **AWS Account** with sufficient permissions for:
   - IAM role creation
   - ECS cluster management
   - ECR repository management
   - CloudFormation stack deployment
   - Aurora PostgreSQL setup
   - S3 bucket creation
   - Cognito user pool management

## Architecture Overview

The production deployment uses:

- **Amazon ECS Fargate** for containerized services
- **Application Load Balancer** for traffic distribution
- **Amazon Aurora PostgreSQL** with pgVector for data storage
- **Amazon S3** for file storage
- **Amazon Cognito** for authentication
- **Amazon Bedrock** for AI model access
- **CloudWatch** for logging and monitoring
- **Nginx** as reverse proxy (optional)

## Deployment Steps

### 1. Prepare Infrastructure

#### Set Up Database
```bash
# Create Aurora PostgreSQL cluster with pgVector
aws rds create-db-cluster \
  --db-cluster-identifier smart-allergen-cartoonizer-prod-db \
  --engine aurora-postgresql \
  --engine-version 15.4 \
  --master-username admin \
  --manage-master-user-password \
  --database-name allergen_db \
  --vpc-security-group-ids sg-xxxxxxxxx \
  --db-subnet-group-name default \
  --enable-http-endpoint \
  --serverless-v2-scaling-configuration MinCapacity=0.5,MaxCapacity=4

# Enable pgVector extension (after cluster is available)
aws rds-data execute-statement \
  --resource-arn "arn:aws:rds:us-west-2:ACCOUNT_ID:cluster:smart-allergen-cartoonizer-prod-db" \
  --secret-arn "arn:aws:secretsmanager:us-west-2:ACCOUNT_ID:secret:rds-db-credentials/cluster-xxx" \
  --database allergen_db \
  --sql "CREATE EXTENSION IF NOT EXISTS vector;"
```

#### Create S3 Bucket
```bash
# Create S3 bucket for file storage
aws s3 mb s3://smart-allergen-cartoonizer-prod-storage --region us-west-2

# Enable versioning and encryption
aws s3api put-bucket-versioning \
  --bucket smart-allergen-cartoonizer-prod-storage \
  --versioning-configuration Status=Enabled

aws s3api put-bucket-encryption \
  --bucket smart-allergen-cartoonizer-prod-storage \
  --server-side-encryption-configuration '{
    "Rules": [{
      "ApplyServerSideEncryptionByDefault": {
        "SSEAlgorithm": "AES256"
      }
    }]
  }'
```

#### Set Up Cognito User Pools
```bash
# Create user pool for patients
aws cognito-idp create-user-pool \
  --pool-name smart-allergen-cartoonizer-patients \
  --policies '{
    "PasswordPolicy": {
      "MinimumLength": 8,
      "RequireUppercase": true,
      "RequireLowercase": true,
      "RequireNumbers": true,
      "RequireSymbols": false
    }
  }' \
  --auto-verified-attributes email \
  --username-attributes email

# Create user pool client
aws cognito-idp create-user-pool-client \
  --user-pool-id us-west-2_XXXXXXXXX \
  --client-name smart-allergen-cartoonizer-client \
  --generate-secret \
  --explicit-auth-flows ADMIN_NO_SRP_AUTH USER_PASSWORD_AUTH
```

### 2. Run Deployment Script

```bash
# Navigate to project root
cd smart-allergen-cartoonizer

# Make deployment script executable
chmod +x scripts/deploy_production.py

# Run deployment (this will take several minutes)
python scripts/deploy_production.py \
  --project-name smart-allergen-cartoonizer \
  --environment prod \
  --region us-west-2
```

The deployment script will:
1. Deploy IAM roles via CloudFormation
2. Create ECR repositories
3. Build and push Docker images
4. Create CloudWatch log groups
5. Create ECS cluster
6. Register ECS task definition
7. Generate production environment file

### 3. Configure Environment Variables

Update the generated `.env.prod` file with your actual AWS resource ARNs:

```bash
# Edit the environment file
nano .env.prod
```

Update these values:
- `DATABASE_CLUSTER_ARN`: Your Aurora cluster ARN
- `DATABASE_SECRET_ARN`: Your database secret ARN
- `S3_BUCKET_NAME`: Your S3 bucket name
- `COGNITO_USER_POOL_ID`: Your Cognito user pool ID
- `COGNITO_CLIENT_ID`: Your Cognito client ID

### 4. Set Up Networking

#### Create VPC and Security Groups
```bash
# Create VPC (if not using default)
aws ec2 create-vpc --cidr-block 10.0.0.0/16

# Create security group for ECS tasks
aws ec2 create-security-group \
  --group-name smart-allergen-cartoonizer-ecs \
  --description "Security group for Smart Allergen Cartoonizer ECS tasks" \
  --vpc-id vpc-xxxxxxxxx

# Allow inbound traffic on ports 8000 and 8001
aws ec2 authorize-security-group-ingress \
  --group-id sg-xxxxxxxxx \
  --protocol tcp \
  --port 8000 \
  --source-group sg-xxxxxxxxx

aws ec2 authorize-security-group-ingress \
  --group-id sg-xxxxxxxxx \
  --protocol tcp \
  --port 8001 \
  --source-group sg-xxxxxxxxx
```

### 5. Create ECS Service

```bash
# Create ECS service
aws ecs create-service \
  --cluster smart-allergen-cartoonizer-prod \
  --service-name smart-allergen-cartoonizer-service \
  --task-definition smart-allergen-cartoonizer:1 \
  --desired-count 2 \
  --launch-type FARGATE \
  --network-configuration '{
    "awsvpcConfiguration": {
      "subnets": ["subnet-xxxxxxxxx", "subnet-yyyyyyyyy"],
      "securityGroups": ["sg-xxxxxxxxx"],
      "assignPublicIp": "ENABLED"
    }
  }' \
  --load-balancers '[{
    "targetGroupArn": "arn:aws:elasticloadbalancing:us-west-2:ACCOUNT_ID:targetgroup/smart-allergen-cartoonizer/xxxxxxxxx",
    "containerName": "patient-agent",
    "containerPort": 8000
  }]'
```

### 6. Set Up Load Balancer

#### Create Application Load Balancer
```bash
# Create ALB
aws elbv2 create-load-balancer \
  --name smart-allergen-cartoonizer-alb \
  --subnets subnet-xxxxxxxxx subnet-yyyyyyyyy \
  --security-groups sg-xxxxxxxxx

# Create target groups
aws elbv2 create-target-group \
  --name smart-allergen-cartoonizer-agent \
  --protocol HTTP \
  --port 8000 \
  --vpc-id vpc-xxxxxxxxx \
  --target-type ip \
  --health-check-path /health

aws elbv2 create-target-group \
  --name smart-allergen-cartoonizer-admin \
  --protocol HTTP \
  --port 8001 \
  --vpc-id vpc-xxxxxxxxx \
  --target-type ip \
  --health-check-path /health

# Create listeners
aws elbv2 create-listener \
  --load-balancer-arn arn:aws:elasticloadbalancing:us-west-2:ACCOUNT_ID:loadbalancer/app/smart-allergen-cartoonizer-alb/xxxxxxxxx \
  --protocol HTTPS \
  --port 443 \
  --certificates CertificateArn=arn:aws:acm:us-west-2:ACCOUNT_ID:certificate/xxxxxxxxx \
  --default-actions Type=forward,TargetGroupArn=arn:aws:elasticloadbalancing:us-west-2:ACCOUNT_ID:targetgroup/smart-allergen-cartoonizer-agent/xxxxxxxxx
```

### 7. Configure DNS and SSL

#### Request SSL Certificate
```bash
# Request certificate via ACM
aws acm request-certificate \
  --domain-name smart-allergen-cartoonizer.com \
  --subject-alternative-names "*.smart-allergen-cartoonizer.com" \
  --validation-method DNS
```

#### Set Up Route 53
```bash
# Create hosted zone
aws route53 create-hosted-zone \
  --name smart-allergen-cartoonizer.com \
  --caller-reference $(date +%s)

# Create DNS records (after getting ALB DNS name)
aws route53 change-resource-record-sets \
  --hosted-zone-id Z1234567890ABC \
  --change-batch '{
    "Changes": [{
      "Action": "CREATE",
      "ResourceRecordSet": {
        "Name": "patient.smart-allergen-cartoonizer.com",
        "Type": "CNAME",
        "TTL": 300,
        "ResourceRecords": [{"Value": "smart-allergen-cartoonizer-alb-xxxxxxxxx.us-west-2.elb.amazonaws.com"}]
      }
    }]
  }'
```

### 8. Deploy Frontend Applications

#### Build and Deploy Patient App
```bash
cd frontend/patient-app

# Install dependencies
npm install

# Build for production
npm run build

# Deploy to S3 (or your preferred hosting)
aws s3 sync out/ s3://smart-allergen-cartoonizer-patient-app --delete

# Set up CloudFront distribution (optional)
aws cloudfront create-distribution \
  --distribution-config file://cloudfront-config.json
```

#### Build and Deploy Admin Dashboard
```bash
cd frontend/admin-dashboard

# Install dependencies
npm install

# Build for production
npm run build

# Deploy to S3
aws s3 sync out/ s3://smart-allergen-cartoonizer-admin-dashboard --delete
```

## Monitoring and Logging

### CloudWatch Dashboards
```bash
# Create CloudWatch dashboard
aws cloudwatch put-dashboard \
  --dashboard-name "Smart-Allergen-Cartoonizer" \
  --dashboard-body file://infrastructure/monitoring/dashboard.json
```

### Set Up Alarms
```bash
# Create CPU utilization alarm
aws cloudwatch put-metric-alarm \
  --alarm-name "Smart-Allergen-Cartoonizer-High-CPU" \
  --alarm-description "High CPU utilization" \
  --metric-name CPUUtilization \
  --namespace AWS/ECS \
  --statistic Average \
  --period 300 \
  --threshold 80 \
  --comparison-operator GreaterThanThreshold \
  --evaluation-periods 2
```

## Security Considerations

1. **Network Security**
   - Use private subnets for ECS tasks
   - Configure security groups with minimal required access
   - Enable VPC Flow Logs

2. **Data Encryption**
   - Enable encryption at rest for Aurora PostgreSQL
   - Use S3 bucket encryption
   - Encrypt ECS task logs

3. **Access Control**
   - Use IAM roles with least privilege
   - Enable CloudTrail for API logging
   - Implement proper Cognito user pool policies

4. **Secrets Management**
   - Store sensitive configuration in AWS Secrets Manager
   - Use ECS secrets in task definitions
   - Rotate secrets regularly

## Scaling Configuration

### Auto Scaling
```bash
# Create auto scaling target
aws application-autoscaling register-scalable-target \
  --service-namespace ecs \
  --resource-id service/smart-allergen-cartoonizer-prod/smart-allergen-cartoonizer-service \
  --scalable-dimension ecs:service:DesiredCount \
  --min-capacity 2 \
  --max-capacity 10

# Create scaling policy
aws application-autoscaling put-scaling-policy \
  --policy-name smart-allergen-cartoonizer-cpu-scaling \
  --service-namespace ecs \
  --resource-id service/smart-allergen-cartoonizer-prod/smart-allergen-cartoonizer-service \
  --scalable-dimension ecs:service:DesiredCount \
  --policy-type TargetTrackingScaling \
  --target-tracking-scaling-policy-configuration '{
    "TargetValue": 70.0,
    "PredefinedMetricSpecification": {
      "PredefinedMetricType": "ECSServiceAverageCPUUtilization"
    }
  }'
```

## Backup and Disaster Recovery

1. **Database Backups**
   - Enable automated backups for Aurora
   - Set up cross-region backup replication
   - Test restore procedures

2. **S3 Backups**
   - Enable versioning and cross-region replication
   - Set up lifecycle policies for cost optimization

3. **Configuration Backups**
   - Store infrastructure as code in version control
   - Backup CloudFormation templates
   - Document manual configuration steps

## Troubleshooting

### Common Issues

1. **ECS Tasks Not Starting**
   - Check CloudWatch logs for error messages
   - Verify IAM role permissions
   - Ensure security groups allow required traffic

2. **Database Connection Issues**
   - Verify database cluster is running
   - Check security group rules
   - Validate database credentials in Secrets Manager

3. **Load Balancer Health Checks Failing**
   - Verify health check endpoints are responding
   - Check target group configuration
   - Review ECS task health status

### Useful Commands

```bash
# Check ECS service status
aws ecs describe-services \
  --cluster smart-allergen-cartoonizer-prod \
  --services smart-allergen-cartoonizer-service

# View CloudWatch logs
aws logs tail /ecs/smart-allergen-cartoonizer/patient-agent --follow

# Check load balancer target health
aws elbv2 describe-target-health \
  --target-group-arn arn:aws:elasticloadbalancing:us-west-2:ACCOUNT_ID:targetgroup/smart-allergen-cartoonizer-agent/xxxxxxxxx
```

## Cost Optimization

1. **Right-sizing Resources**
   - Monitor CPU and memory utilization
   - Adjust ECS task definitions based on usage
   - Use Aurora Serverless v2 for variable workloads

2. **Storage Optimization**
   - Implement S3 lifecycle policies
   - Use appropriate storage classes
   - Clean up old logs and backups

3. **Reserved Capacity**
   - Consider Reserved Instances for predictable workloads
   - Use Savings Plans for flexible compute usage

## Maintenance

1. **Regular Updates**
   - Update container images with security patches
   - Keep AWS services up to date
   - Monitor for deprecated features

2. **Performance Monitoring**
   - Review CloudWatch metrics regularly
   - Set up performance alerts
   - Conduct regular load testing

3. **Security Audits**
   - Review IAM permissions quarterly
   - Update security groups as needed
   - Monitor AWS Security Hub recommendations

For additional support, refer to the AWS documentation or contact your AWS solutions architect.