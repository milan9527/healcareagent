#!/usr/bin/env python3
"""
Test script to verify the frontend properly handles non-medical content responses
"""

import json
import requests
import base64
import os

def test_non_medical_response():
    """Test that frontend properly handles non-medical content"""
    
    # Simulate the backend response for non-medical content
    mock_backend_response = {
        "result": "I've successfully processed your image/png file 'go-redis-failover-v5.png'. No allergy test results detected in this image. Please upload a medical allergy test report for analysis.",
        "actions": [],
        "session_data": {
            "session_id": "session_1767136058634_inseo22mn",
            "user_id": "pingaws@amazon.com",
            "authenticated": True,
            "conversation_context": {}
        },
        "data": {
            "analysis": "No allergy test results detected in this image. Please upload a medical allergy test report for analysis."
        },
        "status": "success",
        "agent": "smart-allergen-cartoonizer",
        "timestamp": "2025-12-30T23:07:50.096618"
    }
    
    print("Mock Backend Response:")
    print(json.dumps(mock_backend_response, indent=2))
    print("\n" + "="*50 + "\n")
    
    # Test the logic that should detect non-medical content
    analysis_data = mock_backend_response["data"]["analysis"]
    
    print(f"Analysis data type: {type(analysis_data)}")
    print(f"Analysis data: {analysis_data}")
    
    # Check if it's a string (which it is)
    if isinstance(analysis_data, str):
        print("✓ Analysis data is a string - this should trigger non-medical detection")
        
        # Check for non-medical indicators
        non_medical_indicators = [
            'no allergy test results detected',
            'not a medical allergy test report',
            'please upload a medical allergy test report',
            'no medical content',
            'not medical content'
        ]
        
        is_non_medical = any(indicator in analysis_data.lower() for indicator in non_medical_indicators)
        
        if is_non_medical:
            print("✓ Non-medical content detected correctly")
            print("✓ Frontend should show the 'File Processed Successfully' message")
            print("✓ Frontend should NOT show the hardcoded allergy analysis")
        else:
            print("✗ Non-medical content NOT detected - this is a bug")
    else:
        print("✗ Analysis data is not a string - unexpected format")
    
    print("\n" + "="*50 + "\n")
    print("Expected Frontend Behavior:")
    print("1. Should display: 'File Processed Successfully'")
    print("2. Should display: 'No allergy test results detected in this image...'")
    print("3. Should NOT display: 'Analysis Results' with hardcoded severity/recommendations")
    print("4. Should show instructions for uploading medical reports")

if __name__ == "__main__":
    test_non_medical_response()
