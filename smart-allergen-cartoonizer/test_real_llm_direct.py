#!/usr/bin/env python3
"""
Direct test of real LLM integration bypassing hardcoded responses.
"""

import sys
import os
import json
import base64
import tempfile
import requests
from datetime import datetime

# Add project root to path
project_root = os.path.abspath(os.path.dirname(__file__))
sys.path.insert(0, project_root)

def test_direct_llm_analysis():
    """Test direct LLM analysis by uploading a file."""
    print("🔬 Testing Direct LLM Analysis (File Upload)")
    print("=" * 60)
    
    # Create a sample allergen report content
    sample_report_content = """
    ALLERGEN TEST REPORT
    Patient: Test Patient
    Date: 2024-12-28
    
    Dust Mite Allergens:
    - Der p 1: 5.2 kU/L (Class 3 - Moderate)
    - Der p 2: 3.8 kU/L (Class 3 - Moderate)
    
    Total IgE: 150 IU/mL
    
    Interpretation: Moderate sensitivity to dust mite allergens.
    Recommendations: Environmental control measures recommended.
    """
    
    # Encode as base64
    encoded_content = base64.b64encode(sample_report_content.encode()).decode()
    
    # Prepare file upload payload
    payload = {
        "prompt": "Please analyze this allergen test report",
        "file_upload": {
            "name": "test_allergen_report.txt",
            "type": "text/plain",
            "data": encoded_content
        },
        "session_id": f"test_session_{int(datetime.now().timestamp())}",
        "user_id": "test_user_llm"
    }
    
    print(f"📤 Uploading test allergen report...")
    print(f"   File size: {len(sample_report_content)} characters")
    print(f"   Session ID: {payload['session_id']}")
    
    try:
        # Make request with longer timeout for real LLM processing
        start_time = datetime.now()
        response = requests.post(
            "http://localhost:8080/invocations",
            headers={"Content-Type": "application/json"},
            json=payload,
            timeout=120  # 2 minutes for real LLM processing
        )
        end_time = datetime.now()
        
        processing_time = (end_time - start_time).total_seconds()
        
        if response.status_code == 200:
            result = response.json()
            
            print(f"✅ Response received in {processing_time:.1f} seconds")
            print(f"📊 Response length: {len(result.get('result', ''))} characters")
            
            # Check for real LLM indicators
            response_text = result.get('result', '')
            actions = result.get('actions', [])
            
            print(f"\n🔍 LLM Analysis Indicators:")
            print(f"   Processing time: {processing_time:.1f}s ({'REAL LLM' if processing_time > 5 else 'MOCK/FAST'})")
            print(f"   Actions generated: {len(actions)}")
            print(f"   Response complexity: {len(response_text)} chars")
            
            # Look for analysis-specific content
            analysis_indicators = [
                'severity' in response_text.lower(),
                'analysis' in response_text.lower(),
                'der p' in response_text.lower(),
                'allergen' in response_text.lower(),
                'recommendation' in response_text.lower()
            ]
            
            print(f"   Analysis content: {sum(analysis_indicators)}/5 indicators")
            
            if processing_time > 5 and len(actions) > 0:
                print(f"✅ HIGH CONFIDENCE: Real LLM processing detected")
                print(f"\n📋 Sample response:")
                print(f"   {response_text[:200]}...")
                
                if actions:
                    print(f"\n🎬 Actions generated:")
                    for action in actions[:3]:
                        print(f"   - {action.get('type', 'unknown')}: {action.get('status', 'unknown')}")
                
                return True
            else:
                print(f"⚠️  POSSIBLE MOCK: Fast response or no actions")
                print(f"\n📋 Full response:")
                print(f"   {response_text}")
                return False
                
        else:
            print(f"❌ Request failed: {response.status_code}")
            print(f"   Error: {response.text}")
            return False
            
    except requests.exceptions.Timeout:
        print(f"⏰ Request timed out (this might indicate real LLM processing)")
        print(f"   Try increasing timeout or check if processing is still ongoing")
        return False
    except Exception as e:
        print(f"❌ Request error: {str(e)}")
        return False

def test_allergen_analyzer_direct():
    """Test the allergen analyzer directly."""
    print("\n🧪 Testing Allergen Analyzer Directly")
    print("=" * 60)
    
    try:
        from shared.processing import AllergenAnalyzer
        
        analyzer = AllergenAnalyzer()
        
        # Check if it's using real Bedrock
        if analyzer.bedrock_client is None:
            print("❌ Allergen analyzer is in mock mode (no Bedrock client)")
            return False
        
        print("✅ Allergen analyzer has Bedrock client")
        print(f"   Model ID: {analyzer.model_id}")
        print(f"   Region: {analyzer.region_name}")
        
        # Test analysis
        sample_text = """
        Dust Mite Allergens:
        - Der p 1: 5.2 kU/L (Class 3)
        - Der p 2: 3.8 kU/L (Class 3)
        Total IgE: 150 IU/mL
        """
        
        print(f"\n📊 Running analysis...")
        start_time = datetime.now()
        
        analysis = analyzer.analyze_allergen_report(
            sample_text, 
            "test_report_001", 
            "test_user"
        )
        
        end_time = datetime.now()
        processing_time = (end_time - start_time).total_seconds()
        
        print(f"✅ Analysis completed in {processing_time:.1f} seconds")
        print(f"   Severity: {analysis.severity_category.value}")
        print(f"   Overall Score: {analysis.overall_score}")
        print(f"   Confidence: {analysis.confidence_score:.2f}")
        
        if processing_time > 3:
            print(f"✅ REAL LLM: Processing time indicates real Bedrock usage")
            return True
        else:
            print(f"⚠️  FAST RESPONSE: Might be mock or cached")
            return False
            
    except Exception as e:
        print(f"❌ Direct analyzer test failed: {str(e)}")
        return False

def main():
    """Run all real LLM tests."""
    print("🔬 Smart Allergen Cartoonizer - Real LLM Direct Testing")
    print("=" * 70)
    
    # Test 1: File upload (should trigger real LLM)
    file_test = test_direct_llm_analysis()
    
    # Test 2: Direct analyzer (should use real Bedrock)
    analyzer_test = test_allergen_analyzer_direct()
    
    print("\n" + "=" * 70)
    print("📊 REAL LLM TEST SUMMARY")
    print("=" * 70)
    
    if file_test and analyzer_test:
        print("✅ REAL LLM CONFIRMED: Both tests show real processing")
    elif file_test or analyzer_test:
        print("⚠️  PARTIAL REAL LLM: Some components using real LLM")
    else:
        print("❌ MOCK MODE DETECTED: System not using real LLM")
        print("\n🔧 Troubleshooting suggestions:")
        print("   1. Check AWS credentials (profile 'pdx')")
        print("   2. Verify Bedrock service access in us-west-2")
        print("   3. Check .env.local configuration")
        print("   4. Restart services after configuration changes")
    
    print(f"\n🌐 Test completed at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

if __name__ == "__main__":
    main()