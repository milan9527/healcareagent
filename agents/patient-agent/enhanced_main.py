"""
Smart Allergen Cartoonizer Patient Agent - Enhanced Production Version

Enhanced AgentCore entry point with core Smart Allergen Cartoonizer functionality.
"""

import os
import sys
import json
import logging
import base64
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
            
            # Handle legacy format (image_data + filename)
            if not file_upload and payload.get("image_data"):
                file_upload = {
                    "data": payload.get("image_data"),
                    "name": payload.get("filename", "uploaded_image.png"),
                    "type": "image/png"
                }
            
            logger.info(f"Processing request: {user_message[:100]}...")
            
            # Handle file upload if present
            if file_upload:
                return self._handle_file_upload(file_upload, user_message, session_id, payload.get("user_id", "unknown"))
            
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
    
    def _handle_file_upload(self, file_upload: Dict[str, Any], user_message: str, session_id: str, user_id: str = "unknown") -> Dict[str, Any]:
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
            
            # Use Bedrock Nova for image analysis instead of Textract
            extracted_text = ""
            if self.bedrock_client and file_type in ["image/jpeg", "image/png"]:
                try:
                    # Use Nova model for image analysis
                    image_base64 = base64.b64encode(file_data).decode('utf-8')
                    
                    response = self.bedrock_client.invoke_model(
                        modelId="us.amazon.nova-pro-v1:0",
                        body=json.dumps({
                            "messages": [
                                {
                                    "role": "user",
                                    "content": [
                                        {
                                            "text": """FIRST: Determine if this image contains actual medical allergy test results.

Look for these medical indicators:
- Hospital/clinic headers or logos
- Patient information sections
- Medical terminology (allergy, allergen, test results)
- Proper medical report formatting
- Reference ranges or normal values

If this is NOT a medical allergy test report (e.g., just numbers, logs, charts, random data), respond with: "NOT_MEDICAL_CONTENT"

If it IS a medical allergy test report, extract data in this format:
Allergen: [exact name] | Value: [exact number] | Unit: [exact unit from image]

Example: Allergen: 蟑螂 | Value: 18.887 | Unit: IU/ml

Only extract actual test results with numerical values and proper medical context."""
                                        },
                                        {
                                            "image": {
                                                "format": "jpeg" if file_type == "image/jpeg" else "png",
                                                "source": {"bytes": image_base64}
                                            }
                                        }
                                    ]
                                }
                            ],
                            "inferenceConfig": {
                                "max_new_tokens": 800,
                                "temperature": 0.1
                            }
                        })
                    )
                    
                    response_body = json.loads(response['body'].read())
                    extracted_text = response_body['output']['message']['content'][0]['text']
                    logger.info(f"Nova extracted text: {extracted_text[:200]}...")
                    
                    # Check if Nova determined this is not medical content
                    if "NOT_MEDICAL_CONTENT" in extracted_text:
                        extracted_text = ""  # Clear the text so validation will catch it
                    
                except Exception as e:
                    logger.warning(f"Nova image analysis failed: {e}")
                    # Fallback to Textract if Nova fails
                    if self.textract_client:
                        try:
                            response = self.textract_client.detect_document_text(
                                Document={'Bytes': file_data}
                            )
                            
                            text_blocks = []
                            for block in response.get('Blocks', []):
                                if block['BlockType'] == 'LINE':
                                    text_blocks.append(block['Text'])
                            
                            extracted_text = '\n'.join(text_blocks)
                            logger.info(f"Textract fallback extracted {len(extracted_text)} characters")
                        except Exception as te:
                            logger.warning(f"Textract fallback also failed: {te}")
                            extracted_text = "Unable to extract text from image"
            elif self.textract_client and file_type == "application/pdf":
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
            
            # Analyze the content and get structured results
            analysis_result, severity_score, is_medical = self._analyze_allergy_content_with_severity(extracted_text or "File uploaded successfully")
            
            # Build response based on whether content is medical
            if not is_medical:
                return {
                    "result": f"I've successfully processed your {file_type} file '{file_name}'. {analysis_result}",
                    "actions": [],
                    "session_data": {
                        "session_id": session_id,
                        "user_id": user_id,
                        "authenticated": True,
                        "conversation_context": {}
                    },
                    "data": {
                        "analysis": analysis_result,
                        "severity_score": severity_score
                    },
                    "status": "success",
                    "agent": "smart-allergen-cartoonizer",
                    "timestamp": datetime.now().isoformat()
                }
            else:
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
                    "severity_score": severity_score,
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
    
    def _analyze_allergy_content_with_severity(self, content: str) -> tuple[str, int, bool]:
        """Analyze allergy content and return analysis, severity score, and medical status."""
        if not self.bedrock_client or not content.strip():
            return "Basic analysis: Please provide more details about your allergy test results for a comprehensive analysis.", 0, False
        
        # First validate if this is actually medical content
        if not self._is_medical_content(content):
            return "No allergy test results detected in this image. Please upload a medical allergy test report for analysis.", 0, False
        
        # Extract allergen data to calculate severity
        allergen_data = self._extract_allergen_data(content)
        
        # Calculate overall severity score (0-5 scale)
        severity_score = 0
        if allergen_data:
            max_severity = 0
            for allergen_info in allergen_data.values():
                level = allergen_info.get('level', 0)
                if level > max_severity:
                    max_severity = level
            severity_score = max_severity
        else:
            # Use LLM to determine severity if no structured data found
            severity_score = self._get_llm_severity_score(content)
        
        try:
            # Use Amazon Bedrock for comprehensive content analysis
            prompt = f"""
            You are an expert allergist. Analyze this allergy test content and provide accurate medical assessment.

            CONTENT: {content}

            CRITICAL INSTRUCTIONS:
            1. IGNORE any "Grade" or "级" information in the content - it's often incorrect
            2. Focus ONLY on the numerical values and units (IU/ml, KUA/L)
            3. For IU/ml units with 0-0.35 reference range:
               - <0.35 = Normal/Negative (Grade 0)
               - 0.35-3.5 = Low positive (Grade 1-2)  
               - 3.5-17.5 = Moderate positive (Grade 3)
               - >17.5 = High positive (Grade 4-5)
            4. Calculate the correct grade based on the value, not what's written
            5. Be specific about which allergens are concerning

            Format:
            ## Analysis Result
            [State if this contains actual allergy test results]

            ## Key Findings
            For each allergen: Name | Value | Correct Grade | Severity
            Example: Cockroach (蟑螂) | 18.887 IU/ml | Grade 5 (High) | Significant allergy requiring avoidance

            ## Medical Recommendations  
            [Specific recommendations based on actual severity levels]
            """
            
            response = self.bedrock_client.invoke_model(
                modelId='us.amazon.nova-pro-v1:0',
                body=json.dumps({
                    "messages": [{"role": "user", "content": [{"text": prompt}]}],
                    "inferenceConfig": {
                        "maxTokens": 1000,
                        "temperature": 0.2
                    }
                })
            )
            
            result = json.loads(response['body'].read())
            analysis = result.get('output', {}).get('message', {}).get('content', [])
            
            if analysis and isinstance(analysis, list) and len(analysis) > 0:
                analysis_text = analysis[0].get('text', 'Analysis completed')
            else:
                analysis_text = 'Analysis completed'
            
            logger.info("AI analysis completed successfully")
            return analysis_text, severity_score, True
            
        except Exception as e:
            logger.warning(f"AI analysis failed: {e}")
            return "I've received your allergy information. While I couldn't perform AI analysis at this moment, I can still help you understand your results and provide general guidance.", severity_score, True

    def _analyze_allergy_content(self, content: str) -> str:
        """Analyze allergy content using AI if available."""
        analysis_result, _, _ = self._analyze_allergy_content_with_severity(content)
        return analysis_result
    
    def _get_llm_severity_score(self, content: str) -> int:
        """Use LLM to determine severity score when structured extraction fails."""
        if not self.bedrock_client:
            return 0
            
        try:
            prompt = f"""Analyze this medical allergy test content and determine the overall severity score on a scale of 0-5:

0 = No allergies or normal values
1 = Mild allergies 
2 = Low-moderate allergies
3 = Moderate allergies
4 = High allergies
5 = Severe/very high allergies

Content: {content}

Respond with only a single number (0-5) representing the highest severity level found."""

            response = self.bedrock_client.invoke_model(
                modelId='us.amazon.nova-pro-v1:0',
                body=json.dumps({
                    "messages": [{"role": "user", "content": [{"text": prompt}]}],
                    "inferenceConfig": {"maxTokens": 10, "temperature": 0.1}
                })
            )
            
            result = json.loads(response['body'].read())
            analysis = result.get('output', {}).get('message', {}).get('content', [])
            
            if analysis and isinstance(analysis, list) and len(analysis) > 0:
                severity_text = analysis[0].get('text', '0').strip()
                # Extract number from response
                import re
                match = re.search(r'[0-5]', severity_text)
                if match:
                    return int(match.group())
            
            return 0
        except Exception as e:
            logger.warning(f"LLM severity scoring failed: {e}")
            return 0

    def _is_medical_content(self, content: str) -> bool:
        """Validate if content contains actual medical/allergy test information."""
        if not content or len(content.strip()) < 20:
            return False
            
        # Check for medical indicators
        medical_keywords = [
            'hospital', '医院', 'clinic', '诊所', 'laboratory', '实验室',
            'allergy', '过敏', 'allergen', '过敏原', 'test', '检测',
            'iu/ml', 'kua/l', 'class', '级', 'positive', '阳性',
            'negative', '阴性', 'result', '结果', 'report', '报告',
            'patient', '患者', 'name', '姓名', 'age', '年龄',
            'date', '日期', 'doctor', '医生', 'department', '科室',
            'cat dander', '蟑螂', 'cockroach', 'dust mite', 'pollen',
            'tree', 'grass', 'mold', 'food', 'milk', 'egg', 'peanut'
        ]
        
        content_lower = content.lower()
        medical_score = sum(1 for keyword in medical_keywords if keyword in content_lower)
        
        # Check for allergen data patterns
        import re
        allergen_patterns = [
            r'allergen.*value.*unit',  # Structured allergen data
            r'\d+\.\d+.*iu/ml',        # IU/ml values
            r'\d+\.\d+.*kua/l',        # KUA/L values
            r'grade\s*\d+',            # Grade numbers
            r'class\s*\d+',            # Class numbers
            r'\d+\s*级',                # Chinese grade
        ]
        
        allergen_matches = sum(1 for pattern in allergen_patterns 
                              if re.search(pattern, content_lower))
        
        # Check for timestamp patterns (indicates log data, not medical)
        timestamp_patterns = [
            r'\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2}',  # 2025-06-05 08:46:33
            r'\d{2}:\d{2}:\d{2}\.\d{3}',               # 08:46:33.640
        ]
        
        timestamp_matches = sum(1 for pattern in timestamp_patterns 
                              if re.search(pattern, content))
        
        # If many timestamps but few medical keywords, likely not medical
        if timestamp_matches > 5 and medical_score < 2:
            return False
        
        # If we have allergen patterns, it's likely medical
        if allergen_matches > 0:
            return True
            
        # Need at least some medical indicators
        return medical_score >= 2
    
    def _extract_allergen_data(self, content: str) -> dict:
        """Extract structured allergen data from the raw text content."""
        allergen_data = {}
        
        # Don't pre-filter content - let the extraction patterns determine if it's medical
        import re
        
        # Look for patterns in medical reports (both English and Chinese)
        lines = content.split('\n')
        for i, line in enumerate(lines):
            line = line.strip()
            if not line:
                continue
                
            # Pattern 0: Nova extraction format (multiple variations)
            # Example: - **Allergen:** Cat dander | **Value:** 86.8 | **Unit:** (5%)
            nova_pattern1 = r'-\s*\*\*Allergen:\*\*\s*([^|]+?)\s*\|\s*\*\*Value:\*\*\s*([\d.]+)\s*\|\s*\*\*Unit:\*\*\s*\(([0-6])[级%]\)'
            nova_match1 = re.search(nova_pattern1, line)
            
            if nova_match1:
                allergen_name = nova_match1.group(1).strip()
                value = float(nova_match1.group(2))
                level = int(nova_match1.group(3))
                unit = 'IU/ml'  # Assuming IU/ml for Nova format
                
                # Determine severity based on Chinese grading system (0-6级)
                if level >= 4:
                    severity = 'high'
                elif level >= 2:
                    severity = 'moderate'
                elif level >= 1:
                    severity = 'low'
                else:
                    severity = 'normal'
                
                allergen_data[allergen_name] = {
                    'value': value,
                    'level': level,
                    'unit': unit,
                    'severity': severity,
                    'raw_line': line
                }
                continue
                
            # Pattern 0b: Simple Nova extraction format
            # Example: Allergen: Cat dander | Value: 86.8 | Unit: (5级) or (5%)
            nova_pattern = r'Allergen:\s*([^|]+?)\s*\|\s*Value:\s*([\d.]+)\s*\|\s*Unit:\s*\(([0-6])[级%]\)'
            nova_match = re.search(nova_pattern, line)
            
            if nova_match:
                allergen_name = nova_match.group(1).strip()
                value = float(nova_match.group(2))
                level = int(nova_match.group(3))
                unit = 'IU/ml'  # Assuming IU/ml for Nova format
                
                # Determine severity based on Chinese grading system (0-6级)
                if level >= 4:
                    severity = 'high'
                elif level >= 2:
                    severity = 'moderate'
                elif level >= 1:
                    severity = 'low'
                else:
                    severity = 'normal'
                
                allergen_data[allergen_name] = {
                    'value': value,
                    'level': level,
                    'unit': unit,
                    'severity': severity,
                    'raw_line': line
                }
                continue
                
            # Pattern 0c: Nova extraction format with "Extracted Data" section
            # Example: - Allergen: 猫皮屑 | Value: 86.8 | Unit: KUA/L
            nova_pattern2 = r'-\s*Allergen:\s*([^|]+?)\s*\|\s*Value:\s*([\d.]+)\s*\|\s*Unit:\s*([^|\n]+)'
            nova_match2 = re.search(nova_pattern2, line)
            
            if nova_match2:
                allergen_name = nova_match2.group(1).strip()
                value = float(nova_match2.group(2))
                unit = nova_match2.group(3).strip()
                
                # Determine level based on value and unit
                if unit.upper() == 'KUA/L':
                    # Use KUA/L thresholds
                    if value >= 50:
                        level = 5
                        severity = 'high'
                    elif value >= 3.5:
                        level = 3
                        severity = 'moderate'
                    elif value >= 0.35:
                        level = 1
                        severity = 'low'
                    else:
                        level = 0
                        severity = 'normal'
                else:
                    # Use IU/ml thresholds (0-0.35 reference range)
                    if value >= 17.5:  # Very high
                        level = 5
                        severity = 'high'
                    elif value >= 3.5:  # High
                        level = 4
                        severity = 'high' 
                    elif value >= 0.7:  # Moderate
                        level = 2
                        severity = 'moderate'
                    elif value >= 0.35:  # Low positive
                        level = 1
                        severity = 'low'
                    else:  # Normal
                        level = 0
                        severity = 'normal'
                
                allergen_data[allergen_name] = {
                    'value': value,
                    'level': level,
                    'unit': unit,
                    'severity': severity,
                    'raw_line': line
                }
                continue
                
            # Pattern 1: Table format from Nova extraction
            # Example: | Cat dander    | 86.8  | (5级) |
            table_pattern = r'\|\s*([^|]+?)\s*\|\s*([\d.]+)\s*\|\s*\(([0-6])级\)\s*\|'
            table_match = re.search(table_pattern, line)
            
            if table_match:
                allergen_name = table_match.group(1).strip()
                value = float(table_match.group(2))
                level = int(table_match.group(3))
                unit = 'KUA/L'  # Standard unit for these tests
                
                # Skip header rows
                if allergen_name.lower() in ['allergen name', 'value', 'unit']:
                    continue
                
                # Determine severity based on Chinese grading system (0-6级)
                if level >= 4:
                    severity = 'high'
                elif level >= 2:
                    severity = 'moderate'
                elif level >= 1:
                    severity = 'low'
                else:
                    severity = 'normal'
                
                allergen_data[allergen_name] = {
                    'value': value,
                    'level': level,
                    'unit': unit,
                    'severity': severity,
                    'raw_line': line
                }
                continue
            
            # Pattern 2: Numbered list format from Nova
            # Example: 1. **Cat dander** - 86.8 KUA/L (5级)
            list_pattern = r'\d+\.\s*\*\*([^*]+?)\*\*\s*-\s*([\d.]+)\s*KUA/L\s*\(([0-6])级\)'
            list_match = re.search(list_pattern, line)
            
            if list_match:
                allergen_name = list_match.group(1).strip()
                value = float(list_match.group(2))
                level = int(list_match.group(3))
                unit = 'KUA/L'
                
                # Determine severity
                if level >= 4:
                    severity = 'high'
                elif level >= 2:
                    severity = 'moderate'
                elif level >= 1:
                    severity = 'low'
                else:
                    severity = 'normal'
                
                allergen_data[allergen_name] = {
                    'value': value,
                    'level': level,
                    'unit': unit,
                    'severity': severity,
                    'raw_line': line
                }
                continue
            
            # Pattern 3: Chinese allergen with value and grade (original format)
            # Example: 猫皮屑 Cat dander 86.8(5级) KUA/L
            pattern1 = r'([\u4e00-\u9fff]+.*?)\s+([\d.]+)\s*\(([0-6])级\)\s*(KUA/L|kUA/L|U/mL|u/ml)?'
            match1 = re.search(pattern1, line, re.IGNORECASE)
            
            if match1:
                allergen_name = match1.group(1).strip()
                value = float(match1.group(2))
                level = int(match1.group(3))
                unit = match1.group(4) or 'KUA/L'
                
                # Determine severity based on Chinese grading system (0-6级)
                if level >= 4:
                    severity = 'high'
                elif level >= 2:
                    severity = 'moderate'
                elif level >= 1:
                    severity = 'low'
                else:
                    severity = 'normal'
                
                allergen_data[allergen_name] = {
                    'value': value,
                    'level': level,
                    'unit': unit,
                    'severity': severity,
                    'raw_line': line
                }
                continue
            
            # Pattern 4: Allergen code with name and value
            # Example: e1 花生, 榛子, 巴西栗, 杏仁, 椰子 0.08(0级) KUA/L
            pattern2 = r'([a-zA-Z]\d+)\s+([\u4e00-\u9fff\w\s,]+?)\s+([\d.]+)\s*(?:\(([0-6])级\))?\s*(KUA/L|kUA/L|U/mL|u/ml)?'
            match2 = re.search(pattern2, line, re.IGNORECASE)
            
            if match2:
                code = match2.group(1)
                allergen_name = match2.group(2).strip()
                value = float(match2.group(3))
                level = int(match2.group(4)) if match2.group(4) else None
                unit = match2.group(5) or 'KUA/L'
                
                # Determine severity
                if level is not None:
                    if level >= 4:
                        severity = 'high'
                    elif level >= 2:
                        severity = 'moderate'
                    elif level >= 1:
                        severity = 'low'
                    else:
                        severity = 'normal'
                else:
                    # Use value-based thresholds for KUA/L
                    if value >= 50:
                        severity = 'high'
                        level = 4
                    elif value >= 3.5:
                        severity = 'moderate'
                        level = 2
                    elif value >= 0.35:
                        severity = 'low'
                        level = 1
                    else:
                        severity = 'normal'
                        level = 0
                
                allergen_data[f"{code} {allergen_name}"] = {
                    'value': value,
                    'level': level,
                    'unit': unit,
                    'severity': severity,
                    'raw_line': line,
                    'code': code
                }
                continue
            
            # Pattern 5: Nova Pro specific format with markdown
            # Example: **Allergen: 蟑螂 (Cockroach)** | **Value: 18.887** | **Grade: 1级** | **Unit: IU/ml**
            nova_pattern = r'\*\*Allergen:\s*([^*]+?)\*\*\s*\|\s*\*\*Value:\s*([\d.]+)\*\*\s*\|\s*\*\*Grade:\s*([0-6])级?\*\*\s*\|\s*\*\*Unit:\s*(KUA/L|U/mL|IU/ml|iu/ml)\*\*'
            nova_match = re.search(nova_pattern, line, re.IGNORECASE)
            
            if nova_match:
                allergen_name = nova_match.group(1).strip()
                value = float(nova_match.group(2))
                level = int(nova_match.group(3))
                unit = nova_match.group(4)
                
                # For IU/ml units, ignore Nova's incorrect grade and use value-based assessment
                if unit.lower() in ['iu/ml', 'iu/ml']:
                    # Use IU/ml thresholds (0-0.35 reference range)
                    if value >= 17.5:  # Very high
                        severity = 'high'
                        level = 5
                    elif value >= 3.5:  # High
                        severity = 'high' 
                        level = 4
                    elif value >= 0.7:  # Moderate
                        severity = 'moderate'
                        level = 2
                    elif value >= 0.35:  # Low positive
                        severity = 'low'
                        level = 1
                    else:  # Normal
                        severity = 'normal'
                        level = 0
                else:
                    # Use Nova's grade for KUA/L units
                    if level >= 4:
                        severity = 'high'
                    elif level >= 2:
                        severity = 'moderate'
                    elif level >= 1:
                        severity = 'low'
                    else:
                        severity = 'normal'
                
                allergen_data[allergen_name] = {
                    'value': value,
                    'level': level,
                    'unit': unit,
                    'severity': severity,
                    'raw_line': line
                }
                continue
            
            # Pattern 6: IU/ml format without grades
            # Example: 蟑螂    18.887    0-0.35    IU/ml
            iu_pattern = r'([^\d\s]+)\s+([\d.]+)\s+[\d.-]+\s+(IU/ml|iu/ml)'
            iu_match = re.search(iu_pattern, line, re.IGNORECASE)
            
            if iu_match:
                allergen_name = iu_match.group(1).strip()
                value = float(iu_match.group(2))
                unit = iu_match.group(3)
                
                # Determine severity based on IU/ml thresholds (0-0.35 reference range)
                if value >= 17.5:  # Very high
                    severity = 'high'
                    level = 5
                elif value >= 3.5:  # High
                    severity = 'high' 
                    level = 4
                elif value >= 0.7:  # Moderate
                    severity = 'moderate'
                    level = 2
                elif value >= 0.35:  # Low positive
                    severity = 'low'
                    level = 1
                else:  # Normal
                    severity = 'normal'
                    level = 0
                
                allergen_data[allergen_name] = {
                    'value': value,
                    'level': level,
                    'unit': unit,
                    'severity': severity,
                    'raw_line': line
                }
                continue
        
        if allergen_data:
            logger.info(f"Extracted {len(allergen_data)} allergens from content")
        else:
            logger.info("No structured allergen data found in content")
            
        return allergen_data
    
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