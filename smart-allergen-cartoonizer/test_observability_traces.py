#!/usr/bin/env python3
"""
Test to generate traces that should appear in AgentCore Observability dashboard
"""

import requests
import json
import base64
import time

def generate_observable_traces():
    """Generate multiple requests to create observable traces"""
    
    app_url = "http://sac-prod-alb-1929108741.us-west-2.elb.amazonaws.com"
    
    print("🔍 Generating Observable Traces for AgentCore Dashboard")
    print("=" * 60)
    
    # Generate multiple requests with different patterns
    test_scenarios = [
        {
            "name": "Simple Text Query",
            "payload": {
                "prompt": "What are the most common dust mite allergens?",
                "session_id": f"observability_text_{int(time.time())}",
                "user_id": "observability_user"
            }
        },
        {
            "name": "File Upload Analysis", 
            "payload": {
                "prompt": "Analyze this allergen report for observability testing",
                "session_id": f"observability_file_{int(time.time())}",
                "user_id": "observability_user",
                "file_upload": {
                    "name": "observability_test.txt",
                    "type": "text/plain",
                    "data": base64.b64encode("""
OBSERVABILITY TEST REPORT
Patient: Dashboard Test
Date: December 30, 2024

Dust Mite Allergens:
Der p 1: 50.2 kU/L (EXTREMELY HIGH)
Der f 1: 42.8 kU/L (VERY HIGH)

This test generates traces for the observability dashboard.
""".encode()).decode()
                }
            }
        },
        {
            "name": "Treatment Query",
            "payload": {
                "prompt": "What treatments are recommended for severe dust mite allergies?",
                "session_id": f"observability_treatment_{int(time.time())}",
                "user_id": "observability_user"
            }
        }
    ]
    
    results = []
    
    for i, scenario in enumerate(test_scenarios, 1):
        print(f"\n{i}. Testing: {scenario['name']}")
        print(f"   Session ID: {scenario['payload']['session_id']}")
        
        try:
            start_time = time.time()
            response = requests.post(
                f"{app_url}/api/agentcore",
                json=scenario['payload'],
                headers={
                    "Content-Type": "application/json",
                    "X-Trace-Test": "observability-dashboard",
                    "X-Request-ID": f"obs-test-{i}-{int(time.time())}"
                },
                timeout=90
            )
            end_time = time.time()
            
            if response.status_code == 200:
                result = response.json()
                processing_time = end_time - start_time
                
                print(f"   ✅ Success ({processing_time:.2f}s)")
                print(f"   📝 Response: {result.get('result', '')[:100]}...")
                
                results.append({
                    "scenario": scenario['name'],
                    "session_id": scenario['payload']['session_id'],
                    "processing_time": processing_time,
                    "success": True,
                    "response_length": len(result.get('result', ''))
                })
            else:
                print(f"   ❌ Failed: {response.status_code}")
                results.append({
                    "scenario": scenario['name'],
                    "session_id": scenario['payload']['session_id'],
                    "success": False,
                    "error": response.status_code
                })
                
        except Exception as e:
            print(f"   ❌ Error: {e}")
            results.append({
                "scenario": scenario['name'],
                "session_id": scenario['payload']['session_id'],
                "success": False,
                "error": str(e)
            })
        
        # Small delay between requests
        time.sleep(2)
    
    print("\n" + "=" * 60)
    print("📊 Trace Generation Summary:")
    
    successful = [r for r in results if r['success']]
    failed = [r for r in results if not r['success']]
    
    print(f"   ✅ Successful traces: {len(successful)}")
    print(f"   ❌ Failed traces: {len(failed)}")
    
    if successful:
        avg_time = sum(r['processing_time'] for r in successful) / len(successful)
        print(f"   ⏱️  Average processing time: {avg_time:.2f}s")
        
        print(f"\n🔍 Session IDs for dashboard lookup:")
        for result in successful:
            print(f"   - {result['session_id']} ({result['scenario']})")
    
    print(f"\n💡 Check AgentCore Observability Dashboard for these traces:")
    print(f"   - Time range: Last 30 minutes")
    print(f"   - Service: smart_allergen_cartoonizer.production")
    print(f"   - Environment: bedrock-agentcore:default")
    
    return len(successful) > 0

def main():
    """Main function"""
    print("AgentCore Observability Trace Generation")
    print("This test generates multiple traces that should appear in the dashboard")
    print()
    
    success = generate_observable_traces()
    
    if success:
        print("\n🎉 Traces generated successfully!")
        print("Check the AgentCore Observability dashboard in AWS Console")
    else:
        print("\n❌ Failed to generate traces")
    
    return 0 if success else 1

if __name__ == "__main__":
    exit(main())