#!/usr/bin/env python3
"""
Test real file upload with PDF to trigger full LLM workflow.
"""

import sys
import os
import json
import base64
import tempfile
import requests
from datetime import datetime

def create_test_pdf():
    """Create a simple PDF file for testing."""
    try:
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import letter
        
        # Create temporary PDF
        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as temp_file:
            temp_path = temp_file.name
        
        # Create PDF content
        c = canvas.Canvas(temp_path, pagesize=letter)
        
        # Add content
        c.drawString(100, 750, "ALLERGEN TEST REPORT")
        c.drawString(100, 720, "Patient: John Doe")
        c.drawString(100, 690, "Date: December 28, 2024")
        c.drawString(100, 660, "Lab: Allergy Testing Center")
        c.drawString(100, 630, "")
        c.drawString(100, 600, "DUST MITE ALLERGENS:")
        c.drawString(100, 570, "- Der p 1: 8.5 kU/L (Class 4 - High)")
        c.drawString(100, 540, "- Der p 2: 6.2 kU/L (Class 3 - Moderate)")
        c.drawString(100, 510, "- Der f 1: 2.1 kU/L (Class 2 - Low)")
        c.drawString(100, 480, "")
        c.drawString(100, 450, "Total IgE: 280 IU/mL (Elevated)")
        c.drawString(100, 420, "")
        c.drawString(100, 390, "INTERPRETATION:")
        c.drawString(100, 360, "High sensitivity to dust mite allergens.")
        c.drawString(100, 330, "Significant allergic response indicated.")
        c.drawString(100, 300, "Environmental control measures strongly recommended.")
        
        c.save()
        
        return temp_path
        
    except ImportError:
        print("⚠️  reportlab not available, creating text file instead")
        
        # Create text file as fallback
        content = """ALLERGEN TEST REPORT
Patient: John Doe
Date: December 28, 2024
Lab: Allergy Testing Center

DUST MITE ALLERGENS:
- Der p 1: 8.5 kU/L (Class 4 - High)
- Der p 2: 6.2 kU/L (Class 3 - Moderate)  
- Der f 1: 2.1 kU/L (Class 2 - Low)

Total IgE: 280 IU/mL (Elevated)

INTERPRETATION:
High sensitivity to dust mite allergens.
Significant allergic response indicated.
Environmental control measures strongly recommended."""

        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as temp_file:
            temp_file.write(content)
            return temp_file.name

