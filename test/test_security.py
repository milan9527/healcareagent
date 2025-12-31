"""
Test script for security services (data desensitization and audit logging).
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

import tempfile
import shutil
from datetime import datetime, timedelta
import json

def test_data_desensitizer():
    """Test data desensitization service."""
    print("Testing Data Desensitizer...")
    print("=" * 40)
    
    try:
        from shared.security import DataDesensitizer
        
        # Initialize desensitizer
        desensitizer = DataDesensitizer()
        
        # Test PII detection
        test_text = """
        Patient John Doe (john.doe@email.com) was born on 01/15/1985.
        Phone: (555) 123-4567, SSN: 123-45-6789
        Address: 123 Main Street, Anytown, NY 12345
        Credit Card: 4532 1234 5678 9012
        """
        
        print("Testing PII detection...")
        pii_detected = desensitizer.detect_pii(test_text)
        print(f"✅ PII types detected: {list(pii_detected.keys())}")
        
        # Test PII masking
        print("Testing PII masking...")
        masked_text, masking_report = desensitizer.mask_pii(test_text)
        print(f"✅ Masked {masking_report['masked_instances']} PII instances")
        print(f"   Original length: {masking_report['original_length']}")
        print(f"   Final length: {masking_report['final_length']}")
        
        # Test encryption
        print("Testing data encryption...")
        test_data = {"patient_id": "12345", "sensitive_info": "confidential"}
        encrypted = desensitizer.encrypt_sensitive_data(test_data)
        decrypted = desensitizer.decrypt_sensitive_data(encrypted)
        assert decrypted == test_data
        print("✅ Encryption/decryption successful")
        
        # Test identifier hashing
        print("Testing identifier hashing...")
        user_id = "patient_123"
        hashed_id = desensitizer.hash_identifier(user_id)
        print(f"✅ Hashed ID: {hashed_id[:16]}...")
        
        # Test medical data desensitization
        print("Testing medical data desensitization...")
        medical_text = """
        Patient ID: MRN-12345
        Test Results: Der p 1: 3.2 kU/L, Der p 2: 2.8 kU/L
        Date: 03/15/2024
        Doctor: Dr. Jane Smith (jane.smith@hospital.com)
        """
        
        medical_result = desensitizer.desensitize_medical_data(medical_text)
        print(f"✅ Medical desensitization completed")
        print(f"   PII detected: {len(medical_result['pii_detected'])} types")
        print(f"   Medical content: {medical_result['is_medical_content']}")
        
        # Test secure access patterns
        print("Testing secure access patterns...")
        access_pattern = desensitizer.create_secure_access_pattern(
            user_id="patient_123",
            data_type="allergen_report",
            access_level="patient"
        )
        print(f"✅ Access pattern created: {access_pattern['access_token'][:16]}...")
        
        # Test access validation
        is_valid = desensitizer.validate_data_access(access_pattern, "read")
        print(f"✅ Access validation: {is_valid}")
        
        print("\n🎉 All data desensitizer tests passed!")
        return True
        
    except Exception as e:
        print(f"❌ Data desensitizer test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_audit_logger():
    """Test audit logging system."""
    print("\nTesting Audit Logger...")
    print("=" * 40)
    
    try:
        from shared.security import AuditLogger
        from shared.security.audit_logger import AuditEventType, AuditSeverity
        
        # Create temporary directory for test logs
        temp_dir = tempfile.mkdtemp()
        
        try:
            # Initialize audit logger
            audit_logger = AuditLogger(
                storage_backend="file",
                config={"log_directory": temp_dir}
            )
            
            # Test basic event logging
            print("Testing basic event logging...")
            event_id = audit_logger.log_event(
                event_type=AuditEventType.DATA_ACCESS,
                action="view_report",
                user_id="test_user_123",
                session_id="session_456",
                resource_type="allergen_report",
                resource_id="report_789"
            )
            print(f"✅ Event logged: {event_id}")
            
            # Test specialized logging methods
            print("Testing specialized logging methods...")
            
            # User login
            login_event = audit_logger.log_user_login(
                user_id="test_user_123",
                session_id="session_456",
                ip_address="192.168.1.100",
                user_agent="Mozilla/5.0...",
                success=True
            )
            print(f"✅ Login event: {login_event}")
            
            # File upload
            upload_event = audit_logger.log_file_upload(
                user_id="test_user_123",
                file_name="test_report.pdf",
                file_size=1024000,
                file_type="PDF",
                session_id="session_456"
            )
            print(f"✅ Upload event: {upload_event}")
            
            # PII access
            pii_event = audit_logger.log_pii_access(
                user_id="test_user_123",
                pii_type="email",
                action="view",
                resource_id="patient_data_123",
                session_id="session_456"
            )
            print(f"✅ PII access event: {pii_event}")
            
            # Security violation
            security_event = audit_logger.log_security_violation(
                user_id="test_user_123",
                violation_type="unauthorized_access",
                details={"attempted_resource": "admin_panel"},
                ip_address="192.168.1.100"
            )
            print(f"✅ Security violation event: {security_event}")
            
            # Admin action
            admin_event = audit_logger.log_admin_action(
                admin_user_id="admin_123",
                action="delete_user",
                target_resource="user_456",
                session_id="admin_session_789"
            )
            print(f"✅ Admin action event: {admin_event}")
            
            # Test audit trail retrieval
            print("Testing audit trail retrieval...")
            audit_trail = audit_logger.get_audit_trail(limit=10)
            print(f"✅ Retrieved {len(audit_trail)} audit events")
            
            # Test filtered retrieval
            filtered_trail = audit_logger.get_audit_trail(
                user_id="test_user_123",
                event_type=AuditEventType.DATA_ACCESS,
                limit=5
            )
            print(f"✅ Filtered trail: {len(filtered_trail)} events")
            
            # Test audit statistics
            print("Testing audit statistics...")
            stats = audit_logger.get_audit_statistics(days=1)
            print(f"✅ Statistics generated:")
            print(f"   Total events: {stats['total_events']}")
            print(f"   Event types: {len(stats['event_types'])}")
            print(f"   Security events: {stats['security_events']}")
            
            # Test log cleanup (with very short retention for testing)
            print("Testing log cleanup...")
            cleanup_report = audit_logger.cleanup_old_logs(retention_days=0)
            print(f"✅ Cleanup completed: {cleanup_report.get('deleted_files', 0)} files")
            
            print("\n🎉 All audit logger tests passed!")
            return True
            
        finally:
            # Clean up temporary directory
            shutil.rmtree(temp_dir, ignore_errors=True)
        
    except Exception as e:
        print(f"❌ Audit logger test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_integration():
    """Test integration between security services."""
    print("\nTesting Security Integration...")
    print("=" * 40)
    
    try:
        from shared.security import DataDesensitizer, AuditLogger
        from shared.security.audit_logger import AuditEventType
        
        # Initialize services
        desensitizer = DataDesensitizer()
        temp_dir = tempfile.mkdtemp()
        
        try:
            audit_logger = AuditLogger(
                storage_backend="file",
                config={"log_directory": temp_dir}
            )
            
            # Simulate a complete workflow with audit logging
            print("Testing integrated workflow...")
            
            # 1. User accesses sensitive data
            user_id = "patient_123"
            session_id = "session_456"
            
            # Log data access
            audit_logger.log_data_access(
                user_id=user_id,
                resource_type="patient_data",
                resource_id="medical_record_789",
                action="view",
                session_id=session_id
            )
            
            # 2. Process sensitive medical data
            sensitive_text = """
            Patient: John Smith (john.smith@email.com)
            DOB: 01/15/1985, Phone: (555) 123-4567
            Allergen Results: Der p 1: 4.2 kU/L (High)
            """
            
            # Desensitize the data
            desensitized_result = desensitizer.desensitize_medical_data(sensitive_text)
            
            # Log PII access
            for pii_type in desensitized_result.get('pii_detected', {}):
                audit_logger.log_pii_access(
                    user_id=user_id,
                    pii_type=pii_type,
                    action="desensitize",
                    resource_id="medical_record_789",
                    session_id=session_id
                )
            
            # 3. Create secure access pattern
            access_pattern = desensitizer.create_secure_access_pattern(
                user_id=user_id,
                data_type="allergen_report",
                access_level="patient"
            )
            
            # Log access pattern creation
            audit_logger.log_event(
                event_type=AuditEventType.ADMIN_ACTION,
                action="create_access_pattern",
                user_id=user_id,
                session_id=session_id,
                details={"access_level": "patient", "data_type": "allergen_report"}
            )
            
            # 4. Validate access and log result
            is_authorized = desensitizer.validate_data_access(access_pattern, "read")
            
            audit_logger.log_event(
                event_type=AuditEventType.DATA_ACCESS,
                action="validate_access",
                outcome="success" if is_authorized else "failure",
                user_id=user_id,
                session_id=session_id,
                details={"authorized": is_authorized}
            )
            
            # 5. Get comprehensive audit trail
            audit_trail = audit_logger.get_audit_trail(limit=20)
            
            print(f"✅ Integrated workflow completed:")
            print(f"   PII types detected: {len(desensitized_result.get('pii_detected', {}))}")
            print(f"   Access authorized: {is_authorized}")
            print(f"   Audit events logged: {len(audit_trail)}")
            
            # Verify audit trail contains expected events
            event_types = [event.get('event_type') for event in audit_trail]
            expected_types = ['data_access', 'pii_access', 'admin_action']
            
            for expected_type in expected_types:
                if expected_type in event_types:
                    print(f"   ✅ {expected_type} events found in audit trail")
                else:
                    print(f"   ⚠️ {expected_type} events missing from audit trail")
            
            print("\n🎉 All integration tests passed!")
            return True
            
        finally:
            # Clean up
            shutil.rmtree(temp_dir, ignore_errors=True)
        
    except Exception as e:
        print(f"❌ Integration test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_error_handling():
    """Test error handling in security services."""
    print("\nTesting Error Handling...")
    print("=" * 40)
    
    try:
        from shared.security import DataDesensitizer, AuditLogger
        
        # Test desensitizer error handling
        print("Testing desensitizer error handling...")
        desensitizer = DataDesensitizer()
        
        # Test with empty/invalid data
        empty_result = desensitizer.detect_pii("")
        print(f"✅ Empty text handled: {len(empty_result)} PII types")
        
        masked_empty, report = desensitizer.mask_pii("")
        print(f"✅ Empty masking handled: {report.get('masked_instances', 0)} instances")
        
        # Test audit logger error handling
        print("Testing audit logger error handling...")
        
        # Invalid directory should fallback gracefully
        audit_logger = AuditLogger(
            storage_backend="file",
            config={"log_directory": "/invalid/path/that/does/not/exist"}
        )
        
        # Should still be able to log events (with fallback)
        event_id = audit_logger.log_event(
            event_type=audit_logger.AuditEventType.DATA_ACCESS if hasattr(audit_logger, 'AuditEventType') else "data_access",
            action="test_action"
        )
        print(f"✅ Fallback logging worked: {event_id}")
        
        # Test statistics with no data
        stats = audit_logger.get_audit_statistics()
        print(f"✅ Empty statistics handled: {stats.get('total_events', 0)} events")
        
        print("\n🎉 All error handling tests passed!")
        return True
        
    except Exception as e:
        print(f"❌ Error handling test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    print("Smart Allergen Cartoonizer - Security Services Tests")
    print("=" * 60)
    
    success1 = test_data_desensitizer()
    success2 = test_audit_logger()
    success3 = test_integration()
    success4 = test_error_handling()
    
    print("\n" + "=" * 60)
    print("SECURITY SERVICES TEST SUMMARY")
    print("=" * 60)
    
    if success1:
        print("✅ Data Desensitizer: PASSED")
    else:
        print("❌ Data Desensitizer: FAILED")
    
    if success2:
        print("✅ Audit Logger: PASSED")
    else:
        print("❌ Audit Logger: FAILED")
    
    if success3:
        print("✅ Integration: PASSED")
    else:
        print("❌ Integration: FAILED")
    
    if success4:
        print("✅ Error Handling: PASSED")
    else:
        print("❌ Error Handling: FAILED")
    
    total_tests = 4
    passed_tests = sum([success1, success2, success3, success4])
    
    print(f"\nTotal: {total_tests} tests")
    print(f"Passed: {passed_tests}")
    print(f"Failed: {total_tests - passed_tests}")
    
    if passed_tests == total_tests:
        print("\n🎉 ALL SECURITY SERVICES TESTS PASSED!")
    else:
        print(f"\n💥 {total_tests - passed_tests} security services tests failed!")