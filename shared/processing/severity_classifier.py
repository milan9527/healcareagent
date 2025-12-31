"""
Severity Classification Service for Allergen Analysis.

This service provides detailed severity categorization logic and risk
profile generation based on mite allergen levels and analysis results.
"""

import logging
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from enum import Enum

from ..models import AllergenAnalysis, MiteAllergenLevel, RiskFactor, SeverityLevel

logger = logging.getLogger(__name__)


class RiskCategory(Enum):
    """Risk categories for allergen exposure."""
    ENVIRONMENTAL = "environmental"
    CLINICAL = "clinical"
    LIFESTYLE = "lifestyle"
    SEASONAL = "seasonal"


@dataclass
class SeverityThresholds:
    """Thresholds for severity classification."""
    low_max: float = 2.0
    moderate_max: float = 5.0
    high_max: float = 8.0
    # severe is > high_max


@dataclass
class AllergenThresholds:
    """Specific thresholds for different allergens."""
    der_p1_low: float = 0.35
    der_p1_moderate: float = 3.5
    der_p1_high: float = 17.5
    
    der_p2_low: float = 0.35
    der_p2_moderate: float = 3.5
    der_p2_high: float = 17.5
    
    der_f1_low: float = 0.35
    der_f1_moderate: float = 3.5
    der_f1_high: float = 17.5


@dataclass
class RiskProfile:
    """Comprehensive risk profile for a patient."""
    overall_risk: SeverityLevel
    primary_allergens: List[str]
    risk_factors: List[RiskFactor]
    environmental_score: float
    clinical_score: float
    lifestyle_score: float
    recommendations: List[str]
    monitoring_frequency: str
    treatment_urgency: str


