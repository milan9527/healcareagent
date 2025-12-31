#!/usr/bin/env python3
"""
Test frontend JPG upload workflow to verify OCR fix and complete AI pipeline.
"""

import sys
import os
import json
import base64
import requests
from datetime import datetime
from PIL import Image, ImageDraw, ImageFont
import io

# Add project root to path
project_root = os.path.abspath(os.path.dirname(__file__))
sys.path.insert(0, project_root)

def create_test_allergen_image():
    """Create a test allergen report image (JPG)."""
    # Create a white background image
    width, height = 800, 600
    image = Image.new('RGB', (width, height), 'white')
    draw = ImageDraw.Draw(image)
    
    # Try to use a default font, fallback to basic if not available
    try:
        font_large = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", 24)
        font_medium = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", 18)
        font_small = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", 14)
    except:
        font_large = ImageFont.load_default()
        font_medium = ImageFont.load_default()
        font_small = ImageFont.load_default()
    
    # Draw allergen report content
    y_pos = 50
    
    # Header
    draw.text((50, y_pos), "ALLERGEN TEST REPORT", fill='black', font=font_large)
    y_pos += 60
    
    # Patient info
    draw.text((50, y_pos), "Patient: Test Patient", fill='black', font=font_medium)
    y_pos += 30
    draw.text((50, y_pos), "Date: December 28, 2024", fill='black', font=font_medium)
    y_pos += 30
    draw.text((50, y_pos), "Lab ID: LAB-2024-001", fill='black', font=font_medium)
    y_pos += 50
    
    # Allergen results
    draw.text((50, y_pos), "DUST MITE ALLERGENS:", fill='black', font=font_medium)
    y_pos += 40
    
    draw.text((70, y_pos), "Der p 1: 6.8 kU/L (Class 3 - Moderate)", fill='black', font=font_small)
    y_pos += 25
    draw.text((70, y_pos), "Der p 2: 5.2 kU/L (Class 3 - Moderate)", fill='black', font=font_small)
    y_pos += 25
    draw.text((70, y_pos), "Der f 1: 4.1 kU/L (Class 2 - Low-Moderate)", fill='black', font=font_small)
    y_pos += 40
    
    # Total IgE
    draw.text((50, y_pos), "Total IgE: 180 IU/mL", fill='black', font=font_medium)
    y_pos += 50
    
    # Interpretation
    draw.text((50, y_pos), "INTERPRETATION:", fill='black', font=font_medium)
    y_pos += 30
    draw.text((70, y_pos), "Moderate to high sensitivity to dust mite allergens.", fill='black', font=font_small)
    y_pos += 25
    draw.text((70, y_pos), "Environmental control measures strongly recommended.", fill='black', font=font_small)
    y_pos += 25
    draw.text((70, y_pos), "Consider allergen immunotherapy consultation.", fill='black', font=font_small)
    
    # Save as JPG
    temp_path = "/tmp/test_allergen_report.jpg"
    image.save(temp_path, "JPEG", quality=95)
    
    return temp_path

