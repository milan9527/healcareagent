"""
Simple AgentCore test agent for deployment validation
"""

from bedrock_agentcore import BedrockAgentCoreApp

app = BedrockAgentCoreApp()

@app.entrypoint
def invoke(payload, context):
    """Simple test entrypoint"""
    user_message = payload.get("prompt", "Hello!")
    return {
        "result": f"Smart Allergen Cartoonizer received: {user_message}",
        "status": "success",
        "agent": "smart-allergen-cartoonizer"
    }

if __name__ == "__main__":
    app.run()