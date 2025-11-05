# DocAI - AWS Deployment Ready

A full-stack document analysis application with AI-powered features, ready for AWS cloud deployment.

## 🏗️ Architecture

### Frontend
- **React 18** with Vite for fast development
- **React Router** for client-side routing
- **Modern UI** with responsive design
- **Static hosting** on S3 + CloudFront

### Backend
- **FastAPI** Python framework
- **PostgreSQL** database with SQLAlchemy ORM
- **JWT authentication** with refresh tokens
- **S3 integration** for file storage
- **AI analysis** with OpenAI integration
- **Docker containerization** for ECS deployment

### AWS Infrastructure
- **VPC** with public/private subnets
- **ECS Fargate** for container hosting
- **RDS PostgreSQL** for database
- **S3** for file storage and static hosting
- **CloudFront** CDN for global distribution
- **Application Load Balancer** for high availability
- **CloudWatch** monitoring and alerting

## 🚀 Quick Start

### Local Development

1. **Clone and setup:**
```bash
git clone <repository-url>
cd docai
chmod +x scripts/local-setup.sh
./scripts/local-setup.sh
```

2. **Start services:**
```bash
docker-compose up -d
```

3. **Access the application:**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs

### AWS Deployment

1. **Prerequisites:**
   - AWS CLI configured
   - Docker installed
   - Appropriate AWS permissions

2. **Deploy to AWS:**
```bash
chmod +x scripts/deploy.sh
./scripts/deploy.sh production us-east-1
```

## 📁 Project Structure

```
docai/
├── backend/                 # Python FastAPI backend
│   ├── app/
│   │   ├── api/            # API endpoints
│   │   ├── core/           # Core configuration
│   │   ├── models/         # Database models
│   │   ├── services/       # Business logic
│   │   └── schemas/        # Pydantic schemas
│   ├── Dockerfile          # Backend container
│   └── requirements.txt    # Python dependencies
├── docai/                  # React frontend
│   ├── src/
│   │   ├── components/     # React components
│   │   ├── pages/          # Page components
│   │   └── App.jsx         # Main app component
│   └── package.json        # Node.js dependencies
├── aws/                    # AWS infrastructure
│   └── cloudformation/     # CloudFormation templates
├── scripts/                # Deployment scripts
├── config/                 # Environment configurations
└── docker-compose.yml     # Local development
```

## 🔧 Configuration

### Environment Variables

The application uses environment-specific configuration files:

- `config/development.env` - Local development
- `config/staging.env` - Staging environment  
- `config/production.env` - Production environment

Key variables:
- `DATABASE_URL` - PostgreSQL connection string
- `SECRET_KEY` - JWT signing key
- `AWS_*` - AWS credentials and configuration
- `OPENAI_API_KEY` - OpenAI API key for AI features
- `S3_BUCKET_NAME` - S3 bucket for file storage

### AWS Secrets Manager

Production secrets are managed via AWS Secrets Manager:
- Database credentials
- JWT secret keys
- External API keys

## 🛠️ Development

### Backend Development

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python run.py
```

### Frontend Development

```bash
cd docai
npm install
npm run dev
```

### Database Management

```bash
cd backend
python manage_db.py init     # Initialize database
python manage_db.py sample   # Create sample data
python manage_db.py check    # Check connection
python manage_db.py reset    # Reset database (dev only)
```

## 🔒 Security Features

- **JWT Authentication** with access and refresh tokens
- **Password hashing** with bcrypt
- **CORS configuration** for cross-origin requests
- **Input validation** with Pydantic schemas
- **SQL injection protection** with SQLAlchemy ORM
- **File upload validation** with type and size limits
- **AWS IAM roles** with least privilege access
- **VPC isolation** for database and backend services
- **HTTPS enforcement** via CloudFront and ALB

## 📊 Monitoring

### CloudWatch Dashboard
- Application Load Balancer metrics
- ECS service performance
- RDS database health
- CloudFront distribution stats

### Alerts
- High response times
- Error rate spikes
- Resource utilization
- Database connection issues

### Logs
- Application logs via CloudWatch
- Access logs from ALB and CloudFront
- Database query logs (production)

## 🧪 Testing

### Backend Tests
```bash
cd backend
pytest tests/
```

### Frontend Tests
```bash
cd docai
npm test
```

### Integration Tests
```bash
docker-compose -f docker-compose.test.yml up --abort-on-container-exit
```

## 📦 Deployment

### Infrastructure Deployment

The deployment uses CloudFormation templates in sequence:

1. **VPC Infrastructure** (`vpc-infrastructure.yaml`)
   - VPC with public/private subnets
   - NAT gateways and route tables
   - Security groups

2. **S3 Storage** (`s3-storage.yaml`)
   - Document storage bucket
   - Frontend hosting bucket
   - Deployment artifacts bucket

3. **RDS Database** (`rds-database.yaml`)
   - PostgreSQL instance
   - Subnet groups and parameter groups
   - Secrets Manager integration

4. **ECS Backend** (`ecs-backend.yaml`)
   - ECS cluster and service
   - Application Load Balancer
   - Auto-scaling configuration

5. **CloudFront Frontend** (`cloudfront-frontend.yaml`)
   - CloudFront distribution
   - Origin Access Control
   - Security headers

6. **Monitoring** (`monitoring.yaml`)
   - CloudWatch dashboard
   - Alarms and notifications
   - Custom metrics

### CI/CD Pipeline

GitHub Actions workflow (`.github/workflows/deploy.yml`):
- **Test** - Run backend and frontend tests
- **Security Scan** - Vulnerability scanning with Trivy
- **Deploy Staging** - Auto-deploy from `develop` branch
- **Deploy Production** - Auto-deploy from `main` branch

## 🔍 API Documentation

### Authentication Endpoints
- `POST /api/auth/login` - User login
- `POST /api/auth/register` - User registration
- `POST /api/auth/refresh` - Refresh access token
- `GET /api/auth/me` - Get current user info

### Document Management
- `POST /api/documents/upload` - Upload document
- `GET /api/documents/` - List user documents
- `GET /api/documents/{id}` - Get document details
- `DELETE /api/documents/{id}` - Delete document

### AI Analysis
- `POST /api/analysis/summarize` - Generate summary
- `POST /api/analysis/questions` - Generate questions
- `POST /api/analysis/videos` - Suggest videos
- `POST /api/analysis/insights` - Extract insights

### Health & Status
- `GET /health` - Application health check
- `GET /db/status` - Database status (dev only)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Create an issue in the repository
- Check the documentation in `/docs`
- Review CloudWatch logs for deployment issues

## 🚀 Deployment Status

### Current Implementation Status: ✅ PRODUCTION READY

| Component | Status | Progress |
|-----------|--------|----------|
| Backend API | ✅ Complete | 100% |
| Database Models | ✅ Complete | 100% |
| Authentication | ✅ Complete | 100% |
| File Upload/S3 | ✅ Complete | 100% |
| AI Services | ✅ Complete | 100% |
| AWS Infrastructure | ✅ Complete | 100% |
| Docker Setup | ✅ Complete | 100% |
| Monitoring | ✅ Complete | 100% |
| Security Config | ✅ Complete | 100% |
| CI/CD Pipeline | ✅ Complete | 100% |

**The application is now ready for AWS deployment!** 🎉

### Next Steps:
1. Configure AWS credentials
2. Update environment variables
3. Run deployment script
4. Monitor application health

### Estimated Deployment Time: 15-20 minutes
### Estimated Monthly AWS Cost: $50-150 (depending on usage)