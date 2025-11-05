#!/usr/bin/env python3
"""
Database management CLI script for DocAI backend.
"""

import argparse
import sys
import logging
from app.core.database_manager import db_manager
from app.core.config import settings

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def init_db():
    """Initialize database with tables."""
    logger.info("Initializing database...")
    
    # Wait for database
    if not db_manager.wait_for_database():
        logger.error("Database is not available")
        sys.exit(1)
    
    # Create tables
    db_manager.create_tables()
    logger.info("Database initialized successfully")


def reset_db():
    """Reset database (drop and recreate all tables)."""
    logger.warning("This will delete ALL data in the database!")
    
    if not settings.debug:
        logger.error("Database reset is only allowed in development mode")
        sys.exit(1)
    
    confirm = input("Are you sure you want to reset the database? (yes/no): ")
    if confirm.lower() != 'yes':
        logger.info("Database reset cancelled")
        return
    
    db_manager.reset_database()
    logger.info("Database reset completed")


def create_sample_data():
    """Create sample data for development."""
    logger.info("Creating sample data...")
    
    if not settings.debug:
        logger.error("Sample data creation is only allowed in development mode")
        sys.exit(1)
    
    db_manager.create_sample_data()
    logger.info("Sample data created successfully")


def check_db():
    """Check database connection and status."""
    logger.info("Checking database connection...")
    
    if db_manager.check_connection():
        logger.info("Database connection: OK")
        
        # Get table info
        table_info = db_manager.get_table_info()
        if table_info:
            logger.info("Database tables:")
            for table, info in table_info.items():
                logger.info(f"  - {table}: {info['row_count']} rows")
        else:
            logger.info("No tables found")
    else:
        logger.error("Database connection: FAILED")
        sys.exit(1)


def main():
    """Main CLI function."""
    parser = argparse.ArgumentParser(description="DocAI Database Management")
    parser.add_argument(
        "command",
        choices=["init", "reset", "check", "sample"],
        help="Database management command"
    )
    
    args = parser.parse_args()
    
    try:
        if args.command == "init":
            init_db()
        elif args.command == "reset":
            reset_db()
        elif args.command == "check":
            check_db()
        elif args.command == "sample":
            create_sample_data()
    except Exception as e:
        logger.error(f"Command failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()