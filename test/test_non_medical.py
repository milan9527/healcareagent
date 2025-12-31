#!/usr/bin/env python3
import base64
import json
import sys
sys.path.insert(0, './smart-allergen-cartoonizer/agents/patient-agent')
from enhanced_main import EnhancedPatientAgent

def test_non_medical():
    with open('./test_non_medical.png', 'rb') as f:
        image_data = f.read()
    
    image_b64 = base64.b64encode(image_data).decode('utf-8')
    payload = {
        'prompt': 'Please analyze my allergy test results',
        'session_id': 'test_session',
        'file_upload': {
            'data': f'data:image/png;base64,{image_b64}',
            'name': 'test_non_medical.png',
            'type': 'image/png'
        }
    }
    
    agent = EnhancedPatientAgent()
    result = agent.process_request(payload, None)
    
    print(f"Status: {result['status']}")
    print(f"Analysis: {result.get('analysis', '')}")
    print(f"Severity: {result.get('severity', '')}")
    
    return result

if __name__ == "__main__":
    test_non_medical()
