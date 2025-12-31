#!/usr/bin/env python3
"""
Test script to verify the severity score fix for non-medical images.
"""

import sys
import os
import base64
import json
from datetime import datetime

# Add the agent path
sys.path.append('/home/ec2-user/project/HealthcareAgent/smart-allergen-cartoonizer/agents/patient-agent')

# Import the enhanced agent
from enhanced_main import EnhancedPatientAgent

def test_non_medical_image():
    """Test processing of non-medical image."""
    
    # Initialize the agent
    agent = EnhancedPatientAgent()
    
    # Read the test non-medical image
    image_path = "/home/ec2-user/project/HealthcareAgent/test_non_medical.png"
    
    try:
        with open(image_path, "rb") as f:
            image_data = f.read()
        
        # Encode as base64
        image_base64 = base64.b64encode(image_data).decode('utf-8')
        
        # Create test payload
        payload = {
            "prompt": "Please analyze this image",
            "session_id": "test_session_123",
            "user_id": "test_user@example.com",
            "file_upload": {
                "data": image_base64,
                "name": "test_non_medical.png",
                "type": "image/png"
            }
        }
        
        # Process the request
        result = agent.process_request(payload, None)
        
        # Print the result
        print("=== Test Result ===")
        print(json.dumps(result, indent=2))
        
        # Check if severity score is 0 for non-medical image
        severity_score = result.get("data", {}).get("severity_score", -1)
        print(f"\n=== Severity Score Check ===")
        print(f"Severity Score: {severity_score}")
        
        if severity_score == 0:
            print("✅ PASS: Severity score is correctly set to 0 for non-medical image")
        else:
            print(f"❌ FAIL: Expected severity score 0, got {severity_score}")
        
        # Check if medical recommendations are not provided
        result_text = result.get("result", "")
        has_medical_recommendations = any(keyword in result_text.lower() for keyword in [
            "use allergen-proof bedding",
            "maintain humidity below 50%",
            "regular vacuuming with hepa",
            "consider air purifiers",
            "consult with healthcare provider"
        ])
        
        print(f"\n=== Medical Recommendations Check ===")
        if not has_medical_recommendations:
            print("✅ PASS: No inappropriate medical recommendations provided")
        else:
            print("❌ FAIL: Medical recommendations found in non-medical image response")
        
        return severity_score == 0 and not has_medical_recommendations
        
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False

if __name__ == "__main__":
    print("Testing severity score fix for non-medical images...")
    success = test_non_medical_image()
    
    if success:
        print("\n🎉 All tests passed!")
    else:
        print("\n💥 Some tests failed!")
    
    sys.exit(0 if success else 1)
