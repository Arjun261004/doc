"""
Main FastAPI application entry point.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware

from app.core.config import settings
from app.core.database_manager import db_manager

# Create FastAPI application
app = FastAPI(
    title=settings.app_name,
    version=settings.version,
    debug=settings.debug,
    docs_url="/docs" if settings.debug else None,
    redoc_url="/redoc" if settings.debug else None,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

# Add trusted host middleware for production
if not settings.debug:
    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=["docai.app", "*.docai.app", "localhost"]
    )


@app.on_event("startup")
async def startup_event():
    """Initialize application on startup."""
    # Wait for database to be available
    if not db_manager.wait_for_database():
        raise Exception("Database is not available")
    
    # Create database tables
    db_manager.create_tables()
    
    # Create sample data in development
    if settings.debug:
        db_manager.create_sample_data()


@app.get("/")
async def root():
    """Root endpoint for health check."""
    return {
        "message": f"Welcome to {settings.app_name}",
        "version": settings.version,
        "status": "healthy"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    from datetime import datetime
    
    # Check database connection
    db_status = "healthy" if db_manager.check_connection() else "unhealthy"
    
    return {
        "status": "healthy" if db_status == "healthy" else "unhealthy",
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "database": db_status,
        "version": settings.version
    }


@app.get("/db/status")
async def database_status():
    """Database status endpoint."""
    if not settings.debug:
        return {"error": "Not available in production"}
    
    return {
        "connection": db_manager.check_connection(),
        "tables": db_manager.get_table_info(),
        "database_url": settings.database_url.split('@')[1] if '@' in settings.database_url else "hidden"
    }


# Include API routers
from app.api import auth, documents, analysis
app.include_router(auth.router, prefix="/api/auth", tags=["authentication"])
app.include_router(documents.router, prefix="/api/documents", tags=["documents"])
app.include_router(analysis.router, prefix="/api/analysis", tags=["analysis"])

# TODO: Add remaining routers
# from app.api import users
# app.include_router(users.router, prefix="/api/users", tags=["users"])