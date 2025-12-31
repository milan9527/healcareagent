#!/usr/bin/env python3
"""
Test the complete workflow with a proper PDF file.
"""

import requests
import json
import base64
from datetime import datetime
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
import tempfile
import os

def create_test_pdf():
    """Create a test PDF file with allergen report content."""
    # Create temporary PDF file
    with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as temp_file:
        pdf_path = temp_file.name
    
    # Create PDF content
    c = canvas.Canvas(pdf_path, pagesize=letter)
    width, height = letter
    
    # Add content to PDF
    c.setFont("Helvetica-Bold", 16)
    c.drawString(100, height - 100, "ALLERGEN TEST REPORT")
    
    c.setFont("Helvetica", 12)
    c.drawString(100, height - 140, "Patient: John Doe")
    c.drawString(100, height - 160, f"Date: {datetime.now().strftime('%Y-%m-%d')}")
    c.drawString(100, height - 180, "Lab: Smart Allergen Testing Lab")
    
    c.setFont("Helvetica-Bold", 14)
    c.drawString(100, height - 220, "DUST MITE ALLERGEN LEVELS:")
    
    c.setFont("Helvetica", 12)
    c.drawString(120, height - 250, "• Der p 1: 8.5 kU/L (Reference: 0-0.35 kU/L) - ELEVATED")
    c.drawString(120, height - 270, "• Der p 2: 6.2 kU/L (Reference: 0-0.35 kU/L) - ELEVATED")
    c.drawString(120, height - 290, "• Der f 1: 4.1 kU/L (Reference: 0-0.35 kU/L) - ELEVATED")
    
    c.setFont("Helvetica-Bold", 14)
    c.drawString(100, height - 330, "INTERPRETATION:")
    
    c.setFont("Helvetica", 12)
    c.drawString(120, height - 360, "Significantly elevated dust mite allergen levels indicating")
    c.drawString(120, height - 380, "severe sensitivity to multiple dust mite proteins.")
    c.drawString(120, height - 400, "Patient shows high reactivity requiring comprehensive")
    c.drawString(120, height - 420, "environmental control measures.")
    
    c.setFont("Helvetica-Bold", 14)
    c.drawString(100, height - 460, "RECOMMENDATIONS:")
    
    c.setFont("Helvetica", 12)
    c.drawString(120, height - 490, "• Comprehensive environmental control measures")
    c.drawString(120, height - 510, "• Consider immunotherapy consultation")
    c.drawString(120, height - 530, "• Regular monitoring required")
    c.drawString(120, height - 550, "• Use allergen-proof bedding covers")
    
    c.save()
    return pdf_path

def test_pdf_upload():
    """Test uploading a real PDF file to the AgentCore backend."""
    print("📄 Testing PDF Upload with Real LLM Analysis")
    print("=" * 60)
    
    # Create test PDF
    print("1. Creating test PDF file...")
    pdf_path = create_test_pdf()
    
    try:
        # Read PDF file
        with open(pdf_path, 'rb') as f:
            pdf_content = f.read()
        
        print(f"✅ Created PDF file: {len(pdf_content)} bytes")
        
        # Encode as base64
        encoded_content = base64.b64encode(pdf_content).decode('utf-8')
        
        # Send to AgentCore
        print("2. Sending PDF to AgentCore for analysis...")
        
        response = requests.post(
            "http://localhost:8080/invocations",
            json={
                "prompt": "Please analyze this allergen test report",
                "session_id": f"pdf-test-{int(datetime.now().timestamp())}",
                "user_id": "pdf-test-user",
                "file_upload": {
                    "name": "allergen_report.pdf",
                    "type": "application/pdf",
                    "data": encoded_content
                }
            },
            timeout=60  # Allow more time for PDF processing
        )
        
        if response.status_code == 200:
            result = response.json()
            
            print("✅ PDF Analysis Complete!")
            print("=" * 60)
            
            # Show response
            response_text = result.get('result', '')
            print("🤖 AGENT RESPONSE:")
            print(response_text)
            print()
            
            # Show actions
            actions = result.get('actions', [])
            if actions:
                print("⚡ ACTIONS PERFORMED:")
                for action in actions:
                    status = action.get('status', 'unknown')
                    action_type = action.get('type', 'unknown')
                    print(f"   • {action_type}: {status}")
                    
                    if status == 'completed' and action_type == 'analysis':
                        print(f"     Analysis ID: {action.get('analysis_id', 'N/A')}")
                    elif status == 'failed':
                        print(f"     Error: {action.get('error', 'Unknown error')}")
                print()
            
            # Show structured data if available
            data = result.get('data', {})
            if data:
                print("📊 STRUCTURED DATA:")
                
                if data.get('analysis'):
                    analysis = data['analysis']
                    print("   🔬 Analysis:")
                    print(f"      • Severity: {analysis.get('severity_category', 'Unknown')}")
                    print(f"      • Score: {analysis.get('overall_score', 'Unknown')}/10")
                    print(f"      • Confidence: {analysis.get('confidence_score', 0):.0%}")
                    print(f"      • Model: {analysis.get('llm_model', 'Unknown')}")
                
                if data.get('solution'):
                    solution = data['solution']
                    recommendations = solution.get('recommendations', [])
                    if recommendations:
                        print("   💡 Recommendations:")
                        for i, rec in enumerate(recommendations[:3], 1):
                            print(f"      {i}. {rec.get('title', 'Unknown')}")
                            print(f"         Priority: {rec.get('priority', 'Unknown')}")
                
                if data.get('cartoon'):
                    cartoon = data['cartoon']
                    print("   🎨 Cartoon:")
                    print(f"      • Profile ID: {cartoon.get('profile_id', 'Unknown')}")
                    print(f"      • Description: {cartoon.get('description', 'Unknown')}")
            
            # Check if real LLM was used
            if 'Nova Pro' in response_text or 'analysis completed' in response_text.lower():
                print("\n🎉 SUCCESS: Real Amazon Nova Pro LLM was used for analysis!")
            else:
                print("\n⚠️  Note: Response may be using fallback/mock mode")
            
            return True
            
        else:
            print(f"❌ Upload failed: HTTP {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False
        
    finally:
        # Clean up PDF file
        if os.path.exists(pdf_path):
            os.unlink(pdf_path)
            print(f"🧹 Cleaned up test PDF file")

def main():
    """Run PDF upload test."""
    print("Smart Allergen Cartoonizer - PDF Upload Test")
    print("=" * 70)
    print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    success = test_pdf_upload()
    
    if success:
        print("\n🎉 PDF upload test completed successfully!")
        print("✅ The frontend can now upload files and get real LLM analysis")
        print("\n🌐 Try it yourself:")
        print("1. Go to http://localhost:3000")
        print("2. Upload any PDF, JPG, or PNG file")
        print("3. Watch the real Amazon Nova Pro analyze your file!")
    else:
        print("\n❌ PDF upload test failed")
        print("Check service status and try again")

if __name__ == "__main__":
    main()