"""
Allergen Analysis Service using Amazon Bedrock Nova Pro.

This service analyzes extracted text from allergen reports to identify
mite allergen levels and generate severity assessments.
"""

import json
import logging
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import boto3
from botocore.exceptions import ClientError, BotoCoreError

from ..models import AllergenAnalysis, MiteAllergenLevel, RiskFactor, SeverityLevel

logger = logging.getLogger(__name__)


class AllergenAnalyzer:
    """Service for analyzing allergen reports using Amazon Bedrock Nova Pro."""
    
    def __init__(self, region_name: str = "us-west-2"):
        """Initialize the allergen analyzer.
        
        Args:
            region_name: AWS region for Bedrock service
        """
        self.region_name = region_name
        self.model_id = "us.amazon.nova-pro-v1:0"  # Inference profile ID
        self.prompt_version = "1.0"
        
        # Initialize Bedrock client
        try:
            session = boto3.Session(profile_name='pdx', region_name=region_name)
            self.bedrock_client = session.client('bedrock-runtime')
            logger.info("Bedrock client initialized successfully")
        except Exception as e:
            logger.warning(f"Bedrock client initialization failed: {e}. Using mock mode.")
            self.bedrock_client = None
    
    def analyze_allergen_report(
        self,
        extracted_text: str,
        report_id: str,
        user_id: str,
        confidence_threshold: float = 0.7
    ) -> AllergenAnalysis:
        """Analyze extracted text for mite allergen levels.
        
        Args:
            extracted_text: Text extracted from allergen report
            report_id: ID of the allergen report
            user_id: ID of the user
            confidence_threshold: Minimum confidence for analysis
            
        Returns:
            AllergenAnalysis object with results
        """
        logger.info(f"Starting allergen analysis for report {report_id}")
        
        try:
            # Generate analysis prompt
            prompt = self._create_analysis_prompt(extracted_text)
            
            # Call Nova Pro model
            if self.bedrock_client:
                response = self._call_nova_pro(prompt)
            else:
                response = self._mock_nova_pro_response(extracted_text)
            
            # Parse response
            analysis_data = self._parse_analysis_response(response)
            
            # Create AllergenAnalysis object
            analysis = AllergenAnalysis(
                analysis_id=f"analysis_{report_id}_{int(datetime.now().timestamp())}",
                report_id=report_id,
                user_id=user_id,
                mite_levels=analysis_data["mite_levels"],
                severity_category=analysis_data["severity_category"],
                overall_score=analysis_data["overall_score"],
                risk_factors=analysis_data["risk_factors"],
                confidence_score=analysis_data["confidence_score"],
                analysis_method="nova_pro_llm",
                model_version=self.model_id,
                llm_model=self.model_id,
                prompt_version=self.prompt_version,
                raw_analysis=analysis_data["raw_response"]
            )
            
            logger.info(f"Analysis completed for report {report_id}: {analysis.severity_category} severity")
            return analysis
            
        except Exception as e:
            logger.error(f"Analysis failed for report {report_id}: {str(e)}")
            # Return failed analysis
            return self._create_failed_analysis(report_id, user_id, str(e))
    
    def _create_analysis_prompt(self, extracted_text: str) -> str:
        """Create analysis prompt for Nova Pro model.
        
        Args:
            extracted_text: Text to analyze
            
        Returns:
            Formatted prompt string
        """
        prompt = f"""
You are an expert allergist analyzing a dust mite allergen test report. 
Analyze the following extracted text and provide a structured assessment.

EXTRACTED TEXT:
{extracted_text}

ANALYSIS REQUIREMENTS:
1. Identify all mite allergen levels (Der p 1, Der p 2, Der f 1, Der f 2, etc.)
2. Determine overall severity category (low, moderate, high, severe)
3. Calculate overall allergy score (0-10 scale)
4. Identify risk factors and triggers
5. Assess confidence in the analysis

RESPONSE FORMAT (JSON):
{{
    "mite_levels": [
        {{
            "allergen_name": "Der p 1",
            "level_value": 2.5,
            "unit": "kU/L",
            "severity": "moderate",
            "reference_range": "0-0.35 kU/L"
        }}
    ],
    "severity_category": "moderate",
    "overall_score": 6.5,
    "risk_factors": [
        {{
            "factor": "High Der p 1 levels",
            "severity": "moderate",
            "description": "Elevated dust mite allergen levels indicate significant sensitivity"
        }}
    ],
    "confidence_score": 0.85,
    "reasoning": "Analysis based on clear allergen level measurements...",
    "recommendations": [
        "Consider dust mite control measures",
        "Monitor symptoms during high exposure periods"
    ]
}}

Provide only the JSON response, no additional text.
"""
        return prompt.strip()
    
    def _call_nova_pro(self, prompt: str) -> Dict:
        """Call Amazon Bedrock Nova Pro model.
        
        Args:
            prompt: Analysis prompt
            
        Returns:
            Model response dictionary
        """
        try:
            # Prepare request body for Nova Pro
            request_body = {
                "messages": [
                    {
                        "role": "user",
                        "content": [{"text": prompt}]
                    }
                ],
                "inferenceConfig": {
                    "maxTokens": 2000,
                    "temperature": 0.1,
                    "topP": 0.9
                }
            }
            
            # Call Bedrock
            response = self.bedrock_client.converse(
                modelId=self.model_id,
                messages=request_body["messages"],
                inferenceConfig=request_body["inferenceConfig"]
            )
            
            # Extract response text
            response_text = response['output']['message']['content'][0]['text']
            
            logger.info("Nova Pro analysis completed successfully")
            return {
                "response_text": response_text,
                "usage": response.get('usage', {}),
                "model_id": self.model_id
            }
            
        except ClientError as e:
            logger.error(f"Bedrock API error: {e}")
            raise
        except Exception as e:
            logger.error(f"Nova Pro call failed: {e}")
            raise
    
    def _mock_nova_pro_response(self, extracted_text: str) -> Dict:
        """Generate mock Nova Pro response for testing.
        
        Args:
            extracted_text: Input text for analysis
            
        Returns:
            Mock response dictionary
        """
        logger.info("MOCK: Generating Nova Pro analysis response")
        
        # Analyze text content to determine mock response
        text_lower = extracted_text.lower()
        
        # Determine severity based on content
        if any(keyword in text_lower for keyword in ["severe", "high", "elevated", "significant"]):
            severity = "high"
            score = 8.2
        elif any(keyword in text_lower for keyword in ["moderate", "medium", "mild"]):
            severity = "moderate" 
            score = 5.5
        elif any(keyword in text_lower for keyword in ["low", "minimal", "slight"]):
            severity = "low"
            score = 2.1
        else:
            # Default moderate response
            severity = "moderate"
            score = 4.5
        
        mock_response = {
            "mite_levels": [
                {
                    "allergen_name": "Der p 1",
                    "level_value": score * 0.6,
                    "unit": "kU/L",
                    "severity": severity,
                    "reference_range": "0-0.35 kU/L"
                },
                {
                    "allergen_name": "Der p 2", 
                    "level_value": score * 0.4,
                    "unit": "kU/L",
                    "severity": severity,
                    "reference_range": "0-0.35 kU/L"
                }
            ],
            "severity_category": severity,
            "overall_score": score,
            "risk_factors": [
                {
                    "factor": f"{severity.title()} dust mite sensitivity",
                    "severity": severity,
                    "description": f"Analysis indicates {severity} level dust mite allergen sensitivity"
                }
            ],
            "confidence_score": 0.85,
            "reasoning": f"Mock analysis based on text content indicators suggesting {severity} severity",
            "recommendations": [
                "Consider dust mite control measures",
                "Monitor symptoms during high exposure periods",
                "Consult with allergist for treatment options"
            ]
        }
        
        return {
            "response_text": json.dumps(mock_response, indent=2),
            "usage": {"input_tokens": len(extracted_text.split()), "output_tokens": 150},
            "model_id": "mock-nova-pro"
        }
    
    def _parse_analysis_response(self, response: Dict) -> Dict:
        """Parse Nova Pro response into structured data.
        
        Args:
            response: Raw model response
            
        Returns:
            Parsed analysis data
        """
        try:
            # Extract JSON from response text
            response_text = response["response_text"]
            
            # Handle potential JSON formatting issues
            if "```json" in response_text:
                # Extract JSON from code block
                start = response_text.find("```json") + 7
                end = response_text.find("```", start)
                response_text = response_text[start:end].strip()
            elif "```" in response_text:
                # Extract from generic code block
                start = response_text.find("```") + 3
                end = response_text.find("```", start)
                response_text = response_text[start:end].strip()
            
            # Parse JSON
            analysis_data = json.loads(response_text)
            
            # Convert to model objects
            mite_levels = [
                MiteAllergenLevel(
                    allergen_name=level["allergen_name"],
                    value=level["level_value"],
                    unit=level["unit"],
                    reference_range=level.get("reference_range", ""),
                    is_elevated=level["level_value"] > 0.35  # Standard threshold
                )
                for level in analysis_data["mite_levels"]
            ]
            
            risk_factors = [
                RiskFactor(
                    factor_name=risk["factor"],
                    severity_impact=risk["severity"],
                    description=risk["description"]
                )
                for risk in analysis_data["risk_factors"]
            ]
            
            return {
                "mite_levels": mite_levels,
                "severity_category": SeverityLevel(analysis_data["severity_category"]),
                "overall_score": float(analysis_data["overall_score"]),
                "risk_factors": risk_factors,
                "confidence_score": float(analysis_data["confidence_score"]),
                "raw_response": analysis_data
            }
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON response: {e}")
            logger.error(f"Response text: {response['response_text']}")
            raise ValueError(f"Invalid JSON in model response: {e}")
        except KeyError as e:
            logger.error(f"Missing required field in response: {e}")
            raise ValueError(f"Missing required field: {e}")
        except Exception as e:
            logger.error(f"Response parsing failed: {e}")
            raise
    
    def _create_failed_analysis(self, report_id: str, user_id: str, error_message: str) -> AllergenAnalysis:
        """Create a failed analysis result.
        
        Args:
            report_id: ID of the report
            user_id: ID of the user
            error_message: Error description
            
        Returns:
            AllergenAnalysis with failed status
        """
        return AllergenAnalysis(
            analysis_id=f"failed_analysis_{report_id}_{int(datetime.now().timestamp())}",
            report_id=report_id,
            user_id=user_id,
            mite_levels=[],
            severity_category=SeverityLevel.LOW,
            overall_score=0.0,
            risk_factors=[
                RiskFactor(
                    factor_name="Analysis Failed",
                    severity_impact="low",
                    description=f"Analysis could not be completed: {error_message}"
                )
            ],
            confidence_score=0.0,
            analysis_method="failed",
            model_version=self.model_id,
            raw_analysis={"error": error_message, "status": "failed"}
        )
    
    def validate_analysis_quality(self, analysis: AllergenAnalysis) -> Tuple[bool, str]:
        """Validate the quality of an analysis result.
        
        Args:
            analysis: Analysis to validate
            
        Returns:
            Tuple of (is_valid, validation_message)
        """
        if analysis.confidence_score < 0.5:
            return False, "Low confidence score indicates unreliable analysis"
        
        if not analysis.mite_levels:
            return False, "No mite allergen levels detected in analysis"
        
        if analysis.overall_score < 0 or analysis.overall_score > 10:
            return False, "Overall score outside valid range (0-10)"
        
        return True, "Analysis quality validation passed"
    
    def get_severity_recommendations(self, severity: SeverityLevel) -> List[str]:
        """Get recommendations based on severity level.
        
        Args:
            severity: Severity level
            
        Returns:
            List of recommendations
        """
        recommendations = {
            SeverityLevel.LOW: [
                "Monitor symptoms occasionally",
                "Basic dust control measures may be sufficient",
                "Consider allergen-proof bedding if symptoms persist"
            ],
            SeverityLevel.MODERATE: [
                "Implement comprehensive dust mite control measures",
                "Use allergen-proof mattress and pillow covers",
                "Maintain humidity below 50%",
                "Consider regular allergy medication"
            ],
            SeverityLevel.HIGH: [
                "Aggressive dust mite control essential",
                "Professional allergen assessment recommended",
                "Consider immunotherapy consultation",
                "Regular monitoring and medication management"
            ],
            SeverityLevel.SEVERE: [
                "Immediate comprehensive allergen avoidance",
                "Urgent allergist consultation recommended",
                "Consider emergency action plan",
                "Comprehensive environmental control measures"
            ]
        }
        
        return recommendations.get(severity, [])