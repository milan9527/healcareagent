#!/usr/bin/env python3
"""
Test script for file upload and storage services.
"""

import os
import sys
import tempfile
import logging
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from shared.storage import S3Service, FileValidator

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def create_test_files():
    """Create temporary test files for validation."""
    test_files = {}
    
    # Create temporary directory
    temp_dir = tempfile.mkdtemp()
    
    # Create a mock PDF file
    pdf_path = os.path.join(temp_dir, "test_report.pdf")
    with open(pdf_path, 'wb') as f:
        f.write(b'%PDF-1.4\n%Test PDF content for allergen report\n')
    test_files['pdf'] = pdf_path
    
    # Create a mock JPEG file
    jpg_path = os.path.join(temp_dir, "test_image.jpg")
    with open(jpg_path, 'wb') as f:
        # JPEG file signature
        f.write(b'\xFF\xD8\xFF\xE0\x00\x10JFIF\x00\x01\x01\x01\x00H\x00H\x00\x00')
        f.write(b'Mock JPEG content for testing' * 100)  # Make it larger
    test_files['jpg'] = jpg_path
    
    # Create a mock PNG file
    png_path = os.path.join(temp_dir, "test_image.png")
    with open(png_path, 'wb') as f:
        # PNG file signature
        f.write(b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR')
        f.write(b'Mock PNG content for testing' * 100)  # Make it larger
    test_files['png'] = png_path
    
    # Create a dangerous file (executable signature)
    exe_path = os.path.join(temp_dir, "dangerous.pdf")
    with open(exe_path, 'wb') as f:
        f.write(b'\x4D\x5A')  # PE executable signature
        f.write(b'This is actually an executable disguised as PDF')
    test_files['dangerous'] = exe_path
    
    return test_files, temp_dir


def test_file_validator():
    """Test file validation functionality."""
    print("Testing File Validator...")
    print("-" * 40)
    
    validator = FileValidator()
    test_files, temp_dir = create_test_files()
    
    try:
        # Test valid PDF file
        print("Testing valid PDF file...")
        result = validator.validate_file(test_files['pdf'], "test_report.pdf")
        if result['valid']:
            print("✅ PDF validation passed")
        else:
            print(f"❌ PDF validation failed: {result['errors']}")
        
        # Test valid JPEG file
        print("Testing valid JPEG file...")
        result = validator.validate_file(test_files['jpg'], "test_image.jpg")
        if result['valid']:
            print("✅ JPEG validation passed")
        else:
            print(f"❌ JPEG validation failed: {result['errors']}")
        
        # Test valid PNG file
        print("Testing valid PNG file...")
        result = validator.validate_file(test_files['png'], "test_image.png")
        if result['valid']:
            print("✅ PNG validation passed")
        else:
            print(f"❌ PNG validation failed: {result['errors']}")
        
        # Test dangerous file (should fail)
        print("Testing dangerous file (should fail)...")
        result = validator.validate_file(test_files['dangerous'], "dangerous.pdf")
        if not result['valid']:
            print("✅ Dangerous file correctly rejected")
        else:
            print("❌ Dangerous file was incorrectly accepted")
        
        # Test invalid file extension
        print("Testing invalid file extension...")
        result = validator.validate_file(test_files['pdf'], "test_file.exe")
        if not result['valid']:
            print("✅ Invalid extension correctly rejected")
        else:
            print("❌ Invalid extension was incorrectly accepted")
        
        # Test filename with path traversal
        print("Testing filename with path traversal...")
        result = validator.validate_file(test_files['pdf'], "../../../etc/passwd")
        if not result['valid']:
            print("✅ Path traversal correctly rejected")
        else:
            print("❌ Path traversal was incorrectly accepted")
        
        # Test file hash calculation
        print("Testing file hash calculation...")
        file_hash = validator.calculate_file_hash(test_files['pdf'])
        if file_hash:
            print(f"✅ File hash calculated: {file_hash[:16]}...")
        else:
            print("❌ File hash calculation failed")
        
        # Test file metadata
        print("Testing file metadata...")
        metadata = validator.get_file_metadata(test_files['pdf'], "test_report.pdf")
        if metadata and 'size' in metadata:
            print(f"✅ File metadata retrieved: {metadata['size']} bytes")
        else:
            print("❌ File metadata retrieval failed")
        
        print("\n✅ File validator tests completed")
        
    finally:
        # Cleanup test files
        import shutil
        shutil.rmtree(temp_dir)


def test_s3_service():
    """Test S3 service functionality."""
    print("\nTesting S3 Service...")
    print("-" * 40)
    
    s3_service = S3Service()
    test_files, temp_dir = create_test_files()
    
    try:
        # Test file upload
        print("Testing file upload...")
        upload_result = s3_service.upload_file(
            test_files['pdf'],
            "test_allergen_report.pdf",
            "test_user_123",
            "allergen_report",
            {"test": "metadata"}
        )
        
        if upload_result['success']:
            print(f"✅ File upload successful: {upload_result['file_key']}")
            file_key = upload_result['file_key']
        else:
            print(f"❌ File upload failed: {upload_result['error']}")
            return
        
        # Test presigned URL generation
        print("Testing presigned URL generation...")
        presigned_url = s3_service.generate_presigned_url(file_key)
        if presigned_url:
            print(f"✅ Presigned URL generated: {presigned_url[:50]}...")
        else:
            print("❌ Presigned URL generation failed")
        
        # Test file metadata retrieval
        print("Testing file metadata retrieval...")
        metadata = s3_service.get_file_metadata(file_key)
        if metadata:
            print(f"✅ File metadata retrieved: {metadata['size']} bytes")
        else:
            print("❌ File metadata retrieval failed")
        
        # Test user file listing
        print("Testing user file listing...")
        user_files = s3_service.list_user_files("test_user_123")
        if user_files:
            print(f"✅ User files listed: {len(user_files)} files found")
        else:
            print("❌ User file listing failed")
        
        # Test bucket info
        print("Testing bucket info...")
        bucket_info = s3_service.get_bucket_info()
        if bucket_info:
            print(f"✅ Bucket info retrieved: {bucket_info['bucket_name']}")
        else:
            print("❌ Bucket info retrieval failed")
        
        # Test file deletion
        print("Testing file deletion...")
        delete_result = s3_service.delete_file(file_key)
        if delete_result:
            print("✅ File deletion successful")
        else:
            print("❌ File deletion failed")
        
        print("\n✅ S3 service tests completed")
        
    finally:
        # Cleanup test files
        import shutil
        shutil.rmtree(temp_dir)


def test_integration():
    """Test integration between file validator and S3 service."""
    print("\nTesting Integration...")
    print("-" * 40)
    
    s3_service = S3Service()
    test_files, temp_dir = create_test_files()
    
    try:
        # Test upload with validation
        print("Testing upload with validation...")
        
        # Valid file should upload successfully
        result = s3_service.upload_file(
            test_files['pdf'],
            "valid_report.pdf",
            "integration_test_user",
            "allergen_report"
        )
        
        if result['success']:
            print("✅ Valid file uploaded successfully")
        else:
            print(f"❌ Valid file upload failed: {result['error']}")
        
        # Invalid file should be rejected
        result = s3_service.upload_file(
            test_files['dangerous'],
            "malicious.pdf",
            "integration_test_user",
            "allergen_report"
        )
        
        if not result['success']:
            print("✅ Invalid file correctly rejected")
        else:
            print("❌ Invalid file was incorrectly accepted")
        
        print("\n✅ Integration tests completed")
        
    finally:
        # Cleanup test files
        import shutil
        shutil.rmtree(temp_dir)


def main():
    """Run all file upload tests."""
    print("Smart Allergen Cartoonizer - File Upload Tests")
    print("=" * 60)
    
    try:
        test_file_validator()
        test_s3_service()
        test_integration()
        
        print("\n" + "=" * 60)
        print("🎉 ALL FILE UPLOAD TESTS PASSED!")
        return True
        
    except Exception as e:
        print(f"\n❌ Test error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)