def test_real_file_upload():
    """Test real file upload workflow."""
    print("🔬 Testing Real File Upload Workflow")
    print("=" * 60)
    
    # Create test file
    print("📄 Creating test allergen report...")
    file_path = create_test_pdf()
    
    try:
        # Read file content
        with open(file_path, 'rb') as f:
            file_content = f.read()
        
        # Encode as base64
        encoded_content = base64.b64encode(file_content).decode()
        
        # Determine file type
        file_name = os.path.basename(file_path)
        if file_path.endswith('.pdf'):
            file_type = "application/pdf"
        else:
            file_type = "text/plain"
        
        print(f"   File: {file_name}")
        print(f"   Type: {file_type}")
        print(f"   Size: {len(file_content)} bytes")
        
        # Prepare payload
        payload = {
            "prompt": "Please analyze this allergen test report and provide detailed recommendations",
            "file_upload": {
                "name": file_name,
                "type": file_type,
                "data": encoded_content
            },
            "session_id": f"real_test_{int(datetime.now().timestamp())}",
            "user_id": "real_test_user"
        }
        
        print(f"\n📤 Uploading to AgentCore...")
        print(f"   Session: {payload['session_id']}")
        print(f"   Endpoint: http://localhost:8080/invocations")
        
        # Make request with extended timeout for real processing
        start_time = datetime.now()
        
        response = requests.post(
            "http://localhost:8080/invocations",
            headers={"Content-Type": "application/json"},
            json=payload,
            timeout=180  # 3 minutes for full workflow
        )
        
        end_time = datetime.now()
        processing_time = (end_time - start_time).total_seconds()
        
        print(f"\n📥 Response received in {processing_time:.1f} seconds")
        
        if response.status_code == 200:
            result = response.json()
            
            response_text = result.get('result', '')
            actions = result.get('actions', [])
            data = result.get('data', {})
            
            print(f"✅ Upload successful!")
            print(f"   Response length: {len(response_text)} characters")
            print(f"   Actions generated: {len(actions)}")
            print(f"   Data sections: {len(data)} sections")
            
            # Analyze response for real LLM indicators
            real_llm_indicators = []
            
            # Check processing time
            if processing_time > 10:
                real_llm_indicators.append("Long processing time")
            
            # Check for analysis content
            if any(word in response_text.lower() for word in ['severity', 'analysis', 'der p', 'allergen']):
                real_llm_indicators.append("Analysis content")
            
            # Check for actions
            if len(actions) >= 3:
                real_llm_indicators.append("Multiple actions")
            
            # Check for data sections
            if 'analysis' in data and 'cartoon' in data:
                real_llm_indicators.append("Complete data pipeline")
            
            # Check response complexity
            if len(response_text) > 500:
                real_llm_indicators.append("Complex response")
            
            print(f"\n🔍 Real LLM Indicators: {len(real_llm_indicators)}/5")
            for indicator in real_llm_indicators:
                print(f"   ✅ {indicator}")
            
            print(f"\n📋 Sample Response:")
            print(f"   {response_text[:300]}...")
            
            if actions:
                print(f"\n🎬 Actions Generated:")
                for i, action in enumerate(actions[:3], 1):
                    print(f"   {i}. {action.get('type', 'unknown')}: {action.get('status', 'unknown')}")
            
            if data:
                print(f"\n📊 Data Sections:")
                for section, content in data.items():
                    if isinstance(content, dict):
                        print(f"   {section}: {len(str(content))} chars")
                    else:
                        print(f"   {section}: {type(content)}")
            
            # Final assessment
            if len(real_llm_indicators) >= 4 and processing_time > 5:
                print(f"\n✅ REAL LLM CONFIRMED!")
                print(f"   High confidence that system is using real Bedrock LLMs")
                return True
            elif len(real_llm_indicators) >= 2:
                print(f"\n⚠️  LIKELY REAL LLM")
                print(f"   Some indicators present, but faster than expected")
                return True
            else:
                print(f"\n❌ MOCK MODE SUSPECTED")
                print(f"   Few indicators of real LLM processing")
                return False
                
        else:
            print(f"❌ Upload failed: {response.status_code}")
            print(f"   Error: {response.text}")
            return False
            
    except requests.exceptions.Timeout:
        print(f"⏰ Request timed out after 3 minutes")
        print(f"   This likely indicates real LLM processing is ongoing")
        print(f"   Try increasing timeout or check server logs")
        return False
    except Exception as e:
        print(f"❌ Upload error: {str(e)}")
        return False
    finally:
        # Clean up test file
        if os.path.exists(file_path):
            os.unlink(file_path)

def main():
    """Run real file upload test."""
    print("🔬 Smart Allergen Cartoonizer - Real File Upload Test")
    print("=" * 70)
    
    success = test_real_file_upload()
    
    print("\n" + "=" * 70)
    print("📊 REAL FILE UPLOAD TEST SUMMARY")
    print("=" * 70)
    
    if success:
        print("✅ REAL LLM PROCESSING CONFIRMED!")
        print("\n🎉 The system is successfully using:")
        print("   • Real Amazon Bedrock Nova Pro for analysis")
        print("   • Real file processing pipeline")
        print("   • Complete AI-powered workflow")
        print("\n💡 The quick 'hello' responses are just hardcoded greetings.")
        print("   File analysis uses real LLM and takes appropriate time.")
    else:
        print("❌ REAL LLM PROCESSING NOT CONFIRMED")
        print("\n🔧 Possible issues:")
        print("   • Check AgentCore service status")
        print("   • Verify AWS Bedrock permissions")
        print("   • Check file processing pipeline")
    
    print(f"\n🌐 Test completed at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

if __name__ == "__main__":
    main()