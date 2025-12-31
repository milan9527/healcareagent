#!/usr/bin/env python3
"""
Debug the AllergenAnalyzer to see why it's not using real LLM.
"""

import sys
import os
import logging
from datetime import datetime

# Add project root to path
project_root = os.path.abspath(os.path.dirname(__file__))
sys.path.insert(0, project_root)

# Enable debug logging
logging.basicConfig(level=logging.DEBUG)

def test_allergen_analyzer_debug():
    """Test the allergen analyzer with debug logging."""
    print("🔬 Debugging AllergenAnalyzer")
    print("=" * 50)
    
    try:
        from shared.processing import AllergenAnalyzer
        
        # Create analyzer with debug
        analyzer = AllergenAnalyzer()
        
        print(f"✅ Analyzer created")
        print(f"   Model ID: {analyzer.model_id}")
        print(f"   Region: {analyzer.region_name}")
        print(f"   Bedrock client: {analyzer.bedrock_client is not None}")
        
        if analyzer.bedrock_client:
            print(f"   Client type: {type(analyzer.bedrock_client)}")
        
        # Test with sample text
        sample_text = """
        ALLERGEN TEST REPORT
        Patient: Test Patient
        Date: 2024-12-28
        
        Dust Mite Allergens:
        - Der p 1: 5.2 kU/L (Class 3 - Moderate)
        - Der p 2: 3.8 kU/L (Class 3 - Moderate)
        
        Total IgE: 150 IU/mL
        
        Interpretation: Moderate sensitivity to dust mite allergens.
        """
        
        print(f"\n📊 Running analysis with debug logging...")
        print(f"   Sample text length: {len(sample_text)} characters")
        
        start_time = datetime.now()
        
        # This should trigger debug logs
        analysis = analyzer.analyze_allergen_report(
            sample_text, 
            "debug_report_001", 
            "debug_user"
        )
        
        end_time = datetime.now()
        processing_time = (end_time - start_time).total_seconds()
        
        print(f"\n✅ Analysis completed in {processing_time:.1f} seconds")
        print(f"   Analysis ID: {analysis.analysis_id}")
        print(f"   Severity: {analysis.severity_category.value}")
        print(f"   Overall Score: {analysis.overall_score}")
        print(f"   Confidence: {analysis.confidence_score:.2f}")
        print(f"   Analysis Method: {analysis.analysis_method}")
        print(f"   Model Version: {analysis.model_version}")
        print(f"   LLM Model: {analysis.llm_model}")
        
        # Check if it used real LLM
        if analysis.analysis_method == "nova_pro_llm" and processing_time > 3:
            print(f"\n✅ REAL LLM CONFIRMED!")
            print(f"   Processing time: {processing_time:.1f}s (indicates real API call)")
            print(f"   Model: {analysis.llm_model}")
            return True
        elif analysis.analysis_method == "nova_pro_llm":
            print(f"\n⚠️  REAL LLM BUT FAST RESPONSE")
            print(f"   Processing time: {processing_time:.1f}s (unusually fast)")
            print(f"   Check if there are cached responses or errors")
            return False
        else:
            print(f"\n❌ MOCK MODE DETECTED")
            print(f"   Analysis method: {analysis.analysis_method}")
            print(f"   This indicates fallback to mock mode")
            return False
            
    except Exception as e:
        print(f"❌ Test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def test_direct_bedrock_call():
    """Test direct Bedrock call to compare timing."""
    print(f"\n🤖 Testing Direct Bedrock Call")
    print("=" * 50)
    
    try:
        import boto3
        import json
        
        session = boto3.Session(profile_name='pdx', region_name='us-west-2')
        bedrock = session.client('bedrock-runtime')
        
        # Create a similar prompt to what AllergenAnalyzer uses
        prompt = """
You are an expert allergist analyzing a dust mite allergen test report. 
Analyze the following extracted text and provide a structured assessment.

EXTRACTED TEXT:
ALLERGEN TEST REPORT
Patient: Test Patient
Date: 2024-12-28

Dust Mite Allergens:
- Der p 1: 5.2 kU/L (Class 3 - Moderate)
- Der p 2: 3.8 kU/L (Class 3 - Moderate)

Total IgE: 150 IU/mL

Interpretation: Moderate sensitivity to dust mite allergens.

ANALYSIS REQUIREMENTS:
1. Identify all mite allergen levels (Der p 1, Der p 2, Der f 1, Der f 2, etc.)
2. Determine overall severity category (low, moderate, high, severe)
3. Calculate overall allergy score (0-10 scale)
4. Identify risk factors and triggers
5. Assess confidence in the analysis

Please provide a detailed analysis.
"""
        
        print(f"📤 Sending direct Bedrock request...")
        start_time = datetime.now()
        
        response = bedrock.converse(
            modelId="us.amazon.nova-pro-v1:0",
            messages=[{
                "role": "user",
                "content": [{"text": prompt}]
            }],
            inferenceConfig={
                "maxTokens": 2000,
                "temperature": 0.1,
                "topP": 0.9
            }
        )
        
        end_time = datetime.now()
        processing_time = (end_time - start_time).total_seconds()
        
        response_text = response['output']['message']['content'][0]['text']
        
        print(f"✅ Direct Bedrock call completed in {processing_time:.1f} seconds")
        print(f"📝 Response length: {len(response_text)} characters")
        print(f"📋 Sample response: {response_text[:200]}...")
        
        if processing_time > 3:
            print(f"✅ REAL BEDROCK: Direct call shows expected timing")
            return True
        else:
            print(f"⚠️  FAST BEDROCK: Even direct call is fast")
            return False
            
    except Exception as e:
        print(f"❌ Direct Bedrock call failed: {str(e)}")
        return False

def main():
    """Run debug tests."""
    print("🔬 AllergenAnalyzer Debug Test")
    print("=" * 60)
    
    # Test 1: AllergenAnalyzer with debug logging
    analyzer_test = test_allergen_analyzer_debug()
    
    # Test 2: Direct Bedrock call for comparison
    bedrock_test = test_direct_bedrock_call()
    
    print("\n" + "=" * 60)
    print("📊 DEBUG TEST SUMMARY")
    print("=" * 60)
    
    if analyzer_test and bedrock_test:
        print("✅ BOTH TESTS PASSED: AllergenAnalyzer using real LLM")
    elif bedrock_test and not analyzer_test:
        print("⚠️  BEDROCK WORKS: But AllergenAnalyzer has issues")
        print("   Check error handling and fallback logic in AllergenAnalyzer")
    elif analyzer_test and not bedrock_test:
        print("⚠️  ANALYZER WORKS: But direct Bedrock is fast")
        print("   This is unusual - check Bedrock service status")
    else:
        print("❌ BOTH TESTS FAILED: Check AWS configuration")
    
    print(f"\n🌐 Debug completed at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

if __name__ == "__main__":
    main()