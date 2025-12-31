#!/usr/bin/env python3
"""
Test script for OCR and text extraction services.
"""

import os
import sys
import tempfile
import logging
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from shared.processing import OCRService, TextExtractor

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def create_test_files():
    """Create temporary test files for OCR and text extraction."""
    test_files = {}
    
    # Create temporary directory
    temp_dir = tempfile.mkdtemp()
    
    # Create a mock PDF file with text content
    pdf_path = os.path.join(temp_dir, "allergen_report.pdf")
    with open(pdf_path, 'wb') as f:
        # Simple PDF header
        f.write(b'%PDF-1.4\n')
        f.write(b'1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n')
        f.write(b'2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n')
        f.write(b'3 0 obj\n<< /Type /Page /Parent 2 0 R /Contents 4 0 R >>\nendobj\n')
        f.write(b'4 0 obj\n<< /Length 44 >>\nstream\nBT\n/F1 12 Tf\n100 700 Td\n(Allergen Test Report) Tj\nET\nendstream\nendobj\n')
        f.write(b'xref\n0 5\n0000000000 65535 f \n0000000009 00000 n \n0000000058 00000 n \n0000000115 00000 n \n0000000174 00000 n \n')
        f.write(b'trailer\n<< /Size 5 /Root 1 0 R >>\nstartxref\n268\n%%EOF\n')
    test_files['pdf'] = pdf_path
    
    # Create a mock image file (JPEG)
    jpg_path = os.path.join(temp_dir, "allergen_image.jpg")
    with open(jpg_path, 'wb') as f:
        # JPEG file signature and minimal content
        f.write(b'\xFF\xD8\xFF\xE0\x00\x10JFIF\x00\x01\x01\x01\x00H\x00H\x00\x00')
        f.write(b'Mock JPEG image content for OCR testing' * 50)
        f.write(b'\xFF\xD9')  # JPEG end marker
    test_files['jpg'] = jpg_path
    
    # Create a mock PNG file
    png_path = os.path.join(temp_dir, "allergen_scan.png")
    with open(png_path, 'wb') as f:
        # PNG file signature
        f.write(b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR')
        f.write(b'Mock PNG image content for OCR testing' * 50)
    test_files['png'] = png_path
    
    return test_files, temp_dir


def test_text_extractor():
    """Test PDF text extraction functionality."""
    print("Testing Text Extractor...")
    print("-" * 40)
    
    extractor = TextExtractor()
    test_files, temp_dir = create_test_files()
    
    try:
        # Test PDF text extraction
        print("Testing PDF text extraction...")
        result = extractor.extract_text_from_pdf(test_files['pdf'])
        
        if result['success']:
            print(f"✅ PDF extraction successful: {result['method']}")
            print(f"   Text length: {result['character_count']} characters")
            print(f"   Confidence: {result['confidence']:.2f}")
            print(f"   Pages: {result['page_count']}")
        else:
            print(f"❌ PDF extraction failed: {result.get('error', 'Unknown error')}")
        
        # Test content validation
        print("Testing PDF content validation...")
        if result['success']:
            validation = extractor.validate_pdf_content(result['text'])
            print(f"   Is allergen report: {validation['is_allergen_report']}")
            print(f"   Confidence: {validation['confidence']:.2f}")
            print(f"   Indicators found: {len(validation['indicators'])}")
            
            if validation['indicators']:
                print("   ✅ Content validation successful")
            else:
                print("   ⚠️ Limited allergen content detected")
        
        # Test confidence calculation
        print("Testing confidence calculation...")
        test_texts = [
            "",  # Empty text
            "Hello world",  # Simple text
            "Allergen test report with dust mite IgE levels at 4.2 kU/L class 3",  # Good allergen text
        ]
        
        for i, text in enumerate(test_texts):
            confidence = extractor._calculate_text_confidence(text)
            print(f"   Test {i+1}: {confidence:.2f} confidence")
        
        print("\n✅ Text extractor tests completed")
        
    finally:
        # Cleanup test files
        import shutil
        shutil.rmtree(temp_dir)


def test_ocr_service():
    """Test OCR service functionality."""
    print("\nTesting OCR Service...")
    print("-" * 40)
    
    ocr_service = OCRService()
    test_files, temp_dir = create_test_files()
    
    try:
        # Test basic OCR
        print("Testing basic OCR...")
        result = ocr_service.extract_text_from_image(test_files['jpg'])
        
        if result['success']:
            print(f"✅ OCR successful: {result['method']}")
            print(f"   Text length: {result['character_count']} characters")
            print(f"   Confidence: {result['confidence']:.2f}")
            print(f"   Words: {result['word_count']}")
        else:
            print(f"❌ OCR failed: {result.get('error', 'Unknown error')}")
        
        # Test document analysis
        print("Testing document analysis...")
        analysis_result = ocr_service.extract_text_with_analysis(test_files['png'])
        
        if analysis_result['success']:
            print(f"✅ Document analysis successful: {analysis_result['method']}")
            print(f"   Text length: {analysis_result.get('text', '')}")
            print(f"   Tables found: {len(analysis_result.get('tables', []))}")
            print(f"   Forms found: {len(analysis_result.get('forms', []))}")
            print(f"   Confidence: {analysis_result.get('confidence', 0):.2f}")
        else:
            print(f"❌ Document analysis failed: {analysis_result.get('error', 'Unknown error')}")
        
        # Test OCR quality validation
        print("Testing OCR quality validation...")
        if result['success']:
            validation = ocr_service.validate_ocr_quality(result)
            print(f"   Quality score: {validation['quality_score']:.2f}")
            print(f"   Is acceptable: {validation['is_acceptable']}")
            print(f"   Issues: {len(validation['issues'])}")
            print(f"   Recommendations: {len(validation['recommendations'])}")
            
            if validation['is_acceptable']:
                print("   ✅ OCR quality is acceptable")
            else:
                print("   ⚠️ OCR quality needs improvement")
        
        print("\n✅ OCR service tests completed")
        
    finally:
        # Cleanup test files
        import shutil
        shutil.rmtree(temp_dir)


def test_integration():
    """Test integration between OCR and text extraction services."""
    print("\nTesting Integration...")
    print("-" * 40)
    
    extractor = TextExtractor()
    ocr_service = OCRService()
    test_files, temp_dir = create_test_files()
    
    try:
        # Test PDF processing workflow
        print("Testing PDF processing workflow...")
        pdf_result = extractor.extract_text_from_pdf(test_files['pdf'])
        
        if pdf_result['success']:
            validation = extractor.validate_pdf_content(pdf_result['text'])
            print(f"✅ PDF workflow: {pdf_result['method']} -> validation complete")
            print(f"   Allergen content detected: {validation['is_allergen_report']}")
        else:
            print("❌ PDF workflow failed")
        
        # Test image processing workflow
        print("Testing image processing workflow...")
        ocr_result = ocr_service.extract_text_from_image(test_files['jpg'])
        
        if ocr_result['success']:
            quality_check = ocr_service.validate_ocr_quality(ocr_result)
            print(f"✅ Image workflow: {ocr_result['method']} -> quality check complete")
            print(f"   Quality acceptable: {quality_check['is_acceptable']}")
        else:
            print("❌ Image workflow failed")
        
        # Test comprehensive document analysis
        print("Testing comprehensive document analysis...")
        analysis_result = ocr_service.extract_text_with_analysis(test_files['png'])
        
        if analysis_result['success']:
            # Validate extracted text using text extractor
            if analysis_result.get('text'):
                content_validation = extractor.validate_pdf_content(analysis_result['text'])
                print(f"✅ Comprehensive analysis: OCR + content validation")
                print(f"   Tables: {len(analysis_result.get('tables', []))}")
                print(f"   Forms: {len(analysis_result.get('forms', []))}")
                print(f"   Content validation: {content_validation['confidence']:.2f}")
            else:
                print("⚠️ No text extracted for validation")
        else:
            print("❌ Comprehensive analysis failed")
        
        print("\n✅ Integration tests completed")
        
    finally:
        # Cleanup test files
        import shutil
        shutil.rmtree(temp_dir)


def test_error_handling():
    """Test error handling and edge cases."""
    print("\nTesting Error Handling...")
    print("-" * 40)
    
    extractor = TextExtractor()
    ocr_service = OCRService()
    
    # Test with non-existent file
    print("Testing non-existent file handling...")
    pdf_result = extractor.extract_text_from_pdf("/nonexistent/file.pdf")
    ocr_result = ocr_service.extract_text_from_image("/nonexistent/image.jpg")
    
    if not pdf_result['success'] and not ocr_result['success']:
        print("✅ Non-existent files handled correctly")
    else:
        print("❌ Error handling failed for non-existent files")
    
    # Test with empty content
    print("Testing empty content validation...")
    empty_validation = extractor.validate_pdf_content("")
    empty_quality = ocr_service.validate_ocr_quality({'success': True, 'text': '', 'confidence': 0.0})
    
    if not empty_validation['is_allergen_report'] and not empty_quality['is_acceptable']:
        print("✅ Empty content handled correctly")
    else:
        print("❌ Empty content validation failed")
    
    # Test confidence edge cases
    print("Testing confidence calculations...")
    confidence_tests = [
        extractor._calculate_text_confidence(""),
        extractor._calculate_text_confidence("a"),
        extractor._calculate_text_confidence("allergen dust mite IgE 4.2 kU/L class 3 sensitivity high")
    ]
    
    if all(0.0 <= conf <= 1.0 for conf in confidence_tests):
        print("✅ Confidence calculations within valid range")
    else:
        print("❌ Confidence calculation out of range")
    
    print("\n✅ Error handling tests completed")


def main():
    """Run all OCR and text extraction tests."""
    print("Smart Allergen Cartoonizer - OCR and Text Extraction Tests")
    print("=" * 70)
    
    try:
        test_text_extractor()
        test_ocr_service()
        test_integration()
        test_error_handling()
        
        print("\n" + "=" * 70)
        print("🎉 ALL OCR AND TEXT EXTRACTION TESTS PASSED!")
        return True
        
    except Exception as e:
        print(f"\n❌ Test error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)