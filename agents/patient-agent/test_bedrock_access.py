#!/usr/bin/env python3
"""
Test Bedrock model access for the Smart Allergen Cartoonizer agent.
"""

import boto3
import json
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv('../../.env.aws')

def test_bedrock_access():
    """Test if we can access Bedrock models."""
    
    try:
        # Initialize Bedrock client
        bedrock_client = boto3.client('bedrock-runtime', region_name='us-west-2')
        
        print("🧪 Testing Bedrock model access...")
        
        # Test prompt
        test_prompt = """
        As an allergy specialist AI, analyze this allergy information:
        
        Patient has allergies to:
        - Peanuts (severe reaction)
        - Dust mites (moderate reaction)  
        - Pollen (mild reaction)
        
        Please provide:
        1. Key allergens identified
        2. Severity assessment
        3. Brief recommendations
        
        Keep the response concise and patient-friendly.
        """
        
        # Test Nova Pro model
        print("🔬 Testing Amazon Nova Pro model...")
        response = bedrock_client.invoke_model(
            modelId='us.amazon.nova-pro-v1:0',
            body=json.dumps({
                "messages": [{"role": "user", "content": [{"text": test_prompt}]}],
                "inferenceConfig": {
                    "maxTokens": 500,
                    "temperature": 0.3
                }
            })
        )
        
        result = json.loads(response['body'].read())
        analysis = result.get('output', {}).get('message', {}).get('content', 'No content returned')
        
        print("✅ Bedrock model access successful!")
        print(f"📋 Analysis result:\n{analysis}")
        
        return True
        
    except Exception as e:
        print(f"❌ Bedrock access failed: {str(e)}")
        return False

if __name__ == "__main__":
    success = test_bedrock_access()
    if success:
        print("\n🎉 Bedrock integration is working correctly!")
    else:
        print("\n⚠️  Bedrock integration needs attention.")