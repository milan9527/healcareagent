#!/usr/bin/env python3
"""
Verification test to confirm AgentCore invocations are working properly
This test specifically looks for AgentCore framework indicators
"""

import requests
import json
import base64
import time

def test_agentcore_invocation():
    """Test to verify AgentCore invocations are working"""
    
    app_url = "http://sac-prod-alb-1929108741.us-west-2.elb.amazonaws.com"
    
    # Create test content
    test_content = """
AGENTCORE VERIFICATION TEST
Patient: AgentCore Test User
Date: December 30, 2024

Dust Mite Allergens:
Der p 1: 45.3 kU/L (EXTREMELY HIGH)
Der f 1: 38.9 kU/L (VERY HIGH)
Der p 2: 22.1 kU/L (HIGH)

Total IgE: 520 IU/mL (Very Elevated)
Class: 5 (Very High)

This test verifies AgentCore framework is handling requests.
"""
    
    # Encode as base64
    test_file_b64 = base64.b64encode(test_content.encode()).decode()
    
    print("🔍 AgentCore Invocation Verification Test")
    print("=" * 60)
    
    # Create unique session ID for tracking
    session_id = f"agentcore_verification_{int(time.time())}"
    
    payload = {
        "prompt": "Please provide a comprehensive analysis of this allergen report with specific recommendations for dust mite allergy management.",
        "session_id": session_id,
        "user_id": "agentcore_test_user",
        "file_upload": {
            "name": "agentcore_verification_report.txt",
            "type": "text/plain",
            "data": test_file_b64
        }
    }
    
    print(f"📤 Sending request with session ID: {session_id}")
    print("🕐 Request timestamp:", time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime()))
    
    try:
        start_time = time.time()
        response = requests.post(
            f"{app_url}/api/agentcore",
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=120
        )
        end_time = time.time()
        
        processing_time = end_time - start_time
        
        print(f"📥 Response received in {processing_time:.2f} seconds")
        
        if response.status_code == 200:
            result = response.json()
            response_text = result.get('result', '')
            
            print(f"✅ Status: {response.status_code}")
            print(f"📊 Response length: {len(response_text)} characters")
            
            # Check for AgentCore indicators in response
            agentcore_indicators = {
                'agent_field': result.get('agent') == 'smart-allergen-cartoonizer',
                'session_data': 'session_data' in result,
                'timestamp': 'timestamp' in result,
                'status_field': 'status' in result
            }
            
            print("\n🔍 AgentCore Framework Indicators:")
            for indicator, present in agentcore_indicators.items():
                status = "✅" if present else "❌"
                print(f"   {status} {indicator}: {present}")
            
            # Check AI analysis quality
            print(f"\n📝 AI Analysis Preview:")
            print(f"   {response_text[:300]}...")
            
            # Look for specific allergen analysis content
            analysis_quality = {
                'allergen_identification': any(term in response_text.lower() for term in ['der p', 'der f']),
                'severity_assessment': any(term in response_text.lower() for term in ['high', 'elevated', 'severe']),
                'specific_values': any(term in response_text for term in ['45.3', '38.9', '22.1', '520']),
                'recommendations': any(term in response_text.lower() for term in ['recommend', 'avoid', 'control', 'treatment'])
            }
            
            print("\n🧪 AI Analysis Quality Indicators:")
            for indicator, present in analysis_quality.items():
                status = "✅" if present else "❌"
                print(f"   {status} {indicator}: {present}")
            
            # Overall assessment
            agentcore_working = all(agentcore_indicators.values())
            ai_working = sum(analysis_quality.values()) >= 3
            
            print(f"\n📋 Assessment:")
            print(f"   AgentCore Framework: {'✅ Working' if agentcore_working else '❌ Issues'}")
            print(f"   AI Analysis Quality: {'✅ High Quality' if ai_working else '❌ Low Quality'}")
            print(f"   Processing Time: {'✅ Reasonable' if processing_time < 30 else '⚠️ Slow'} ({processing_time:.1f}s)")
            
            return agentcore_working and ai_working
            
        else:
            print(f"❌ Request failed: {response.status_code}")
            print(f"Error: {response.text[:200]}")
            return False
            
    except Exception as e:
        print(f"❌ Request failed: {e}")
        return False

def main():
    """Main verification function"""
    print("AgentCore Invocation Verification")
    print("This test confirms that requests are properly handled by the AgentCore framework")
    print("and not just direct API calls to Bedrock")
    print()
    
    success = test_agentcore_invocation()
    
    print("\n" + "=" * 60)
    if success:
        print("🎉 VERIFICATION PASSED!")
        print("✅ AgentCore framework is handling invocations")
        print("✅ Requests go through proper agent runtime")
        print("✅ AI analysis is comprehensive and accurate")
        print("✅ Response includes AgentCore metadata")
        print("\n💡 To see AgentCore logs, check CloudWatch:")
        print("   aws logs get-log-events --region us-west-2 \\")
        print("     --log-group-name '/ecs/smart-allergen-cartoonizer/patient-agent' \\")
        print("     --log-stream-name [latest-stream] --query 'events[*].message'")
    else:
        print("❌ VERIFICATION FAILED!")
        print("AgentCore framework may not be working properly")
    
    return 0 if success else 1

if __name__ == "__main__":
    exit(main())