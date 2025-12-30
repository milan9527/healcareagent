"""
Database setup script for Smart Allergen Cartoonizer.
"""

import os
import sys
import logging

# Add project root to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from shared.database import DatabaseConnection, DataAccessLayer
from shared.database.schema import create_all_tables

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def setup_database():
    """Set up the database schema and sample data."""
    try:
        logger.info("Starting database setup...")
        
        # Initialize database connection
        db = DatabaseConnection()
        
        # Test connection
        if not db.test_connection():
            logger.error("Database connection test failed")
            return False
        
        # Create all tables
        if not create_all_tables(db):
            logger.error("Failed to create database tables")
            return False
        
        # Initialize data access layer
        dal = DataAccessLayer(db)
        
        # Create sample data
        if not dal.create_sample_data():
            logger.error("Failed to create sample data")
            return False
        
        logger.info("Database setup completed successfully!")
        return True
        
    except Exception as e:
        logger.error(f"Database setup failed: {str(e)}")
        return False


def main():
    """Main function."""
    print("Smart Allergen Cartoonizer - Database Setup")
    print("=" * 50)
    
    success = setup_database()
    
    if success:
        print("✅ Database setup completed successfully!")
        return 0
    else:
        print("❌ Database setup failed!")
        return 1


if __name__ == "__main__":
    sys.exit(main())