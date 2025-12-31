# Smart Allergen Cartoonizer - AWS Integration Guide

## Overview

This guide walks you through integrating the Smart Allergen Cartoonizer with real AWS services for testing and production use. The system supports both mock mode (for local development) and real AWS mode (for testing with actual services).

## Prerequisites

### AWS Account Setup
- Active AWS account with appropriate permissions
- AWS CLI configured with credentials
- Sufficient permissions for:
  - S3 (bucket creation and management)
  - RDS (Aurora Serverless cluster creation)
  - Cognito (User Pool management)
  - IAM (role and policy management)
  - Bedrock (AI model access)
  - Secrets Manager (credential storage)

### Local Environment
- Python 3.11+
- AWS CLI configured
- Existing Smart Allergen Cartoonizer development environment

## Quick Start

### 1. Setup AWS Services

Run the automated AWS setup script:

```bash
cd smart-allergen-cartoonizer
python scripts/setup_aws_integration.py
```

This script will:
- ✅ Create S3 bucket for file storage
- ✅ Setup Cognito User Pool for authentication
- ✅ Create IAM roles and policies
- ⚠️ Optionally create Aurora PostgreSQL database (takes 10-15 minutes)

### 2. Switch to Real AWS Mode

```bash
python scripts/switch_aws_mode.py
```

Select option 2 to switch to Real AWS Mode.

### 3. Test Integration

```bash
python scripts/test_aws_integration.py
```

This will test all AWS services to ensure they're working correctly.

### 4. Restart Services

```bash
python start_local_dev.py
```

Your services will now use real AWS infrastructure!

## Detailed Setup

### AWS Services Created

#### 1. S3 Bucket
- **Purpose**: Store uploaded allergen reports and generated content
- **Name**: `smart-allergen-cartoonizer-dev-files`
- **Features**:
  - Server-side encryption (AES256)
  - Versioning enabled
  - Public access blocked
  - Lifecycle policies for cost optimization

#### 2. Aurora PostgreSQL Serverless
- **Purpose**: Store user data, analysis results, and vector embeddings
- **Configuration**:
  - Engine: PostgreSQL 15.4
  - Serverless v2 (0.5-2.0 ACU)
  - Data API enabled
  - pgVector extension for embeddings
  - Automatic backups (7 days)

#### 3. Cognito User Pool
- **Purpose**: User authentication and authorization
- **Features**:
  - Email-based authentication
  - User groups (patients, administrators)
  - Password policies
  - JWT token validation

#### 4. IAM Roles
- **AgentCore Execution Role**: Permissions for Bedrock, S3, RDS, Secrets Manager
- **Least privilege principle**: Only necessary permissions granted

### Environment Configuration

The setup creates `.env.aws` with all necessary configuration:

```bash
# AWS Integration Configuration
AWS_REGION=us-west-2
ENVIRONMENT=dev

# S3 Configuration
S3_BUCKET_NAME=smart-allergen-cartoonizer-dev-files

# Database Configuration
DATABASE_CLUSTER_ARN=arn:aws:rds:us-west-2:123456789012:cluster:smart-allergen-cartoonizer-dev-db
DATABASE_SECRET_ARN=arn:aws:secretsmanager:us-west-2:123456789012:secret:smart-allergen-cartoonizer-dev-db-secret

# Cognito Configuration
COGNITO_USER_POOL_ID=us-west-2_XXXXXXXXX
COGNITO_CLIENT_ID=XXXXXXXXXXXXXXXXXXXXXXXXXX
COGNITO_REGION=us-west-2

# IAM Configuration
AGENTCORE_ROLE_ARN=arn:aws:iam::123456789012:role/smart-allergen-cartoonizer-dev-agentcore-role

# Disable mock modes
S3_MODE=real
DATABASE_MODE=real
COGNITO_MODE=real
```

## Testing AWS Integration

### Automated Testing

Run the comprehensive test suite:

```bash
python scripts/test_aws_integration.py
```

**Tests performed:**
1. **S3 Integration**
   - File upload and download
   - Metadata retrieval
   - Presigned URL generation
   - File listing and cleanup

2. **Database Integration**
   - Connection testing
   - pgVector extension
   - CRUD operations
   - Transaction handling

3. **Cognito Integration**
   - User pool access
   - Group management
   - Token validation

4. **Bedrock AI Integration**
   - Allergen analysis
   - Cartoon generation
   - AI model connectivity

### Manual Testing

#### Test File Upload Workflow
1. Open patient app: `http://localhost:3000`
2. Upload a sample allergen report (PDF)
3. Verify file appears in S3 bucket
4. Check analysis results in database

#### Test Admin Dashboard
1. Open admin dashboard: `http://localhost:3001`
2. View user statistics
3. Check system monitoring
4. Verify audit logs

## Cost Management

### Estimated Costs (Development)

**Monthly estimates for light development usage:**

