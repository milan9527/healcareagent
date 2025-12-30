"""
Smart Allergen Cartoonizer Patient Agent

Main AgentCore entry point for processing allergen test reports and generating
personalized cartoon visualizations for patients.
"""

import os
import sys
import json
import logging
import tempfile
import base64
from typing import Dict, Any, Optional, List
from datetime import datetime

# Load environment variables from .env.local file
from dotenv import load_dotenv
load_dotenv('.env.local')

from bedrock_agentcore import BedrockAgentCoreApp
from fastapi.middleware.cors import CORSMiddleware

# Add shared modules to path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
sys.path.insert(0, project_root)

# Import all processing services
from shared.auth import AgentCoreAuthMixin
from shared.database import DatabaseConnection, DataAccessLayer
from shared.storage import S3Service, FileValidator
from shared.processing import (
    TextExtractor, OCRService, AllergenAnalyzer, SeverityClassifier,
    CartoonGenerator, TemplateManager, DocumentVectorizer, RAGQuerySystem,
    SolutionRecommender, PersonalizationEngine
)
from shared.models import (
    UserProfile, AllergenReport, AllergenAnalysis, CartoonProfile,
    TreatmentSolution, SeverityLevel
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize AgentCore app
app = BedrockAgentCoreApp()

# Add CORS middleware to allow frontend connections
try:
    # Try to access the underlying FastAPI app and add CORS middleware
    if hasattr(app, 'app') and hasattr(app.app, 'add_middleware'):
        app.app.add_middleware(
            CORSMiddleware,
            allow_origins=[
                "http://localhost:3000",  # Patient app
                "http://localhost:3001",  # Admin dashboard
                "http://127.0.0.1:3000",
                "http://127.0.0.1:3001"
            ],
            allow_credentials=True,
            allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
            allow_headers=["*"],
        )
        logger.info("CORS middleware added to AgentCore app")
    elif hasattr(app, 'add_middleware'):
        app.add_middleware(
            CORSMiddleware,
            allow_origins=[
                "http://localhost:3000",  # Patient app
                "http://localhost:3001",  # Admin dashboard
                "http://127.0.0.1:3000",
                "http://127.0.0.1:3001"
            ],
            allow_credentials=True,
            allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
            allow_headers=["*"],
        )
        logger.info("CORS middleware added directly to AgentCore app")
    else:
        logger.warning("Could not add CORS middleware - app structure not recognized")
except Exception as e:
    logger.warning(f"Could not add CORS middleware: {str(e)}")
    # Continue without CORS - the YAML config might handle it


class PatientAgent(AgentCoreAuthMixin):
    """Patient agent with full processing pipeline integration."""
    
    def __init__(self):
        super().__init__()
        
        # Initialize simple memory storage (will be replaced with AgentCore Memory in runtime)
        self.conversation_memory = {}
        
        # Initialize database and data access
        self.db_connection = DatabaseConnection()
        self.data_access = DataAccessLayer(self.db_connection)
        
        # Initialize storage services
        self.s3_service = S3Service()
        self.file_validator = FileValidator()
        
        # Initialize processing services
        self.text_extractor = TextExtractor()
        self.ocr_service = OCRService()
        self.allergen_analyzer = AllergenAnalyzer()
        self.severity_classifier = SeverityClassifier()
        
        # Initialize cartoon generation
        self.cartoon_generator = CartoonGenerator()
        self.template_manager = TemplateManager()
        
        # Initialize RAG and solution services
        self.document_vectorizer = DocumentVectorizer(self.data_access, mock_mode=False)
        self.rag_system = RAGQuerySystem(self.data_access, self.document_vectorizer)
        self.solution_recommender = SolutionRecommender(self.rag_system, mock_mode=False)
        self.personalization_engine = PersonalizationEngine()
        
        logger.info("Patient agent initialized with all processing services and memory")
    
    def store_conversation_memory(self, session_id: str, user_id: str, user_message: str, 
                                 agent_response: str, context_data: Optional[Dict[str, Any]] = None) -> None:
        """Store conversation in memory for context persistence."""
        try:
            if not session_id:
                return
            
            memory_data = {
                "timestamp": datetime.utcnow().isoformat(),
                "user_id": user_id,
                "user_message": user_message,
                "agent_response": agent_response,
                "context": context_data or {}
            }
            
            # Store in simple memory (will be replaced with AgentCore Memory in runtime)
            if session_id not in self.conversation_memory:
                self.conversation_memory[session_id] = []
            
            self.conversation_memory[session_id].append(memory_data)
            
            # Keep only last 50 conversations per session to manage memory
            if len(self.conversation_memory[session_id]) > 50:
                self.conversation_memory[session_id] = self.conversation_memory[session_id][-50:]
            
            logger.info(f"Stored conversation memory for session {session_id}")
            
        except Exception as e:
            logger.error(f"Error storing conversation memory: {str(e)}")
    
    def retrieve_conversation_history(self, session_id: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Retrieve recent conversation history from memory."""
        try:
            if not session_id or session_id not in self.conversation_memory:
                return []
            
            # Get recent conversations
            history = self.conversation_memory[session_id][-limit:] if limit > 0 else self.conversation_memory[session_id]
            
            logger.info(f"Retrieved {len(history)} conversation memories for session {session_id}")
            return history
            
        except Exception as e:
            logger.error(f"Error retrieving conversation history: {str(e)}")
            return []
    
    def get_conversation_context(self, session_id: str, user_id: str) -> Dict[str, Any]:
        """Get conversation context for context-aware responses."""
        try:
            history = self.retrieve_conversation_history(session_id, limit=5)
            
            context = {
                "has_history": len(history) > 0,
                "conversation_count": len(history),
                "recent_topics": [],
                "user_preferences": {},
                "previous_uploads": []
            }
            
            # Analyze conversation history for context
            for memory in history:
                if "user_message" in memory:
                    message = memory["user_message"].lower()
                    
                    # Track topics
                    if "allergen" in message or "allergy" in message:
                        context["recent_topics"].append("allergies")
                    if "treatment" in message or "solution" in message:
                        context["recent_topics"].append("treatment")
                    if "cartoon" in message or "visualization" in message:
                        context["recent_topics"].append("visualization")
                
                # Track file uploads
                if memory.get("context", {}).get("file_upload"):
                    context["previous_uploads"].append({
                        "timestamp": memory.get("timestamp"),
                        "file_name": memory.get("context", {}).get("file_name")
                    })
            
            # Remove duplicates from topics
            context["recent_topics"] = list(set(context["recent_topics"]))
            
            return context
            
        except Exception as e:
            logger.error(f"Error getting conversation context: {str(e)}")
            return {"has_history": False, "conversation_count": 0, "recent_topics": [], "user_preferences": {}, "previous_uploads": []}
    
    def process_request(self, payload: Dict[str, Any], context: Any) -> Dict[str, Any]:
        """
        Process patient request with full workflow integration and memory persistence.
        
        Args:
            payload: Request payload
            context: AgentCore context
            
        Returns:
            Response dictionary
        """
        try:
            # Authenticate request (optional for patient interactions)
            user_info = self.authenticate_request(payload)
            
            # Extract request data
            user_message = payload.get("prompt", "")
            session_id = payload.get("session_id")
            user_id = payload.get("user_id") or (user_info.get('username') if user_info else None)
            file_upload = payload.get("file_upload")
            
            # Get conversation context from memory
            conversation_context = self.get_conversation_context(session_id, user_id)
            
            # Initialize response
            response = {
                "result": "",
                "actions": [],
                "session_data": {
                    "session_id": session_id,
                    "user_id": user_id,
                    "authenticated": user_info is not None,
                    "conversation_context": conversation_context
                }
            }
            
            # Add user info if authenticated
            if user_info:
                response["session_data"]["user_type"] = user_info.get('user_type')
                response["session_data"]["username"] = user_info.get('username')
            
            # Handle different types of interactions
            if file_upload:
                # Complete file processing workflow
                result = self._handle_file_upload(file_upload, user_id, user_info, response)
                
            elif "hello" in user_message.lower() or "hi" in user_message.lower():
                # Greeting workflow with context awareness
                result = self._handle_greeting(user_info, response, conversation_context)
                
            elif "help" in user_message.lower():
                # Help workflow
                result = self._handle_help_request(response)
                
            elif "status" in user_message.lower() or "report" in user_message.lower():
                # Status check workflow
                result = self._handle_status_request(user_id, response)
                
            elif "solution" in user_message.lower() or "treatment" in user_message.lower():
                # Treatment solutions workflow
                result = self._handle_solution_request(user_id, response)
                
            else:
                # General conversation with context-aware responses
                result = self._handle_general_conversation(user_message, user_id, response, conversation_context)
            
            # Store conversation in memory
            self.store_conversation_memory(
                session_id, 
                user_id, 
                user_message, 
                result["result"],
                {
                    "file_upload": file_upload is not None,
                    "file_name": file_upload.get("name") if file_upload else None,
                    "actions": result.get("actions", []),
                    "authenticated": user_info is not None
                }
            )
            
            return result
            
        except Exception as e:
            logger.error(f"Error processing request: {str(e)}")
            error_response = {
                "result": "I apologize, but I encountered an error processing your request. Please try again or contact support if the issue persists.",
                "error": str(e),
                "session_data": {
                    "session_id": session_id,
                    "user_id": user_id,
                    "authenticated": False
                }
            }
            
            # Store error in memory for debugging
            if session_id:
                self.store_conversation_memory(
                    session_id,
                    user_id,
                    user_message,
                    error_response["result"],
                    {"error": str(e), "error_type": "processing_error"}
                )
            
            return error_response
    
    def _handle_file_upload(self, file_upload: Dict[str, Any], user_id: str, 
                           user_info: Optional[Dict[str, Any]], response: Dict[str, Any]) -> Dict[str, Any]:
        """Handle complete file upload and processing workflow."""
        try:
            # Extract file data
            file_data = file_upload.get("data")  # Base64 encoded
            file_name = file_upload.get("name", "allergen_report.pdf")
            file_type = file_upload.get("type", "application/pdf")
            
            if not file_data:
                response["result"] = "No file data received. Please try uploading your allergen test report again."
                return response
            
            # Decode file data
            file_content = base64.b64decode(file_data)
            
            # Create temporary file for processing
            with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file_name)[1]) as temp_file:
                temp_file.write(file_content)
                temp_file_path = temp_file.name
            
            try:
                # Step 1: Validate file
                validation_result = self.file_validator.validate_file(temp_file_path, file_name)
                if not validation_result["valid"]:
                    errors = validation_result.get("errors", ["Unknown validation error"])
                    response["result"] = f"File validation failed: {'; '.join(errors)}"
                    return response
                
                # Step 2: Upload to S3
                s3_result = self.s3_service.upload_file(
                    temp_file_path, 
                    file_name,
                    user_id or "anonymous", 
                    file_type="allergen_report"
                )
                
                # Handle S3 upload result
                if isinstance(s3_result, dict):
                    if s3_result.get('success'):
                        s3_key = s3_result.get('file_key') or s3_result.get('key', f"uploads/{file_name}")
                    else:
                        response["result"] = f"File upload failed: {s3_result.get('error', 'Unknown S3 error')}"
                        return response
                else:
                    s3_key = s3_result  # Assume it's a string key
                
                # Step 3: Extract text content
                if file_type.lower() == "application/pdf":
                    extraction_result = self.text_extractor.extract_text_from_pdf(temp_file_path)
                else:
                    extraction_result = self.ocr_service.extract_text_from_image(temp_file_path)
                
                extracted_text = extraction_result.get("text", "")
                confidence = extraction_result.get("confidence", 0.0)
                
                # Normalize file type for model validation
                normalized_file_type = file_type.upper()
                if normalized_file_type == "APPLICATION/PDF":
                    normalized_file_type = "PDF"
                elif normalized_file_type in ["IMAGE/JPEG", "IMAGE/JPG"]:
                    normalized_file_type = "JPG"
                elif normalized_file_type == "IMAGE/PNG":
                    normalized_file_type = "PNG"
                
                # Step 4: Create allergen report record
                report = AllergenReport(
                    report_id=f"report_{user_id}_{int(datetime.utcnow().timestamp())}",
                    user_id=user_id or "anonymous",
                    file_path=s3_key,
                    file_name=file_name,
                    file_type=normalized_file_type,
                    file_size=len(file_content),
                    processing_status="processing",
                    extracted_text=extracted_text,
                    ocr_confidence=confidence
                )
                
                # Step 5: Analyze allergen content
                analysis = self.allergen_analyzer.analyze_allergen_report(extracted_text, report.report_id, user_id or "anonymous")
                
                # Step 6: Generate cartoon visualization
                cartoon_profile = self.cartoon_generator.generate_cartoon(analysis, user_id or "anonymous")
                
                # Step 7: Generate treatment solutions
                user_profile = self._get_or_create_user_profile(user_id, user_info)
                solution = self.solution_recommender.generate_recommendations(analysis, user_profile)
                
                # Step 8: Personalize recommendations
                personalization_profile = self.personalization_engine.create_personalization_profile(user_profile, analysis)
                personalized_recommendations = self.personalization_engine.personalize_recommendations(
                    solution.recommendations, personalization_profile, analysis
                )
                
                # Update solution with personalized recommendations
                solution.recommendations = personalized_recommendations
                
                # Prepare comprehensive response
                username = user_info.get('username', 'there') if user_info else 'there'
                severity_desc = analysis.get_severity_description()
                
                response["result"] = f"""Hello {username}! I've successfully analyzed your allergen test report. Here's what I found:

🔬 **Analysis Results:**
• Severity Level: {analysis.severity_category.value.title()}
• Overall Score: {analysis.overall_score:.1f}/10
• Confidence: {analysis.confidence_score:.0%}

🎨 **Cartoon Visualization:**
Your personalized cartoon has been generated showing your allergy profile in a friendly, visual format.

💡 **Treatment Recommendations:**
I've created {len(solution.recommendations)} personalized recommendations based on your profile:
{self._format_recommendations_summary(solution.recommendations[:3])}

Would you like me to explain any of these results in more detail?"""
                
                response["actions"] = [
                    {"type": "file_processing", "status": "completed", "report_id": report.report_id},
                    {"type": "analysis", "status": "completed", "analysis_id": analysis.analysis_id},
                    {"type": "cartoon_generation", "status": "completed", "cartoon_id": cartoon_profile.profile_id},
                    {"type": "solution_generation", "status": "completed", "solution_id": solution.solution_id}
                ]
                
                response["data"] = {
                    "analysis": analysis.to_dict(),
                    "cartoon": cartoon_profile.to_dict(),
                    "solution": solution.to_dict()
                }
                
            finally:
                # Clean up temporary file
                if os.path.exists(temp_file_path):
                    os.unlink(temp_file_path)
            
            return response
            
        except Exception as e:
            logger.error(f"Error in file upload workflow: {str(e)}")
            response["result"] = f"I encountered an error processing your file: {str(e)}. Please try again with a different file or contact support."
            response["actions"] = [{"type": "file_processing", "status": "failed", "error": str(e)}]
            return response
    
    def _handle_greeting(self, user_info: Optional[Dict[str, Any]], response: Dict[str, Any], 
                        conversation_context: Dict[str, Any]) -> Dict[str, Any]:
        """Handle greeting interactions with conversation context awareness."""
        username = user_info.get('username', 'there') if user_info else 'there'
        
        # Personalize greeting based on conversation history
        if conversation_context["has_history"]:
            if conversation_context["conversation_count"] > 5:
                greeting = f"Welcome back, {username}!"
            else:
                greeting = f"Hello again, {username}!"
            
            # Reference previous topics if available
            if conversation_context["recent_topics"]:
                topics = ", ".join(conversation_context["recent_topics"])
                context_note = f" I see we've been discussing {topics}."
            else:
                context_note = ""
            
            # Reference previous uploads
            if conversation_context["previous_uploads"]:
                upload_count = len(conversation_context["previous_uploads"])
                upload_note = f" You've uploaded {upload_count} report{'s' if upload_count > 1 else ''} in our previous conversations."
            else:
                upload_note = ""
            
            response["result"] = f"""{greeting}{context_note}{upload_note}

How can I help you today? I can:
1. 📄 **Analyze New Reports**: Upload another allergen test result
2. 📊 **Review Previous Results**: Discuss your past analyses
3. 💡 **Update Recommendations**: Get new treatment suggestions
4. 🎨 **Generate New Visualizations**: Create updated cartoon profiles

What would you like to do?"""
        else:
            # First-time greeting
            greeting = f"Hello {username}!"
            response["result"] = f"""{greeting} I'm your Smart Allergen Cartoonizer assistant. I can help you understand your mite allergy profile by:

1. 📄 **Analyzing Reports**: Upload your allergen test results (PDF, JPG, PNG)
2. 🎨 **Creating Visualizations**: Get personalized cartoon representations
3. 💡 **Providing Solutions**: Receive evidence-based treatment recommendations
4. 📊 **Tracking Progress**: Monitor your allergy management over time

Please upload your allergen test report to get started, or ask me any questions about allergies and dust mites!"""
        
        return response
    
    def _handle_help_request(self, response: Dict[str, Any]) -> Dict[str, Any]:
        """Handle help requests."""
        response["result"] = """I can help you with:

• **Upload Reports**: Share your allergen test results (PDF, JPG, PNG formats)
• **Analysis**: I'll identify mite allergen levels using advanced AI
• **Visualization**: Get a cartoon representation of your allergy profile
• **Solutions**: Receive personalized treatment recommendations
• **Education**: Learn about dust mites and allergy management
• **Progress Tracking**: Monitor your treatment effectiveness

**Common Questions:**
- "What are normal allergen levels?"
- "How can I reduce dust mites at home?"
- "What treatment options are available?"
- "Show me my previous reports"

What would you like to know more about?"""
        
        return response
    
    def _handle_status_request(self, user_id: str, response: Dict[str, Any]) -> Dict[str, Any]:
        """Handle status and report history requests."""
        try:
            if not user_id:
                response["result"] = "Please log in to view your report history and status."
                return response
            
            # Get user's recent reports (mock implementation)
            response["result"] = """📊 **Your Allergy Profile Status:**

**Recent Reports:**
• Last analysis: 3 days ago - Moderate severity
• Trend: Stable allergen levels
• Treatment progress: On track

**Current Recommendations:**
• Environmental controls: Active
• Medication regimen: Following plan
• Next check-up: In 2 weeks

Would you like to upload a new report or review your treatment plan?"""
            
            return response
            
        except Exception as e:
            logger.error(f"Error retrieving status: {str(e)}")
            response["result"] = "I couldn't retrieve your status right now. Please try again later."
            return response
    
    def _handle_solution_request(self, user_id: str, response: Dict[str, Any]) -> Dict[str, Any]:
        """Handle treatment solution requests."""
        try:
            # Use RAG system to provide general treatment information
            query = "dust mite allergy treatment options environmental control medication"
            context = self.rag_system.retrieve_context(query, max_context_length=1000)
            
            response["result"] = """💡 **Dust Mite Allergy Treatment Options:**

**Environmental Controls:**
• Use allergen-proof bedding covers
• Maintain humidity below 50%
• Regular vacuuming with HEPA filters
• Wash bedding in hot water weekly

**Medical Treatments:**
• Antihistamines for symptom relief
• Nasal corticosteroids for inflammation
• Immunotherapy for long-term management

**Lifestyle Modifications:**
• Remove carpets and heavy curtains
• Use air purifiers with HEPA filters
• Keep pets out of bedrooms

For personalized recommendations based on your specific allergen levels, please upload your test report. I'll analyze it and provide tailored treatment suggestions!"""
            
            return response
            
        except Exception as e:
            logger.error(f"Error providing solutions: {str(e)}")
            response["result"] = "I can help you with treatment options! Please upload your allergen test report for personalized recommendations."
            return response
    
    def _handle_general_conversation(self, user_message: str, user_id: str, response: Dict[str, Any], 
                                   conversation_context: Dict[str, Any]) -> Dict[str, Any]:
        """Handle general conversation with context-aware responses."""
        try:
            # Enhance query with conversation context
            enhanced_query = user_message
            if conversation_context["recent_topics"]:
                topics = " ".join(conversation_context["recent_topics"])
                enhanced_query = f"{user_message} context: {topics}"
            
            # Use RAG system for context-aware responses
            context = self.rag_system.retrieve_context(enhanced_query, max_context_length=500)
            
            # Build context-aware response
            if context.get("total_chunks", 0) > 0:
                # Generate contextual response with conversation awareness
                base_response = f"""I understand you're asking about: "{user_message}".

Based on current allergy research and guidelines:
{context.get('context', 'No specific information available.')}"""
                
                # Add conversation context if relevant
                if conversation_context["has_history"]:
                    if "allergies" in conversation_context["recent_topics"]:
                        base_response += "\n\nBased on our previous discussions about allergies, this information should be particularly relevant to your situation."
                    
                    if conversation_context["previous_uploads"]:
                        base_response += f"\n\nSince you've uploaded {len(conversation_context['previous_uploads'])} report(s) before, I can provide more personalized advice if you'd like to discuss your specific results."
                
                base_response += "\n\nFor the most accurate and personalized advice, I recommend uploading your allergen test report so I can analyze your specific situation and provide tailored recommendations."
                
                response["result"] = base_response
            else:
                # No RAG context found - use direct LLM for general allergy questions
                try:
                    # Call AllergenAnalyzer's LLM directly for general questions
                    llm_response = self._call_llm_for_general_question(user_message)
                    
                    fallback_response = f"""Based on current allergy research and medical knowledge:

{llm_response}

For personalized recommendations specific to your situation, please upload your allergen test report for detailed analysis."""
                    
                    response["result"] = fallback_response
                    
                except Exception as llm_error:
                    logger.error(f"LLM call failed: {str(llm_error)}")
                    # Use hardcoded fallback only if LLM fails
                    fallback_response = f"""I understand you're asking about: "{user_message}". 

I specialize in analyzing allergen test reports and providing personalized treatment recommendations for dust mite allergies."""
                    
                    # Add conversation context
                    if conversation_context["has_history"]:
                        if conversation_context["conversation_count"] > 3:
                            fallback_response += " As we've been chatting for a while, I want to make sure I'm giving you the most helpful information."
                        
                        if conversation_context["previous_uploads"]:
                            fallback_response += f" I notice you've uploaded reports before - would you like me to help you interpret those results in relation to your current question?"
                    
                    fallback_response += "\n\nTo give you the most helpful and accurate information, please upload your allergen test report. If you have general questions about allergies or dust mites, feel free to ask! I can also help you understand what to expect from allergy testing."
                    
                    response["result"] = fallback_response
            
            return response
            
        except Exception as e:
            logger.error(f"Error in general conversation: {str(e)}")
            
            # Context-aware error response
            if conversation_context["has_history"]:
                response["result"] = "I'd be happy to continue our conversation! Please upload your allergen test report for personalized analysis, or ask me about dust mite allergies and treatment options."
            else:
                response["result"] = "I'd be happy to help! Please upload your allergen test report for personalized analysis, or ask me about dust mite allergies and treatment options."
            
            return response
    
    def _call_llm_for_general_question(self, user_question: str) -> str:
        """Call LLM directly for general allergy questions."""
        try:
            # Use the allergen analyzer's Bedrock client for general questions
            if not self.allergen_analyzer.bedrock_client:
                raise Exception("No Bedrock client available")
            
            # Create a prompt for general allergy questions
            prompt = f"""You are an expert allergist. Please provide a clear, accurate, and helpful answer to this question about allergies and dust mites:

Question: {user_question}

Please provide:
1. A direct answer to the question
2. Relevant medical/scientific information
3. Practical advice if applicable

Keep the response informative but accessible to patients. Focus on dust mite allergies when relevant."""

            # Call Nova Pro model
            response = self.allergen_analyzer.bedrock_client.converse(
                modelId=self.allergen_analyzer.model_id,
                messages=[{
                    "role": "user",
                    "content": [{"text": prompt}]
                }],
                inferenceConfig={
                    "maxTokens": 1000,
                    "temperature": 0.2,
                    "topP": 0.9
                }
            )
            
            # Extract response text
            response_text = response['output']['message']['content'][0]['text']
            logger.info("LLM response generated for general question")
            return response_text
            
        except Exception as e:
            logger.error(f"Error calling LLM for general question: {str(e)}")
            raise

    def _get_or_create_user_profile(self, user_id: str, user_info: Optional[Dict[str, Any]]) -> UserProfile:
        """Get existing user profile or create a basic one."""
        try:
            if user_id and user_info:
                return UserProfile(
                    user_id=user_id,
                    email=user_info.get('username', f"{user_id}@example.com"),
                    user_type=user_info.get('user_type', 'patient'),
                    cognito_user_id=user_info.get('cognito_user_id', user_id),
                    profile_data=user_info.get('profile_data', {})
                )
            else:
                # Anonymous user profile
                return UserProfile(
                    user_id=user_id or "anonymous",
                    email="anonymous@example.com",
                    user_type="patient",
                    cognito_user_id="anonymous"
                )
        except Exception as e:
            logger.error(f"Error creating user profile: {str(e)}")
            # Return minimal profile
            return UserProfile(
                user_id=user_id or "anonymous",
                email="anonymous@example.com",
                user_type="patient",
                cognito_user_id="anonymous"
            )
    
    def _format_recommendations_summary(self, recommendations: List) -> str:
        """Format a summary of recommendations."""
        if not recommendations:
            return "• No specific recommendations available"
        
        summary = []
        for i, rec in enumerate(recommendations, 1):
            priority_icon = "🔴" if rec.priority == "high" else "🟡" if rec.priority == "medium" else "🟢"
            summary.append(f"• {priority_icon} {rec.title}")
        
        return "\n".join(summary)


# Initialize patient agent
patient_agent = PatientAgent()


@app.entrypoint
def invoke(payload: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    Main agent entry point for processing patient interactions.
    
    Args:
        payload: Request payload containing:
            - prompt: User message/query
            - session_id: Optional session identifier
            - user_id: Optional user identifier
            - file_upload: Optional file upload data with base64 encoded content
            - auth_token: Optional authentication token
        context: AgentCore context object
    
    Returns:
        Response dictionary with result, actions, and session data
    """
    return patient_agent.process_request(payload, context)


def health_check() -> Dict[str, str]:
    """Health check endpoint for AgentCore Runtime."""
    return {"status": "healthy", "service": "smart-allergen-cartoonizer-patient-agent"}


if __name__ == "__main__":
    # Set port from environment or default to 8080 (AgentCore standard)
    port = int(os.environ.get("PORT", 8080))
    
    # Run the AgentCore app with specific port
    app.run(host="0.0.0.0", port=port)