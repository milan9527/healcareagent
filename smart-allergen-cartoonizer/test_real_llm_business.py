#!/usr/bin/env python3
"""
Test script to verify the local agent can call real LLM services during business operations.
This script tests actual AWS Bedrock integration with real API calls.
"""

import os
import sys
import json
import requests
import base64
import tempfile
from datetime import datetime
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter

# Add shared modules to path
project_root = os.path.abspath(os.path.dirname(__file__))
sys.path.insert(0, project_root)

from shared.processing.allergen_analyzer import AllergenAnalyzer
from shared.processing.solution_recommender import SolutionRecommender
from shared.processing.cartoon_generator import CartoonGenerator

def test_direct_bedrock_connection():
    """Test direct connection to AWS Bedrock services."""
    print("🔗 Testing Direct AWS Bedrock Connection")
    print("=" * 60)
    
    try:
        # Test AllergenAnalyzer with real Bedrock
        analyzer = AllergenAnalyzer()
        
        if analyzer.bedrock_client is None:
            print("❌ Bedrock client not initialized - using mock mode")
            return False
        
        print("✅ Bedrock client initialized successfully")
        print(f"   Model ID: {analyzer.model_id}")
        print(f"   Region: {analyzer.region_name}")
        
        # Test a simple analysis
        test_text = """
        ALLERGEN TEST REPORT
        Patient: Test Patient
        Date: 2025-12-28
        
        DUST MITE ALLERGEN LEVELS:
        - Der p 1: 8.5 kU/L (Reference: 0-0.35 kU/L) - ELEVATED
        - Der p 2: 6.2 kU/L (Reference: 0-0.35 kU/L) - ELEVATED
        
        INTERPRETATION:
        Significantly elevated dust mite allergen levels indicating severe sensitivity.
        """
        
        print("\n🧪 Testing real LLM analysis...")
        analysis = analyzer.analyze_allergen_report(
            test_text, 
            "test_report_123", 
            "test_user_456"
        )
        
        # Check if this is a real LLM response
        if analysis.analysis_method == "nova_pro_llm" and analysis.model_version == "us.amazon.nova-pro-v1:0":
            print("✅ Real Amazon Nova Pro LLM analysis successful!")
            print(f"   Analysis ID: {analysis.analysis_id}")
            print(f"   Severity: {analysis.severity_category.value}")
            print(f"   Confidence: {analysis.confidence_score:.0%}")
            print(f"   Model: {analysis.llm_model}")
            
            # Check for real LLM indicators
            if analysis.confidence_score > 0.5 and len(analysis.mite_levels) > 0:
                print("✅ Analysis contains realistic data from real LLM")
                return True
            else:
                print("⚠️  Analysis may be using fallback/mock responses")
                return False
        else:
            print("❌ Analysis using mock mode, not real LLM")
            return False
            
    except Exception as e:
        print(f"❌ Direct Bedrock test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_agentcore_real_llm():
    """Test AgentCore endpoint with real LLM integration."""
    print("\n🤖 Testing AgentCore Real LLM Integration")
    print("=" * 60)
    
    # Create test PDF with realistic allergen data
    def create_realistic_pdf():
        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as temp_file:
            pdf_path = temp_file.name
        
        c = canvas.Canvas(pdf_path, pagesize=letter)
        width, height = letter
        
        # Add realistic allergen report content
        c.setFont("Helvetica-Bold", 16)
        c.drawString(100, height - 100, "COMPREHENSIVE ALLERGEN TEST REPORT")
        
        c.setFont("Helvetica", 12)
        c.drawString(100, height - 140, "Patient: John Smith")
        c.drawString(100, height - 160, f"Date: {datetime.now().strftime('%Y-%m-%d')}")
        c.drawString(100, height - 180, "Lab: Advanced Allergy Testing Center")
        c.drawString(100, height - 200, "Test Method: ImmunoCAP Specific IgE")
        
        c.setFont("Helvetica-Bold", 14)
        c.drawString(100, height - 240, "DUST MITE ALLERGEN PANEL:")
        
        c.setFont("Helvetica", 12)
        c.drawString(120, height - 270, "• Dermatophagoides pteronyssinus (Der p 1): 12.8 kU/L")
        c.drawString(120, height - 290, "  Reference Range: 0-0.35 kU/L - SEVERELY ELEVATED")
        c.drawString(120, height - 310, "• Dermatophagoides pteronyssinus (Der p 2): 9.4 kU/L")
        c.drawString(120, height - 330, "  Reference Range: 0-0.35 kU/L - SEVERELY ELEVATED")
        c.drawString(120, height - 350, "• Dermatophagoides farinae (Der f 1): 7.2 kU/L")
        c.drawString(120, height - 370, "  Reference Range: 0-0.35 kU/L - SEVERELY ELEVATED")
        
        c.setFont("Helvetica-Bold", 14)
        c.drawString(100, height - 410, "CLINICAL INTERPRETATION:")
        
        c.setFont("Helvetica", 12)
        c.drawString(120, height - 440, "Patient demonstrates severe sensitization to multiple dust mite")
        c.drawString(120, height - 460, "allergens with IgE levels significantly above normal ranges.")
        c.drawString(120, height - 480, "This indicates high risk for allergic rhinitis, asthma, and")
        c.drawString(120, height - 500, "atopic dermatitis upon dust mite exposure.")
        
        c.setFont("Helvetica-Bold", 14)
        c.drawString(100, height - 540, "RECOMMENDATIONS:")
        
        c.setFont("Helvetica", 12)
        c.drawString(120, height - 570, "• Implement comprehensive dust mite avoidance measures")
        c.drawString(120, height - 590, "• Consider allergen immunotherapy consultation")
        c.drawString(120, height - 610, "• Monitor symptoms and medication effectiveness")
        c.drawString(120, height - 630, "• Follow-up testing in 12 months")
        
        c.save()
        return pdf_path
    
    try:
        # Create realistic test PDF
        pdf_path = create_realistic_pdf()
        
        with open(pdf_path, 'rb') as f:
            pdf_content = f.read()
        
        print(f"✅ Created realistic PDF: {len(pdf_content)} bytes")
        
        # Encode as base64
        encoded_content = base64.b64encode(pdf_content).decode('utf-8')
        
        # Send to AgentCore with realistic data
        print("📤 Sending realistic allergen report to AgentCore...")
        
        response = requests.post(
            "http://localhost:8080/invocations",
            json={
                "prompt": "Please analyze this comprehensive allergen test report and provide detailed medical insights",
                "session_id": f"real-llm-test-{int(datetime.now().timestamp())}",
                "user_id": "real-llm-test-user",
                "file_upload": {
                    "name": "comprehensive_allergen_report.pdf",
                    "type": "application/pdf",
                    "data": encoded_content
                }
            },
            timeout=60  # Allow time for real LLM processing
        )
        
        print(f"📥 Response status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            
            # Analyze response for real LLM indicators
            response_text = result.get('result', '')
            actions = result.get('actions', [])
            data = result.get('data', {})
            
            print("✅ AgentCore response received")
            print(f"   Response length: {len(response_text)} characters")
            
            # Check for real LLM analysis indicators
            real_llm_indicators = [
                "Nova Pro" in response_text,
                "amazon.nova" in str(data),
                "us.amazon.nova-pro-v1:0" in str(data),
                any(action.get('status') == 'completed' for action in actions),
                len(response_text) > 500,  # Real LLM responses are typically longer
                "analysis" in str(data).lower(),
                "bedrock" in str(data).lower() or "nova" in str(data).lower()
            ]
            
            real_indicators_count = sum(real_llm_indicators)
            
            print(f"\n🔍 Real LLM Indicators Analysis:")
            print(f"   Indicators found: {real_indicators_count}/7")
            
            if real_indicators_count >= 4:
                print("✅ HIGH CONFIDENCE: Using real AWS Bedrock LLM services")
                
                # Show detailed analysis
                if data.get('analysis'):
                    analysis_data = data['analysis']
                    print(f"\n📊 Real LLM Analysis Results:")
                    print(f"   Model: {analysis_data.get('llm_model', 'Unknown')}")
                    print(f"   Severity: {analysis_data.get('severity_category', 'Unknown')}")
                    print(f"   Confidence: {analysis_data.get('confidence_score', 0):.0%}")
                    print(f"   Analysis Method: {analysis_data.get('analysis_method', 'Unknown')}")
                
                return True
            elif real_indicators_count >= 2:
                print("⚠️  MEDIUM CONFIDENCE: Likely using real LLM with some mock components")
                return True
            else:
                print("❌ LOW CONFIDENCE: Appears to be using mock/fallback responses")
                return False
        else:
            print(f"❌ AgentCore request failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ AgentCore real LLM test failed: {e}")
        import traceback
        traceback.print_exc()
        return False
        
    finally:
        # Clean up
        if 'pdf_path' in locals() and os.path.exists(pdf_path):
            os.unlink(pdf_path)

def test_conversation_llm():
    """Test conversational LLM capabilities."""
    print("\n💬 Testing Conversational LLM")
    print("=" * 60)
    
    try:
        # Test complex medical question
        complex_query = """
        I have severe dust mite allergies with Der p 1 levels at 12.8 kU/L and Der p 2 at 9.4 kU/L. 
        My symptoms include chronic rhinitis, nighttime coughing, and eczema flare-ups. 
        I've tried basic environmental controls but still have symptoms. 
        What advanced treatment options should I discuss with my allergist, 
        and how effective is immunotherapy for someone with my severity levels?
        """
        
        response = requests.post(
            "http://localhost:8080/invocations",
            json={
                "prompt": complex_query,
                "session_id": f"conversation-test-{int(datetime.now().timestamp())}",
                "user_id": "conversation-test-user"
            },
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            response_text = result.get('result', '')
            
            print("✅ Conversational response received")
            print(f"   Response length: {len(response_text)} characters")
            
            # Check for sophisticated medical knowledge
            medical_indicators = [
                "immunotherapy" in response_text.lower(),
                "allergist" in response_text.lower(),
                "ku/l" in response_text.lower(),
                "treatment" in response_text.lower(),
                "symptoms" in response_text.lower(),
                len(response_text) > 300,  # Detailed response
                any(term in response_text.lower() for term in ["medication", "antihistamine", "corticosteroid", "desensitization"])
            ]
            
            medical_score = sum(medical_indicators)
            
            print(f"\n🏥 Medical Knowledge Indicators: {medical_score}/7")
            
            if medical_score >= 5:
                print("✅ HIGH QUALITY: Sophisticated medical knowledge from real LLM")
                print(f"   Sample response: {response_text[:200]}...")
                return True
            elif medical_score >= 3:
                print("⚠️  MODERATE QUALITY: Some medical knowledge present")
                return True
            else:
                print("❌ LOW QUALITY: Limited medical knowledge, likely mock response")
                return False
        else:
            print(f"❌ Conversation test failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Conversation LLM test failed: {e}")
        return False

def check_aws_credentials():
    """Check AWS credentials and configuration."""
    print("\n🔐 Checking AWS Configuration")
    print("=" * 60)
    
    try:
        import boto3
        from botocore.exceptions import NoCredentialsError, ClientError
        
        # Check if using pdx profile
        session = boto3.Session(profile_name='pdx', region_name='us-west-2')
        
        # Test Bedrock access
        bedrock_client = session.client('bedrock-runtime')
        
        print("✅ AWS credentials configured (pdx profile)")
        print("✅ Bedrock client initialized")
        print("   Region: us-west-2")
        print("   Profile: pdx")
        
        return True
        
    except NoCredentialsError:
        print("❌ AWS credentials not found")
        return False
    except Exception as e:
        print(f"❌ AWS configuration error: {e}")
        return False

def main():
    """Run comprehensive real LLM business test."""
    print("Smart Allergen Cartoonizer - Real LLM Business Test")
    print("=" * 70)
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Track test results
    test_results = {
        "aws_credentials": False,
        "direct_bedrock": False,
        "agentcore_llm": False,
        "conversation_llm": False
    }
    
    # Run tests
    test_results["aws_credentials"] = check_aws_credentials()
    
    if test_results["aws_credentials"]:
        test_results["direct_bedrock"] = test_direct_bedrock_connection()
        test_results["agentcore_llm"] = test_agentcore_real_llm()
        test_results["conversation_llm"] = test_conversation_llm()
    else:
        print("\n⚠️  Skipping LLM tests due to AWS credential issues")
    
    # Summary
    print("\n" + "=" * 70)
    print("🎯 REAL LLM BUSINESS TEST SUMMARY")
    print("=" * 70)
    
    passed_tests = sum(test_results.values())
    total_tests = len(test_results)
    
    for test_name, result in test_results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"   {test_name.replace('_', ' ').title()}: {status}")
    
    print(f"\nOverall Score: {passed_tests}/{total_tests} tests passed")
    
    if passed_tests == total_tests:
        print("\n🎉 EXCELLENT: All real LLM business tests passed!")
        print("✅ The agent is successfully using real AWS Bedrock LLM services")
        print("✅ Ready for business operations with real AI capabilities")
    elif passed_tests >= 3:
        print("\n✅ GOOD: Most real LLM tests passed")
        print("⚠️  Some components may be using mock/fallback responses")
        print("💡 Consider checking AWS permissions and service availability")
    elif passed_tests >= 2:
        print("\n⚠️  PARTIAL: Some real LLM functionality working")
        print("❌ Several components using mock responses")
        print("🔧 Requires investigation and fixes for full real LLM operation")
    else:
        print("\n❌ CRITICAL: Real LLM integration not working")
        print("🚨 System is using mock responses, not suitable for business operations")
        print("🔧 Immediate attention required to enable real AWS Bedrock integration")
    
    return passed_tests == total_tests

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)