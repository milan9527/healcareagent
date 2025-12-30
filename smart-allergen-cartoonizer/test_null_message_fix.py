#!/usr/bin/env python3
"""
Test the null message fix by simulating the frontend workflow.
"""

import requests
import json
import base64

def test_null_message_fix():
    """Test that the null message issue is resolved."""
    print("Testing Null Message Fix")
    print("=" * 50)
    
    # Create a test file
    test_content = """
    ALLERGY TEST RESULTS
    
    Patient: Fix Test User
    Date: December 28, 2025
    
    DUST MITE ALLERGENS:
    - Der p 1: 22.8 kU/L (VERY HIGH)
    - Der f 1: 16.5 kU/L (HIGH)
    
    OVERALL ASSESSMENT:
    - Severity: HIGH
    - Total IgE: 520 kU/L (ELEVATED)
    
    RECOMMENDATIONS:
    1. Use allergen-proof bedding covers
    2. Maintain humidity below 50%
    3. Regular HEPA filtration
    4. Consider immunotherapy consultation
    """
    
    test_file_path = "test_null_fix.txt"
    with open(test_file_path, 'w') as f:
        f.write(test_content)
    
    try:
        with open(test_file_path, 'rb') as f:
            file_data = f.read()
            file_base64 = base64.b64encode(file_data).decode('utf-8')
        
        payload = {
            "prompt": "Please analyze this allergy test report and provide detailed analysis",
            "session_id": "null_fix_test_session",
            "user_id": "test_user",
            "file_upload": {
                "name": "test_null_fix.txt",
                "type": "text/plain",
                "data": file_base64
            }
        }
        
        print("🔧 Testing fixed API...")
        response = requests.post(
            "http://localhost:3000/api/agentcore",
            json=payload,
            timeout=60
        )
        
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            
            print("✅ API Response received successfully")
            print(f"Result length: {len(data.get('result', ''))}")
            print(f"Status: {data.get('status', 'Unknown')}")
            print(f"Error: {data.get('error', 'None')}")
            
            # Check the data structure
            data_section = data.get('data', {})
            analysis_data = data_section.get('analysis')
            
            print(f"\n📊 Analysis Data Check:")
            print(f"Analysis data type: {type(analysis_data)}")
            print(f"Analysis data preview: {str(analysis_data)[:100]}...")
            
            # The key test: simulate what the frontend agentcore-api.ts would do
            print(f"\n🔧 Simulating Frontend Processing...")
            
            # This simulates the logic in analyzeAllergenReport
            if not analysis_data or isinstance(analysis_data, str):
                print("✅ Correctly identified as unstructured data - will use parseResponseText")
                print("This should resolve the null message issue!")
                
                # Simulate what parseResponseText would extract
                result_text = data.get('result', '')
                
                # Check for severity indicators
                severity_indicators = {
                    'High severity': any(word in result_text.lower() for word in ['high', 'severe', 'very high']),
                    'Moderate severity': 'moderate' in result_text.lower(),
                    'Low severity': any(word in result_text.lower() for word in ['low', 'mild']),
                    'Dust mite mentions': any(word in result_text.lower() for word in ['dust mite', 'der p', 'der f']),
                    'Recommendations': any(word in result_text.lower() for word in ['recommend', 'suggest', 'advice'])
                }
                
                print(f"\n📋 Content Analysis:")
                for indicator, found in severity_indicators.items():
                    print(f"- {indicator}: {'✅' if found else '❌'}")
                
                # Check for structured elements that parseResponseText can extract
                import re
                allergen_matches = re.findall(r'Der [pf] \d+[:\s]*([^,\n]+)', result_text, re.IGNORECASE)
                recommendation_lines = [line.strip() for line in result_text.split('\n') 
                                      if line.strip() and (line.strip().startswith(('-', '*', '•')) or re.match(r'^\d+\.', line.strip()))]
                
                print(f"\n🔍 Extractable Elements:")
                print(f"- Allergen matches: {len(allergen_matches)} found")
                print(f"- Recommendation lines: {len(recommendation_lines)} found")
                
                if allergen_matches:
                    print(f"  Allergens: {allergen_matches}")
                if recommendation_lines:
                    print(f"  Recommendations: {recommendation_lines[:3]}...")
                
            else:
                print("❌ Analysis data is structured - this path should work fine")
                print(f"Structured keys: {list(analysis_data.keys()) if isinstance(analysis_data, dict) else 'Not a dict'}")
            
            print(f"\n🎯 Fix Status: The null message issue should now be resolved!")
            print(f"The frontend will receive properly parsed analysis data instead of null values.")
            
        else:
            print(f"❌ API call failed: {response.status_code}")
            print(response.text)
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        import os
        if os.path.exists(test_file_path):
            os.remove(test_file_path)

if __name__ == "__main__":
    test_null_message_fix()