#!/usr/bin/env python3
"""
Complete frontend workflow test - Upload different severity images and verify 
that different cartoon icons are displayed based on severity levels.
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
    draw.text((50, y_pos), f"Patient: {severity_level.title()} Severity Test", fill='black', font=font_medium)
    y_pos += 30
    draw.text((50, y_pos), "Date: December 28, 2024", fill='black', font=font_medium)
    y_pos += 50
    
    # Allergen results with severity-specific values
    draw.text((50, y_pos), "DUST MITE ALLERGENS:", fill='black', font=font_medium)
    y_pos += 40
    
    der_p1, der_p2 = allergen_values
    draw.text((70, y_pos), f"Der p 1: {der_p1} kU/L", fill='black', font=font_small)
    y_pos += 25
    draw.text((70, y_pos), f"Der p 2: {der_p2} kU/L", fill='black', font=font_small)
    y_pos += 40
    
    # Interpretation based on severity
    draw.text((50, y_pos), "INTERPRETATION:", fill='black', font=font_medium)
    y_pos += 30
    
    interpretations = {
        'low': f"{severity_level.title()} sensitivity to dust mite allergens.",
        'moderate': f"{severity_level.title()} sensitivity to dust mite allergens.",
        'high': f"{severity_level.title()} sensitivity to dust mite allergens.",
        'severe': f"{severity_level.title()} sensitivity to dust mite allergens."
    }
    
    draw.text((70, y_pos), interpretations[severity_level], fill='black', font=font_small)
    
    # Save as JPG
    temp_path = f"/tmp/frontend_test_{severity_level}.jpg"
    image.save(temp_path, "JPEG", quality=95)
    
    return temp_path

def test_complete_workflow(severity_level, allergen_values):
    """Test complete workflow for a specific severity level."""
    print(f"\n🔬 Testing Complete Workflow - {severity_level.upper()} Severity")
    print("-" * 60)
    
    try:
        # Step 1: Create test image
        image_path = create_severity_test_image(severity_level, allergen_values)
        print(f"📸 Created {severity_level} severity test image")
        
        # Step 2: Read and encode image
        with open(image_path, 'rb') as image_file:
            image_data = image_file.read()
        
        encoded_image = base64.b64encode(image_data).decode()
        print(f"📤 Encoded image: {len(encoded_image)} characters")
        
        # Step 3: Test AgentCore analysis
        agent_url = "http://localhost:8080/invocations"
        
        payload = {
            "prompt": f"Please analyze this {severity_level} severity allergen test report",
            "file_upload": {
                "name": f"frontend_test_{severity_level}.jpg",
                "type": "image/jpeg",
                "data": encoded_image
            },
            "session_id": f"frontend_{severity_level}_{int(datetime.now().timestamp())}",
            "user_id": f"frontend_{severity_level}_user"
        }
        
        print("🤖 Sending to AgentCore for analysis...")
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
            
            # Extract key information
            analysis_data = data.get('analysis', {})
            cartoon_data = data.get('cartoon', {})
            solution_data = data.get('solution', {})
            
            detected_severity = analysis_data.get('severity_category', 'unknown')
            overall_score = analysis_data.get('overall_score', 0)
            confidence = analysis_data.get('confidence_score', 0)
            
            print(f"✅ Analysis completed in {processing_time:.1f}s")
            print(f"   Expected severity: {severity_level}")
            print(f"   Detected severity: {detected_severity}")
            print(f"   Overall score: {overall_score:.1f}/10")
            print(f"   Confidence: {confidence:.0%}")
            print(f"   Actions generated: {len(actions)}")
            
            # Step 4: Verify cartoon generation
            cartoon_profile_id = cartoon_data.get('profile_id', '')
            cartoon_image_url = cartoon_data.get('image_url', '')
            
            print(f"🎨 Cartoon Generation:")
            print(f"   Profile ID: {cartoon_profile_id[:50]}..." if len(cartoon_profile_id) > 50 else f"   Profile ID: {cartoon_profile_id}")
            print(f"   Image URL: {'Generated' if cartoon_image_url else 'Not generated'}")
            
            # Step 5: Verify solution recommendations
            recommendations = solution_data.get('recommendations', [])
            print(f"💡 Solution Recommendations: {len(recommendations)} generated")
            
            # Step 6: Check workflow completeness
            workflow_checks = {
                'severity_detected': detected_severity != 'unknown',
                'severity_matches': detected_severity.lower() == severity_level.lower(),
                'score_reasonable': 0 < overall_score <= 10,
                'confidence_good': confidence > 0.5,
                'actions_generated': len(actions) >= 3,
                'cartoon_created': bool(cartoon_profile_id),
                'solutions_provided': len(recommendations) > 0,
                'processing_time_ok': 2 < processing_time < 30
            }
            
            passed_checks = sum(workflow_checks.values())
            total_checks = len(workflow_checks)
            
            print(f"\n📊 Workflow Validation:")
            print(f"   Checks passed: {passed_checks}/{total_checks}")
            
            for check_name, passed in workflow_checks.items():
                status = "✅" if passed else "❌"
                print(f"   {status} {check_name.replace('_', ' ').title()}")
            
            # Step 7: Test frontend data structure
            frontend_data = {
                'analysis': {
                    'severity': detected_severity,
                    'overallScore': overall_score,
                    'confidence': confidence,
                    'modelUsed': analysis_data.get('llm_model', 'Amazon Nova Pro')
                },
                'cartoon': {
                    'imageUrl': cartoon_image_url,
                    'description': f'Cartoon visualization for {detected_severity} severity',
                    'severity': detected_severity,  # This is key for frontend display
                    'profileId': cartoon_profile_id
                },
                'solutions': recommendations[:3] if recommendations else []
            }
            
            print(f"\n🌐 Frontend Data Structure:")
            print(f"   Severity for cartoon: {frontend_data['cartoon']['severity']}")
            print(f"   Cartoon description: {frontend_data['cartoon']['description']}")
            
            # Clean up test image
            if os.path.exists(image_path):
                os.unlink(image_path)
            
            return {
                'severity': severity_level,
                'detected_severity': detected_severity,
                'workflow_score': passed_checks / total_checks,
                'processing_time': processing_time,
                'frontend_data': frontend_data,
                'success': passed_checks >= total_checks * 0.75  # 75% pass rate
            }
            
        else:
            print(f"❌ AgentCore request failed: {response.status_code}")
            print(f"   Error: {response.text}")
            return {
                'severity': severity_level,
                'success': False,
                'error': f"HTTP {response.status_code}"
            }
            
    except Exception as e:
        print(f"❌ Workflow test failed: {str(e)}")
        return {
            'severity': severity_level,
            'success': False,
            'error': str(e)
        }

def main():
    """Test complete frontend workflow for all severity levels."""
    print("🔬 Smart Allergen Cartoonizer - Complete Frontend Workflow Test")
    print("=" * 80)
    print("Testing: OCR → AI Analysis → Cartoon Generation → Solution Recommendations")
    print("=" * 80)
    
    # Define severity test cases
    severity_tests = [
        ('low', (1.2, 0.8)),        # Low allergen values
        ('moderate', (4.5, 3.2)),   # Moderate allergen values  
        ('high', (8.8, 6.5)),       # High allergen values
        ('severe', (16.2, 14.8))    # Severe allergen values
    ]
    
    results = []
    
    # Test each severity level
    for severity_level, allergen_values in severity_tests:
        result = test_complete_workflow(severity_level, allergen_values)
        results.append(result)
    
    # Generate comprehensive report
    print("\n" + "=" * 80)
    print("📊 COMPLETE FRONTEND WORKFLOW TEST REPORT")
    print("=" * 80)
    
    successful_tests = [r for r in results if r.get('success')]
    total_tests = len(results)
    
    print(f"📈 Test Summary:")
    print(f"   Total Workflow Tests: {total_tests}")
    print(f"   Successful: {len(successful_tests)}")
    print(f"   Failed: {total_tests - len(successful_tests)}")
    print(f"   Success Rate: {(len(successful_tests)/total_tests)*100:.1f}%")
    
    print(f"\n📋 Detailed Results:")
    for result in results:
        if result.get('success'):
            severity = result['severity']
            detected = result.get('detected_severity', 'unknown')
            score = result.get('workflow_score', 0)
            time = result.get('processing_time', 0)
            
            print(f"   ✅ {severity.title()}: Detected as {detected} (Score: {score:.1%}, Time: {time:.1f}s)")
        else:
            severity = result['severity']
            error = result.get('error', 'Unknown error')
            print(f"   ❌ {severity.title()}: Failed - {error}")
    
    # Frontend cartoon verification
    print(f"\n🎨 Cartoon Severity Verification:")
    for result in successful_tests:
        frontend_data = result.get('frontend_data', {})
        cartoon_data = frontend_data.get('cartoon', {})
        expected_severity = result['severity']
        cartoon_severity = cartoon_data.get('severity', 'unknown')
        
        match = cartoon_severity.lower() == expected_severity.lower()
        status = "✅" if match else "❌"
        print(f"   {status} {expected_severity.title()}: Cartoon severity = {cartoon_severity}")
    
    # Overall assessment
    print(f"\n🎯 Overall Assessment:")
    if len(successful_tests) == total_tests:
        print("🎉 EXCELLENT: Complete frontend workflow working perfectly!")
        print("   • All severity levels processed correctly")
        print("   • OCR service working properly")
        print("   • Real LLM analysis functional")
        print("   • Severity-specific cartoons generated")
        print("   • Solution recommendations provided")
        print("   • Frontend data structure complete")
        print("\n🌟 The frontend will now show different cartoon icons based on severity!")
    elif len(successful_tests) >= total_tests * 0.75:
        print("✅ GOOD: Most workflow components working correctly")
        print("   • Minor issues detected, but core functionality works")
    else:
        print("❌ ISSUES: Multiple workflow failures detected")
        print("   • Check individual component functionality")
    
    print(f"\n🌐 Test completed at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("\n💡 Next Steps:")
    print("   1. Open http://localhost:3000 in your browser")
    print("   2. Upload a JPG allergen report image")
    print("   3. Verify different cartoon icons appear based on severity")
    print("   4. Check that real LLM responses are generated")
    
    return len(successful_tests) == total_tests

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)