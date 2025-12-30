# 🚀 AWS Integration Quick Start

Ready to test with real AWS services? Follow these steps to integrate your Smart Allergen Cartoonizer with actual AWS infrastructure.

## ⚡ Quick Setup (5 minutes)

### 1. Prerequisites Check
```bash
# Verify AWS CLI is configured
aws sts get-caller-identity

# Should show your AWS account info
```

### 2. Run AWS Setup
```bash
cd smart-allergen-cartoonizer
python scripts/setup_aws_integration.py
```

**What this creates:**
- ✅ S3 bucket for file storage
- ✅ Cognito User Pool for authentication  
- ✅ IAM roles and policies
- ⚠️ Aurora PostgreSQL database (optional - takes 10-15 minutes)

### 3. Switch to Real AWS Mode
```bash
python scripts/switch_aws_mode.py
# Select option 2: Switch to Real AWS Mode
```

### 4. Test Integration
```bash
python scripts/test_aws_integration.py
```

### 5. Restart Services
```bash
python start_local_dev.py
```

🎉 **Done!** Your system now uses real AWS services.

## 🧪 Test the Integration

### Upload a File
1. Open http://localhost:3000 (Patient App)
2. Upload a sample PDF allergen report
3. Watch it get processed with real AI services!

### Check Admin Dashboard
1. Open http://localhost:3001 (Admin Dashboard)
2. View real user statistics and system monitoring

### Verify AWS Resources
```bash
# Check S3 bucket
aws s3 ls smart-allergen-cartoonizer-dev-files

# Check Cognito User Pool
aws cognito-idp list-user-pools --max-results 10

# Check database (if created)
aws rds describe-db-clusters --query 'DBClusters[?contains(DBClusterIdentifier, `smart-allergen-cartoonizer`)]'
```

## 💰 Cost Awareness

**Estimated monthly costs for development:**
- S3: $1-5
- Aurora Serverless: $15-30 (if enabled)
- Cognito: Free (up to 50K users)
- Bedrock AI: $5-20 (usage-based)

**Total: ~$20-55/month**

## 🔄 Switch Back to Mock Mode

When you want to develop without AWS costs:

```bash
python scripts/switch_aws_mode.py
# Select option 1: Switch to Mock Mode
```

## 🆘 Need Help?

### Common Issues
- **AWS credentials not found**: Run `aws configure`
- **Permission denied**: Check IAM permissions
- **Services not working**: Run `python scripts/test_aws_integration.py`

### Get Support
- Check `doc/AWS_INTEGRATION.md` for detailed guide
- Review troubleshooting section
- Test individual services with debug mode

## 🎯 What's Next?

1. **Test complete workflows** with real data
2. **Monitor AWS costs** in the AWS Console
3. **Deploy to production** using `doc/DEPLOYMENT.md`
4. **Add more features** with real AI capabilities

---

**Ready to go live?** 🚀 Your Smart Allergen Cartoonizer is now powered by real AWS services!