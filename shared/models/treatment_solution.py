"""
Treatment Solution data model for the Smart Allergen Cartoonizer system.
"""

from datetime import datetime
from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field, validator
from .base import BaseEntity, SeverityLevel


class Recommendation(BaseModel):
    """Individual treatment recommendation."""
    
    recommendation_id: str = Field(..., description="Unique recommendation identifier")
    category: str = Field(..., description="Recommendation category (medication, lifestyle, etc.)")
    title: str = Field(..., description="Recommendation title")
    description: str = Field(..., description="Detailed recommendation description")
    priority: str = Field(..., description="Priority level (high, medium, low)")
    
    # Evidence and sources
    evidence_level: str = Field(..., description="Evidence level (strong, moderate, weak)")
    sources: List[str] = Field(default_factory=list, description="Evidence sources from RAG")
    
    # Implementation details
    implementation_steps: List[str] = Field(
        default_factory=list,
        description="Step-by-step implementation guide"
    )
    expected_timeline: Optional[str] = Field(None, description="Expected timeline for results")
    cost_estimate: Optional[str] = Field(None, description="Estimated cost range")
    
    # Effectiveness tracking
    effectiveness_rating: Optional[float] = Field(None, description="Effectiveness rating (0-10)")
    user_feedback: Optional[str] = Field(None, description="User feedback on recommendation")
    
    @validator('priority')
    def validate_priority(cls, v):
        """Validate priority level."""
        allowed_priorities = ['high', 'medium', 'low']
        if v.lower() not in allowed_priorities:
            raise ValueError(f'Priority must be one of: {allowed_priorities}')
        return v.lower()
    
    @validator('evidence_level')
    def validate_evidence_level(cls, v):
        """Validate evidence level."""
        allowed_levels = ['strong', 'moderate', 'weak']
        if v.lower() not in allowed_levels:
            raise ValueError(f'Evidence level must be one of: {allowed_levels}')
        return v.lower()
    
    class Config:
        json_schema_extra = {
            "example": {
                "recommendation_id": "rec_123456",
                "category": "environmental_control",
                "title": "Use dust mite-proof bedding covers",
                "description": "Encase mattress, pillows, and box spring in allergen-proof covers",
                "priority": "high",
                "evidence_level": "strong",
                "sources": ["Clinical study on dust mite control", "Allergy guidelines 2024"],
                "implementation_steps": [
                    "Purchase allergen-proof covers",
                    "Wash existing bedding in hot water",
                    "Install covers on all bedding"
                ],
                "expected_timeline": "2-4 weeks for symptom improvement",
                "cost_estimate": "$100-200"
            }
        }


class TreatmentSolution(BaseEntity):
    """Treatment solution model containing personalized recommendations."""
    
    solution_id: str = Field(..., description="Unique solution identifier")
    user_id: str = Field(..., description="User who owns this solution")
    analysis_id: str = Field(..., description="Reference to the analysis that generated this solution")
    
    # Recommendations
    recommendations: List[Recommendation] = Field(
        default_factory=list,
        description="List of personalized recommendations"
    )
    
    # Solution metadata
    severity_level: SeverityLevel = Field(..., description="Severity level this solution addresses")
    personalization_factors: Dict[str, Any] = Field(
        default_factory=dict,
        description="Factors used for personalization"
    )
    
    # AI generation details
    generation_model: str = Field("amazon.nova-premium-v1:0", description="AI model used")
    generation_prompt: str = Field(..., description="Prompt used to generate solutions")
    rag_sources_used: List[str] = Field(
        default_factory=list,
        description="RAG knowledge base sources consulted"
    )
    
    # Evidence and quality
    overall_evidence_quality: str = Field(..., description="Overall evidence quality assessment")
    confidence_score: float = Field(..., description="Solution confidence score (0-1)")
    
    # User interaction
    user_viewed: bool = Field(False, description="Whether user has viewed the solution")
    user_rating: Optional[float] = Field(None, description="User rating of solution (1-5)")
    user_feedback: Optional[str] = Field(None, description="User feedback text")
    
    # Follow-up
    follow_up_scheduled: Optional[datetime] = Field(None, description="Scheduled follow-up date")
    follow_up_completed: bool = Field(False, description="Whether follow-up was completed")
    
    # Timestamps
    generation_timestamp: datetime = Field(default_factory=datetime.utcnow)
    last_updated: Optional[datetime] = Field(None, description="Last update timestamp")
    
    @validator('confidence_score')
    def validate_confidence_score(cls, v):
        """Validate confidence score is between 0 and 1."""
        if not 0 <= v <= 1:
            raise ValueError('Confidence score must be between 0 and 1')
        return v
    
    @validator('user_rating')
    def validate_user_rating(cls, v):
        """Validate user rating is between 1 and 5."""
        if v is not None and not 1 <= v <= 5:
            raise ValueError('User rating must be between 1 and 5')
        return v
    
    class Config:
        """Pydantic configuration."""
        json_schema_extra = {
            "example": {
                "solution_id": "solution_123456",
                "user_id": "user_123456",
                "analysis_id": "analysis_123456",
                "recommendations": [
                    {
                        "recommendation_id": "rec_123456",
                        "category": "environmental_control",
                        "title": "Use dust mite-proof bedding covers",
                        "description": "Encase mattress and pillows in allergen-proof covers",
                        "priority": "high",
                        "evidence_level": "strong"
                    }
                ],
                "severity_level": "moderate",
                "personalization_factors": {
                    "age_range": "25-35",
                    "living_situation": "apartment",
                    "budget_range": "moderate"
                },
                "overall_evidence_quality": "strong",
                "confidence_score": 0.89,
                "rag_sources_used": ["Allergy treatment guidelines", "Clinical studies database"]
            }
        }
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return self.model_dump(mode='json', exclude_none=True)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "TreatmentSolution":
        """Create instance from dictionary."""
        return cls(**data)
    
    def get_high_priority_recommendations(self) -> List[Recommendation]:
        """Get high priority recommendations."""
        return [rec for rec in self.recommendations if rec.priority == "high"]
    
    def get_recommendations_by_category(self, category: str) -> List[Recommendation]:
        """Get recommendations by category."""
        return [rec for rec in self.recommendations if rec.category == category]
    
    def mark_as_viewed(self) -> None:
        """Mark solution as viewed by user."""
        self.user_viewed = True
        self.last_updated = datetime.utcnow()
    
    def add_user_rating(self, rating: float, feedback: Optional[str] = None) -> None:
        """Add user rating and feedback."""
        self.user_rating = rating
        if feedback:
            self.user_feedback = feedback
        self.last_updated = datetime.utcnow()
    
    def get_effectiveness_summary(self) -> Dict[str, Any]:
        """Get summary of solution effectiveness."""
        rated_recommendations = [r for r in self.recommendations if r.effectiveness_rating is not None]
        
        if not rated_recommendations:
            return {"average_effectiveness": None, "total_recommendations": len(self.recommendations)}
        
        avg_effectiveness = sum(r.effectiveness_rating for r in rated_recommendations) / len(rated_recommendations)
        
        return {
            "average_effectiveness": round(avg_effectiveness, 2),
            "total_recommendations": len(self.recommendations),
            "rated_recommendations": len(rated_recommendations),
            "user_rating": self.user_rating,
            "confidence_score": self.confidence_score
        }