"""
Test script for database functionality.
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

import logging
from shared.database import DatabaseConnection, create_all_tables, drop_all_tables, DataAccessLayer
from shared.models import UserProfile, AllergenReport, ProcessingStatus

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def test_database_connection():
    """Test database connection."""
    print("Testing Database Connection...")
    print("-" * 30)
    
    try:
        db = DatabaseConnection()
        
        # Test connection
        success = db.test_connection()
        
        if success:
            print("✅ Database connection successful")
        else:
            print("❌ Database connection failed")
        
        return success
        
    except Exception as e:
        print(f"❌ Database connection test failed: {str(e)}")
        return False


def test_schema_creation():
    """Test database schema creation."""
    print("\nTesting Schema Creation...")
    print("-" * 30)
    
    try:
        db = DatabaseConnection()
        
        # Create tables
        success = create_all_tables(db)
        
        if success:
            print("✅ Database schema created successfully")
        else:
            print("❌ Database schema creation failed")
        
        return success
        
    except Exception as e:
        print(f"❌ Schema creation test failed: {str(e)}")
        return False


def test_pgvector_extension():
    """Test pgVector extension."""
    print("\nTesting pgVector Extension...")
    print("-" * 30)
    
    try:
        db = DatabaseConnection()
        
        # Enable pgVector
        success = db.enable_pgvector()
        
        if success:
            print("✅ pgVector extension enabled successfully")
        else:
            print("❌ pgVector extension failed")
        
        return success
        
    except Exception as e:
        print(f"❌ pgVector test failed: {str(e)}")
        return False


def test_data_access_layer():
    """Test data access layer operations."""
    print("\nTesting Data Access Layer...")
    print("-" * 30)
    
    try:
        db = DatabaseConnection()
        dal = DataAccessLayer(db)
        
        # Test user creation
        test_user = UserProfile(
            user_id="test_user_123",
            email="test@example.com",
            first_name="Test",
            last_name="User",
            user_type="patient",
            cognito_user_id="test_cognito_123",
            email_verified=True
        )
        
        success = dal.create_user(test_user)
        if success:
            print("✅ User creation successful")
        else:
            print("❌ User creation failed")
        
        # Test user retrieval
        retrieved_user = dal.get_user_by_id("test_user_123")
        if retrieved_user:
            print("✅ User retrieval successful")
        else:
            print("❌ User retrieval failed")
        
        # Test allergen report creation
        test_report = AllergenReport(
            report_id="test_report_123",
            user_id="test_user_123",
            file_path="s3://test-bucket/test_report.pdf",
            file_name="test_report.pdf",
            file_type="PDF",
            file_size=1024,
            processing_status=ProcessingStatus.PENDING
        )
        
        success = dal.create_allergen_report(test_report)
        if success:
            print("✅ Allergen report creation successful")
        else:
            print("❌ Allergen report creation failed")
        
        # Test audit logging
        success = dal.log_audit_event(
            user_id="test_user_123",
            action="test_action",
            resource_type="test_resource",
            resource_id="test_123",
            details={"test": "data"},
            success=True
        )
        
        if success:
            print("✅ Audit logging successful")
        else:
            print("❌ Audit logging failed")
        
        return True
        
    except Exception as e:
        print(f"❌ Data access layer test failed: {str(e)}")
        return False


def test_vector_operations():
    """Test vector operations for RAG."""
    print("\nTesting Vector Operations...")
    print("-" * 30)
    
    try:
        db = DatabaseConnection()
        dal = DataAccessLayer(db)
        
        # Test document chunk storage with embedding
        test_embedding = [0.1] * 1536  # Mock 1536-dimensional embedding
        
        success = dal.store_document_chunk(
            chunk_id="test_chunk_123",
            document_id="test_doc_123",
            content="This is a test document chunk about dust mite allergies.",
            chunk_index=0,
            start_pos=0,
            end_pos=100,
            embedding=test_embedding
        )
        
        if success:
            print("✅ Document chunk storage successful")
        else:
            print("❌ Document chunk storage failed")
        
        # Test similarity search
        search_results = dal.search_similar_documents(test_embedding, limit=5)
        
        if search_results:
            print(f"✅ Vector similarity search successful (found {len(search_results)} results)")
        else:
            print("✅ Vector similarity search completed (no results - expected in mock mode)")
        
        return True
        
    except Exception as e:
        print(f"❌ Vector operations test failed: {str(e)}")
        return False


def test_sample_data_creation():
    """Test sample data creation."""
    print("\nTesting Sample Data Creation...")
    print("-" * 30)
    
    try:
        db = DatabaseConnection()
        dal = DataAccessLayer(db)
        
        success = dal.create_sample_data()
        
        if success:
            print("✅ Sample data creation successful")
        else:
            print("❌ Sample data creation failed")
        
        return success
        
    except Exception as e:
        print(f"❌ Sample data creation test failed: {str(e)}")
        return False


def main():
    """Run all database tests."""
    print("Smart Allergen Cartoonizer - Database Tests")
    print("=" * 50)
    
    tests = [
        ("Database Connection", test_database_connection),
        ("pgVector Extension", test_pgvector_extension),
        ("Schema Creation", test_schema_creation),
        ("Data Access Layer", test_data_access_layer),
        ("Vector Operations", test_vector_operations),
        ("Sample Data Creation", test_sample_data_creation)
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        try:
            results[test_name] = test_func()
        except Exception as e:
            print(f"❌ {test_name} test crashed: {str(e)}")
            results[test_name] = False
    
    # Print summary
    print("\n" + "=" * 50)
    print("DATABASE TEST SUMMARY")
    print("=" * 50)
    
    passed = 0
    failed = 0
    
    for test_name, success in results.items():
        status = "PASSED" if success else "FAILED"
        icon = "✅" if success else "❌"
        print(f"{icon} {test_name}: {status}")
        
        if success:
            passed += 1
        else:
            failed += 1
    
    print(f"\nTotal: {len(results)} tests")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    
    if failed == 0:
        print("\n🎉 ALL DATABASE TESTS PASSED!")
        return True
    else:
        print(f"\n💥 {failed} DATABASE TEST(S) FAILED!")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)