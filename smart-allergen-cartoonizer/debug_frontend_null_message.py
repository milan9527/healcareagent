#!/usr/bin/env python3
"""
Debug the frontend null message issue by testing the exact user workflow.
"""

import requests
import json
import base64
import time

def debug_frontend_workflow():
    """Debug the frontend workflow to identify where null messages appear."""
    print("Debugging Frontend Null Message Issue")
    print("=" * 50)
    
    # Create a test file similar to what a user would upload
    test_content = """
    ALLERGY TEST RESULTS
    
    Patient: Test User
    Date: December 28, 2025
    
    DUST MITE ALLERGENS:
    - Der p 1: 18.5 kU/L (HIGH)
    - Der f 1: 12.3 kU/L (MODERATE)
    
    OVERALL ASSESSMENT:
    - Severity: HIGH
    - Recommendations: Environmental control measures
    """
    
    test_file_path = "debug_allergy_test.txt"
    with open(test_file_path, 'w') as f:
        f.write(test_content)
    
    try:
        # Step 1: Test the API directly (like our previous tests)
        print("🔧 Step 1: Testing API Direct Call")
        with open(test_file_path, 'rb') as f:
            file_data = f.read()
            file_base64 = base64.b64encode(file_data).decode('utf-8')
        
        api_payload = {
            "prompt": "Please analyze this allergy test report",
            "session_id": "debug_session",
            "user_id": "debug_user",
            "file_upload": {
                "name": "debug_allergy_test.txt",
                "type": "text/plain",
                "data": file_base64
            }
        }
        
        print("   Sending request to /api/agentcore...")
        api_response = requests.post(
            "http://localhost:3000/api/agentcore",
            json=api_payload,
            timeout=60
        )
        
        print(f"   API Status: {api_response.status_code}")
        
        if api_response.status_code == 200:
            api_data = api_response.json()
            print(f"   API Result Length: {len(api_data.get('result', ''))}")
            print(f"   API Result Preview: {api_data.get('result', '')[:100]}...")
            print(f"   API Status: {api_data.get('status', 'Unknown')}")
            print(f"   API Error: {api_data.get('error', 'None')}")
            
            # Check the data structure that the frontend expects
            data_section = api_data.get('data', {})
            print(f"\n   📊 Data Section Analysis:")
            print(f"   - Has 'data' key: {bool(data_section)}")
            print(f"   - Analysis data: {bool(data_section.get('analysis'))}")
            print(f"   - Cartoon data: {bool(data_section.get('cartoon'))}")
            print(f"   - Solution data: {bool(data_section.get('solution'))}")
            
            if data_section.get('analysis'):
                analysis = data_section['analysis']
                print(f"\n   🔍 Analysis Structure:")
                print(f"   - Severity: {analysis.get('severity', 'Missing')}")
                print(f"   - Overall Score: {analysis.get('overallScore', 'Missing')}")
                print(f"   - Mite Allergens: {bool(analysis.get('miteAllergens'))}")
                print(f"   - Recommendations: {len(analysis.get('recommendations', []))}")
            
            # Step 2: Test what the agentcore-api.ts would do with this response
            print(f"\n🔧 Step 2: Simulating AgentCore API Processing")
            
            # Simulate the analyzeAllergenReport method logic
            if api_data.get('error'):
                print(f"   ❌ Would throw error: {api_data['error']}")
            else:
                # Check if file processing failed
                actions = api_data.get('actions', [])
                file_processing_action = next((action for action in actions if action.get('type') == 'file_processing'), None)
                
                if file_processing_action and file_processing_action.get('status') == 'failed':
                    print(f"   ❌ File processing failed: {file_processing_action.get('error', 'Unknown error')}")
                else:
                    print(f"   ✅ File processing successful")
                
                # Extract analysis data (like the frontend does)
                analysis_data = data_section.get('analysis')
                cartoon_data = data_section.get('cartoon')
                solution_data = data_section.get('solution')
                
                if not analysis_data:
                    print(f"   ⚠️  No structured analysis data - would use parseResponseText")
                    # This is where the issue might be - let's check what parseResponseText would do
                    result_text = api_data.get('result', '')
                    print(f"   Result text for parsing: {result_text[:200]}...")
                    
                    # Check for key patterns that parseResponseText looks for
                    result_lower = result_text.lower()
                    patterns = {
                        'Severity Level': 'severity level:' in result_lower,
                        'Overall Score': 'overall score:' in result_lower,
                        'Confidence': 'confidence:' in result_lower,
                        'Recommendations': any(word in result_lower for word in ['recommend', 'suggest', 'advice'])
                    }
                    
                    print(f"   📋 Text Parsing Patterns:")
                    for pattern, found in patterns.items():
                        print(f"   - {pattern}: {'✅' if found else '❌'}")
                else:
                    print(f"   ✅ Structured analysis data available")
                    
                # Simulate the final result structure
                final_result = {
                    'analysis': {
                        'severity': analysis_data.get('severity_category', 'moderate') if analysis_data else 'moderate',
                        'overallScore': analysis_data.get('overall_score', 0) if analysis_data else 0,
                        'confidence': analysis_data.get('confidence_score', 0) if analysis_data else 0,
                        'miteAllergens': {},  # Would be formatted from analysis_data
                        'recommendations': analysis_data.get('recommendations', []) if analysis_data else [],
                        'modelUsed': analysis_data.get('llm_model', 'Amazon Nova Pro') if analysis_data else 'Amazon Nova Pro'
                    },
                    'cartoon': {
                        'imageUrl': cartoon_data.get('image_url', '/api/placeholder/400/400') if cartoon_data else '/api/placeholder/400/400',
                        'description': cartoon_data.get('description', 'Cartoon visualization') if cartoon_data else 'Cartoon visualization',
                        'severity': analysis_data.get('severity_category', 'moderate') if analysis_data else 'moderate'
                    },
                    'solutions': [],  # Would be formatted from solution_data
                    'reportId': analysis_data.get('analysis_id', f'report_{int(time.time())}') if analysis_data else f'report_{int(time.time())}'
                }
                
                print(f"\n   📋 Final Result Structure:")
                print(f"   - Analysis severity: {final_result['analysis']['severity']}")
                print(f"   - Analysis score: {final_result['analysis']['overallScore']}")
                print(f"   - Recommendations count: {len(final_result['analysis']['recommendations'])}")
                print(f"   - Cartoon URL: {final_result['cartoon']['imageUrl']}")
                print(f"   - Solutions count: {len(final_result['solutions'])}")
                
                # Check if any critical fields are null/empty that would cause UI issues
                critical_fields = {
                    'Analysis Severity': final_result['analysis']['severity'],
                    'Analysis Score': final_result['analysis']['overallScore'],
                    'Recommendations': final_result['analysis']['recommendations'],
                    'Cartoon Description': final_result['cartoon']['description']
                }
                
                print(f"\n   🚨 Critical Field Check:")
                for field, value in critical_fields.items():
                    is_empty = not value or (isinstance(value, list) and len(value) == 0)
                    print(f"   - {field}: {'❌ EMPTY/NULL' if is_empty else '✅ OK'}")
                    if is_empty:
                        print(f"     Value: {repr(value)}")
        
        else:
            print(f"   ❌ API call failed: {api_response.text}")
            
    except Exception as e:
        print(f"❌ Error during debugging: {e}")
    finally:
        # Clean up
        import os
        if os.path.exists(test_file_path):
            os.remove(test_file_path)

if __name__ == "__main__":
    debug_frontend_workflow()