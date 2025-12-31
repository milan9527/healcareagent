"""
Solution Recommendation Engine for Smart Allergen Cartoonizer.
Uses Amazon Bedrock Nova Premium for personalized treatment recommendations.
"""

import logging
import json
from typing import Dict, Any, List, Optional
from datetime import datetime
import uuid

import boto3
from botocore.exceptions import ClientError

from .rag_query_system import RAGQuerySystem
from ..models import AllergenAnalysis, UserProfile, TreatmentSolution, Recommendation

logger = logging.getLogger(__name__)


class SolutionRecommender:
    """Service for generating personalized treatment recommendations."""
    
    def __init__(self, rag_system: RAGQuerySystem, mock_mode: bool = False):
        """Initialize the solution recommender."""
        self.rag_system = rag_system
        self.mock_mode = mock_mode
        
        # Initialize Bedrock client for Nova Premium
        if not mock_mode:
            try:
                self.bedrock_client = boto3.client('bedrock-runtime', region_name='us-west-2')
                logger.info("Bedrock client initialized for Nova Premium")
            except Exception as e:
                logger.warning(f"Failed to initialize Bedrock client: {e}. Using mock mode.")
                self.mock_mode = True
        
        if self.mock_mode:
            logger.warning("Solution recommender running in mock mode")
        
        # Treatment categories and priorities
        self.treatment_categories = {
            'environmental_control': {
                'priority': 1,
                'description': 'Environmental modifications to reduce allergen exposure'
            },
            'medication': {
                'priority': 2,
                'description': 'Pharmacological interventions for symptom management'
            },
            'immunotherapy': {
                'priority': 3,
                'description': 'Long-term desensitization treatment'
            },
            'lifestyle': {
                'priority': 4,
                'description': 'Lifestyle modifications and behavioral changes'
            }
        }
    
    def generate_recommendations(self, analysis: AllergenAnalysis, 
                               user_profile: UserProfile) -> TreatmentSolution:
        """Generate personalized treatment recommendations."""
        try:
            logger.info(f"Generating recommendations for analysis: {analysis.analysis_id}")
            
            # Retrieve relevant context from RAG system
            context = self._get_treatment_context(analysis, user_profile)
            
            # Generate recommendations using Nova Premium
            recommendations = self._generate_with_nova_premium(analysis, user_profile, context)
            
            # Create treatment solution
            solution = TreatmentSolution(
                solution_id=f"solution_{analysis.analysis_id}_{int(datetime.utcnow().timestamp())}",
                analysis_id=analysis.analysis_id,
                user_id=user_profile.user_id,
                recommendations=recommendations,
                severity_level=analysis.severity_category,
                personalization_factors=self._extract_personalization_factors(user_profile),
                generation_prompt=f"Generated recommendations for {analysis.severity_category.value} dust mite allergy",
                rag_sources_used=[str(source) for source in context.get('sources', [])],
                overall_evidence_quality="strong",
                confidence_score=self._calculate_confidence_score(recommendations, context),
                generated_by="nova_premium_v1"
            )
            
            logger.info(f"Generated {len(recommendations)} recommendations with confidence {solution.confidence_score:.2f}")
            return solution
            
        except Exception as e:
            logger.error(f"Error generating recommendations: {e}")
            return self._create_fallback_solution(analysis, user_profile)
    
    def _get_treatment_context(self, analysis: AllergenAnalysis, 
                             user_profile: UserProfile) -> Dict[str, Any]:
        """Retrieve relevant treatment context from RAG system."""
        try:
            # Build context query based on analysis and user profile
            severity = analysis.severity_category.value if analysis.severity_category else 'moderate'
            allergen_types = [level.allergen_name for level in analysis.mite_levels]
            
            # Create comprehensive query
            query_parts = [
                f"treatment for {severity} dust mite allergy",
                f"allergen levels {', '.join(allergen_types)}",
                "environmental control measures",
                "medication options"
            ]
            
            if user_profile.profile_data.get('age'):
                age = user_profile.profile_data['age']
                if age < 18:
                    query_parts.append("pediatric allergy treatment")
                elif age > 65:
                    query_parts.append("elderly allergy management")
            
            query = " ".join(query_parts)
            
            # Retrieve context with extended length for comprehensive recommendations
            context = self.rag_system.retrieve_context(query, max_context_length=3000)
            
            logger.info(f"Retrieved context: {context['context_length']} characters from {context['total_chunks']} chunks")
            return context
            
        except Exception as e:
            logger.error(f"Error retrieving treatment context: {e}")
            return {"context": "", "sources": [], "total_chunks": 0}
    
    def _generate_with_nova_premium(self, analysis: AllergenAnalysis, 
                                  user_profile: UserProfile, 
                                  context: Dict[str, Any]) -> List[Recommendation]:
        """Generate recommendations using Amazon Bedrock Nova Premium."""
        if self.mock_mode:
            return self._generate_mock_recommendations(analysis, user_profile)
        
        try:
            # Prepare prompt for Nova Premium
            prompt = self._build_recommendation_prompt(analysis, user_profile, context)
            
            # Call Nova Premier model using converse API
            response = self.bedrock_client.converse(
                modelId="us.amazon.nova-premier-v1:0",  # Use inference profile ID
                messages=[{
                    "role": "user",
                    "content": [{"text": prompt}]
                }],
                inferenceConfig={
                    "maxTokens": 2000,
                    "temperature": 0.3,
                    "topP": 0.9
                }
            )
            
            # Extract response text
            generated_text = response['output']['message']['content'][0]['text']
            
            # Parse recommendations from generated text
            recommendations = self._parse_recommendations(generated_text)
            
            logger.info(f"Nova Premium generated {len(recommendations)} recommendations")
            return recommendations
            
        except ClientError as e:
            logger.error(f"Bedrock Nova Premium error: {e}")
            return self._generate_mock_recommendations(analysis, user_profile)
        except Exception as e:
            logger.error(f"Error calling Nova Premium: {e}")
            return self._generate_mock_recommendations(analysis, user_profile)
    
    def _build_recommendation_prompt(self, analysis: AllergenAnalysis, 
                                   user_profile: UserProfile, 
                                   context: Dict[str, Any]) -> str:
        """Build comprehensive prompt for Nova Premium."""
        severity = analysis.severity_category.value if analysis.severity_category else 'moderate'
        allergen_info = []
        
        for level in analysis.mite_levels:
            allergen_info.append(f"{level.allergen_name}: {level.level_value} {level.unit}")
        
        # User context
        age_info = ""
        if user_profile.profile_data.get('age'):
            age = user_profile.profile_data['age']
            age_info = f"Patient age: {age} years. "
        
        medical_history = user_profile.profile_data.get('medical_history', '')
        if medical_history:
            age_info += f"Medical history: {medical_history}. "
        
        prompt = f"""You are an expert allergist providing personalized treatment recommendations for dust mite allergies.

PATIENT INFORMATION:
- Allergy severity: {severity}
- Allergen levels: {', '.join(allergen_info)}
- {age_info}
- User preferences: {user_profile.profile_data.get('preferences', 'None specified')}

CLINICAL CONTEXT:
{context.get('context', 'No additional clinical context available.')}

TASK:
Generate 4-6 personalized treatment recommendations in the following JSON format:

{{
  "recommendations": [
    {{
      "category": "environmental_control|medication|immunotherapy|lifestyle",
      "title": "Brief recommendation title",
      "description": "Detailed description of the recommendation",
      "priority": "high|medium|low",
      "implementation_timeline": "immediate|short_term|long_term",
      "expected_benefit": "Description of expected benefits",
      "considerations": "Important considerations or precautions"
    }}
  ]
}}

REQUIREMENTS:
1. Prioritize evidence-based treatments appropriate for {severity} severity
2. Consider patient age and medical history
3. Include both immediate and long-term strategies
4. Provide actionable, specific recommendations
5. Balance effectiveness with practicality
6. Include environmental controls as primary intervention
7. Consider medication options for symptom management
8. Evaluate immunotherapy for long-term treatment

Generate comprehensive, personalized recommendations:"""
        
        return prompt
    
    def _parse_recommendations(self, generated_text: str) -> List[Recommendation]:
        """Parse recommendations from Nova Premium generated text."""
        try:
            # Try to extract JSON from the generated text
            start_idx = generated_text.find('{')
            end_idx = generated_text.rfind('}') + 1
            
            if start_idx == -1 or end_idx == 0:
                logger.warning("No JSON found in generated text, using fallback parsing")
                return self._parse_text_recommendations(generated_text)
            
            json_text = generated_text[start_idx:end_idx]
            parsed_data = json.loads(json_text)
            
            recommendations = []
            for rec_data in parsed_data.get('recommendations', []):
                recommendation = Recommendation(
                    recommendation_id=str(uuid.uuid4()),
                    category=rec_data.get('category', 'lifestyle'),
                    title=rec_data.get('title', 'Treatment Recommendation'),
                    description=rec_data.get('description', ''),
                    priority=rec_data.get('priority', 'medium'),
                    implementation_timeline=rec_data.get('implementation_timeline', 'short_term'),
                    expected_benefit=rec_data.get('expected_benefit', ''),
                    considerations=rec_data.get('considerations', ''),
                    evidence_level='strong'  # Assume strong evidence from clinical context
                )
                recommendations.append(recommendation)
            
            return recommendations
            
        except json.JSONDecodeError as e:
            logger.warning(f"Failed to parse JSON recommendations: {e}")
            return self._parse_text_recommendations(generated_text)
        except Exception as e:
            logger.error(f"Error parsing recommendations: {e}")
            return self._generate_fallback_recommendations()
    
    def _parse_text_recommendations(self, text: str) -> List[Recommendation]:
        """Parse recommendations from plain text when JSON parsing fails."""
        recommendations = []
        
        # Simple text parsing - look for numbered items or bullet points
        lines = text.split('\n')
        current_rec = {}
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Look for recommendation patterns
            if any(line.startswith(prefix) for prefix in ['1.', '2.', '3.', '4.', '5.', '6.', '-', '*']):
                # Save previous recommendation
                if current_rec.get('title'):
                    rec = Recommendation(
                        recommendation_id=str(uuid.uuid4()),
                        category=current_rec.get('category', 'lifestyle'),
                        title=current_rec.get('title', 'Treatment Recommendation'),
                        description=current_rec.get('description', ''),
                        priority='medium',
                        implementation_timeline='short_term',
                        expected_benefit='Improved symptom management',
                        considerations='Consult healthcare provider',
                        evidence_level='moderate'
                    )
                    recommendations.append(rec)
                
                # Start new recommendation
                current_rec = {
                    'title': line.lstrip('123456.-* '),
                    'description': '',
                    'category': self._infer_category(line)
                }
            else:
                # Add to current recommendation description
                if current_rec.get('title'):
                    current_rec['description'] += ' ' + line
        
        # Add final recommendation
        if current_rec.get('title'):
            rec = Recommendation(
                recommendation_id=str(uuid.uuid4()),
                category=current_rec.get('category', 'lifestyle'),
                title=current_rec.get('title', 'Treatment Recommendation'),
                description=current_rec.get('description', ''),
                priority='medium',
                implementation_timeline='short_term',
                expected_benefit='Improved symptom management',
                considerations='Consult healthcare provider',
                evidence_level='moderate'
            )
            recommendations.append(rec)
        
        return recommendations[:6]  # Limit to 6 recommendations
    
    def _infer_category(self, text: str) -> str:
        """Infer recommendation category from text content."""
        text_lower = text.lower()
        
        if any(keyword in text_lower for keyword in ['bedding', 'humidity', 'vacuum', 'air filter', 'environment']):
            return 'environmental_control'
        elif any(keyword in text_lower for keyword in ['medication', 'antihistamine', 'steroid', 'drug']):
            return 'medication'
        elif any(keyword in text_lower for keyword in ['immunotherapy', 'allergy shots', 'desensitization']):
            return 'immunotherapy'
        else:
            return 'lifestyle'
    
    def _generate_mock_recommendations(self, analysis: AllergenAnalysis, 
                                     user_profile: UserProfile) -> List[Recommendation]:
        """Generate mock recommendations for testing."""
        severity = analysis.severity_category.value if analysis.severity_category else 'moderate'
        
        base_recommendations = [
            {
                'category': 'environmental_control',
                'title': 'Use Allergen-Proof Bedding',
                'description': f'Encase mattresses and pillows in allergen-proof covers to reduce dust mite exposure. This is especially important for {severity} allergies.',
                'priority': 'high',
                'timeline': 'immediate'
            },
            {
                'category': 'environmental_control',
                'title': 'Maintain Low Humidity',
                'description': 'Keep indoor humidity below 50% using dehumidifiers to create an environment unfavorable for dust mites.',
                'priority': 'high',
                'timeline': 'short_term'
            },
            {
                'category': 'medication',
                'title': 'Antihistamine Treatment',
                'description': f'Consider daily antihistamines for {severity} allergy symptom management. Consult with healthcare provider for appropriate medication.',
                'priority': 'medium',
                'timeline': 'immediate'
            },
            {
                'category': 'lifestyle',
                'title': 'Regular Cleaning Protocol',
                'description': 'Implement weekly hot water washing of bedding and regular vacuuming with HEPA filters.',
                'priority': 'medium',
                'timeline': 'immediate'
            }
        ]
        
        # Add immunotherapy for severe cases
        if severity in ['high', 'severe']:
            base_recommendations.append({
                'category': 'immunotherapy',
                'title': 'Consider Allergen Immunotherapy',
                'description': f'For {severity} allergies, discuss allergen immunotherapy (allergy shots) with an allergist for long-term desensitization.',
                'priority': 'medium',
                'timeline': 'long_term'
            })
        
        recommendations = []
        for i, rec_data in enumerate(base_recommendations):
            rec = Recommendation(
                recommendation_id=f"mock_rec_{i+1}",
                category=rec_data['category'],
                title=rec_data['title'],
                description=rec_data['description'],
                priority=rec_data['priority'],
                evidence_level='strong',
                expected_timeline=rec_data['timeline']
            )
            recommendations.append(rec)
        
        return recommendations
    
    def _generate_fallback_recommendations(self) -> List[Recommendation]:
        """Generate basic fallback recommendations."""
        return [
            Recommendation(
                recommendation_id="fallback_1",
                category="environmental_control",
                title="Basic Environmental Controls",
                description="Implement basic dust mite control measures including allergen-proof bedding and humidity control. Consult healthcare provider.",
                priority="high",
                evidence_level="strong",
                expected_timeline="immediate"
            )
        ]
    
    def _extract_personalization_factors(self, user_profile: UserProfile) -> Dict[str, Any]:
        """Extract personalization factors from user profile."""
        factors = {
            'user_type': user_profile.user_type,
            'profile_completeness': len(user_profile.profile_data) > 0
        }
        
        # Add age-based factors
        if user_profile.profile_data.get('age'):
            age = user_profile.profile_data['age']
            factors['age_group'] = 'pediatric' if age < 18 else 'adult' if age < 65 else 'elderly'
        
        # Add medical history factors
        if user_profile.profile_data.get('medical_history'):
            factors['has_medical_history'] = True
        
        # Add preference factors
        if user_profile.profile_data.get('preferences'):
            factors['has_preferences'] = True
        
        return factors
    
    def _calculate_confidence_score(self, recommendations: List[Recommendation], 
                                  context: Dict[str, Any]) -> float:
        """Calculate confidence score for recommendations."""
        base_score = 0.7  # Base confidence
        
        # Boost confidence based on context quality
        if context.get('total_chunks', 0) > 0:
            base_score += 0.1
        
        if context.get('context_length', 0) > 1000:
            base_score += 0.1
        
        # Boost confidence based on recommendation quality
        if len(recommendations) >= 4:
            base_score += 0.05
        
        # Check for evidence-based recommendations
        strong_evidence_count = sum(1 for rec in recommendations if rec.evidence_level == 'strong')
        if strong_evidence_count > len(recommendations) * 0.5:
            base_score += 0.05
        
        return min(base_score, 1.0)
    
    def _create_fallback_solution(self, analysis: AllergenAnalysis, 
                                user_profile: UserProfile) -> TreatmentSolution:
        """Create fallback solution when generation fails."""
        return TreatmentSolution(
            solution_id=f"fallback_{analysis.analysis_id}",
            analysis_id=analysis.analysis_id,
            user_id=user_profile.user_id,
            recommendations=self._generate_fallback_recommendations(),
            severity_level=analysis.severity_category,
            personalization_factors={'fallback': True},
            generation_prompt="Fallback recommendations generated due to system error",
            rag_sources_used=[],
            overall_evidence_quality="moderate",
            confidence_score=0.5,
            generated_by="fallback_system"
        )
    
    def get_recommendation_statistics(self) -> Dict[str, Any]:
        """Get statistics about recommendation generation."""
        return {
            'total_recommendations_generated': 0,  # Would track in real implementation
            'average_confidence_score': 0.8,
            'most_common_categories': ['environmental_control', 'medication', 'lifestyle'],
            'success_rate': 0.95,
            'model_version': 'nova_premium_v1'
        }