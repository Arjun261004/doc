# Production Environment Configuration Guide

This guide helps you configure the DocAI application for production deployment on AWS.

## 🔧 Configuration Overview

### Required Changes Summary

| Category | Local Value | Production Value | Source |
|----------|-------------|------------------|---------|
| **Environment** | `development` | `production` | Manual change |
| **Debug Mode** | `true` | `false` | Security requirement |
| **Database** | `localhost:5432` | RDS endpoint | AWS RDS Console |
| **Security** | Local secret | Strong random key | Generate new |
| **S3 Bucket** | Local name | AWS bucket name | S3 Console |
| **CORS** | `localhost:3000` | Production URLs | CloudFront/ALB |

## 📋 Step-by-Step Configuration

### 1. Environment Settings

```bash
# Mandatory changes for production
ENVIRONMENT=production
DEBUG=false
```

### 2. Database Configuration (RDS)

After creating your RDS PostgreSQL instance:

```bash
# Get these values from AWS RDS Console → Database details
POSTGRES_HOST=docai-production-db.cluster-xyz.us-east-1.rds.amazonaws.com
POSTGRES_DB=docai
POSTGRES_USER=docai_admin
POSTGRES_PASSWORD=your_secure_rds_password

# Construct the full DATABASE_URL
DATABASE_URL=postgresql://docai_admin:your_secure_rds_password@docai-production-db.cluster-xyz.us-east-1.rds.amazonaws.com:5432/docai
```

**How to find RDS details:**
1. Go to AWS RDS Console
2. Click on your database instance
3. Copy the "Endpoint" value for `POSTGRES_HOST`
4. Use the master username/password you set during creation

### 3. Security Configuration

**Generate a new SECRET_KEY:**

```bash
# Run this command to generate a secure secret key
python -c 'import secrets; print(secrets.token_urlsafe(32))'

# Example output: 'K7x9mP2nQ8vR5wE1tY6uI3oA7sD9fG2hJ4kL8mN0pQ5r'
```

```bash
# Use the generated key
SECRET_KEY=K7x9mP2nQ8vR5wE1tY6uI3oA7sD9fG2hJ4kL8mN0pQ5r
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=15  # Shorter for production
```

### 4. AWS S3 Configuration

```bash
# DO NOT set these in production (use IAM roles instead)
# AWS_ACCESS_KEY_ID=  # Remove this line
# AWS_SECRET_ACCESS_KEY=  # Remove this line

# Set your actual S3 bucket name
S3_BUCKET_NAME=docai-document-storage-prod-2024
```

**How to find S3 bucket name:**
1. Go to AWS S3 Console
2. Find your documents bucket (created by CloudFormation)
3. Copy the exact bucket name

### 5. CORS Configuration

**Critical for frontend-backend communication:**

```bash
# Replace with your actual frontend URLs
ALLOWED_ORIGINS=["https://d1234567890.cloudfront.net","https://docai.yourdomain.com"]
```

**How to find your URLs:**
- **CloudFront URL**: AWS CloudFront Console → Distribution → Domain Name
- **Custom Domain**: Your configured domain name (if any)

### 6. Optional Services

**Redis/ElastiCache (if using):**
```bash
REDIS_URL=redis://docai-cache.abc123.cache.amazonaws.com:6379/0
```

**OpenAI API (store in AWS Secrets Manager):**
```bash
# Better to store in AWS Secrets Manager, not in environment file
OPENAI_API_KEY=sk-your-openai-api-key-here
```

## 🔐 AWS Secrets Manager Integration

For enhanced security, store sensitive values in AWS Secrets Manager:

### Create Secrets

```bash
# Create database secret
aws secretsmanager create-secret \
    --name "docai/production/database" \
    --description "DocAI Production Database Credentials" \
    --secret-string '{"username":"docai_admin","password":"your_secure_password","host":"your-rds-endpoint","dbname":"docai"}'

# Create application secret
aws secretsmanager create-secret \
    --name "docai/production/app" \
    --description "DocAI Production Application Secrets" \
    --secret-string '{"secret_key":"your_generated_secret_key","openai_api_key":"your_openai_key"}'
```

### Update ECS Task Definition

The ECS task definition should reference secrets:

```yaml
secrets:
  - name: DATABASE_URL
    valueFrom: "arn:aws:secretsmanager:region:account:secret:docai/production/database:database_url::"
  - name: SECRET_KEY
    valueFrom: "arn:aws:secretsmanager:region:account:secret:docai/production/app:secret_key::"
```

## 🚀 Deployment Process

### 1. Update Configuration Files

```bash
# Copy production template
cp config/production.env.template config/production.env

# Edit with your actual values
nano config/production.env
```

### 2. Deploy Infrastructure

```bash
# Deploy AWS infrastructure
./scripts/deploy.sh production us-east-1
```

### 3. Verify Configuration

After deployment, check the application logs:

```bash
# View ECS logs
aws logs tail /ecs/docai-production-backend --follow

# Check health endpoint
curl https://your-alb-url/health
```

## ✅ Configuration Checklist

- [ ] Environment set to `production`
- [ ] Debug mode disabled (`DEBUG=false`)
- [ ] RDS endpoint and credentials configured
- [ ] New SECRET_KEY generated and set
- [ ] S3 bucket name updated
- [ ] CORS origins set to production URLs
- [ ] AWS credentials removed (using IAM roles)
- [ ] Sensitive data moved to Secrets Manager
- [ ] Log level set appropriately
- [ ] Performance settings optimized

## 🔍 Troubleshooting

### Common Issues

**Database Connection Failed:**
- Verify RDS endpoint URL
- Check security group allows connections from ECS
- Confirm database credentials

**CORS Errors:**
- Ensure ALLOWED_ORIGINS includes exact frontend URLs
- Check protocol (http vs https)
- Verify no trailing slashes

**S3 Access Denied:**
- Confirm ECS task role has S3 permissions
- Verify bucket name is correct
- Check bucket policy allows ECS access

**Authentication Issues:**
- Ensure SECRET_KEY is properly set
- Check JWT token expiration settings
- Verify user creation process

## 📞 Support

If you encounter issues:

1. Check CloudWatch logs for detailed error messages
2. Verify all AWS resources are properly created
3. Test individual components (database, S3, etc.)
4. Review security group and IAM role configurations

## 🔒 Security Best Practices

1. **Never commit production credentials to version control**
2. **Use AWS Secrets Manager for sensitive data**
3. **Enable CloudTrail for audit logging**
4. **Regularly rotate secrets and passwords**
5. **Use least-privilege IAM policies**
6. **Enable encryption at rest and in transit**
7. **Monitor access patterns and set up alerts**