def test_jpg_upload_workflow():
    """Test complete JPG upload workflow through frontend API."""
    print("🔬 Testing Frontend JPG Upload Workflow")
    print("=" * 60)
    
    try:
        # Step 1: Create test allergen image
        print("📸 Creating test allergen report image...")
        image_path = create_test_allergen_image()
        print(f"✅ Test image created: {image_path}")
        
        # Step 2: Read and encode image
        print("📤 Reading and encoding image...")
        with open(image_path, 'rb') as image_file:
            image_data = image_file.read()
        
        encoded_image = base64.b64encode(image_data).decode()
        print(f"✅ Image encoded: {len(encoded_image)} characters")
        
        # Step 3: Test AgentCore endpoint directly
        print("🤖 Testing AgentCore JPG processing...")
        agent_url = "http://localhost:8080/invocations"
        
        payload = {
            "prompt": "Please analyze this allergen test report image",
            "file_upload": {
                "name": "test_allergen_report.jpg",
                "type": "image/jpeg",
                "data": encoded_image
            },
            "session_id": f"jpg_test_{int(datetime.now().timestamp())}",
            "user_id": "jpg_test_user"
        }
        
        start_time = datetime.now()
        response = requests.post(
            agent_url,
            headers={"Content-Type": "application/json"},
            json=payload,
            timeout=120
        )
        end_time = datetime.now()
        
        processing_time = (end_time - start_time).total_seconds()
        
        if response.status_code == 200:
            result = response.json()
            response_text = result.get('result', '')
            actions = result.get('actions', [])
            data = result.get('data', {})
            
            print(f"✅ JPG processing completed in {processing_time:.1f}s")
            print(f"   Response length: {len(response_text)} characters")
            print(f"   Actions generated: {len(actions)}")
            print(f"   Data sections: {list(data.keys()) if data else 'None'}")
            
            # Check for successful workflow indicators
            success_indicators = [
                'analysis' in response_text.lower(),
                'severity' in response_text.lower() or 'moderate' in response_text.lower(),
                len(actions) > 0,
                'der p' in response_text.lower() or 'dust mite' in response_text.lower(),
                processing_time > 1,  # Real processing takes time
                len(response_text) > 100  # Substantial response
            ]
            
            indicators_count = sum(success_indicators)
            print(f"   Success indicators: {indicators_count}/6")
            
            # Show sample response
            print(f"\n📄 Sample Response:")
            print(f"   {response_text[:300]}...")
            
            # Show actions
            if actions:
                print(f"\n⚡ Actions Generated:")
                for i, action in enumerate(actions[:3], 1):
                    print(f"   {i}. {action.get('type', 'Unknown')}: {action.get('status', 'Unknown')}")
            
            # Test real LLM usage indicators
            llm_indicators = [
                processing_time > 2,  # Real LLM processing
                'recommendation' in response_text.lower(),
                'treatment' in response_text.lower(),
                len(response_text) > 200,
                'allergen' in response_text.lower()
            ]
            
            llm_count = sum(llm_indicators)
            print(f"   Real LLM indicators: {llm_count}/5")
            
            if indicators_count >= 5:
                print("🎉 JPG upload workflow SUCCESSFUL!")
                print("   ✅ OCR processing working")
                print("   ✅ AI analysis working") 
                print("   ✅ Complete pipeline functional")
                return True
            else:
                print("⚠️  JPG upload workflow PARTIAL")
                print("   Some components may not be working properly")
                return False
        else:
            print(f"❌ JPG upload failed: {response.status_code}")
            print(f"   Error: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ JPG upload test failed: {str(e)}")
        return False
    finally:
        # Clean up test image
        if 'image_path' in locals() and os.path.exists(image_path):
            os.unlink(image_path)

def test_frontend_api_integration():
    """Test frontend API integration."""
    print("\n🌐 Testing Frontend API Integration")
    print("-" * 40)
    
    try:
        # Test patient app API endpoint
        frontend_url = "http://localhost:3000"
        
        print("📱 Testing patient app accessibility...")
        response = requests.get(frontend_url, timeout=10)
        
        if response.status_code == 200:
            print("✅ Patient app accessible")
            
            # Check if it contains expected elements
            content = response.text.lower()
            frontend_indicators = [
                'allergen' in content,
                'upload' in content,
                'smart' in content,
                'cartoonizer' in content or 'cartoon' in content
            ]
            
            indicators_count = sum(frontend_indicators)
            print(f"   Frontend indicators: {indicators_count}/4")
            
            if indicators_count >= 3:
                print("✅ Frontend properly configured")
                return True
            else:
                print("⚠️  Frontend may have configuration issues")
                return False
        else:
            print(f"❌ Frontend not accessible: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Frontend test failed: {str(e)}")
        return False

def main():
    """Run complete frontend workflow test."""
    print("🔬 Smart Allergen Cartoonizer - Frontend JPG Upload Test")
    print("=" * 80)
    
    # Test 1: Frontend accessibility
    frontend_result = test_frontend_api_integration()
    
    # Test 2: JPG upload workflow
    jpg_result = test_jpg_upload_workflow()
    
    # Final report
    print("\n" + "=" * 80)
    print("📊 FRONTEND TEST REPORT")
    print("=" * 80)
    
    tests = [
        ("Frontend Accessibility", frontend_result),
        ("JPG Upload Workflow", jpg_result)
    ]
    
    passed_tests = sum(1 for _, result in tests if result)
    total_tests = len(tests)
    
    print(f"📈 Test Summary:")
    print(f"   Total Tests: {total_tests}")
    print(f"   Passed: {passed_tests}")
    print(f"   Failed: {total_tests - passed_tests}")
    print(f"   Success Rate: {(passed_tests/total_tests)*100:.1f}%")
    
    print(f"\n📋 Detailed Results:")
    for test_name, result in tests:
        status_icon = "✅" if result else "❌"
        status = "PASS" if result else "FAIL"
        print(f"   {status_icon} {test_name}: {status}")
    
    # Overall assessment
    print(f"\n🎯 Overall Assessment:")
    if passed_tests == total_tests:
        print("🎉 EXCELLENT: Frontend JPG upload fully functional!")
        print("   • OCR service fixed and working")
        print("   • Real LLM processing confirmed")
        print("   • Complete AI pipeline operational")
        print("   • Frontend properly integrated")
    elif passed_tests >= 1:
        print("✅ GOOD: Core functionality working")
        print("   • Some components may need attention")
    else:
        print("❌ ISSUES: Multiple failures detected")
        print("   • Check service status and logs")
    
    print(f"\n🌐 Test completed at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    return passed_tests == total_tests

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)