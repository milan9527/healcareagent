"""
Cartoon Profile data model for the Smart Allergen Cartoonizer system.
"""

from datetime import datetime
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field, HttpUrl
from .base import BaseEntity, SeverityLevel


class CartoonProfile(BaseEntity):
    """Cartoon profile model for patient visualizations."""
    
    profile_id: str = Field(..., description="Unique cartoon profile identifier")
    user_id: str = Field(..., description="User who owns this cartoon profile")
    analysis_id: str = Field(..., description="Reference to the analysis that generated this cartoon")
    
    # Severity and visual representation
    severity_level: SeverityLevel = Field(..., description="Allergy severity level")
    
    # Image information
    image_url: str = Field(..., description="S3 URL to the generated cartoon image")
    image_path: str = Field(..., description="S3 path to the cartoon image")
    thumbnail_url: Optional[str] = Field(None, description="S3 URL to thumbnail image")
    
    # Generation details
    generation_prompt: str = Field(..., description="Prompt used to generate the cartoon")
    generation_model: str = Field("amazon.nova-canvas-v1:0", description="AI model used for generation")
    generation_parameters: Dict[str, Any] = Field(
        default_factory=dict,
        description="Parameters used for image generation"
    )
    
    # Visual characteristics
    visual_elements: Dict[str, Any] = Field(
        default_factory=dict,
        description="Description of visual elements in the cartoon"
    )
    
    # Template information (if pre-generated)
    is_template: bool = Field(False, description="Whether this is a pre-generated template")
    template_category: Optional[str] = Field(None, description="Template category if applicable")
    
    # Usage tracking
    view_count: int = Field(0, description="Number of times this cartoon has been viewed")
    last_viewed: Optional[datetime] = Field(None, description="Last time cartoon was viewed")
    
    # Generation metadata
    generation_timestamp: datetime = Field(default_factory=datetime.utcnow)
    generation_duration: Optional[float] = Field(None, description="Generation time in seconds")
    
    class Config:
        """Pydantic configuration."""
        json_schema_extra = {
            "example": {
                "profile_id": "cartoon_123456",
                "user_id": "user_123456",
                "analysis_id": "analysis_123456",
                "severity_level": "moderate",
                "image_url": "https://s3.amazonaws.com/bucket/cartoons/cartoon_123456.png",
                "image_path": "cartoons/user_123456/cartoon_123456.png",
                "generation_prompt": "Create a friendly cartoon showing moderate dust mite allergy symptoms",
                "generation_parameters": {
                    "style": "friendly",
                    "color_scheme": "warm",
                    "complexity": "moderate"
                },
                "visual_elements": {
                    "character": "friendly person",
                    "symptoms": ["sneezing", "watery eyes"],
                    "environment": "bedroom with dust mites"
                },
                "is_template": False,
                "view_count": 5
            }
        }
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return self.model_dump(mode='json', exclude_none=True)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "CartoonProfile":
        """Create instance from dictionary."""
        return cls(**data)
    
    def increment_view_count(self) -> None:
        """Increment view count and update last viewed timestamp."""
        self.view_count += 1
        self.last_viewed = datetime.utcnow()
    
    def get_severity_color(self) -> str:
        """Get color associated with severity level."""
        colors = {
            SeverityLevel.LOW: "#4CAF50",      # Green
            SeverityLevel.MODERATE: "#FF9800", # Orange
            SeverityLevel.HIGH: "#F44336",     # Red
            SeverityLevel.SEVERE: "#9C27B0"    # Purple
        }
        return colors.get(self.severity_level, "#757575")  # Default gray
    
    def get_display_title(self) -> str:
        """Get display title for the cartoon."""
        return f"{self.severity_level.title()} Allergy Profile"
    
    def is_recently_generated(self, hours: int = 24) -> bool:
        """Check if cartoon was generated recently."""
        if not self.generation_timestamp:
            return False
        
        time_diff = datetime.utcnow() - self.generation_timestamp
        return time_diff.total_seconds() < (hours * 3600)
    
    def get_generation_summary(self) -> Dict[str, Any]:
        """Get summary of generation details."""
        return {
            "model": self.generation_model,
            "timestamp": self.generation_timestamp,
            "duration": self.generation_duration,
            "severity": self.severity_level,
            "is_template": self.is_template
        }