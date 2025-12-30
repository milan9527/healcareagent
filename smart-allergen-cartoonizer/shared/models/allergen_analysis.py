"""
Allergen Analysis data model for the Smart Allergen Cartoonizer system.
"""

from datetime import datetime
from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field, validator
from .base import BaseEntity, SeverityLevel


class MiteAllergenLevel(BaseModel):
    """Mite allergen level measurement."""
    
    allergen_name: str = Field(..., description="Name of the mite allergen")
    value: float = Field(..., description="Measured value")
    unit: str = Field(..., description="Unit of measurement (e.g., kU/L)")
    reference_range: str = Field(..., description="Normal reference range")
    is_elevated: bool = Field(..., description="Whether level is elevated")
    
    class Config:
        json_schema_extra = {
            "example": {
                "allergen_name": "Dermatophagoides pteronyssinus",
                "value": 3.2,
                "unit": "kU/L",
                "reference_range": "< 0.35",
                "is_elevated": True
            }
        }


class RiskFactor(BaseModel):
    """Risk factor identified in analysis."""
    
    factor_name: str = Field(..., description="Name of the risk factor")
    description: str = Field(..., description="Description of the risk factor")
    severity_impact: str = Field(..., description="Impact on severity (low/medium/high)")
    
    class Config:
        json_schema_extra = {
            "example": {
                "factor_name": "High dust mite exposure",
                "description": "Elevated levels indicate significant exposure to dust mites",
                "severity_impact": "high"
            }
        }


class AllergenAnalysis(BaseEntity):
    """Allergen analysis results model."""
    
    analysis_id: str = Field(..., description="Unique analysis identifier")
    report_id: str = Field(..., description="Reference to the source report")
    user_id: str = Field(..., description="User who owns this analysis")
    
    # Mite allergen levels
    mite_levels: List[MiteAllergenLevel] = Field(
        default_factory=list,
        description="Detailed mite allergen measurements"
    )
    
    # Overall assessment
    severity_category: SeverityLevel = Field(..., description="Overall severity assessment")
    overall_score: float = Field(..., description="Overall allergy score (0-10)")
    
    # Risk factors
    risk_factors: List[RiskFactor] = Field(
        default_factory=list,
        description="Identified risk factors"
    )
    
    # Analysis metadata
    confidence_score: float = Field(..., description="Analysis confidence (0-1)")
    analysis_method: str = Field(..., description="Analysis method used")
    model_version: str = Field(..., description="AI model version used")
    
    # Timestamps
    analysis_timestamp: datetime = Field(default_factory=datetime.utcnow)
    
    # AI model details
    llm_model: str = Field("amazon.nova-pro-v1:0", description="LLM model used")
    prompt_version: str = Field("1.0", description="Prompt template version")
    
    # Raw AI response
    raw_analysis: Dict[str, Any] = Field(
        default_factory=dict,
        description="Raw analysis response from AI model"
    )
    
    @validator('overall_score')
    def validate_overall_score(cls, v):
        """Validate overall score is between 0 and 10."""
        if not 0 <= v <= 10:
            raise ValueError('Overall score must be between 0 and 10')
        return v
    
    @validator('confidence_score')
    def validate_confidence_score(cls, v):
        """Validate confidence score is between 0 and 1."""
        if not 0 <= v <= 1:
            raise ValueError('Confidence score must be between 0 and 1')
        return v
    
    class Config:
        """Pydantic configuration."""
        json_schema_extra = {
            "example": {
                "analysis_id": "analysis_123456",
                "report_id": "report_123456",
                "user_id": "user_123456",
                "mite_levels": [
                    {
                        "allergen_name": "Dermatophagoides pteronyssinus",
                        "value": 3.2,
                        "unit": "kU/L",
                        "reference_range": "< 0.35",
                        "is_elevated": True
                    }
                ],
                "severity_category": "moderate",
                "overall_score": 6.5,
                "risk_factors": [
                    {
                        "factor_name": "High dust mite exposure",
                        "description": "Elevated levels indicate significant exposure",
                        "severity_impact": "high"
                    }
                ],
                "confidence_score": 0.92,
                "analysis_method": "llm_analysis",
                "model_version": "1.0"
            }
        }
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return self.model_dump(mode='json', exclude_none=True)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "AllergenAnalysis":
        """Create instance from dictionary."""
        return cls(**data)
    
    def get_highest_mite_level(self) -> Optional[MiteAllergenLevel]:
        """Get the highest mite allergen level."""
        if not self.mite_levels:
            return None
        return max(self.mite_levels, key=lambda x: x.value)
    
    def get_elevated_allergens(self) -> List[MiteAllergenLevel]:
        """Get list of elevated allergen levels."""
        return [level for level in self.mite_levels if level.is_elevated]
    
    def is_high_risk(self) -> bool:
        """Check if analysis indicates high risk."""
        return self.severity_category in [SeverityLevel.HIGH, SeverityLevel.SEVERE]
    
    def get_severity_description(self) -> str:
        """Get human-readable severity description."""
        descriptions = {
            SeverityLevel.LOW: "Low allergy risk - minimal symptoms expected",
            SeverityLevel.MODERATE: "Moderate allergy risk - some symptoms may occur",
            SeverityLevel.HIGH: "High allergy risk - significant symptoms likely",
            SeverityLevel.SEVERE: "Severe allergy risk - immediate attention recommended"
        }
        return descriptions.get(self.severity_category, "Unknown severity level")