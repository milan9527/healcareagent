#!/usr/bin/env python3
"""
Test script to verify medical images still work correctly.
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

def test_medical_image():
    """Test processing of medical image."""
    
    # Initialize the agent
    agent = EnhancedPatientAgent()
    
    # Read the test medical image
    image_path = "/home/ec2-user/project/HealthcareAgent/test_image.png"
    
    try:
        with open(image_path, "rb") as f:
            image_data = f.read()
        
        # Encode as base64
        image_base64 = base64.b64encode(image_data).decode('utf-8')
        
        # Create test payload
        payload = {
            "prompt": "Please analyze this medical allergy test",
            "session_id": "test_session_456",
            "user_id": "test_user@example.com",
            "file_upload": {
                "data": image_base64,
                "name": "test_image.png",
                "type": "image/png"
            }
        }
        
        # Process the request
        result = agent.process_request(payload, None)
        
        # Print the result
        print("=== Medical Image Test Result ===")
        print(json.dumps(result, indent=2))
        
        # Check if severity score is > 0 for medical image with allergies
        severity_score = result.get("severity_score", -1)
        print(f"\n=== Severity Score Check ===")
        print(f"Severity Score: {severity_score}")
        
        if severity_score > 0:
            print("✅ PASS: Severity score is correctly > 0 for medical image")
        else:
            print(f"❌ FAIL: Expected severity score > 0, got {severity_score}")
        
        # Check if medical recommendations are provided
        result_text = result.get("result", "")
        has_next_steps = "next_steps" in result
        
        print(f"\n=== Medical Response Check ===")
        if has_next_steps:
            print("✅ PASS: Medical image response includes next steps")
        else:
            print("❌ FAIL: Medical image response missing next steps")
        
        return severity_score > 0 and has_next_steps
        
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return False

if __name__ == "__main__":
    print("Testing medical image processing...")
    success = test_medical_image()
    
    if success:
        print("\n🎉 Medical image test passed!")
    else:
        print("\n💥 Medical image test failed!")
    
    sys.exit(0 if success else 1)
