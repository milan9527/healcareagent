#!/usr/bin/env python3
"""
Comprehensive test of Smart Allergen Cartoonizer AgentCore deployment functionality.
"""

import json
import subprocess
import sys
from datetime import datetime

def run_agentcore_test(prompt, description):
    """Run an AgentCore invoke test and return the result."""
    print(f"\n🧪 Testing: {description}")
    print(f"📝 Prompt: {prompt}")
    
    try:
        # Run agentcore invoke
        result = subprocess.run([
            'agentcore', 'invoke', json.dumps({"prompt": prompt})
        ], capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            # Parse the response - find the JSON after "Response:"
            output = result.stdout.strip()
            response_start = output.find('Response:')
            
            if response_start != -1:
                # Extract everything after "Response:"
                json_text = output[response_start + 9:].strip()
                
                try:
                    response_data = json.loads(json_text)
                    print(f"✅ Success: {response_data.get('status', 'unknown')}")
                    print(f"📋 Result: {response_data.get('result', 'No result')[:200]}...")
                    return True, response_data
                except json.JSONDecodeError as e:
                    print(f"⚠️  JSON parsing failed: {str(e)}")
                    print(f"📄 Raw response: {json_text[:200]}...")
                    return False, None
            else:
                print(f"⚠️  No 'Response:' found in output")
                print(f"📄 Raw output: {output[:300]}...")
                return False, None
        else:
            print(f"❌ Command failed: {result.stderr}")
            return False, None
            
    except subprocess.TimeoutExpired:
        print("⏰ Test timed out")
        return False, None
    except Exception as e:
        print(f"❌ Test error: {str(e)}")
        return False, None

def main():
    """Run comprehensive functionality tests."""
    print("🚀 Smart Allergen Cartoonizer - Full Functionality Test")
    print("=" * 60)
    
    # Test cases
    test_cases = [
        {
            "prompt": "Hello! What can you help me with?",
            "description": "Basic greeting and capabilities"
        },
        {
            "prompt": "I have allergies to peanuts, dust mites, and pollen. Can you help me understand these?",
            "description": "Allergy analysis request"
        },
        {
            "prompt": "Can you create a cartoon visualization of my allergies?",
            "description": "Cartoon generation request"
        },
        {
            "prompt": "What treatment recommendations do you have for severe peanut allergies?",
            "description": "Treatment recommendations"
        },
        {
            "prompt": "I need help analyzing my allergy test report that shows class 4 peanuts and class 2 pollen.",
            "description": "Detailed allergy report analysis"
        }
    ]
    
    # Run tests
    results = []
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{'='*20} Test {i}/{len(test_cases)} {'='*20}")
        success, response = run_agentcore_test(
            test_case["prompt"], 
            test_case["description"]
        )
        results.append({
            "test": test_case["description"],
            "success": success,
            "response": response
        })
    
    # Summary
    print(f"\n{'='*60}")
    print("📊 TEST SUMMARY")
    print(f"{'='*60}")
    
    successful_tests = sum(1 for r in results if r["success"])
    total_tests = len(results)
    
    print(f"✅ Successful tests: {successful_tests}/{total_tests}")
    print(f"📈 Success rate: {(successful_tests/total_tests)*100:.1f}%")
    
    print(f"\n📋 Detailed Results:")
    for i, result in enumerate(results, 1):
        status = "✅ PASS" if result["success"] else "❌ FAIL"
        print(f"{i}. {status} - {result['test']}")
    
    # Feature validation
    print(f"\n🔍 Feature Validation:")
    features_working = []
    
    # Check if agent responds appropriately to different query types
    for result in results:
        if result["success"] and result["response"]:
            response_data = result["response"]
            if "capabilities" in response_data:
                features_working.append("Capability listing")
            if "treatment_categories" in response_data:
                features_working.append("Treatment recommendations")
            if "cartoon_options" in response_data:
                features_working.append("Cartoon generation")
            if response_data.get("agent") == "smart-allergen-cartoonizer":
                features_working.append("Agent identification")
    
    unique_features = list(set(features_working))
    for feature in unique_features:
        print(f"✅ {feature}")
    
    # Overall assessment
    print(f"\n🎯 DEPLOYMENT STATUS:")
    if successful_tests == total_tests:
        print("🎉 FULLY FUNCTIONAL - All tests passed!")
        print("✅ Agent is ready for production use")
    elif successful_tests >= total_tests * 0.8:
        print("✅ MOSTLY FUNCTIONAL - Most tests passed")
        print("⚠️  Some features may need attention")
    else:
        print("⚠️  PARTIALLY FUNCTIONAL - Several tests failed")
        print("🔧 Requires debugging and fixes")
    
    print(f"\n📅 Test completed at: {datetime.now().isoformat()}")
    
    return successful_tests == total_tests

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)