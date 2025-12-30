"""
Smart Allergen Cartoonizer Patient Agent - Enhanced Production Version

Enhanced AgentCore entry point with core Smart Allergen Cartoonizer functionality.
"""

import os
import sys
import json
import logging
import base64
import tempfile
from typing import Dict, Any, Optional, List
from datetime import datetime

# Load environment variables
from dotenv import load_dotenv

# Configure logging first
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load appropriate environment file based on runtime
if os.path.exists('.env.aws'):
    load_dotenv('.env.aws')
    logger.info("Loaded .env.aws configuration")
elif os.path.exists('.env.local'):
    # Only load .env.local if not in AgentCore runtime
    agentcore_runtime = (
        os.environ.get('AWS_EXECUTION_ENV') or 
        os.environ.get('LAMBDA_RUNTIME_DIR') or
        os.environ.get('BEDROCK_AGENTCORE_RUNTIME') or
        'agentcore' in os.environ.get('AWS_LAMBDA_FUNCTION_NAME', '').lower()
    )
    
    if not agentcore_runtime:
        load_dotenv('.env.local')
        logger.info("Loaded .env.local configuration")
    else:
        logger.info("Skipped .env.local in AgentCore runtime to avoid profile conflicts")
else:
    logger.info("No environment file found, using system environment variables")

from bedrock_agentcore import BedrockAgentCoreApp
import boto3
import pandas as pd

# Add shared modules to path
project_root = '/app'
sys.path.insert(0, project_root)

# Initialize AgentCore app
app = BedrockAgentCoreApp()

