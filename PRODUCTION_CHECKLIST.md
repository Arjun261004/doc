# 🚀 DocAI Production Deployment Checklist

## 📋 Pre-Deployment Configuration

### ✅ Required Changes for Production

| Variable | Local Value | Production Action | Critical? |
|----------|-------------|-------------------|-----------|
| `ENVIRONMENT` | `development` | → `production` | ✅ **CRITICAL** |
| `DEBUG` | `true` | → `false` | ✅ **CRITICAL** |
| `POSTGRES_HOST` | `localhost` | → `[RDS_ENDPOINT]` | ✅ **CRITICAL** |
| `POSTGRES_PASSWORD` | `password` | → `[SECURE_PASSWORD]` | ✅ **CRITICAL** |
| `SECRET_KEY` | `local-dev-key...` | → `[NEW_RANDOM_KEY]` | ✅ **CRITICAL** |
| `S3_BUCKET_NAME` | `docai-documents-local` | → `[AWS_BUCKET_NAME]` | ✅ **CRITICAL** |
| `ALLOWED_ORIGINS` | `["http://localhost:3000"]` | → `["https://[DOMAIN]"]` | ✅ **CRITICAL** |

### 🔧 Quick Configuration Commands

```bash
# 1. Interactive configuration helper
./scripts/configure-production.sh

# 2. Generate secure secret key
python -c 'import secrets; print(secrets.token_urlsafe(32))'

# 3. Validate configuration
./scripts/configure-production.sh validate

# 4. Deploy to production
./scripts/deploy.sh production us-east-1
```

## 🏗️ AWS Resources Required

### Before Deployment, Ensure You Have:

- [ ] **AWS Account** with appropriate permissions
- [ ] **AWS CLI** configured with credentials
- [ ] **Docker** installed for image building
- [ ] **Domain name** (optional, for custom URLs)
- [ ] **SSL Certificate** (optional, for HTTPS)

### AWS Resources That Will Be Created:

- [ ] **VPC** with public/private subnets
- [ ] **RDS PostgreSQL** database instance
- [ ] **S3 Buckets** for documents and static hosting
- [ ] **ECS Cluster** with Fargate service
- [ ] **Application Load Balancer** for high availability
- [ ] **CloudFront Distribution** for CDN
- [ ] **CloudWatch** monitoring and alerts
- [ ] **IAM Roles** and security policies

## 🔐 Security Configuration

### Critical Security Steps:

1. **Generate New SECRET_KEY:**
   ```bash
   python -c 'import secrets; print(secrets.token_urlsafe(32))'
   ```

2. **Remove AWS Credentials from Environment:**
   ```bash
   # DO NOT set these in production (use IAM roles)
   # AWS_ACCESS_KEY_ID=
   # AWS_SECRET_ACCESS_KEY=
   ```

3. **Use AWS Secrets Manager (Recommended):**
   ```bash
   # Store sensitive data in Secrets Manager
   aws secretsmanager create-secret --name "docai/production/database"
   aws secretsmanager create-secret --name "docai/production/app"
   ```

4. **Configure CORS Properly:**
   ```bash
   # Must match your actual frontend URLs
   ALLOWED_ORIGINS=["https://d1234567890.cloudfront.net"]
   ```

## 📊 Deployment Process

### Step-by-Step Deployment:

1. **Configure Environment:**
   ```bash
   ./scripts/configure-production.sh
   ```

2. **Validate Configuration:**
   ```bash
   ./scripts/configure-production.sh validate
   ```

3. **Deploy Infrastructure:**
   ```bash
   ./scripts/deploy.sh production us-east-1
   ```

4. **Monitor Deployment:**
   ```bash
   # Check CloudFormation stacks
   aws cloudformation list-stacks --stack-status-filter CREATE_COMPLETE UPDATE_COMPLETE
   
   # Monitor ECS service
   aws ecs describe-services --cluster docai-production-cluster --services docai-production-backend
   ```

5. **Verify Application:**
   ```bash
   # Test health endpoint
   curl https://[ALB_URL]/health
   
   # Check API documentation
   curl https://[ALB_URL]/docs
   ```

## 🔍 Post-Deployment Verification

### Health Checks:

- [ ] **Backend API** responds at `/health` endpoint
- [ ] **Database** connection successful
- [ ] **S3** file upload/download working
- [ ] **Authentication** login/register functional
- [ ] **AI Analysis** features operational
- [ ] **Frontend** loads and communicates with backend
- [ ] **CORS** allows frontend-backend communication
- [ ] **HTTPS** enforced (no HTTP access)

### Monitoring Setup:

- [ ] **CloudWatch Dashboard** showing metrics
- [ ] **Alarms** configured for critical thresholds
- [ ] **Log Groups** collecting application logs
- [ ] **SNS Notifications** for alerts working

## 💰 Cost Estimation

### Expected Monthly AWS Costs:

| Service | Development | Production | Notes |
|---------|-------------|------------|-------|
| **ECS Fargate** | $15-25 | $30-60 | Based on CPU/memory usage |
| **RDS PostgreSQL** | $15-20 | $25-50 | t3.micro to t3.small |
| **S3 Storage** | $1-5 | $5-20 | Depends on file volume |
| **CloudFront** | $1-3 | $5-15 | Based on traffic |
| **Load Balancer** | $16 | $16 | Fixed ALB cost |
| **Data Transfer** | $1-5 | $5-25 | Based on usage |
| **Total Estimate** | **$49-74** | **$86-186** | Per month |

## 🆘 Troubleshooting

### Common Issues and Solutions:

**Database Connection Failed:**
```bash
# Check RDS endpoint and security groups
aws rds describe-db-instances --db-instance-identifier docai-production-db
```

**CORS Errors:**
```bash
# Verify ALLOWED_ORIGINS matches frontend URL exactly
# Check browser developer tools for exact error
```

**S3 Access Denied:**
```bash
# Check ECS task role permissions
aws iam get-role-policy --role-name docai-production-ecs-task-role --policy-name S3Access
```

**ECS Service Not Starting:**
```bash
# Check ECS service events
aws ecs describe-services --cluster docai-production-cluster --services docai-production-backend
```

### Getting Help:

1. **Check CloudWatch Logs** for detailed error messages
2. **Review CloudFormation Events** for infrastructure issues
3. **Test Individual Components** (database, S3, etc.)
4. **Verify Security Groups** and network connectivity

## 📞 Support Resources

- **AWS Documentation**: https://docs.aws.amazon.com/
- **FastAPI Documentation**: https://fastapi.tiangolo.com/
- **React Documentation**: https://react.dev/
- **Docker Documentation**: https://docs.docker.com/

---

## 🎉 Success Criteria

Your deployment is successful when:

- ✅ All health checks pass
- ✅ Frontend loads without errors
- ✅ Users can register and login
- ✅ File upload to S3 works
- ✅ AI analysis features function
- ✅ Monitoring dashboards show green status
- ✅ No critical alerts in CloudWatch

**Estimated Deployment Time: 15-25 minutes**
**Estimated Setup Time: 30-45 minutes (including configuration)**