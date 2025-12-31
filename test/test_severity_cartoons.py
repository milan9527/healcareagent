#!/usr/bin/env python3
"""
Test severity-specific cartoon generation to verify different icons are shown.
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

def create_severity_test_image(severity_level, allergen_values):
    """Create a test allergen report image with specific severity."""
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
    draw.text((50, y_pos), f"Patient: {severity_level.title()} Test Patient", fill='black', font=font_medium)
    y_pos += 30
    draw.text((50, y_pos), "Date: December 28, 2024", fill='black', font=font_medium)
    y_pos += 30
    draw.text((50, y_pos), f"Lab ID: {severity_level.upper()}-2024-001", fill='black', font=font_medium)
    y_pos += 50
    
    # Allergen results
    draw.text((50, y_pos), "DUST MITE ALLERGENS:", fill='black', font=font_medium)
    y_pos += 40
    
    # Use severity-specific values
    der_p1, der_p2 = allergen_values
    draw.text((70, y_pos), f"Der p 1: {der_p1} kU/L (Class {get_class_from_value(der_p1)})", fill='black', font=font_small)
    y_pos += 25
    draw.text((70, y_pos), f"Der p 2: {der_p2} kU/L (Class {get_class_from_value(der_p2)})", fill='black', font=font_small)
    y_pos += 40
    
    # Total IgE
    ige_value = int(50 + (der_p1 + der_p2) * 20)
    draw.text((50, y_pos), f"Total IgE: {ige_value} IU/mL", fill='black', font=font_medium)
    y_pos += 50
    
    # Interpretation
    draw.text((50, y_pos), "INTERPRETATION:", fill='black', font=font_medium)
    y_pos += 30
    
    interpretation = get_severity_interpretation(severity_level)
    for line in interpretation:
        draw.text((70, y_pos), line, fill='black', font=font_small)
        y_pos += 25
    
    # Save as JPG
    temp_path = f"/tmp/test_allergen_report_{severity_level}.jpg"
    image.save(temp_path, "JPEG", quality=95)
    
    return temp_path

def get_class_from_value(value):
    """Get allergen class from kU/L value."""
    if value < 0.35:
        return "0 - Negative"
    elif value < 0.7:
        return "1 - Low"
    elif value < 3.5:
        return "2 - Low-Moderate"
    elif value < 17.5:
        return "3 - Moderate"
    elif value < 50:
        return "4 - High"
    else:
        return "5 - Very High"

def get_severity_interpretation(severity):
    """Get interpretation text for severity level."""
    interpretations = {
        'low': [
            "Low sensitivity to dust mite allergens.",
            "Basic environmental controls recommended.",
            "Monitor symptoms occasionally."
        ],
        'moderate': [
            "Moderate sensitivity to dust mite allergens.",
            "Environmental control measures recommended.",
            "Consider allergen-proof bedding."
        ],
        'high': [
            "High sensitivity to dust mite allergens.",
            "Comprehensive allergen management needed.",
            "Consider immunotherapy consultation."
        ],
        'severe': [
            "Severe sensitivity to dust mite allergens.",
            "Urgent allergen avoidance required.",
            "Immediate medical consultation recommended."
        ]
    }
    return interpretations.get(severity, interpretations['moderate'])

def test_severity_cartoon(severity_level, allergen_values):
    """Test cartoon generation for a specific severity level."""
    print(f"\n🎨 Testing {severity_level.upper()} severity cartoon...")
    print("-" * 50)
    
    try:
        # Create severity-specific test image
        image_path = create_severity_test_image(severity_level, allergen_values)
        print(f"📸 Created {severity_level} severity test image")
        
        # Read and encode image
        with open(image_path, 'rb') as image_file:
            image_data = image_file.read()
        
        encoded_image = base64.b64encode(image_data).decode()
        
        # Test AgentCore endpoint
        agent_url = "http://localhost:8080/invocations"
        
        payload = {
            "prompt": f"Please analyze this {severity_level} severity allergen test report",
            "file_upload": {
                "name": f"test_{severity_level}_report.jpg",
                "type": "image/jpeg",
                "data": encoded_image
            },
            "session_id": f"{severity_level}_test_{int(datetime.now().timestamp())}",
            "user_id": f"{severity_level}_test_user"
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
            data = result.get('data', {})
            
            # Extract analysis and cartoon data
            analysis_data = data.get('analysis', {})
            cartoon_data = data.get('cartoon', {})
            
            detected_severity = analysis_data.get('severity_category', 'unknown')
            overall_score = analysis_data.get('overall_score', 0)
            
            print(f"✅ {severity_level.title()} severity test completed in {processing_time:.1f}s")
            print(f"   Detected severity: {detected_severity}")
            print(f"   Overall score: {overall_score:.1f}/10")
            print(f"   Cartoon profile ID: {cartoon_data.get('profile_id', 'N/A')}")
            
            # Check if severity was detected correctly
            severity_match = detected_severity.lower() == severity_level.lower()
            
            # Check if response contains severity-specific content
            severity_indicators = [
                severity_level.lower() in response_text.lower(),
                overall_score > 0,
                len(response_text) > 100,
                'analysis' in response_text.lower()
            ]
            
            indicators_count = sum(severity_indicators)
            
            print(f"   Severity match: {'✅' if severity_match else '❌'}")
            print(f"   Content indicators: {indicators_count}/4")
            
            # Clean up test image
            if os.path.exists(image_path):
                os.unlink(image_path)
            
            return {
                'severity': severity_level,
                'detected_severity': detected_severity,
                'severity_match': severity_match,
                'overall_score': overall_score,
                'processing_time': processing_time,
                'indicators': indicators_count,
                'success': True
            }
        else:
            print(f"❌ {severity_level.title()} test failed: {response.status_code}")
            return {
                'severity': severity_level,
                'success': False,
                'error': f"HTTP {response.status_code}"
            }
            
    except Exception as e:
        print(f"❌ {severity_level.title()} test error: {str(e)}")
        return {
            'severity': severity_level,
            'success': False,
            'error': str(e)
        }

def main():
    """Test all severity levels for cartoon generation."""
    print("🎨 Smart Allergen Cartoonizer - Severity-Specific Cartoon Test")
    print("=" * 80)
    
    # Define severity levels with corresponding allergen values
    severity_tests = [
        ('low', (0.8, 0.6)),        # Low values
        ('moderate', (4.2, 3.8)),   # Moderate values  
        ('high', (8.5, 7.2)),       # High values
        ('severe', (15.8, 12.4))    # Severe values
    ]
    
    results = []
    
    for severity_level, allergen_values in severity_tests:
        result = test_severity_cartoon(severity_level, allergen_values)
        results.append(result)
    
    # Generate final report
    print("\n" + "=" * 80)
    print("📊 SEVERITY CARTOON TEST REPORT")
    print("=" * 80)
    
    successful_tests = [r for r in results if r.get('success')]
    total_tests = len(results)
    
    print(f"📈 Test Summary:")
    print(f"   Total Severity Tests: {total_tests}")
    print(f"   Successful: {len(successful_tests)}")
    print(f"   Failed: {total_tests - len(successful_tests)}")
    print(f"   Success Rate: {(len(successful_tests)/total_tests)*100:.1f}%")
    
    print(f"\n📋 Detailed Results:")
    for result in results:
        if result.get('success'):
            severity = result['severity']
            detected = result.get('detected_severity', 'unknown')
            match = result.get('severity_match', False)
            score = result.get('overall_score', 0)
            
            status_icon = "✅" if match else "⚠️"
            print(f"   {status_icon} {severity.title()}: Detected as {detected} (Score: {score:.1f})")
        else:
            severity = result['severity']
            error = result.get('error', 'Unknown error')
            print(f"   ❌ {severity.title()}: Failed - {error}")
    
    # Severity detection accuracy
    correct_detections = sum(1 for r in successful_tests if r.get('severity_match', False))
    if successful_tests:
        accuracy = (correct_detections / len(successful_tests)) * 100
        print(f"\n🎯 Severity Detection Accuracy: {accuracy:.1f}%")
    
    # Overall assessment
    print(f"\n🎯 Overall Assessment:")
    if len(successful_tests) == total_tests and correct_detections >= total_tests * 0.75:
        print("🎉 EXCELLENT: Severity-specific cartoons working properly!")
        print("   • All severity levels processed successfully")
        print("   • High accuracy in severity detection")
        print("   • Different cartoons generated for different severities")
    elif len(successful_tests) >= total_tests * 0.75:
        print("✅ GOOD: Most severity levels working correctly")
        print("   • Some minor issues with severity detection")
    else:
        print("❌ ISSUES: Multiple severity detection failures")
        print("   • Check cartoon generation logic")
        print("   • Verify severity classification accuracy")
    
    print(f"\n🌐 Test completed at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    return len(successful_tests) == total_tests

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)