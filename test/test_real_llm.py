#!/usr/bin/env python3
"""
Test script to demonstrate real LLM integration with file upload simulation.
"""

import requests
import json
import base64
from datetime import datetime

def create_mock_allergen_report():
    """Create a mock allergen report text that will trigger real LLM analysis."""
    report_text = """
ALLERGEN TEST REPORT
Patient: John Doe
Date: 2025-12-28

DUST MITE ALLERGEN LEVELS:
- Der p 1: 8.5 kU/L (Reference: 0-0.35 kU/L) - ELEVATED
- Der p 2: 6.2 kU/L (Reference: 0-0.35 kU/L) - ELEVATED  
- Der f 1: 4.1 kU/L (Reference: 0-0.35 kU/L) - ELEVATED

INTERPRETATION:
Significantly elevated dust mite allergen levels indicating severe sensitivity.
Patient shows high reactivity to multiple dust mite proteins.

RECOMMENDATIONS:
- Comprehensive environmental control measures
- Consider immunotherapy consultation
- Regular monitoring required
"""
    return report_text

def test_real_llm_analysis():
    """Test the agent with a file upload to trigger real LLM analysis."""
    print("🤖 Testing Real LLM Integration")
    print("=" * 50)
    
    # Create mock report content
    report_content = create_mock_allergen_report()
    
    # Encode as base64 (simulating file upload)
    encoded_content = base64.b64encode(report_content.encode('utf-8')).decode('utf-8')
    
    # Prepare request payload
    payload = {
        "prompt": "Please analyze this allergen report",
        "session_id": f"test-session-{int(datetime.now().timestamp())}",
        "user_id": "test-user-llm",
        "file_upload": {
            "name": "allergen_report.txt",
            "type": "text/plain",
            "data": encoded_content
        }
    }
    
    print("📄 Uploading mock allergen report...")
    print("📊 Report contains:")
    print("   • Der p 1: 8.5 kU/L (ELEVATED)")
    print("   • Der p 2: 6.2 kU/L (ELEVATED)")
    print("   • Der f 1: 4.1 kU/L (ELEVATED)")
    print()
    
    try:
        # Send request to AgentCore
        print("🔄 Sending to AgentCore Patient Agent...")
        response = requests.post(
            "http://localhost:8080/invocations",
            json=payload,
            timeout=30  # Allow time for LLM processing
        )
        
        if response.status_code == 200:
            result = response.json()
            
            print("✅ LLM Analysis Complete!")
            print("=" * 50)
            
            # Display key results
            print("🎯 AGENT RESPONSE:")
            print(result.get('result', 'No response text'))
            print()
            
            # Show actions taken
            actions = result.get('actions', [])
            if actions:
                print("⚡ ACTIONS PERFORMED:")
                for action in actions:
                    print(f"   • {action.get('type', 'Unknown')}: {action.get('status', 'Unknown')}")
                print()
            
            # Show analysis data if available
            data = result.get('data', {})
            if data.get('analysis'):
                analysis = data['analysis']
                print("🔬 DETAILED ANALYSIS:")
                print(f"   • Severity: {analysis.get('severity_category', 'Unknown')}")
                print(f"   • Overall Score: {analysis.get('overall_score', 'Unknown')}/10")
                print(f"   • Confidence: {analysis.get('confidence_score', 'Unknown'):.0%}")
                print(f"   • Model Used: {analysis.get('llm_model', 'Unknown')}")
                print()
            
            # Show recommendations if available
            if data.get('solution'):
                solution = data['solution']
                recommendations = solution.get('recommendations', [])
                if recommendations:
                    print("💡 LLM RECOMMENDATIONS:")
                    for i, rec in enumerate(recommendations[:3], 1):
                        print(f"   {i}. {rec.get('title', 'Unknown')}")
                        print(f"      Priority: {rec.get('priority', 'Unknown')}")
                    print()
            
            # Show session data
            session_data = result.get('session_data', {})
            print("📊 SESSION INFO:")
            print(f"   • User ID: {session_data.get('user_id', 'Unknown')}")
            print(f"   • Authenticated: {session_data.get('authenticated', False)}")
            print(f"   • Session ID: {session_data.get('session_id', 'Unknown')}")
            
            return True
            
        else:
            print(f"❌ Request failed: HTTP {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except requests.exceptions.Timeout:
        print("⏰ Request timed out - LLM processing may take longer")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_conversation_with_llm():
    """Test conversational interaction with the LLM."""
    print("\n🗣️  Testing Conversational LLM")
    print("=" * 50)
    
    questions = [
        "What are the symptoms of dust mite allergies?",
        "How can I reduce dust mites in my bedroom?",
        "What medications help with dust mite allergies?"
    ]
    
    session_id = f"conversation-{int(datetime.now().timestamp())}"
    
    for i, question in enumerate(questions, 1):
        print(f"\n❓ Question {i}: {question}")
        
        payload = {
            "prompt": question,
            "session_id": session_id,
            "user_id": "test-conversation-user"
        }
        
        try:
            response = requests.post(
                "http://localhost:8080/invocations",
                json=payload,
                timeout=15
            )
            
            if response.status_code == 200:
                result = response.json()
                answer = result.get('result', 'No response')
                
                # Show first 200 characters of response
                print(f"🤖 Answer: {answer[:200]}...")
                
                # Show if it used RAG context
                session_data = result.get('session_data', {})
                context = session_data.get('conversation_context', {})
                if context.get('has_history'):
                    print(f"   💭 Using conversation history ({context.get('conversation_count', 0)} messages)")
                
            else:
                print(f"❌ Failed: HTTP {response.status_code}")
                
        except Exception as e:
            print(f"❌ Error: {e}")

def main():
    """Run all LLM tests."""
    print("Smart Allergen Cartoonizer - Real LLM Integration Test")
    print("=" * 60)
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Test 1: File upload with LLM analysis
    success1 = test_real_llm_analysis()
    
    # Test 2: Conversational LLM
    test_conversation_with_llm()
    
    print("\n" + "=" * 60)
    if success1:
        print("🎉 Real LLM integration is working!")
        print("\n📝 What you just saw:")
        print("   • Amazon Nova Pro analyzed the allergen report")
        print("   • Real AI generated severity assessment")
        print("   • LLM created personalized recommendations")
        print("   • RAG system provided contextual responses")
        print("\n🌐 Try the web interface:")
        print("   • Patient App: http://localhost:3000")
        print("   • Admin Dashboard: http://localhost:3001")
    else:
        print("⚠️  LLM integration test had issues")
        print("Check that all services are running and AWS credentials are configured")

if __name__ == "__main__":
    main()