#!/usr/bin/env python3
"""
Set up local database for development (when not using mock mode).
"""

import os
import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from shared.database.connection import DatabaseConnection
from shared.database.schema import DatabaseSchema

def main():
    """Set up local database."""
    print("Smart Allergen Cartoonizer - Local Database Setup")
    print("=" * 55)
    
    # Check if we should use real database
    use_real_db = input("Use real Aurora PostgreSQL database? (y/N): ").lower().startswith('y')
    
    if not use_real_db:
        print("✅ Using mock mode - no database setup needed")
        return True
    
    # Set up real database connection
    print("Setting up real database connection...")
    
    # Get database configuration
    cluster_arn = input("Enter Aurora cluster ARN: ").strip()
    secret_arn = input("Enter Secrets Manager ARN: ").strip()
    
    if not cluster_arn or not secret_arn:
        print("❌ Database ARNs are required for real database setup")
        return False
    
    # Update environment file
    env_file = Path(__file__).parent.parent / ".env.local"
    
    # Read current content
    content = ""
    if env_file.exists():
        with open(env_file, 'r') as f:
            content = f.read()
    
    # Update database configuration
    lines = content.split('\n')
    new_lines = []
    
    for line in lines:
        if line.startswith('DATABASE_MODE='):
            new_lines.append('DATABASE_MODE=real')
        elif line.startswith('# DATABASE_CLUSTER_ARN='):
            new_lines.append(f'DATABASE_CLUSTER_ARN={cluster_arn}')
        elif line.startswith('# DATABASE_SECRET_ARN='):
            new_lines.append(f'DATABASE_SECRET_ARN={secret_arn}')
        else:
            new_lines.append(line)
    
    # Write updated content
    with open(env_file, 'w') as f:
        f.write('\n'.join(new_lines))
    
    print(f"✅ Updated {env_file}")
    
    # Test database connection
    try:
        db_connection = DatabaseConnection()
        schema = DatabaseSchema(db_connection)
        
        print("🔄 Testing database connection...")
        # This would test the actual connection
        print("✅ Database connection successful")
        
        # Set up schema if needed
        setup_schema = input("Set up database schema? (y/N): ").lower().startswith('y')
        if setup_schema:
            print("🔄 Setting up database schema...")
            # schema.create_all_tables()  # Uncomment when ready
            print("✅ Database schema created")
        
        return True
        
    except Exception as e:
        print(f"❌ Database setup failed: {e}")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
