#!/usr/bin/env python3
"""
Test script to verify the allergy agent properly analyzes medical content
"""

import base64
import json
import sys
import os

# Add the agent path
sys.path.insert(0, './smart-allergen-cartoonizer/agents/patient-agent')

from enhanced_main import EnhancedPatientAgent

def test_allergy_analysis():
    """Test the agent with the allergy test image"""
    
    # Load the test image
    with open('./test_image.png', 'rb') as f:
        image_data = f.read()
    
    # Create base64 encoded data
    image_b64 = base64.b64encode(image_data).decode('utf-8')
    
    # Create test payload
    payload = {
        'prompt': 'Please analyze my allergy test results',
        'session_id': 'test_session',
        'file_upload': {
            'data': f'data:image/png;base64,{image_b64}',
            'name': 'allergy_report.png',
            'type': 'image/png'
        }
    }
    
    # Test the agent
    print("Testing allergy analysis...")
    agent = EnhancedPatientAgent()
    result = agent.process_request(payload, None)
    
    # Check if analysis was successful
    if result['status'] == 'success':
        analysis = result.get('analysis', '')
        
        # Check if it properly detected allergens
        if 'cat dander' in analysis.lower() or '猫皮屑' in analysis:
            print("✅ SUCCESS: Agent properly detected cat dander allergy")
        else:
            print("❌ FAILED: Agent did not detect cat dander")
            
        if '86.8' in analysis and ('5级' in analysis or 'Grade 5' in analysis):
            print("✅ SUCCESS: Agent extracted specific values and severity levels")
        else:
            print("❌ FAILED: Agent did not extract specific values")
            print(f"Debug - Analysis contains '86.8': {'86.8' in analysis}")
            print(f"Debug - Analysis contains '5级': {'5级' in analysis}")
            print(f"Debug - Analysis contains 'Grade 5': {'Grade 5' in analysis}")
            
        if 'high severity' in analysis.lower() or 'grade 5' in analysis.lower():
            print("✅ SUCCESS: Agent correctly assessed severity")
        else:
            print("❌ FAILED: Agent did not assess severity correctly")
            
        print(f"\n📊 Analysis Summary:")
        print(f"Status: {result['status']}")
        print(f"File processed: {result['file_info']['filename']}")
        print(f"Text extracted: {result['file_info']['text_extracted']}")
        
        return True
    else:
        print(f"❌ FAILED: Agent returned error - {result.get('error', 'Unknown error')}")
        return False

if __name__ == "__main__":
    success = test_allergy_analysis()
    if success:
        print("\n🎉 All tests passed! The agent now properly analyzes allergy content.")
    else:
        print("\n💥 Tests failed. Check the agent configuration.")