class SeverityClassifier:
    """Service for classifying allergen severity and generating risk profiles."""
    
    def __init__(self):
        """Initialize the severity classifier."""
        self.severity_thresholds = SeverityThresholds()
        self.allergen_thresholds = AllergenThresholds()
        
        # Clinical severity mapping
        self.clinical_severity_map = {
            SeverityLevel.LOW: {
                "description": "Minimal allergic sensitivity",
                "symptoms": "Occasional mild symptoms",
                "treatment": "Environmental controls may be sufficient"
            },
            SeverityLevel.MODERATE: {
                "description": "Moderate allergic sensitivity", 
                "symptoms": "Regular symptoms with exposure",
                "treatment": "Combination of environmental controls and medication"
            },
            SeverityLevel.HIGH: {
                "description": "Significant allergic sensitivity",
                "symptoms": "Frequent symptoms, quality of life impact",
                "treatment": "Comprehensive management including immunotherapy consideration"
            },
            SeverityLevel.SEVERE: {
                "description": "Severe allergic sensitivity",
                "symptoms": "Persistent symptoms, significant impact",
                "treatment": "Aggressive treatment and specialist care required"
            }
        }
    
    def classify_overall_severity(self, analysis: AllergenAnalysis) -> Tuple[SeverityLevel, Dict]:
        """Classify overall severity based on analysis results.
        
        Args:
            analysis: Allergen analysis results
            
        Returns:
            Tuple of (severity_level, classification_details)
        """
        logger.info(f"Classifying severity for analysis {analysis.analysis_id}")
        
        # Get individual allergen severities
        allergen_severities = self._classify_individual_allergens(analysis.mite_levels)
        
        # Calculate composite severity score
        composite_score = self._calculate_composite_score(analysis)
        
        # Determine overall severity
        overall_severity = self._determine_overall_severity(
            composite_score, 
            allergen_severities,
            analysis.overall_score
        )
        
        # Generate classification details
        details = {
            "composite_score": composite_score,
            "allergen_severities": allergen_severities,
            "primary_drivers": self._identify_primary_drivers(analysis.mite_levels),
            "confidence_factors": self._assess_confidence_factors(analysis),
            "clinical_context": self.clinical_severity_map[overall_severity]
        }
        
        logger.info(f"Severity classified as {overall_severity.value} (score: {composite_score:.2f})")
        return overall_severity, details
    
    def generate_risk_profile(self, analysis: AllergenAnalysis) -> RiskProfile:
        """Generate comprehensive risk profile.
        
        Args:
            analysis: Allergen analysis results
            
        Returns:
            RiskProfile object
        """
        logger.info(f"Generating risk profile for analysis {analysis.analysis_id}")
        
        # Classify severity
        overall_risk, severity_details = self.classify_overall_severity(analysis)
        
        # Identify primary allergens
        primary_allergens = self._identify_primary_allergens(analysis.mite_levels)
        
        # Calculate risk scores
        environmental_score = self._calculate_environmental_risk(analysis)
        clinical_score = self._calculate_clinical_risk(analysis)
        lifestyle_score = self._calculate_lifestyle_risk(analysis)
        
        # Generate enhanced risk factors
        enhanced_risk_factors = self._generate_enhanced_risk_factors(
            analysis, environmental_score, clinical_score, lifestyle_score
        )
        
        # Generate recommendations
        recommendations = self._generate_severity_recommendations(overall_risk, severity_details)
        
        # Determine monitoring and treatment urgency
        monitoring_frequency = self._determine_monitoring_frequency(overall_risk)
        treatment_urgency = self._determine_treatment_urgency(overall_risk, clinical_score)
        
        risk_profile = RiskProfile(
            overall_risk=overall_risk,
            primary_allergens=primary_allergens,
            risk_factors=enhanced_risk_factors,
            environmental_score=environmental_score,
            clinical_score=clinical_score,
            lifestyle_score=lifestyle_score,
            recommendations=recommendations,
            monitoring_frequency=monitoring_frequency,
            treatment_urgency=treatment_urgency
        )
        
        logger.info(f"Risk profile generated: {overall_risk.value} risk with {len(recommendations)} recommendations")
        return risk_profile
    
    def _classify_individual_allergens(self, mite_levels: List[MiteAllergenLevel]) -> Dict[str, SeverityLevel]:
        """Classify severity for individual allergens.
        
        Args:
            mite_levels: List of mite allergen levels
            
        Returns:
            Dictionary mapping allergen names to severity levels
        """
        severities = {}
        
        for level in mite_levels:
            allergen_name = level.allergen_name.lower()
            value = level.value
            
            # Get thresholds for specific allergen
            if "der p 1" in allergen_name:
                thresholds = (self.allergen_thresholds.der_p1_low, 
                            self.allergen_thresholds.der_p1_moderate,
                            self.allergen_thresholds.der_p1_high)
            elif "der p 2" in allergen_name:
                thresholds = (self.allergen_thresholds.der_p2_low,
                            self.allergen_thresholds.der_p2_moderate, 
                            self.allergen_thresholds.der_p2_high)
            elif "der f 1" in allergen_name:
                thresholds = (self.allergen_thresholds.der_f1_low,
                            self.allergen_thresholds.der_f1_moderate,
                            self.allergen_thresholds.der_f1_high)
            else:
                # Default thresholds
                thresholds = (0.35, 3.5, 17.5)
            
            # Classify based on thresholds
            if value <= thresholds[0]:
                severity = SeverityLevel.LOW
            elif value <= thresholds[1]:
                severity = SeverityLevel.MODERATE
            elif value <= thresholds[2]:
                severity = SeverityLevel.HIGH
            else:
                severity = SeverityLevel.SEVERE
            
            severities[level.allergen_name] = severity
        
        return severities
    
    def _calculate_composite_score(self, analysis: AllergenAnalysis) -> float:
        """Calculate composite severity score.
        
        Args:
            analysis: Allergen analysis results
            
        Returns:
            Composite score (0-10)
        """
        # Base score from analysis
        base_score = analysis.overall_score
        
        # Adjust based on number of elevated allergens
        elevated_count = sum(1 for level in analysis.mite_levels if level.value > 0.35)
        elevation_bonus = min(elevated_count * 0.5, 2.0)
        
        # Adjust based on confidence
        confidence_factor = analysis.confidence_score
        
        # Adjust based on risk factors
        risk_factor_bonus = min(len(analysis.risk_factors) * 0.3, 1.5)
        
        composite_score = (base_score + elevation_bonus + risk_factor_bonus) * confidence_factor
        
        # Ensure score is within bounds
        return max(0.0, min(10.0, composite_score))
    
    def _determine_overall_severity(
        self, 
        composite_score: float, 
        allergen_severities: Dict[str, SeverityLevel],
        original_score: float
    ) -> SeverityLevel:
        """Determine overall severity level.
        
        Args:
            composite_score: Calculated composite score
            allergen_severities: Individual allergen severities
            original_score: Original analysis score
            
        Returns:
            Overall severity level
        """
        # Check for any severe individual allergens
        if any(sev == SeverityLevel.SEVERE for sev in allergen_severities.values()):
            return SeverityLevel.SEVERE
        
        # Use composite score for classification
        if composite_score <= self.severity_thresholds.low_max:
            return SeverityLevel.LOW
        elif composite_score <= self.severity_thresholds.moderate_max:
            return SeverityLevel.MODERATE
        elif composite_score <= self.severity_thresholds.high_max:
            return SeverityLevel.HIGH
        else:
            return SeverityLevel.SEVERE
    
    def _identify_primary_drivers(self, mite_levels: List[MiteAllergenLevel]) -> List[str]:
        """Identify primary allergens driving severity.
        
        Args:
            mite_levels: List of mite allergen levels
            
        Returns:
            List of primary driver allergen names
        """
        # Sort by level value
        sorted_levels = sorted(mite_levels, key=lambda x: x.value, reverse=True)
        
        # Take top allergens above threshold
        primary_drivers = []
        for level in sorted_levels:
            if level.value > 0.35:  # Above normal threshold
                primary_drivers.append(level.allergen_name)
            if len(primary_drivers) >= 3:  # Limit to top 3
                break
        
        return primary_drivers
    
    def _identify_primary_allergens(self, mite_levels: List[MiteAllergenLevel]) -> List[str]:
        """Identify primary allergens for risk profile.
        
        Args:
            mite_levels: List of mite allergen levels
            
        Returns:
            List of primary allergen names
        """
        return [level.allergen_name for level in mite_levels if level.value > 1.0]
    
    def _assess_confidence_factors(self, analysis: AllergenAnalysis) -> Dict[str, float]:
        """Assess factors affecting confidence in classification.
        
        Args:
            analysis: Allergen analysis results
            
        Returns:
            Dictionary of confidence factors
        """
        factors = {
            "base_confidence": analysis.confidence_score,
            "data_completeness": min(len(analysis.mite_levels) / 4.0, 1.0),  # Expect ~4 allergens
            "risk_factor_support": min(len(analysis.risk_factors) / 3.0, 1.0),
            "score_consistency": 1.0 - abs(analysis.overall_score - 5.0) / 5.0  # Closer to middle = more consistent
        }
        
        factors["overall_confidence"] = sum(factors.values()) / len(factors)
        return factors
    
    def _calculate_environmental_risk(self, analysis: AllergenAnalysis) -> float:
        """Calculate environmental risk score.
        
        Args:
            analysis: Allergen analysis results
            
        Returns:
            Environmental risk score (0-10)
        """
        # Base environmental risk from allergen levels
        max_level = max((level.value for level in analysis.mite_levels), default=0)
        base_risk = min(max_level / 10.0 * 10, 10.0)
        
        # Adjust for environmental risk factors
        env_risk_factors = [rf for rf in analysis.risk_factors 
                          if any(keyword in rf.factor_name.lower() 
                               for keyword in ["dust", "humidity", "bedding", "carpet"])]
        
        env_adjustment = min(len(env_risk_factors) * 1.5, 3.0)
        
        return min(base_risk + env_adjustment, 10.0)
    
    def _calculate_clinical_risk(self, analysis: AllergenAnalysis) -> float:
        """Calculate clinical risk score.
        
        Args:
            analysis: Allergen analysis results
            
        Returns:
            Clinical risk score (0-10)
        """
        # Base clinical risk from overall score
        base_risk = analysis.overall_score
        
        # Adjust for clinical risk factors
        clinical_risk_factors = [rf for rf in analysis.risk_factors
                               if any(keyword in rf.factor_name.lower()
                                    for keyword in ["symptom", "asthma", "rhinitis", "eczema"])]
        
        clinical_adjustment = min(len(clinical_risk_factors) * 2.0, 4.0)
        
        return min(base_risk + clinical_adjustment, 10.0)
    
    def _calculate_lifestyle_risk(self, analysis: AllergenAnalysis) -> float:
        """Calculate lifestyle risk score.
        
        Args:
            analysis: Allergen analysis results
            
        Returns:
            Lifestyle risk score (0-10)
        """
        # Base lifestyle risk from severity
        severity_scores = {
            SeverityLevel.LOW: 2.0,
            SeverityLevel.MODERATE: 4.0,
            SeverityLevel.HIGH: 7.0,
            SeverityLevel.SEVERE: 9.0
        }
        
        base_risk = severity_scores.get(analysis.severity_category, 4.0)
        
        # Adjust for lifestyle risk factors
        lifestyle_risk_factors = [rf for rf in analysis.risk_factors
                                if any(keyword in rf.factor_name.lower()
                                     for keyword in ["exposure", "activity", "work", "home"])]
        
        lifestyle_adjustment = min(len(lifestyle_risk_factors) * 1.0, 2.0)
        
        return min(base_risk + lifestyle_adjustment, 10.0)
    
    def _generate_enhanced_risk_factors(
        self, 
        analysis: AllergenAnalysis,
        environmental_score: float,
        clinical_score: float, 
        lifestyle_score: float
    ) -> List[RiskFactor]:
        """Generate enhanced risk factors with additional context.
        
        Args:
            analysis: Allergen analysis results
            environmental_score: Environmental risk score
            clinical_score: Clinical risk score
            lifestyle_score: Lifestyle risk score
            
        Returns:
            List of enhanced risk factors
        """
        enhanced_factors = list(analysis.risk_factors)  # Start with existing
        
        # Add environmental risk factor if significant
        if environmental_score > 6.0:
            enhanced_factors.append(RiskFactor(
                factor_name="High Environmental Exposure Risk",
                severity_impact="high" if environmental_score > 8.0 else "moderate",
                description=f"Environmental risk score of {environmental_score:.1f}/10 indicates significant dust mite exposure risk"
            ))
        
        # Add clinical risk factor if significant
        if clinical_score > 6.0:
            enhanced_factors.append(RiskFactor(
                factor_name="Elevated Clinical Risk Profile",
                severity_impact="high" if clinical_score > 8.0 else "moderate",
                description=f"Clinical risk score of {clinical_score:.1f}/10 suggests potential for significant symptoms"
            ))
        
        # Add lifestyle risk factor if significant
        if lifestyle_score > 6.0:
            enhanced_factors.append(RiskFactor(
                factor_name="Lifestyle Impact Considerations",
                severity_impact="moderate",
                description=f"Lifestyle risk score of {lifestyle_score:.1f}/10 indicates potential daily life impact"
            ))
        
        return enhanced_factors
    
    def _generate_severity_recommendations(self, severity: SeverityLevel, details: Dict) -> List[str]:
        """Generate recommendations based on severity and details.
        
        Args:
            severity: Overall severity level
            details: Classification details
            
        Returns:
            List of recommendations
        """
        base_recommendations = {
            SeverityLevel.LOW: [
                "Monitor symptoms occasionally",
                "Basic dust control measures sufficient",
                "Consider allergen-proof bedding if symptoms develop"
            ],
            SeverityLevel.MODERATE: [
                "Implement dust mite control measures",
                "Use allergen-proof mattress and pillow covers", 
                "Maintain indoor humidity below 50%",
                "Consider antihistamines for symptom control"
            ],
            SeverityLevel.HIGH: [
                "Comprehensive dust mite avoidance essential",
                "Professional allergen assessment recommended",
                "Consider consultation with allergist",
                "Implement aggressive environmental controls"
            ],
            SeverityLevel.SEVERE: [
                "Immediate comprehensive allergen management required",
                "Urgent allergist consultation recommended",
                "Consider immunotherapy evaluation",
                "Develop comprehensive treatment plan"
            ]
        }
        
        recommendations = base_recommendations[severity].copy()
        
        # Add specific recommendations based on primary drivers
        primary_drivers = details.get("primary_drivers", [])
        if "Der p 1" in primary_drivers:
            recommendations.append("Focus on Der p 1 allergen reduction strategies")
        if "Der p 2" in primary_drivers:
            recommendations.append("Address Der p 2 exposure through targeted interventions")
        
        return recommendations
    
    def _determine_monitoring_frequency(self, severity: SeverityLevel) -> str:
        """Determine monitoring frequency based on severity.
        
        Args:
            severity: Severity level
            
        Returns:
            Monitoring frequency description
        """
        frequency_map = {
            SeverityLevel.LOW: "Annual review recommended",
            SeverityLevel.MODERATE: "Semi-annual monitoring suggested", 
            SeverityLevel.HIGH: "Quarterly assessment recommended",
            SeverityLevel.SEVERE: "Monthly monitoring essential"
        }
        
        return frequency_map[severity]
    
    def _determine_treatment_urgency(self, severity: SeverityLevel, clinical_score: float) -> str:
        """Determine treatment urgency.
        
        Args:
            severity: Severity level
            clinical_score: Clinical risk score
            
        Returns:
            Treatment urgency description
        """
        if severity == SeverityLevel.SEVERE or clinical_score > 8.0:
            return "Urgent - within 1-2 weeks"
        elif severity == SeverityLevel.HIGH or clinical_score > 6.0:
            return "Prompt - within 1 month"
        elif severity == SeverityLevel.MODERATE:
            return "Routine - within 2-3 months"
        else:
            return "As needed - monitor symptoms"