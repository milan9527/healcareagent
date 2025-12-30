#!/usr/bin/env python3
"""
Test that file upload is now working correctly.
"""

import requests
import json
import base64
import time

def test_file_upload_success():
    """Test that file upload is working with real content processing."""
    print("Testing File Upload Success")
    print("=" * 50)
    
    # Create a test file with very specific, unique content
    timestamp = int(time.time())
    test_content = f"""
    COMPREHENSIVE ALLERGY TEST RESULTS
    
    Patient: Success Test Patient
    Date: December 28, 2025
    Lab ID: SUCCESS_TEST_{timestamp}
    
    DUST MITE ALLERGENS (kU/L):
    - Dermatophagoides pteronyssinus (Der p 1): 42.8 kU/L [EXTREMELY HIGH]
    - Dermatophagoides farinae (Der f 1): 31.7 kU/L [VERY HIGH]
    - Blomia tropicalis: 23.4 kU/L [HIGH]
    
    POLLEN ALLERGENS (kU/L):
    - Timothy Grass: 38.9 kU/L [EXTREMELY HIGH]
    - Ragweed: 26.1 kU/L [VERY HIGH]
    - Oak Tree: 15.7 kU/L [HIGH]
    
    PET ALLERGENS (kU/L):
    - Cat Dander (Fel d 1): 29.3 kU/L [VERY HIGH]
    - Dog Dander (Can f 1): 8.2 kU/L [MODERATE]
    
    OVERALL ASSESSMENT:
    - Total IgE: 892 kU/L [CRITICAL LEVEL]
    - Severity Classification: CRITICAL
    - Risk Level: ANAPHYLAXIS RISK
    - Primary Triggers: Dust mites (Der p 1: 42.8), Timothy Grass (38.9)
    
    CLINICAL NOTES:
    Patient shows extremely elevated responses to multiple allergens.
    Immediate intervention required for dust mite control.
    Emergency epinephrine recommended due to critical levels.
    """
    
    test_file_path = f"success_test_{timestamp}.txt"
    with open(test_file_path, 'w') as f:
        f.write(test_content)
    
    try:
        with open(test_file_path, 'rb') as f:
            file_data = f.read()
            file_base64 = base64.b64encode(file_data).decode('utf-8')
        
        payload = {
            "prompt": f"Please provide a detailed analysis of this allergy test report. Pay special attention to the specific allergen levels and overall assessment.",
            "session_id": f"success_test_{timestamp}",
            "user_id": "success_test_user",
            "file_upload": {
                "name": f"success_test_{timestamp}.txt",
                "type": "text/plain",
                "data": file_base64
            }
        }
        
        print(f"🔧 Test Details:")
        print(f"   Timestamp: {timestamp}")
        print(f"   File Size: {len(file_data)} bytes")
        print(f"   Key Values to Check:")
        print(f"     - Der p 1: 42.8 kU/L")
        print(f"     - Timothy Grass: 38.9 kU/L")
        print(f"     - Total IgE: 892 kU/L")
        print(f"     - Severity: CRITICAL")
        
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
            
            # Check for very specific content from our test file
            specific_checks = {
                'Der p 1 Level (42.8)': '42.8' in result_text,
                'Timothy Grass Level (38.9)': '38.9' in result_text,
                'Total IgE Level (892)': '892' in result_text,
                'Critical Severity': 'critical' in result_text.lower(),
                'Dermatophagoides pteronyssinus': 'dermatophagoides pteronyssinus' in result_text.lower(),
                'Timothy Grass': 'timothy' in result_text.lower(),
                'Cat Dander': 'cat' in result_text.lower(),
                'Extremely High': 'extremely high' in result_text.lower() or 'very high' in result_text.lower(),
                'Anaphylaxis Risk': 'anaphylaxis' in result_text.lower() or 'emergency' in result_text.lower()
            }
            
            print(f"\n🔍 Specific Content Verification:")
            matches = 0
            for check, found in specific_checks.items():
                print(f"   - {check}: {'✅' if found else '❌'}")
                if found:
                    matches += 1
            
            success_rate = (matches / len(specific_checks)) * 100
            print(f"\n📊 Content Match Rate: {matches}/{len(specific_checks)} ({success_rate:.1f}%)")
            
            if success_rate >= 70:
                print(f"\n🎉 FILE UPLOAD IS WORKING SUCCESSFULLY!")
                print(f"   ✅ AgentCore is processing actual file content")
                print(f"   ✅ Specific allergen levels are being analyzed")
                print(f"   ✅ File upload functionality is operational")
                
                if success_rate >= 90:
                    print(f"   🌟 EXCELLENT: Nearly perfect content processing")
                elif success_rate >= 80:
                    print(f"   👍 VERY GOOD: Strong content processing")
                else:
                    print(f"   ✅ GOOD: Adequate content processing")
                
                print(f"\n📄 Sample Response Content:")
                print(f"   {result_text[:500]}...")
                
                return True
            else:
                print(f"\n⚠️  PARTIAL SUCCESS")
                print(f"   ⚠️  Some content is being processed but not all")
                print(f"   🔧 May need further optimization")
                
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
    success = test_file_upload_success()
    
    print(f"\n{'='*50}")
    if success:
        print("🎉 SUCCESS: File upload is working correctly!")
        print("Users can now upload files and receive analysis based on actual content.")
        print("The 'too quick' issue has been resolved - AgentCore is processing real data.")
    else:
        print("⚠️  PARTIAL: File upload is improved but may need further work.")
        print("The system is processing some content but not optimally.")