class EnhancedPatientAgent:
    """Enhanced patient agent with core Smart Allergen Cartoonizer functionality."""
    
    def __init__(self):
        self.conversation_memory = {}
        
        # Initialize AWS clients
        self.aws_region = os.environ.get('AWS_REGION', 'us-west-2')
        self.s3_bucket = os.environ.get('S3_BUCKET_NAME', 'smart-allergen-cartoonizer-dev-files')
        
        try:
            # Initialize AWS services - use IAM roles in AgentCore runtime
            # Remove any profile-based configuration for AgentCore compatibility
            session_kwargs = {
                'region_name': self.aws_region
            }
            
            # In AgentCore runtime, explicitly avoid using profiles
            # The runtime will automatically use the IAM role credentials
            agentcore_runtime = (
                os.environ.get('AWS_EXECUTION_ENV') or 
                os.environ.get('LAMBDA_RUNTIME_DIR') or
                os.environ.get('BEDROCK_AGENTCORE_RUNTIME') or
                'agentcore' in os.environ.get('AWS_LAMBDA_FUNCTION_NAME', '').lower()
            )
            
            if agentcore_runtime:
                # Running in AWS runtime environment (Lambda/AgentCore)
                # Use default credential chain (IAM roles)
                session = boto3.Session(**session_kwargs)
                logger.info("Using IAM role credentials for AgentCore runtime")
            else:
                # Local development - can use profiles if available
                aws_profile = os.environ.get('AWS_PROFILE')
                if aws_profile:
                    session_kwargs['profile_name'] = aws_profile
                    logger.info(f"Using AWS profile: {aws_profile}")
                session = boto3.Session(**session_kwargs)
            
            self.bedrock_client = session.client('bedrock-runtime')
            self.s3_client = session.client('s3')
            self.textract_client = session.client('textract')
            logger.info(f"AWS services initialized successfully in region {self.aws_region}")
        except Exception as e:
            logger.error(f"AWS services initialization failed: {e}")
            logger.error(f"AWS_REGION: {self.aws_region}")
            logger.error(f"AWS_PROFILE: {os.environ.get('AWS_PROFILE', 'Not set')}")
            logger.error(f"AWS_EXECUTION_ENV: {os.environ.get('AWS_EXECUTION_ENV', 'Not set')}")
            logger.error(f"LAMBDA_RUNTIME_DIR: {os.environ.get('LAMBDA_RUNTIME_DIR', 'Not set')}")
            self.bedrock_client = None
            self.s3_client = None
            self.textract_client = None
        
        logger.info("Enhanced Patient Agent initialized")
    
    def process_request(self, payload: Dict[str, Any], context: Any) -> Dict[str, Any]:
        """
        Process patient requests with enhanced functionality.
        
        Args:
            payload: Request payload
            context: AgentCore context
            
        Returns:
            Response dictionary
        """
        try:
            user_message = payload.get("prompt", "")
            session_id = payload.get("session_id", "default")
            file_upload = payload.get("file_upload")
            
            logger.info(f"Processing request: {user_message[:100]}...")
            
            # Handle file upload if present
            if file_upload:
                return self._handle_file_upload(file_upload, user_message, session_id)
            
            # Handle different types of queries (order matters - most specific first)
            if any(keyword in user_message.lower() for keyword in ["emergency planning", "emergency", "epinephrine", "action plan", "accidental exposure", "prepared"]) or ("severe" in user_message.lower() and any(word in user_message.lower() for word in ["allergy", "reaction"])):
                return self._handle_emergency_planning(user_message, session_id)
            elif any(keyword in user_message.lower() for keyword in ["cartoon", "visualization", "picture"]):
                return self._handle_cartoon_request(user_message, session_id)
            elif any(keyword in user_message.lower() for keyword in ["treatment", "recommendation", "help"]):
                return self._handle_treatment_query(user_message, session_id)
            elif any(keyword in user_message.lower() for keyword in ["allergy", "allergen", "report", "test"]):
                return self._handle_allergy_query(user_message, session_id)
            else:
                return self._handle_general_conversation(user_message, session_id)
            
        except Exception as e:
            logger.error(f"Error processing request: {str(e)}")
            return {
                "result": "I apologize, but I encountered an error processing your request. Please try again.",
                "status": "error",
                "error": str(e),
                "agent": "smart-allergen-cartoonizer"
            }
    
    def _handle_file_upload(self, file_upload: Dict[str, Any], user_message: str, session_id: str) -> Dict[str, Any]:
        """Handle file upload and analysis."""
        try:
            # Handle both frontend format (data/name/type) and backend format (content/filename/content_type)
            file_content = file_upload.get("data") or file_upload.get("content", "")
            file_name = file_upload.get("name") or file_upload.get("filename", "uploaded_file")
            file_type = file_upload.get("type") or file_upload.get("content_type", "")
            
            logger.info(f"Processing file upload: {file_name} ({file_type})")
            
            # Decode base64 content
            if file_content.startswith("data:"):
                # Remove data URL prefix
                file_content = file_content.split(",", 1)[1]
            
            file_data = base64.b64decode(file_content)
            
            # Upload to S3 if available
            s3_key = None
            if self.s3_client:
                try:
                    s3_key = f"uploads/{session_id}/{file_name}"
                    self.s3_client.put_object(
                        Bucket=self.s3_bucket,
                        Key=s3_key,
                        Body=file_data,
                        ContentType=file_type
                    )
                    logger.info(f"File uploaded to S3: {s3_key}")
                except Exception as e:
                    logger.warning(f"S3 upload failed: {e}")
            
            # Extract text using Textract if available
            extracted_text = ""
            if self.textract_client and file_type in ["application/pdf", "image/jpeg", "image/png"]:
                try:
                    response = self.textract_client.detect_document_text(
                        Document={'Bytes': file_data}
                    )
                    
                    text_blocks = []
                    for block in response.get('Blocks', []):
                        if block['BlockType'] == 'LINE':
                            text_blocks.append(block['Text'])
                    
                    extracted_text = '\n'.join(text_blocks)
                    logger.info(f"Extracted {len(extracted_text)} characters from document")
                    
                except Exception as e:
                    logger.warning(f"Textract extraction failed: {e}")
                    extracted_text = "Unable to extract text from document"
            elif file_type.startswith("text/") or file_type == "text/plain":
                # Handle text files directly
                try:
                    extracted_text = file_data.decode('utf-8')
                    logger.info(f"Extracted {len(extracted_text)} characters from text file")
                except Exception as e:
                    logger.warning(f"Text file decoding failed: {e}")
                    try:
                        # Try with different encoding
                        extracted_text = file_data.decode('latin-1')
                        logger.info(f"Extracted {len(extracted_text)} characters from text file (latin-1)")
                    except Exception as e2:
                        logger.error(f"Failed to decode text file: {e2}")
                        extracted_text = "Unable to decode text file"
            
            # Analyze the content
            analysis_result = self._analyze_allergy_content(extracted_text or "File uploaded successfully")
            
            return {
                "result": f"I've successfully processed your {file_type} file '{file_name}'. {analysis_result}",
                "status": "success",
                "agent": "smart-allergen-cartoonizer",
                "session_id": session_id,
                "timestamp": datetime.now().isoformat(),
                "file_info": {
                    "filename": file_name,
                    "type": file_type,
                    "s3_key": s3_key,
                    "text_extracted": len(extracted_text) > 0
                },
                "analysis": analysis_result,
                "next_steps": [
                    "I can create a personalized cartoon visualization of your allergies",
                    "I can provide treatment recommendations based on your results",
                    "I can explain any specific allergens you'd like to know more about"
                ]
            }
            
        except Exception as e:
            logger.error(f"File upload processing failed: {e}")
            return {
                "result": "I encountered an error processing your file. Please ensure it's a valid PDF, JPG, or PNG file and try again.",
                "status": "error",
                "error": str(e),
                "agent": "smart-allergen-cartoonizer"
            }
    
    def _analyze_allergy_content(self, content: str) -> str:
        """Analyze allergy content using AI if available."""
        if not self.bedrock_client or not content.strip():
            return "Basic analysis: Please provide more details about your allergy test results for a comprehensive analysis."
        
        try:
            # Use Amazon Bedrock for analysis
            prompt = f"""
            As an allergy specialist AI, analyze this allergy test content and provide insights:
            
            Content: {content[:2000]}  # Limit content length
            
            Please provide:
            1. Key allergens identified
            2. Severity assessment
            3. Brief recommendations
            
            Keep the response concise and patient-friendly.
            """
            
            response = self.bedrock_client.invoke_model(
                modelId='us.amazon.nova-pro-v1:0',
                body=json.dumps({
                    "messages": [{"role": "user", "content": [{"text": prompt}]}],
                    "inferenceConfig": {
                        "maxTokens": 500,
                        "temperature": 0.3
                    }
                })
            )
            
            result = json.loads(response['body'].read())
            analysis = result.get('output', {}).get('message', {}).get('content', [])
            
            # Extract text from the response
            if analysis and isinstance(analysis, list) and len(analysis) > 0:
                analysis_text = analysis[0].get('text', 'Analysis completed')
            else:
                analysis_text = 'Analysis completed'
            
            logger.info("AI analysis completed successfully")
            return analysis_text
            
        except Exception as e:
            logger.warning(f"AI analysis failed: {e}")
            return "I've received your allergy information. While I couldn't perform AI analysis at this moment, I can still help you understand your results and provide general guidance."
    
    def _handle_allergy_query(self, user_message: str, session_id: str) -> Dict[str, Any]:
        """Handle allergy-related queries."""
        response_text = """I'm the Smart Allergen Cartoonizer, your AI assistant for allergy management! 

I can help you with:
🔬 **Allergy Report Analysis** - Upload your test results for detailed insights
🎨 **Cartoon Visualizations** - Create fun, personalized allergy profiles  
💊 **Treatment Recommendations** - Get personalized advice based on your allergies
📊 **Severity Assessment** - Understand the severity of your allergic reactions

To get started, you can:
- Upload your allergy test report (PDF, JPG, or PNG)
- Tell me about specific symptoms you're experiencing
- Ask about particular allergens you're concerned about

What would you like to explore first?"""

        return {
            "result": response_text,
            "status": "success",
            "agent": "smart-allergen-cartoonizer",
            "session_id": session_id,
            "timestamp": datetime.now().isoformat(),
            "capabilities": [
                "Allergy report analysis",
                "Personalized cartoon generation", 
                "Treatment recommendations",
                "Severity assessment",
                "Symptom tracking",
                "Educational content"
            ]
        }
    
    def _handle_cartoon_request(self, user_message: str, session_id: str) -> Dict[str, Any]:
        """Handle cartoon generation requests."""
        return {
            "result": """🎨 **Cartoon Visualization Ready!**

I can create personalized cartoon representations of your allergy profile! These fun visualizations help make allergy information more engaging and easier to understand.

**Cartoon Features:**
- 😊 Severity-based expressions (happy for low, concerned for high)
- 🎨 Color-coded allergen categories
- 📊 Visual severity indicators
- 🏷️ Personalized allergen labels

To create your cartoon:
1. Upload your allergy test results, or
2. Tell me about your known allergies and their severity

Would you like me to create a cartoon based on your allergy profile?""",
            "status": "success",
            "agent": "smart-allergen-cartoonizer",
            "session_id": session_id,
            "timestamp": datetime.now().isoformat(),
            "cartoon_options": [
                "Severity-based emoji representations",
                "Color-coded allergy categories",
                "Personalized allergy profiles",
                "Educational cartoon explanations"
            ]
        }
    
    def _handle_emergency_planning(self, user_message: str, session_id: str) -> Dict[str, Any]:
        """Handle emergency planning and severe allergy management."""
        return {
            "result": """🚨 **Emergency Planning for Severe Allergies**

For severe allergies (especially Class 4 reactions like peanuts), proper emergency planning is critical:

**Essential Emergency Supplies:**
- 💉 **Epinephrine Auto-Injector** (EpiPen/Auvi-Q) - Always carry 2 devices
- 📱 **Medical Alert ID** - Bracelet or phone app with allergy info
- 📋 **Written Action Plan** - Clear steps for emergency response

**Emergency Action Plan Steps:**
1. **Recognize Symptoms**: Difficulty breathing, swelling, hives, vomiting
2. **Use Epinephrine Immediately** - Don't hesitate, inject into thigh
3. **Call 911** - Even if symptoms improve, seek immediate medical care
4. **Second Dose** - Use second epinephrine if symptoms persist after 5-10 minutes
5. **Hospital Follow-up** - Biphasic reactions can occur hours later

**Daily Preparedness:**
- Always carry epinephrine (home, work, car, travel)
- Inform family, friends, and coworkers about your allergies
- Check expiration dates regularly
- Practice using trainer devices
- Wear medical alert identification

**Important:** This is emergency guidance only. Work with your allergist to create a personalized emergency action plan specific to your allergies and medical history.

Would you like help creating a personalized emergency action plan checklist?""",
            "status": "success",
            "agent": "smart-allergen-cartoonizer",
            "session_id": session_id,
            "timestamp": datetime.now().isoformat(),
            "emergency_essentials": [
                "Epinephrine auto-injectors (carry 2)",
                "Written emergency action plan",
                "Medical alert identification",
                "Emergency contact information",
                "Allergist contact details"
            ],
            "action_plan_steps": [
                "Recognize severe reaction symptoms",
                "Use epinephrine immediately",
                "Call 911 for emergency medical care",
                "Use second epinephrine if needed",
                "Seek hospital follow-up care"
            ]
        }
    
    def _handle_treatment_query(self, user_message: str, session_id: str) -> Dict[str, Any]:
        """Handle treatment and recommendation queries."""
        return {
            "result": """💊 **Treatment & Recommendations**

I can provide personalized treatment recommendations based on your allergy profile:

**Available Guidance:**
- 🏠 **Environmental Controls** - Reduce allergen exposure at home
- 💊 **Medication Options** - Antihistamines, nasal sprays, and more
- 🍎 **Dietary Modifications** - Food allergy management strategies
- 🚨 **Emergency Planning** - Action plans for severe reactions
- 📅 **Lifestyle Adjustments** - Daily management tips

**Important Note:** My recommendations are for educational purposes. Always consult with your healthcare provider for medical decisions.

To get personalized recommendations:
- Upload your allergy test results
- Describe your current symptoms
- Tell me about your lifestyle and concerns

What specific aspect of allergy treatment interests you most?""",
            "status": "success",
            "agent": "smart-allergen-cartoonizer",
            "session_id": session_id,
            "timestamp": datetime.now().isoformat(),
            "treatment_categories": [
                "Environmental controls",
                "Medication guidance",
                "Dietary modifications", 
                "Emergency planning",
                "Lifestyle adjustments"
            ]
        }
    
    def _handle_general_conversation(self, user_message: str, session_id: str) -> Dict[str, Any]:
        """Handle general conversation."""
        return {
            "result": f"""Hello! I'm the Smart Allergen Cartoonizer, your AI companion for allergy management. 

You said: "{user_message}"

I specialize in helping people understand and manage their allergies through:
- 📋 Analyzing allergy test reports
- 🎨 Creating personalized cartoon visualizations  
- 💡 Providing treatment recommendations
- 📚 Educational content about allergens

How can I help you with your allergy concerns today? You can upload a test report, ask about specific allergens, or request a cartoon visualization of your allergy profile!""",
            "status": "success",
            "agent": "smart-allergen-cartoonizer",
            "session_id": session_id,
            "timestamp": datetime.now().isoformat()
        }

# Initialize enhanced agent
enhanced_agent = EnhancedPatientAgent()

@app.entrypoint
def invoke(payload: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    Main agent entry point for AgentCore.
    
    Args:
        payload: Request payload
        context: AgentCore context object
    
    Returns:
        Response dictionary
    """
    return enhanced_agent.process_request(payload, context)

def health_check() -> Dict[str, str]:
    """Health check endpoint."""
    return {
        "status": "healthy", 
        "service": "smart-allergen-cartoonizer-enhanced",
        "version": "2.0.0",
        "features": [
            "file_upload",
            "ai_analysis", 
            "cartoon_generation",
            "treatment_recommendations"
        ]
    }

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    logger.info(f"Starting AgentCore server on port {port}")
    try:
        app.run(host='0.0.0.0', port=port)
    except Exception as e:
        logger.error(f"Failed to start AgentCore server: {e}")
        raise