- **S3**: $1-5/month
  - Storage: ~1GB of files
  - Requests: ~1,000 operations
  
- **Aurora Serverless**: $15-30/month
  - 0.5 ACU minimum capacity
  - ~100 hours active time
  
- **Cognito**: Free tier
  - Up to 50,000 MAUs free
  
- **Bedrock**: $5-20/month
  - Depends on AI model usage
  - Claude/Titan model calls

**Total: ~$20-55/month for development**

### Cost Optimization Tips

1. **Use Aurora Serverless v2**
   - Automatically scales to zero when not in use
   - Pay only for active time

2. **S3 Lifecycle Policies**
   - Automatically transition old files to cheaper storage
   - Delete temporary files after 30 days

3. **Monitor Usage**
   - Set up AWS billing alerts
   - Use AWS Cost Explorer
   - Review monthly usage reports

4. **Development Best Practices**
   - Switch to mock mode when not testing AWS features
   - Clean up test data regularly
   - Use minimal Aurora capacity for development

## Switching Between Modes

### Mock Mode (Local Development)
```bash
python scripts/switch_aws_mode.py
# Select option 1: Switch to Mock Mode
```

**Benefits:**
- No AWS costs
- Faster development
- Works offline
- No AWS account required

### Real AWS Mode (Integration Testing)
```bash
python scripts/switch_aws_mode.py
# Select option 2: Switch to Real AWS Mode
```

**Benefits:**
- Test with real services
- Validate AWS integration
- Production-like environment
- Full feature testing

## Troubleshooting

### Common Issues

#### 1. AWS Credentials Not Found
```bash
# Configure AWS CLI
aws configure

# Or set environment variables
export AWS_ACCESS_KEY_ID=your_access_key
export AWS_SECRET_ACCESS_KEY=your_secret_key
export AWS_DEFAULT_REGION=us-west-2
```

#### 2. Insufficient Permissions
Ensure your AWS user/role has these policies:
- `AmazonS3FullAccess`
- `AmazonRDSFullAccess`
- `AmazonCognitoPowerUser`
- `IAMFullAccess`
- `AmazonBedrockFullAccess`

#### 3. Database Connection Issues
```bash
# Check database status
aws rds describe-db-clusters --db-cluster-identifier smart-allergen-cartoonizer-dev-db

# Verify Data API is enabled
# Check security groups allow connections
```

#### 4. S3 Access Denied
```bash
# Check bucket policy
aws s3api get-bucket-policy --bucket smart-allergen-cartoonizer-dev-files

# Verify IAM permissions
aws iam get-role-policy --role-name smart-allergen-cartoonizer-dev-agentcore-role
```

### Debug Mode

Enable debug logging:
```bash
export DEBUG=true
export LOG_LEVEL=DEBUG
python start_local_dev.py
```

### Test Individual Services

```bash
# Test S3 only
python -c "from shared.storage import S3Service; s = S3Service(); print(s.get_bucket_info())"

# Test Database only
python -c "from shared.database import DatabaseConnection; db = DatabaseConnection(); print(db.test_connection())"

# Test Cognito only
python -c "from shared.auth import CognitoService; c = CognitoService(); print(c.get_user_pool_info())"
```

## Security Considerations

### Data Protection
- All S3 files encrypted at rest
- Database connections use TLS
- Secrets stored in AWS Secrets Manager
- No hardcoded credentials

### Access Control
- IAM roles with least privilege
- Cognito user groups for authorization
- API authentication required
- Audit logging enabled

### Network Security
- VPC security groups (if using VPC)
- Private subnets for database
- Public access blocked on S3
- HTTPS/TLS for all communications

## Production Deployment

For production deployment:

1. **Use separate AWS accounts** for dev/staging/prod
2. **Enable additional security features**:
   - AWS WAF for API protection
   - CloudTrail for audit logging
   - GuardDuty for threat detection
3. **Implement monitoring**:
   - CloudWatch alarms
   - Application monitoring
   - Cost monitoring
4. **Use infrastructure as code**:
   - CloudFormation templates
   - Terraform configurations
   - Automated deployments

See `doc/DEPLOYMENT.md` for detailed production deployment instructions.

## Support

### Getting Help
1. Check the troubleshooting section above
2. Review AWS service documentation
3. Check application logs for specific errors
4. Use the test scripts to isolate issues

### Useful Commands
```bash
# Check current mode
python scripts/switch_aws_mode.py

# Test all services
python scripts/test_aws_integration.py

# Check service status
python check_services.py

# View logs
tail -f logs/admin_audit/*.log
```

### AWS Resources
- [AWS Bedrock Documentation](https://docs.aws.amazon.com/bedrock/)
- [Aurora Serverless Guide](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/aurora-serverless-v2.html)
- [Cognito Developer Guide](https://docs.aws.amazon.com/cognito/latest/developerguide/)
- [S3 User Guide](https://docs.aws.amazon.com/s3/latest/userguide/)