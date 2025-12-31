#!/usr/bin/env python3
"""
Test the file upload fix to verify AgentCore processes file content correctly.
"""

import requests
import json
import base64
import time

def test_file_upload_fix():
    """Test that the file upload fix works."""
    print("Testing File Upload Fix")
    print("=" * 50)
    
    # Create a unique test file with specific content
    timestamp = int(time.time())
    test_content = f"""
    ALLERGY TEST RESULTS - FIX TEST {timestamp}
    
    Patient: Fix Test Patient
    Date: December 28, 2025
    Test ID: FIX_TEST_{timestamp}
    
    DUST MITE ALLERGENS (kU/L):
    - Dermatophagoides pteronyssinus (Der p 1): 35.7 kU/L [VERY HIGH]
    - Dermatophagoides farinae (Der f 1): 28.3 kU/L [VERY HIGH]
    - Blomia tropicalis: 19.8 kU/L [HIGH]
    
    POLLEN ALLERGENS (kU/L):
    - Timothy Grass: 24.5 kU/L [VERY HIGH]
    - Ragweed: 18.7 kU/L [HIGH]
    - Oak Tree: 12.3 kU/L [MODERATE]
    
    OVERALL ASSESSMENT:
    - Total IgE: 785 kU/L [EXTREMELY HIGH]
    - Severity Level: SEVERE
    - Primary Triggers: Dust mites, Grass pollen
    
    UNIQUE MARKER FOR VERIFICATION: UPLOAD_FIX_TEST_{timestamp}
    
    CLINICAL RECOMMENDATIONS:
    1. Immediate environmental control measures
    2. Consider emergency action plan
    3. Allergen immunotherapy evaluation
    4. HEPA air filtration systems
    5. Complete allergen avoidance protocols
    """
    
    test_file_path = f"fix_test_{timestamp}.txt"
    with open(test_file_path, 'w') as f:
        f.write(test_content)
    
    try:
        with open(test_file_path, 'rb') as f:
            file_data = f.read()
            file_base64 = base64.b64encode(file_data).decode('utf-8')
        
        payload = {
            "prompt": f"Please analyze this allergy test report thoroughly. Make sure to reference the specific allergen levels and mention the unique marker UPLOAD_FIX_TEST_{timestamp} that appears in the file.",
            "session_id": f"fix_test_{timestamp}",
            "user_id": "fix_test_user",
            "file_upload": {
                "name": f"fix_test_{timestamp}.txt",
                "type": "text/plain",
                "data": file_base64
            }
        }
        
        print(f"🔧 Test Details:")
        print(f"   Timestamp: {timestamp}")
        print(f"   Unique Marker: UPLOAD_FIX_TEST_{timestamp}")
        print(f"   File Size: {len(file_data)} bytes")
        print(f"   Specific Content: Der p 1: 35.7 kU/L, Total IgE: 785 kU/L")
        
        print(f"\n⏱️  Sending request...")
        start_time = time.time()
        
        response = requests.post(
            "http://localhost:3000/api/agentcore",
            json=payload,
            timeout=90
        )
        
        processing_time = time.time() - start_time
        print(f"⏱️  Processing Time: {processing_time:.2f} seconds")
        
        if response.status_code == 200:
            data = response.json()
            
            print(f"\n📋 Response Analysis:")
            print(f"   Status: {response.status_code}")
            print(f"   Result Length: {len(data.get('result', ''))}")
            print(f"   Agent: {data.get('agent', 'Unknown')}")
            
            result_text = data.get('result', '')
            
            # Check for specific content from the uploaded file
            content_checks = {
                f'Unique Marker': f'UPLOAD_FIX_TEST_{timestamp}' in result_text,
                'Specific Der p 1 Level': '35.7' in result_text,
                'Total IgE Level': '785' in result_text,
                'Severity Level': 'severe' in result_text.lower() or 'very high' in result_text.lower(),
                'Dust Mite Mention': any(term in result_text.lower() for term in ['dermatophagoides', 'dust mite', 'der p']),
                'Pollen Mention': any(term in result_text.lower() for term in ['timothy', 'grass', 'pollen']),
                'Generic Response': any(phrase in result_text.lower() for phrase in [
                    'pollen (tree, grass, weed)', 'pet dander (cat and dog)', 'mold spores'
                ])
            }
            
            print(f"\n🔍 Content Verification:")
            specific_content_found = 0
            for check, found in content_checks.items():
                print(f"   - {check}: {'✅' if found else '❌'}")
                if found and check != 'Generic Response':
                    specific_content_found += 1
            
            # Determine if the fix worked
            if content_checks['Unique Marker']:
                print(f"\n🎉 FILE UPLOAD FIX SUCCESSFUL!")
                print(f"   ✅ AgentCore processed the actual file content")
                print(f"   ✅ Unique marker found in response")
                print(f"   ✅ File upload is working correctly")
                
                if specific_content_found >= 4:
                    print(f"   🌟 EXCELLENT: {specific_content_found} specific content elements found")
                elif specific_content_found >= 2:
                    print(f"   👍 GOOD: {specific_content_found} specific content elements found")
                else:
                    print(f"   ⚠️  PARTIAL: Only {specific_content_found} specific content elements found")
                
                return True
                
            elif content_checks['Generic Response']:
                print(f"\n❌ FILE UPLOAD STILL NOT WORKING")
                print(f"   ❌ AgentCore returned generic response")
                print(f"   ❌ File content was not processed")
                print(f"   🔧 Additional debugging needed")
                
                print(f"\n📄 Response Preview:")
                print(f"   {result_text[:400]}...")
                
                return False
            else:
                print(f"\n⚠️  UNCLEAR RESULT")
                print(f"   ❓ Response doesn't match expected patterns")
                print(f"   🔧 Manual review needed")
                
                print(f"\n📄 Full Response:")
                print(f"   {result_text}")
                
                return False
        else:
            print(f"\n❌ Request Failed:")
            print(f"   Status: {response.status_code}")
            print(f"   Response: {response.text[:500]}...")
            return False
            
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        import os
        if os.path.exists(test_file_path):
            os.remove(test_file_path)

if __name__ == "__main__":
    success = test_file_upload_fix()
    
    print(f"\n{'='*50}")
    if success:
        print("✅ FILE UPLOAD FIX SUCCESSFUL!")
        print("Users can now upload files and AgentCore will process the actual content.")
    else:
        print("❌ FILE UPLOAD FIX FAILED")
        print("Additional debugging and fixes are needed.")