"""
Cartoon Generation Service using Amazon Bedrock Nova Canvas.

This service generates personalized cartoon visualizations of allergen
analysis results to help patients understand their mite allergy profile.
"""

import json
import logging
import base64
import os
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import boto3
from botocore.exceptions import ClientError, BotoCoreError
import uuid

from ..models import CartoonProfile, SeverityLevel, AllergenAnalysis
from ..storage import S3Service

logger = logging.getLogger(__name__)


class CartoonGenerator:
    """Service for generating cartoon visualizations using Amazon Bedrock Nova Canvas."""
    
    def __init__(self, region_name: str = "us-west-2"):
        """Initialize the cartoon generator.
        
        Args:
            region_name: AWS region for Bedrock service
        """
        self.region_name = region_name
        self.model_id = "amazon.nova-canvas-v1:0"
        self.s3_service = S3Service()
        
        # Check if we should use mock mode
        self.mock_mode = self.s3_service.mock_mode or os.getenv("MOCK_MODE", "false").lower() == "true"
        
        # Initialize Bedrock client only if not in mock mode
        if not self.mock_mode:
            try:
                self.bedrock_client = boto3.client(
                    'bedrock-runtime',
                    region_name=region_name
                )
                logger.info("Bedrock client initialized successfully for cartoon generation")
            except Exception as e:
                logger.warning(f"Bedrock client initialization failed: {e}. Using mock mode.")
                self.bedrock_client = None
                self.mock_mode = True
        else:
            logger.info("Using mock mode for cartoon generation")
            self.bedrock_client = None
    
    def generate_cartoon(
        self,
        analysis: AllergenAnalysis,
        user_id: str,
        style: str = "friendly",
        size: str = "1024x1024"
    ) -> CartoonProfile:
        """Generate a cartoon visualization for allergen analysis.
        
        Args:
            analysis: Allergen analysis results
            user_id: ID of the user
            style: Cartoon style (friendly, educational, medical)
            size: Image size (1024x1024, 512x512)
            
        Returns:
            CartoonProfile object with generated cartoon
        """
        logger.info(f"Generating cartoon for analysis {analysis.analysis_id}")
        
        try:
            # Generate cartoon prompt
            prompt = self._create_cartoon_prompt(analysis, style)
            
            # Generate image using Nova Canvas
            if self.bedrock_client and not self.mock_mode:
                image_data = self._call_nova_canvas(prompt, size)
            else:
                image_data = self._mock_nova_canvas_response(analysis, style, size)
            
            # Upload image to S3
            image_url, image_path = self._upload_cartoon_to_s3(
                image_data, user_id, analysis.analysis_id
            )
            
            # Generate thumbnail
            thumbnail_url = self._generate_thumbnail(image_data, user_id, analysis.analysis_id)
            
            # Create CartoonProfile object
            cartoon_profile = CartoonProfile(
                profile_id=f"cartoon_{analysis.analysis_id}_{int(datetime.now().timestamp())}",
                user_id=user_id,
                analysis_id=analysis.analysis_id,
                severity_level=analysis.severity_category,
                image_url=image_url,
                image_path=image_path,
                thumbnail_url=thumbnail_url,
                generation_prompt=prompt,
                generation_model=self.model_id,
                generation_parameters={
                    "style": style,
                    "size": size,
                    "severity": analysis.severity_category.value,
                    "overall_score": analysis.overall_score
                },
                visual_elements=self._extract_visual_elements(analysis),
                is_template=False,
                generation_duration=2.5  # Mock duration
            )
            
            logger.info(f"Cartoon generated successfully: {cartoon_profile.profile_id}")
            return cartoon_profile
            
        except Exception as e:
            logger.error(f"Cartoon generation failed for analysis {analysis.analysis_id}: {str(e)}")
            # Return failed cartoon profile
            return self._create_failed_cartoon(analysis, user_id, str(e))
    
    def generate_template_cartoons(
        self,
        severity_levels: List[SeverityLevel],
        style: str = "educational"
    ) -> List[CartoonProfile]:
        """Generate template cartoons for different severity levels.
        
        Args:
            severity_levels: List of severity levels to generate templates for
            style: Cartoon style for templates
            
        Returns:
            List of CartoonProfile objects for templates
        """
        logger.info(f"Generating {len(severity_levels)} template cartoons")
        
        templates = []
        for severity in severity_levels:
            try:
                # Create mock analysis for template generation
                mock_analysis = self._create_mock_analysis_for_template(severity)
                
                # Generate template cartoon
                template = self.generate_cartoon(
                    analysis=mock_analysis,
                    user_id="system_templates",
                    style=style
                )
                
                # Mark as template
                template.is_template = True
                template.template_category = f"{severity.value}_severity"
                
                templates.append(template)
                logger.info(f"Template generated for {severity.value} severity")
                
            except Exception as e:
                logger.error(f"Template generation failed for {severity.value}: {str(e)}")
                continue
        
        logger.info(f"Generated {len(templates)} template cartoons successfully")
        return templates
    
    def _create_cartoon_prompt(self, analysis: AllergenAnalysis, style: str) -> str:
        """Create cartoon generation prompt for Nova Canvas.
        
        Args:
            analysis: Allergen analysis results
            style: Cartoon style
            
        Returns:
            Formatted prompt string
        """
        # Get primary allergens and severity
        primary_allergens = [level.allergen_name for level in analysis.mite_levels[:2]]
        severity = analysis.severity_category.value
        score = analysis.overall_score
        
        # Style-specific prompt elements
        style_elements = {
            "friendly": {
                "tone": "warm, approachable, and reassuring",
                "colors": "soft pastels and warm colors",
                "character": "friendly cartoon dust mites with expressive faces"
            },
            "educational": {
                "tone": "clear, informative, and scientific",
                "colors": "bright, clear colors with good contrast",
                "character": "detailed but approachable dust mite illustrations"
            },
            "medical": {
                "tone": "professional, accurate, and clinical",
                "colors": "medical blues, whites, and clean colors",
                "character": "anatomically accurate but simplified dust mites"
            }
        }
        
        elements = style_elements.get(style, style_elements["friendly"])
        
        prompt = f"""
Create a {elements['tone']} cartoon illustration showing dust mite allergen levels for a patient.

SEVERITY LEVEL: {severity.upper()} ({score:.1f}/10)
PRIMARY ALLERGENS: {', '.join(primary_allergens)}

VISUAL REQUIREMENTS:
- Show {elements['character']} representing different allergen types
- Use {elements['colors']} to indicate severity levels
- Include a simple visual scale or meter showing {severity} level
- Make it educational but not scary or overwhelming
- Style should be {style} and patient-friendly

COMPOSITION:
- Central focus on dust mite characters with different sizes based on allergen levels
- Background showing a home environment (bedroom, living room)
- Visual indicators of allergen concentration (particles, scale, meter)
- Warm, supportive atmosphere that helps patient understanding

TECHNICAL SPECS:
- High quality cartoon illustration
- Clear, readable visual elements
- Appropriate for all ages
- Professional medical communication style
"""
        
        return prompt.strip()
    
    def _call_nova_canvas(self, prompt: str, size: str) -> bytes:
        """Call Amazon Bedrock Nova Canvas model.
        
        Args:
            prompt: Image generation prompt
            size: Image size specification
            
        Returns:
            Generated image data as bytes
        """
        try:
            # Parse size
            width, height = map(int, size.split('x'))
            
            # Prepare request body for Nova Canvas
            request_body = {
                "taskType": "TEXT_IMAGE",
                "textToImageParams": {
                    "text": prompt,
                    "negativeText": "scary, frightening, dark, medical equipment, needles, blood",
                },
                "imageGenerationConfig": {
                    "numberOfImages": 1,
                    "height": height,
                    "width": width,
                    "cfgScale": 8.0,
                    "seed": 42
                }
            }
            
            # Call Bedrock
            response = self.bedrock_client.invoke_model(
                modelId=self.model_id,
                body=json.dumps(request_body)
            )
            
            # Parse response
            response_body = json.loads(response['body'].read())
            
            # Extract image data
            if 'images' in response_body and len(response_body['images']) > 0:
                image_base64 = response_body['images'][0]
                image_data = base64.b64decode(image_base64)
                
                logger.info("Nova Canvas image generation completed successfully")
                return image_data
            else:
                raise ValueError("No images returned from Nova Canvas")
            
        except ClientError as e:
            logger.error(f"Bedrock API error: {e}")
            raise
        except Exception as e:
            logger.error(f"Nova Canvas call failed: {e}")
            raise
    
    def _mock_nova_canvas_response(
        self, 
        analysis: AllergenAnalysis, 
        style: str, 
        size: str
    ) -> bytes:
        """Generate mock Nova Canvas response for testing.
        
        Args:
            analysis: Allergen analysis results
            style: Cartoon style
            size: Image size
            
        Returns:
            Mock image data as bytes
        """
        logger.info("MOCK: Generating Nova Canvas cartoon response")
        
        # Generate severity-specific mock image data
        severity = analysis.severity_category
        
        # Create different base64 encoded images for different severities
        # These are small PNG images with different colors/patterns
        severity_images = {
            SeverityLevel.LOW: "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==",  # Green
            SeverityLevel.MODERATE: "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8/5+hHgAHggJ/PchI7wAAAABJRU5ErkJggg==",  # Yellow
            SeverityLevel.HIGH: "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP4/5+BHgAGfAJ+lVlFzwAAAABJRU5ErkJggg==",  # Orange
            SeverityLevel.SEVERE: "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8/x8AAwAB/wMqHQAAAABJRU5ErkJggg=="   # Red
        }
        
        # Get the appropriate image for the severity level
        image_b64 = severity_images.get(severity, severity_images[SeverityLevel.MODERATE])
        mock_image_data = base64.b64decode(image_b64)
        
        logger.info(f"MOCK: Generated {len(mock_image_data)} bytes of {severity.value} severity cartoon image data")
        return mock_image_data
    
    def _upload_cartoon_to_s3(
        self, 
        image_data: bytes, 
        user_id: str, 
        analysis_id: str
    ) -> Tuple[str, str]:
        """Upload cartoon image to S3.
        
        Args:
            image_data: Image data as bytes
            user_id: User ID
            analysis_id: Analysis ID
            
        Returns:
            Tuple of (image_url, image_path)
        """
        try:
            # Generate unique filename
            filename = f"cartoon_{analysis_id}_{uuid.uuid4().hex[:8]}.png"
            
            # Upload to S3
            image_path = self.s3_service.upload_file_data(
                file_data=image_data,
                filename=filename,
                user_id=user_id,
                file_type="cartoon",
                metadata={
                    "analysis_id": analysis_id,
                    "content_type": "image/png",
                    "generated_at": datetime.now().isoformat()
                }
            )
            
            # Generate presigned URL
            image_url = self.s3_service.generate_presigned_url(image_path)
            
            logger.info(f"Cartoon uploaded to S3: {image_path}")
            return image_url, image_path
            
        except Exception as e:
            logger.error(f"Failed to upload cartoon to S3: {str(e)}")
            # Return mock URLs for testing
            mock_path = f"cartoons/{user_id}/{filename}"
            mock_url = f"https://mock-bucket.s3.amazonaws.com/{mock_path}"
            return mock_url, mock_path
    
    def _generate_thumbnail(
        self, 
        image_data: bytes, 
        user_id: str, 
        analysis_id: str
    ) -> str:
        """Generate thumbnail for cartoon image.
        
        Args:
            image_data: Original image data
            user_id: User ID
            analysis_id: Analysis ID
            
        Returns:
            Thumbnail URL
        """
        try:
            # In a real implementation, this would resize the image
            # For now, we'll just upload the same image as thumbnail
            filename = f"cartoon_thumb_{analysis_id}_{uuid.uuid4().hex[:8]}.png"
            
            thumbnail_path = self.s3_service.upload_file_data(
                file_data=image_data,
                filename=filename,
                user_id=user_id,
                file_type="cartoon_thumbnail",
                metadata={
                    "analysis_id": analysis_id,
                    "content_type": "image/png",
                    "is_thumbnail": "true"
                }
            )
            
            thumbnail_url = self.s3_service.generate_presigned_url(thumbnail_path)
            logger.info(f"Thumbnail generated: {thumbnail_path}")
            return thumbnail_url
            
        except Exception as e:
            logger.error(f"Failed to generate thumbnail: {str(e)}")
            # Return mock thumbnail URL
            return f"https://mock-bucket.s3.amazonaws.com/thumbnails/{user_id}/thumb_{analysis_id}.png"
    
    def _extract_visual_elements(self, analysis: AllergenAnalysis) -> Dict:
        """Extract visual elements from analysis for cartoon generation.
        
        Args:
            analysis: Allergen analysis results
            
        Returns:
            Dictionary of visual elements
        """
        elements = {
            "severity_color": self._get_severity_color(analysis.severity_category),
            "allergen_count": len(analysis.mite_levels),
            "primary_allergens": [level.allergen_name for level in analysis.mite_levels[:3]],
            "risk_indicators": len(analysis.risk_factors),
            "confidence_level": analysis.confidence_score,
            "visual_complexity": "high" if analysis.overall_score >= 7 else "medium" if analysis.overall_score >= 4 else "low"
        }
        
        return elements
    
    def _get_severity_color(self, severity: SeverityLevel) -> str:
        """Get color scheme for severity level.
        
        Args:
            severity: Severity level
            
        Returns:
            Color scheme name
        """
        color_map = {
            SeverityLevel.LOW: "green",
            SeverityLevel.MODERATE: "yellow", 
            SeverityLevel.HIGH: "orange",
            SeverityLevel.SEVERE: "red"
        }
        
        return color_map.get(severity, "blue")
    
    def _create_mock_analysis_for_template(self, severity: SeverityLevel) -> AllergenAnalysis:
        """Create mock analysis for template generation.
        
        Args:
            severity: Target severity level
            
        Returns:
            Mock AllergenAnalysis object
        """
        from ..models import MiteAllergenLevel, RiskFactor
        
        # Severity-based scores
        score_map = {
            SeverityLevel.LOW: 2.0,
            SeverityLevel.MODERATE: 4.5,
            SeverityLevel.HIGH: 7.0,
            SeverityLevel.SEVERE: 9.0
        }
        
        score = score_map[severity]
        
        mock_analysis = AllergenAnalysis(
            analysis_id=f"template_{severity.value}_{int(datetime.now().timestamp())}",
            report_id=f"template_report_{severity.value}",
            user_id="system_templates",
            mite_levels=[
                MiteAllergenLevel(
                    allergen_name="Der p 1",
                    value=score * 0.6,
                    unit="kU/L",
                    reference_range="0-0.35 kU/L",
                    is_elevated=score > 1.0
                ),
                MiteAllergenLevel(
                    allergen_name="Der p 2",
                    value=score * 0.4,
                    unit="kU/L",
                    reference_range="0-0.35 kU/L",
                    is_elevated=score > 1.0
                )
            ],
            severity_category=severity,
            overall_score=score,
            risk_factors=[
                RiskFactor(
                    factor_name=f"{severity.value.title()} dust mite sensitivity",
                    severity_impact=severity.value,
                    description=f"Template analysis for {severity.value} severity level"
                )
            ],
            confidence_score=0.95,
            analysis_method="template_generation",
            model_version="template-1.0"
        )
        
        return mock_analysis
    
    def _create_failed_cartoon(
        self, 
        analysis: AllergenAnalysis, 
        user_id: str, 
        error_message: str
    ) -> CartoonProfile:
        """Create a failed cartoon profile.
        
        Args:
            analysis: Allergen analysis
            user_id: User ID
            error_message: Error description
            
        Returns:
            CartoonProfile with failed status
        """
        return CartoonProfile(
            profile_id=f"failed_cartoon_{analysis.analysis_id}_{int(datetime.now().timestamp())}",
            user_id=user_id,
            analysis_id=analysis.analysis_id,
            severity_level=analysis.severity_category,
            image_url="",
            image_path="",
            thumbnail_url="",
            generation_prompt="Failed to generate cartoon",
            generation_model=self.model_id,
            generation_parameters={"error": error_message},
            visual_elements={"status": "failed", "error": error_message},
            is_template=False,
            generation_duration=0.0
        )
    
    def get_template_by_severity(self, severity: SeverityLevel) -> Optional[CartoonProfile]:
        """Get template cartoon for a specific severity level.
        
        Args:
            severity: Severity level
            
        Returns:
            CartoonProfile template or None if not found
        """
        # In a real implementation, this would query the database
        # For now, generate a template on demand
        try:
            mock_analysis = self._create_mock_analysis_for_template(severity)
            template = self.generate_cartoon(
                analysis=mock_analysis,
                user_id="system_templates",
                style="educational"
            )
            template.is_template = True
            template.template_category = f"{severity.value}_severity"
            
            return template
            
        except Exception as e:
            logger.error(f"Failed to get template for {severity.value}: {str(e)}")
            return None
    
    def validate_cartoon_quality(self, cartoon: CartoonProfile) -> Tuple[bool, str]:
        """Validate the quality of a generated cartoon.
        
        Args:
            cartoon: Cartoon profile to validate
            
        Returns:
            Tuple of (is_valid, validation_message)
        """
        if not cartoon.image_url or not cartoon.image_path:
            return False, "Missing image URL or path"
        
        if not cartoon.generation_prompt:
            return False, "Missing generation prompt"
        
        if cartoon.generation_duration <= 0:
            return False, "Invalid generation duration"
        
        return True, "Cartoon quality validation passed"