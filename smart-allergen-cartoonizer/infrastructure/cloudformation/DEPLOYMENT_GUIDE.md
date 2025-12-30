# Smart Allergen Cartoonizer - Complete CloudFormation Deployment Guide

This guide will help you deploy the complete Smart Allergen Cartoonizer system using a single CloudFormation stack.

## Prerequisites

1. **AWS CLI** configured with appropriate permissions
2. **Docker** installed for building container images
3. **VPC with subnets** already created in your AWS account
4. **Domain and SSL certificate** (optional, for HTTPS)

## Required AWS Permissions

Your AWS user/role needs the following permissions:
- CloudFormation full access
- ECS full access
- ECR full access
- RDS full access
- S3 full access
- Cognito full access
- IAM role creation and management
- Application Load Balancer management
- CloudWatch logs and metrics
- Secrets Manager access
- Bedrock model access

## Step 1: Prepare Your Environment

### 1.1 Clone the Repository
```bash
git clone <repository-url>
cd smart-allergen-cartoonizer
```

### 1.2 Identify Your Network Resources
You'll need:
- **VPC ID**: Your existing VPC
- **Public Subnet IDs**: For the Application Load Balancer (minimum 2 in different AZs)
- **Private Subnet IDs**: For ECS services (minimum 2 in different AZs)
- **Database Subnet IDs**: For Aurora PostgreSQL (minimum 2 in different AZs)

### 1.3 Choose a Unique Cognito Domain Prefix
The Cognito User Pool domain prefix must be globally unique across all AWS accounts.
Example: `smart-allergen-cartoonizer-yourcompany-prod`

## Step 2: Configure Parameters

### 2.1 Copy and Edit Parameters File
```bash
cp infrastructure/cloudformation/parameters-example.json infrastructure/cloudformation/parameters.json
```

### 2.2 Update parameters.json with your values:
```json
[
  {
    "ParameterKey": "Environment",
    "ParameterValue": "prod"
  },
  {
    "ParameterKey": "VpcId",
    "ParameterValue": "vpc-your-vpc-id"
  },
  {
    "ParameterKey": "PublicSubnetIds",
    "ParameterValue": "subnet-public1,subnet-public2"
  },
  {
    "ParameterKey": "PrivateSubnetIds",
    "ParameterValue": "subnet-private1,subnet-private2"
  },
  {
    "ParameterKey": "DatabaseSubnetIds",
    "ParameterValue": "subnet-db1,subnet-db2"
  },
  {
    "ParameterKey": "CertificateArn",
    "ParameterValue": "arn:aws:acm:region:account:certificate/cert-id"
  },
  {
    "ParameterKey": "DatabaseMasterPassword",
    "ParameterValue": "YourSecurePassword123!"
  },
  {
    "ParameterKey": "CognitoUserPoolDomainPrefix",
    "ParameterValue": "your-unique-domain-prefix"
  },
  {
    "ParameterKey": "NotificationEmail",
    "ParameterValue": "admin@yourdomain.com"
  }
]
```

## Step 3: Deploy the CloudFormation Stack

### 3.1 Deploy the Stack
```bash
aws cloudformation create-stack \
  --stack-name smart-allergen-cartoonizer-prod \
  --template-body file://infrastructure/cloudformation/smart-allergen-cartoonizer-complete-stack.yaml \
  --parameters file://infrastructure/cloudformation/parameters.json \
  --capabilities CAPABILITY_NAMED_IAM \
  --region us-west-2
```

### 3.2 Monitor Deployment Progress
```bash
aws cloudformation describe-stacks \
  --stack-name smart-allergen-cartoonizer-prod \
  --region us-west-2 \
  --query 'Stacks[0].StackStatus'
```

The deployment will take approximately 15-20 minutes to complete.

## Step 4: Build and Push Docker Images

After the stack is deployed, you need to build and push the Docker images to the ECR repositories.

### 4.1 Get ECR Repository URIs
```bash
aws cloudformation describe-stacks \
  --stack-name smart-allergen-cartoonizer-prod \
  --region us-west-2 \
  --query 'Stacks[0].Outputs'
```

### 4.2 Login to ECR
```bash
aws ecr get-login-password --region us-west-2 | docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-west-2.amazonaws.com
```

### 4.3 Build and Push Patient Frontend
```bash
cd frontend/patient-app
docker build --platform linux/amd64 -t patient-frontend .
docker tag patient-frontend:latest <account-id>.dkr.ecr.us-west-2.amazonaws.com/smart-allergen-cartoonizer-prod-patient-frontend:latest
docker push <account-id>.dkr.ecr.us-west-2.amazonaws.com/smart-allergen-cartoonizer-prod-patient-frontend:latest
```

### 4.4 Build and Push Admin Dashboard
```bash
cd ../admin-dashboard
docker build --platform linux/amd64 -t admin-dashboard .
docker tag admin-dashboard:latest <account-id>.dkr.ecr.us-west-2.amazonaws.com/smart-allergen-cartoonizer-prod-admin-dashboard:latest
docker push <account-id>.dkr.ecr.us-west-2.amazonaws.com/smart-allergen-cartoonizer-prod-admin-dashboard:latest
```

