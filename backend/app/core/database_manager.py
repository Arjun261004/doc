"""
Database management utilities for initialization, migrations, and maintenance.
"""

from sqlalchemy import create_engine, text
from sqlalchemy.exc import OperationalError
import logging
import time

from .config import settings
from .database import Base, engine, SessionLocal
from ..models import User, Document, Analysis

logger = logging.getLogger(__name__)


class DatabaseManager:
    """Database management utilities."""
    
    def __init__(self):
        self.engine = engine
        self.session_local = SessionLocal
    
    def wait_for_database(self, max_retries: int = 30, retry_interval: int = 2) -> bool:
        """
        Wait for database to become available.
        
        Args:
            max_retries: Maximum number of connection attempts
            retry_interval: Seconds to wait between attempts
            
        Returns:
            bool: True if database is available, False otherwise
        """
        for attempt in range(max_retries):
            try:
                with self.engine.connect() as conn:
                    conn.execute(text("SELECT 1"))
                logger.info("Database connection successful")
                return True
            except OperationalError as e:
                logger.warning(f"Database connection attempt {attempt + 1} failed: {e}")
                if attempt < max_retries - 1:
                    time.sleep(retry_interval)
                else:
                    logger.error("Max database connection retries exceeded")
                    return False
        return False
    
    def create_database_if_not_exists(self):
        """Create database if it doesn't exist."""
        try:
            # Extract database name from URL
            db_name = settings.database_url.split('/')[-1]
            base_url = settings.database_url.rsplit('/', 1)[0]
            
            # Connect to postgres database to create our database
            temp_engine = create_engine(f"{base_url}/postgres")
            
            with temp_engine.connect() as conn:
                # Check if database exists
                result = conn.execute(
                    text("SELECT 1 FROM pg_database WHERE datname = :db_name"),
                    {"db_name": db_name}
                )
                
                if not result.fetchone():
                    # Create database
                    conn.execute(text("COMMIT"))  # End any existing transaction
                    conn.execute(text(f"CREATE DATABASE {db_name}"))
                    logger.info(f"Created database: {db_name}")
                else:
                    logger.info(f"Database {db_name} already exists")
                    
        except Exception as e:
            logger.error(f"Error creating database: {e}")
            raise
    
    def create_tables(self):
        """Create all database tables."""
        try:
            Base.metadata.create_all(bind=self.engine)
            logger.info("Database tables created successfully")
        except Exception as e:
            logger.error(f"Error creating tables: {e}")
            raise
    
    def drop_tables(self):
        """Drop all database tables."""
        try:
            Base.metadata.drop_all(bind=self.engine)
            logger.info("Database tables dropped successfully")
        except Exception as e:
            logger.error(f"Error dropping tables: {e}")
            raise
    
    def reset_database(self):
        """Reset database by dropping and recreating all tables."""
        logger.warning("Resetting database - all data will be lost!")
        self.drop_tables()
        self.create_tables()
        logger.info("Database reset completed")
    
    def check_connection(self) -> bool:
        """Check if database connection is working."""
        try:
            with self.engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            return True
        except Exception as e:
            logger.error(f"Database connection check failed: {e}")
            return False
    
    def get_table_info(self) -> dict:
        """Get information about database tables."""
        try:
            with self.engine.connect() as conn:
                # Get table names
                result = conn.execute(text("""
                    SELECT table_name 
                    FROM information_schema.tables 
                    WHERE table_schema = 'public'
                """))
                tables = [row[0] for row in result]
                
                table_info = {}
                for table in tables:
                    # Get row count for each table
                    count_result = conn.execute(text(f"SELECT COUNT(*) FROM {table}"))
                    count = count_result.scalar()
                    table_info[table] = {"row_count": count}
                
                return table_info
        except Exception as e:
            logger.error(f"Error getting table info: {e}")
            return {}
    
    def create_sample_data(self):
        """Create sample data for development/testing."""
        from ..core.security import get_password_hash
        
        db = self.session_local()
        try:
            # Check if sample user already exists
            existing_user = db.query(User).filter(User.email == "admin@docai.app").first()
            if existing_user:
                logger.info("Sample data already exists")
                return
            
            # Create sample user
            sample_user = User(
                email="admin@docai.app",
                hashed_password=get_password_hash("admin123"),
                full_name="DocAI Administrator",
                is_active=True,
                is_verified=True,
                bio="Sample administrator user for DocAI"
            )
            
            db.add(sample_user)
            db.commit()
            db.refresh(sample_user)
            
            logger.info("Sample data created successfully")
            logger.info("Sample user: admin@docai.app / admin123")
            
        except Exception as e:
            db.rollback()
            logger.error(f"Error creating sample data: {e}")
            raise
        finally:
            db.close()


# Global database manager instance
db_manager = DatabaseManager()