# DocAI Backend

Python FastAPI backend for the DocAI document analysis application.

## Setup

### Prerequisites
- Python 3.11+
- PostgreSQL
- Redis (optional, for caching)

### Installation

1. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your configuration
```

4. Run the application:
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Development

### Project Structure
```
backend/
├── app/
│   ├── api/          # API endpoints
│   ├── core/         # Core configuration and utilities
│   ├── models/       # Database models
│   ├── services/     # Business logic services
│   └── main.py       # FastAPI application
├── requirements.txt  # Python dependencies
└── .env.example     # Environment configuration template
```

### API Documentation
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Environment Variables
See `.env.example` for all available configuration options.

## Deployment

The application is designed to be deployed on AWS using:
- ECS Fargate for container hosting
- RDS PostgreSQL for database
- S3 for file storage
- CloudFront for CDN

See the deployment documentation for detailed instructions.