### 4.5 Build and Push Patient Agent
```bash
cd ../../agents/patient-agent
docker build --platform linux/arm64 -f ../../Dockerfile.patient-agent-arm64 -t patient-agent .
docker tag patient-agent:latest <account-id>.dkr.ecr.us-west-2.amazonaws.com/smart-allergen-cartoonizer-prod-patient-agent:latest
docker push <account-id>.dkr.ecr.us-west-2.amazonaws.com/smart-allergen-cartoonizer-prod-patient-agent:latest
```

### 4.6 Build and Push Admin API
```bash
cd ../admin-api
docker build --platform linux/amd64 -t admin-api .
docker tag admin-api:latest <account-id>.dkr.ecr.us-west-2.amazonaws.com/smart-allergen-cartoonizer-prod-admin-api:latest
docker push <account-id>.dkr.ecr.us-west-2.amazonaws.com/smart-allergen-cartoonizer-prod-admin-api:latest
```

## Step 5: Update ECS Services

After pushing the images, update the ECS services to use the new images:

```bash
aws ecs update-service \
  --cluster smart-allergen-cartoonizer-prod \
  --service smart-allergen-cartoonizer-prod-patient-frontend \
  --force-new-deployment \
  --region us-west-2

aws ecs update-service \
  --cluster smart-allergen-cartoonizer-prod \
  --service smart-allergen-cartoonizer-prod-admin-dashboard \
  --force-new-deployment \
  --region us-west-2

aws ecs update-service \
  --cluster smart-allergen-cartoonizer-prod \
  --service smart-allergen-cartoonizer-prod-patient-agent \
  --force-new-deployment \
  --region us-west-2

aws ecs update-service \
  --cluster smart-allergen-cartoonizer-prod \
  --service smart-allergen-cartoonizer-prod-admin-api \
  --force-new-deployment \
  --region us-west-2
```

## Step 6: Initialize Database

### 6.1 Connect to Aurora PostgreSQL
Use the RDS Data API or connect directly to initialize the database schema and enable pgVector extension.

### 6.2 Enable pgVector Extension
```sql
CREATE EXTENSION IF NOT EXISTS vector;
```

### 6.3 Create Initial Schema
Run your database migration scripts to create the required tables and indexes.

## Step 7: Access Your Application

### 7.1 Get Application URLs
```bash
aws cloudformation describe-stacks \
  --stack-name smart-allergen-cartoonizer-prod \
  --region us-west-2 \
  --query 'Stacks[0].Outputs[?OutputKey==`ApplicationURL`].OutputValue' \
  --output text
```

### 7.2 Access the Applications
- **Patient App**: `https://your-alb-dns-name/`
- **Admin Dashboard**: `https://your-alb-dns-name/admin`

## Step 8: Configure Cognito Users

### 8.1 Create Admin User
```bash
aws cognito-idp admin-create-user \
  --user-pool-id <user-pool-id> \
  --username admin@yourdomain.com \
  --user-attributes Name=email,Value=admin@yourdomain.com Name=email_verified,Value=true \
  --temporary-password TempPassword123! \
  --message-action SUPPRESS \
  --region us-west-2

aws cognito-idp admin-add-user-to-group \
  --user-pool-id <user-pool-id> \
  --username admin@yourdomain.com \
  --group-name administrators \
  --region us-west-2
```

## Step 9: Monitor and Troubleshoot

### 9.1 Check ECS Service Status
```bash
aws ecs describe-services \
  --cluster smart-allergen-cartoonizer-prod \
  --services smart-allergen-cartoonizer-prod-patient-frontend \
  --region us-west-2
```

### 9.2 View CloudWatch Logs
```bash
aws logs describe-log-groups \
  --log-group-name-prefix "/ecs/smart-allergen-cartoonizer-prod" \
  --region us-west-2
```

### 9.3 Access CloudWatch Dashboard
The CloudWatch dashboard URL is provided in the stack outputs.

## Cleanup

To delete all resources:

```bash
aws cloudformation delete-stack \
  --stack-name smart-allergen-cartoonizer-prod \
  --region us-west-2
```

**Note**: You may need to manually delete the S3 bucket contents before the stack can be fully deleted.

## Troubleshooting

### Common Issues:

1. **ECS Tasks Not Starting**: Check CloudWatch logs for container startup errors
2. **Health Check Failures**: Verify the health check endpoints are responding
3. **Database Connection Issues**: Ensure security groups allow traffic on port 5432
4. **Cognito Domain Already Exists**: Choose a different, globally unique domain prefix
5. **ECR Push Failures**: Ensure you're logged in to ECR and using the correct repository URIs

### Support Resources:

- CloudWatch Logs: `/ecs/smart-allergen-cartoonizer-prod/*`
- CloudWatch Dashboard: Available in stack outputs
- SNS Alerts: Configured to send to your notification email

## Security Considerations

1. **Database Password**: Store in AWS Secrets Manager (automatically configured)
2. **HTTPS**: Use ACM certificate for SSL termination
3. **Network Security**: Services run in private subnets with security groups
4. **IAM Roles**: Least privilege access configured for all services
5. **Encryption**: S3 bucket encryption enabled by default

This deployment creates a production-ready, scalable, and secure Smart Allergen Cartoonizer system on AWS.