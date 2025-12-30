#!/usr/bin/env python3
"""
Test the complete user workflow: login, upload file, analyze, get results.
"""

import requests
import json
import base64
import os
import time

def test_complete_workflow():
    """Test the complete user workflow."""
    print("Testing Complete User Workflow")
    print("=" * 50)
    
    # Create a realistic allergy test report
    test_content = """
    ALLERGY TEST RESULTS - COMPREHENSIVE PANEL
    
    Patient: John Doe
    Date: December 28, 2025
    Lab: Advanced Allergy Testing Center
    
    DUST MITE ALLERGENS (kU/L):
    - Dermatophagoides pteronyssinus (Der p 1): 25.8 kU/L [VERY HIGH]
    - Dermatophagoides farinae (Der f 1): 18.3 kU/L [HIGH]
    - Blomia tropicalis: 12.1 kU/L [MODERATE]
    
    POLLEN ALLERGENS (kU/L):
    - Timothy Grass: 15.2 kU/L [HIGH]
    - Ragweed: 8.7 kU/L [MODERATE]
    - Oak Tree: 6.3 kU/L [MODERATE]
    
    PET ALLERGENS (kU/L):
    - Cat Dander (Fel d 1): 22.4 kU/L [VERY HIGH]
    - Dog Dander (Can f 1): 4.2 kU/L [LOW-MODERATE]
    
    MOLD ALLERGENS (kU/L):
    - Aspergillus fumigatus: 7.8 kU/L [MODERATE]
    - Alternaria alternata: 5.1 kU/L [LOW-MODERATE]
    
    OVERALL ASSESSMENT:
    - Total IgE: 485 kU/L [ELEVATED]
    - Severity Level: HIGH
    - Primary Triggers: Dust mites, Cat dander, Grass pollen
    
    CLINICAL RECOMMENDATIONS:
    1. Strict environmental control for dust mites
    2. Avoid cat exposure
    3. Consider immunotherapy for grass pollen
    4. Use HEPA air filtration
    5. Allergen-proof bedding covers
    """
    
    # Write test file
    test_file_path = "comprehensive_allergy_report.txt"
    with open(test_file_path, 'w') as f:
        f.write(test_content)
    
    try:
        print("📋 Step 1: Testing API Health Check")
        health_response = requests.get("http://localhost:3000/api/agentcore", timeout=10)
        print(f"   Health Status: {health_response.status_code}")
        if health_response.status_code == 200:
            health_data = health_response.json()
            print(f"   Agent: {health_data.get('agent', 'Unknown')}")
            print(f"   Status: {health_data.get('status', 'Unknown')}")
        
        print("\n🔐 Step 2: Simulating User Authentication")
        print("   (In real workflow, user would login with Cognito)")
        print("   Test User: pingaws@amazon.com")
        
        print("\n📁 Step 3: Preparing File Upload")
        with open(test_file_path, 'rb') as f:
            file_data = f.read()
            file_base64 = base64.b64encode(file_data).decode('utf-8')
        
        print(f"   File: {test_file_path}")
        print(f"   Size: {len(file_data)} bytes")
        print(f"   Type: Comprehensive allergy test report")
        
        print("\n🔬 Step 4: Sending Analysis Request")
        payload = {
            "prompt": "Please analyze this comprehensive allergy test report and provide detailed insights, severity assessment, and personalized recommendations.",
            "session_id": f"user_session_{int(time.time())}",
            "user_id": "pingaws@amazon.com",
            "file_upload": {
                "name": "comprehensive_allergy_report.txt",
                "type": "text/plain",
                "data": file_base64
            }
        }
        
        print("   Sending request to AgentCore...")
        start_time = time.time()
        
        response = requests.post(
            "http://localhost:3000/api/agentcore",
            json=payload,
            timeout=90  # Extended timeout for comprehensive analysis
        )
        
        end_time = time.time()
        processing_time = end_time - start_time
        
        print(f"   Processing Time: {processing_time:.2f} seconds")
        print(f"   Response Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            
            print("\n✅ Step 5: Analysis Results")
            print("   " + "="*40)
            
            result = data.get('result', '')
            print(f"   Result Length: {len(result)} characters")
            print(f"   Result Preview: {result[:200]}...")
            
            print(f"\n   📊 Response Metadata:")
            print(f"   - Status: {data.get('status', 'Unknown')}")
            print(f"   - Agent: {data.get('agent', 'Unknown')}")
            print(f"   - Timestamp: {data.get('timestamp', 'Unknown')}")
            
            session_data = data.get('session_data', {})
            print(f"   - Session ID: {session_data.get('session_id', 'Unknown')}")
            print(f"   - User ID: {session_data.get('user_id', 'Unknown')}")
            
            analysis_data = data.get('data', {})
            print(f"\n   🔍 Analysis Components:")
            print(f"   - Analysis Data: {'✅' if analysis_data.get('analysis') else '❌'}")
            print(f"   - Cartoon Data: {'✅' if analysis_data.get('cartoon') else '❌'}")
            print(f"   - Solution Data: {'✅' if analysis_data.get('solution') else '❌'}")
            
            if data.get('error'):
                print(f"\n   ⚠️  Errors: {data['error']}")
            
            # Check for key analysis elements in the response
            result_lower = result.lower()
            analysis_elements = {
                'Severity Assessment': any(word in result_lower for word in ['severity', 'high', 'moderate', 'low']),
                'Dust Mite Analysis': any(word in result_lower for word in ['dust mite', 'dermatophagoides', 'der p', 'der f']),
                'Recommendations': any(word in result_lower for word in ['recommend', 'suggest', 'advice', 'treatment']),
                'Environmental Control': any(word in result_lower for word in ['environmental', 'hepa', 'bedding', 'humidity']),
                'Allergen Levels': any(word in result_lower for word in ['ku/l', 'elevated', 'level', 'concentration'])
            }
            
            print(f"\n   🎯 Analysis Quality Check:")
            for element, found in analysis_elements.items():
                print(f"   - {element}: {'✅' if found else '❌'}")
            
            quality_score = sum(analysis_elements.values()) / len(analysis_elements) * 100
            print(f"\n   📈 Overall Quality Score: {quality_score:.1f}%")
            
            if quality_score >= 80:
                print("   🎉 EXCELLENT - Analysis meets high quality standards!")
            elif quality_score >= 60:
                print("   👍 GOOD - Analysis covers most important elements")
            else:
                print("   ⚠️  NEEDS IMPROVEMENT - Analysis may be incomplete")
                
        else:
            print(f"\n❌ Step 5: Analysis Failed")
            print(f"   Status Code: {response.status_code}")
            print(f"   Response: {response.text[:500]}...")
            
        print(f"\n🏁 Workflow Test Complete")
        print(f"   Total Time: {processing_time:.2f} seconds")
        print(f"   Status: {'SUCCESS' if response.status_code == 200 else 'FAILED'}")
            
    except requests.exceptions.Timeout:
        print("❌ Request timed out - analysis may be taking longer than expected")
    except requests.exceptions.ConnectionError:
        print("❌ Connection error - frontend server may not be running")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
    finally:
        # Clean up test file
        if os.path.exists(test_file_path):
            os.remove(test_file_path)
            print(f"\n🧹 Cleaned up test file: {test_file_path}")

if __name__ == "__main__":
    test_complete_workflow()