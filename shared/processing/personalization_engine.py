"""
Personalization Engine for Smart Allergen Cartoonizer.
Analyzes patient profiles and customizes treatment recommendations.
"""

import logging
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime, timedelta
from dataclasses import dataclass
from enum import Enum

from ..models import UserProfile, AllergenAnalysis, TreatmentSolution, Recommendation

logger = logging.getLogger(__name__)


class PersonalizationFactor(Enum):
    """Factors that influence personalization."""
    AGE = "age"
    MEDICAL_HISTORY = "medical_history"
    LIFESTYLE = "lifestyle"
    PREFERENCES = "preferences"
    SEVERITY = "severity"
    PREVIOUS_TREATMENTS = "previous_treatments"
    COMPLIANCE_HISTORY = "compliance_history"


@dataclass
class PersonalizationProfile:
    """Patient personalization profile."""
    user_id: str
    age_group: str  # pediatric, adult, elderly
    risk_factors: List[str]
    preferences: Dict[str, Any]
    contraindications: List[str]
    lifestyle_factors: Dict[str, Any]
    treatment_history: List[str]
    compliance_score: float
    personalization_score: float


class PersonalizationEngine:
    """Engine for personalizing treatment recommendations."""
    
    def __init__(self):
        """Initialize the personalization engine."""
        self.age_thresholds = {
            'pediatric': (0, 17),
            'adult': (18, 64),
            'elderly': (65, 120)
        }
        
        self.risk_factor_weights = {
            'asthma': 0.3,
            'eczema': 0.2,
            'food_allergies': 0.15,
            'family_history': 0.1,
            'environmental_sensitivities': 0.15,
            'immune_deficiency': 0.25
        }
        
        self.lifestyle_factors = {
            'pet_ownership': {'weight': 0.2, 'impact': 'increase_environmental'},
            'smoking_household': {'weight': 0.3, 'impact': 'increase_severity'},
            'urban_environment': {'weight': 0.1, 'impact': 'increase_exposure'},
            'travel_frequency': {'weight': 0.1, 'impact': 'compliance_challenge'},
            'work_environment': {'weight': 0.15, 'impact': 'exposure_variation'}
        }
    
    def create_personalization_profile(self, user_profile: UserProfile, 
                                     analysis: AllergenAnalysis) -> PersonalizationProfile:
        """Create comprehensive personalization profile."""
        try:
            logger.info(f"Creating personalization profile for user: {user_profile.user_id}")
            
            # Determine age group
            age_group = self._determine_age_group(user_profile)
            
            # Extract risk factors
            risk_factors = self._extract_risk_factors(user_profile)
            
            # Analyze preferences
            preferences = self._analyze_preferences(user_profile)
            
            # Identify contraindications
            contraindications = self._identify_contraindications(user_profile)
            
            # Assess lifestyle factors
            lifestyle_factors = self._assess_lifestyle_factors(user_profile)
            
            # Analyze treatment history
            treatment_history = self._analyze_treatment_history(user_profile)
            
            # Calculate compliance score
            compliance_score = self._calculate_compliance_score(user_profile)
            
            # Calculate overall personalization score
            personalization_score = self._calculate_personalization_score(
                user_profile, risk_factors, lifestyle_factors
            )
            
            profile = PersonalizationProfile(
                user_id=user_profile.user_id,
                age_group=age_group,
                risk_factors=risk_factors,
                preferences=preferences,
                contraindications=contraindications,
                lifestyle_factors=lifestyle_factors,
                treatment_history=treatment_history,
                compliance_score=compliance_score,
                personalization_score=personalization_score
            )
            
            logger.info(f"Personalization profile created with score: {personalization_score:.2f}")
            return profile
            
        except Exception as e:
            logger.error(f"Error creating personalization profile: {e}")
            return self._create_default_profile(user_profile)
    
    def personalize_recommendations(self, recommendations: List[Recommendation],
                                  personalization_profile: PersonalizationProfile,
                                  analysis: AllergenAnalysis) -> List[Recommendation]:
        """Personalize recommendations based on patient profile."""
        try:
            logger.info(f"Personalizing {len(recommendations)} recommendations")
            
            personalized_recs = []
            
            for rec in recommendations:
                # Create personalized copy
                personalized_rec = self._personalize_single_recommendation(
                    rec, personalization_profile, analysis
                )
                personalized_recs.append(personalized_rec)
            
            # Reorder based on personalization
            personalized_recs = self._reorder_by_personalization(
                personalized_recs, personalization_profile
            )
            
            # Add personalization-specific recommendations
            additional_recs = self._generate_personalized_recommendations(
                personalization_profile, analysis
            )
            personalized_recs.extend(additional_recs)
            
            logger.info(f"Personalization complete: {len(personalized_recs)} recommendations")
            return personalized_recs
            
        except Exception as e:
            logger.error(f"Error personalizing recommendations: {e}")
            return recommendations  # Return original if personalization fails
    
    def _determine_age_group(self, user_profile: UserProfile) -> str:
        """Determine age group from user profile."""
        age = user_profile.profile_data.get('age')
        if not age:
            return 'adult'  # Default assumption
        
        for group, (min_age, max_age) in self.age_thresholds.items():
            if min_age <= age <= max_age:
                return group
        
        return 'adult'
    
    def _extract_risk_factors(self, user_profile: UserProfile) -> List[str]:
        """Extract risk factors from user profile."""
        risk_factors = []
        
        medical_history = user_profile.profile_data.get('medical_history', {})
        if isinstance(medical_history, str):
            # Parse string medical history
            history_lower = medical_history.lower()
            if 'asthma' in history_lower:
                risk_factors.append('asthma')
            if 'eczema' in history_lower or 'dermatitis' in history_lower:
                risk_factors.append('eczema')
            if 'food allerg' in history_lower:
                risk_factors.append('food_allergies')
        elif isinstance(medical_history, dict):
            # Parse structured medical history
            for condition, present in medical_history.items():
                if present and condition.lower() in self.risk_factor_weights:
                    risk_factors.append(condition.lower())
        
        # Check family history
        family_history = user_profile.profile_data.get('family_history', {})
        if family_history and any(family_history.values()):
            risk_factors.append('family_history')
        
        return risk_factors
    
    def _analyze_preferences(self, user_profile: UserProfile) -> Dict[str, Any]:
        """Analyze user preferences for treatment personalization."""
        preferences = user_profile.profile_data.get('preferences', {})
        
        analyzed_prefs = {
            'treatment_preference': preferences.get('treatment_type', 'balanced'),
            'medication_tolerance': preferences.get('medication_preference', 'moderate'),
            'lifestyle_flexibility': preferences.get('lifestyle_changes', 'moderate'),
            'cost_sensitivity': preferences.get('cost_concern', 'moderate'),
            'time_availability': preferences.get('time_commitment', 'moderate')
        }
        
        return analyzed_prefs
    
    def _identify_contraindications(self, user_profile: UserProfile) -> List[str]:
        """Identify contraindications from user profile."""
        contraindications = []
        
        medical_history = user_profile.profile_data.get('medical_history', {})
        medications = user_profile.profile_data.get('current_medications', [])
        
        # Check for medication contraindications
        if isinstance(medications, list):
            for med in medications:
                med_lower = med.lower() if isinstance(med, str) else ''
                if 'beta blocker' in med_lower:
                    contraindications.append('beta_blocker_interaction')
                if 'ace inhibitor' in med_lower:
                    contraindications.append('ace_inhibitor_interaction')
        
        # Check for condition-based contraindications
        if isinstance(medical_history, (str, dict)):
            history_str = str(medical_history).lower()
            if 'pregnancy' in history_str:
                contraindications.append('pregnancy')
            if 'liver disease' in history_str:
                contraindications.append('hepatic_impairment')
            if 'kidney disease' in history_str:
                contraindications.append('renal_impairment')
        
        return contraindications
    
    def _assess_lifestyle_factors(self, user_profile: UserProfile) -> Dict[str, Any]:
        """Assess lifestyle factors affecting treatment."""
        lifestyle_data = user_profile.profile_data.get('lifestyle', {})
        
        factors = {}
        
        for factor, config in self.lifestyle_factors.items():
            factor_present = lifestyle_data.get(factor, False)
            factors[factor] = {
                'present': factor_present,
                'weight': config['weight'],
                'impact': config['impact']
            }
        
        # Calculate lifestyle complexity score
        complexity_score = sum(
            config['weight'] for factor, config in factors.items() 
            if config['present']
        )
        
        factors['complexity_score'] = min(complexity_score, 1.0)
        
        return factors
    
    def _analyze_treatment_history(self, user_profile: UserProfile) -> List[str]:
        """Analyze previous treatment history."""
        treatment_history = user_profile.profile_data.get('treatment_history', [])
        
        if isinstance(treatment_history, str):
            # Parse string treatment history
            history_lower = treatment_history.lower()
            treatments = []
            
            if 'antihistamine' in history_lower:
                treatments.append('antihistamines')
            if 'steroid' in history_lower or 'corticosteroid' in history_lower:
                treatments.append('corticosteroids')
            if 'immunotherapy' in history_lower or 'allergy shot' in history_lower:
                treatments.append('immunotherapy')
            if 'environmental' in history_lower:
                treatments.append('environmental_control')
            
            return treatments
        
        elif isinstance(treatment_history, list):
            return treatment_history
        
        return []
    
    def _calculate_compliance_score(self, user_profile: UserProfile) -> float:
        """Calculate patient compliance score."""
        base_score = 0.7  # Default moderate compliance
        
        # Adjust based on profile completeness
        profile_completeness = len(user_profile.profile_data) / 10  # Assume 10 ideal fields
        base_score += min(profile_completeness * 0.1, 0.1)
        
        # Adjust based on treatment history
        treatment_history = self._analyze_treatment_history(user_profile)
        if len(treatment_history) > 0:
            base_score += 0.1  # Previous treatment engagement
        
        # Adjust based on preferences
        preferences = user_profile.profile_data.get('preferences', {})
        if preferences.get('lifestyle_changes') == 'high':
            base_score += 0.1
        elif preferences.get('lifestyle_changes') == 'low':
            base_score -= 0.1
        
        return max(0.0, min(base_score, 1.0))
    
    def _calculate_personalization_score(self, user_profile: UserProfile,
                                       risk_factors: List[str],
                                       lifestyle_factors: Dict[str, Any]) -> float:
        """Calculate overall personalization score."""
        base_score = 0.5
        
        # Profile completeness factor
        profile_fields = len(user_profile.profile_data)
        completeness_bonus = min(profile_fields / 15, 0.2)  # Up to 0.2 bonus
        
        # Risk factors complexity
        risk_complexity = sum(self.risk_factor_weights.get(rf, 0.1) for rf in risk_factors)
        risk_bonus = min(risk_complexity, 0.2)
        
        # Lifestyle complexity
        lifestyle_complexity = lifestyle_factors.get('complexity_score', 0)
        lifestyle_bonus = min(lifestyle_complexity * 0.1, 0.1)
        
        total_score = base_score + completeness_bonus + risk_bonus + lifestyle_bonus
        return min(total_score, 1.0)
    
    def _personalize_single_recommendation(self, recommendation: Recommendation,
                                         profile: PersonalizationProfile,
                                         analysis: AllergenAnalysis) -> Recommendation:
        """Personalize a single recommendation."""
        # Create copy of recommendation
        personalized = Recommendation(
            recommendation_id=recommendation.recommendation_id,
            category=recommendation.category,
            title=recommendation.title,
            description=recommendation.description,
            priority=recommendation.priority,
            evidence_level=recommendation.evidence_level,
            sources=recommendation.sources,
            implementation_steps=recommendation.implementation_steps,
            expected_timeline=recommendation.expected_timeline,
            cost_estimate=recommendation.cost_estimate,
            effectiveness_rating=recommendation.effectiveness_rating,
            user_feedback=recommendation.user_feedback
        )
        
        # Adjust based on age group
        if profile.age_group == 'pediatric':
            personalized.description += " Consult pediatric allergist for age-appropriate dosing and safety."
            if recommendation.category == 'medication':
                personalized.priority = 'medium'  # More cautious with pediatric medications
        
        elif profile.age_group == 'elderly':
            personalized.description += " Consider potential drug interactions and reduced metabolism in elderly patients."
            if recommendation.category == 'medication':
                personalized.description += " Start with lower doses and monitor closely."
        
        # Adjust based on risk factors
        if 'asthma' in profile.risk_factors:
            if recommendation.category == 'environmental_control':
                personalized.priority = 'high'
                personalized.description += " Particularly important for asthma management."
        
        # Adjust based on contraindications
        for contraindication in profile.contraindications:
            if contraindication == 'pregnancy' and recommendation.category == 'medication':
                personalized.description += " Pregnancy-safe alternatives should be considered."
                personalized.priority = 'low'
        
        # Adjust based on preferences
        if profile.preferences.get('lifestyle_flexibility') == 'low':
            if recommendation.category == 'lifestyle':
                personalized.description += " Consider gradual implementation to improve adherence."
        
        return personalized
    
    def _reorder_by_personalization(self, recommendations: List[Recommendation],
                                   profile: PersonalizationProfile) -> List[Recommendation]:
        """Reorder recommendations based on personalization factors."""
        def personalization_priority(rec: Recommendation) -> Tuple[int, str]:
            # Priority mapping
            priority_map = {'high': 0, 'medium': 1, 'low': 2}
            base_priority = priority_map.get(rec.priority, 1)
            
            # Adjust based on personalization factors
            if profile.age_group == 'pediatric' and rec.category == 'environmental_control':
                base_priority -= 1  # Higher priority for environmental controls in children
            
            if 'asthma' in profile.risk_factors and rec.category == 'environmental_control':
                base_priority -= 1  # Higher priority for asthma patients
            
            if profile.compliance_score < 0.6 and rec.category == 'lifestyle':
                base_priority += 1  # Lower priority for complex lifestyle changes
            
            return (max(0, base_priority), rec.category)
        
        return sorted(recommendations, key=personalization_priority)
    
    def _generate_personalized_recommendations(self, profile: PersonalizationProfile,
                                             analysis: AllergenAnalysis) -> List[Recommendation]:
        """Generate additional personalized recommendations."""
        additional_recs = []
        
        # Age-specific recommendations
        if profile.age_group == 'pediatric':
            rec = Recommendation(
                recommendation_id=f"personalized_pediatric_{profile.user_id}",
                category="lifestyle",
                title="Pediatric-Specific Allergy Management",
                description="Implement child-friendly environmental controls and establish consistent routines for allergy management. Involve parents/caregivers in all treatment decisions.",
                priority="medium",
                evidence_level="strong",
                expected_timeline="short_term"
            )
            additional_recs.append(rec)
        
        # Risk factor-specific recommendations
        if 'asthma' in profile.risk_factors:
            rec = Recommendation(
                recommendation_id=f"personalized_asthma_{profile.user_id}",
                category="environmental_control",
                title="Enhanced Environmental Controls for Asthma",
                description="Implement comprehensive dust mite control measures with focus on bedroom environment and air quality management. Coordinate with asthma management plan.",
                priority="high",
                evidence_level="strong",
                expected_timeline="immediate"
            )
            additional_recs.append(rec)
        
        # Lifestyle-based recommendations
        if profile.lifestyle_factors.get('pet_ownership', {}).get('present'):
            rec = Recommendation(
                recommendation_id=f"personalized_pets_{profile.user_id}",
                category="environmental_control",
                title="Pet-Specific Allergen Management",
                description="Implement strategies to manage both dust mite and pet allergen exposure simultaneously. Balance pet welfare with allergy management needs.",
                priority="medium",
                evidence_level="moderate",
                expected_timeline="short_term"
            )
            additional_recs.append(rec)
        
        return additional_recs
    
    def _create_default_profile(self, user_profile: UserProfile) -> PersonalizationProfile:
        """Create default personalization profile when analysis fails."""
        return PersonalizationProfile(
            user_id=user_profile.user_id,
            age_group='adult',
            risk_factors=[],
            preferences={},
            contraindications=[],
            lifestyle_factors={},
            treatment_history=[],
            compliance_score=0.7,
            personalization_score=0.5
        )
    
    def get_personalization_insights(self, profile: PersonalizationProfile) -> Dict[str, Any]:
        """Get insights about personalization factors."""
        return {
            'personalization_score': profile.personalization_score,
            'key_factors': {
                'age_group': profile.age_group,
                'risk_factor_count': len(profile.risk_factors),
                'contraindication_count': len(profile.contraindications),
                'compliance_score': profile.compliance_score
            },
            'recommendations': {
                'focus_areas': self._identify_focus_areas(profile),
                'caution_areas': profile.contraindications,
                'enhancement_opportunities': self._identify_enhancement_opportunities(profile)
            }
        }
    
    def _identify_focus_areas(self, profile: PersonalizationProfile) -> List[str]:
        """Identify key focus areas for treatment."""
        focus_areas = []
        
        if profile.age_group == 'pediatric':
            focus_areas.append('pediatric_considerations')
        
        if 'asthma' in profile.risk_factors:
            focus_areas.append('respiratory_health')
        
        if profile.compliance_score < 0.6:
            focus_areas.append('adherence_support')
        
        if profile.lifestyle_factors.get('complexity_score', 0) > 0.5:
            focus_areas.append('lifestyle_modification')
        
        return focus_areas
    
    def _identify_enhancement_opportunities(self, profile: PersonalizationProfile) -> List[str]:
        """Identify opportunities to enhance personalization."""
        opportunities = []
        
        if profile.personalization_score < 0.7:
            opportunities.append('collect_additional_profile_data')
        
        if not profile.treatment_history:
            opportunities.append('document_treatment_history')
        
        if not profile.preferences:
            opportunities.append('capture_treatment_preferences')
        
        return opportunities