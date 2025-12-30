"""
Smart Allergen Cartoonizer Patient Agent - Production Version

Streamlined AgentCore entry point for production deployment.
"""

import os
import json
import logging
from typing import Dict, Any
from datetime import datetime

# Load environment variables
from dotenv import load_dotenv
load_dotenv('.env.local')

from bedrock_agentcore import BedrockAgentCoreApp

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize AgentCore app
app = BedrockAgentCoreApp()

class ProductionPatientAgent:
    """Streamlined patient agent for production deployment."""
    
    def __init__(self):
        self.conversation_memory = {}
        logger.info("Production Patient Agent initialized")
    
    def process_request(self, payload: Dict[str, Any], context: Any) -> Dict[str, Any]:
        """
        Process patient requests with basic functionality.
        
        Args:
            payload: Request payload
            context: AgentCore context
            
        Returns:
            Response dictionary
        """
        try:
            user_message = payload.get("prompt", "")
            session_id = payload.get("session_id", "default")
            
            logger.info(f"Processing request: {user_message[:100]}...")
            
            # Basic response for now - can be enhanced later
            if "allergy" in user_message.lower() or "allergen" in user_message.lower():
                response = {
                    "result": "I'm the Smart Allergen Cartoonizer! I can help you analyze allergy reports and create personalized visualizations. Please upload your allergy test report or describe your symptoms.",
                    "status": "success",
                    "agent": "smart-allergen-cartoonizer",
                    "session_id": session_id,
                    "timestamp": datetime.now().isoformat(),
                    "capabilities": [
                        "Allergy report analysis",
                        "Personalized cartoon generation", 
                        "Treatment recommendations",
                        "Severity assessment"
                    ]
                }
            else:
                response = {
                    "result": f"Hello! I'm the Smart Allergen Cartoonizer. I received your message: '{user_message}'. I specialize in analyzing allergy reports and creating personalized cartoon visualizations. How can I help you with your allergies today?",
                    "status": "success", 
                    "agent": "smart-allergen-cartoonizer",
                    "session_id": session_id,
                    "timestamp": datetime.now().isoformat()
                }
            
            # Store in simple memory
            self.conversation_memory[session_id] = {
                "last_message": user_message,
                "last_response": response["result"],
                "timestamp": datetime.now().isoformat()
            }
            
            return response
            
        except Exception as e:
            logger.error(f"Error processing request: {str(e)}")
            return {
                "result": "I apologize, but I encountered an error processing your request. Please try again.",
                "status": "error",
                "error": str(e),
                "agent": "smart-allergen-cartoonizer"
            }

# Initialize agent
production_agent = ProductionPatientAgent()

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
    return production_agent.process_request(payload, context)

def health_check() -> Dict[str, str]:
    """Health check endpoint."""
    return {
        "status": "healthy", 
        "service": "smart-allergen-cartoonizer-production",
        "version": "1.0.0"
    }

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(port=port)