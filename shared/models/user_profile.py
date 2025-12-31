"""
User Profile data model for the Smart Allergen Cartoonizer system.
"""

from datetime import datetime
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field, EmailStr
from .base import BaseEntity


class UserProfile(BaseEntity):
    """User profile model for patients and administrators."""
    
    user_id: str = Field(..., description="Unique user identifier")
    email: EmailStr = Field(..., description="User email address")
    first_name: Optional[str] = Field(None, description="User first name")
    last_name: Optional[str] = Field(None, description="User last name")
    user_type: str = Field(..., description="User type: patient or administrator")
    cognito_user_id: str = Field(..., description="Cognito user pool ID")
    
    # Privacy and preferences
    privacy_settings: Dict[str, Any] = Field(
        default_factory=dict,
        description="User privacy preferences and settings"
    )
    
    # Profile data
    profile_data: Dict[str, Any] = Field(
        default_factory=dict,
        description="Additional profile information"
    )
    
    # Timestamps
    last_login: Optional[datetime] = Field(None, description="Last login timestamp")
    email_verified: bool = Field(False, description="Email verification status")
    is_active: bool = Field(True, description="Account active status")
    
    class Config:
        """Pydantic configuration."""
        json_schema_extra = {
            "example": {
                "user_id": "user_123456",
                "email": "patient@example.com",
                "first_name": "John",
                "last_name": "Doe",
                "user_type": "patient",
                "cognito_user_id": "cognito_abc123",
                "privacy_settings": {
                    "data_sharing": False,
                    "marketing_emails": False
                },
                "profile_data": {
                    "age_range": "25-35",
                    "location": "Seattle, WA"
                },
                "email_verified": True,
                "is_active": True
            }
        }
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return self.model_dump(mode='json', exclude_none=True)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "UserProfile":
        """Create instance from dictionary."""
        return cls(**data)
    
    def get_display_name(self) -> str:
        """Get user display name."""
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        elif self.first_name:
            return self.first_name
        else:
            return self.email.split("@")[0]
    
    def is_patient(self) -> bool:
        """Check if user is a patient."""
        return self.user_type == "patient"
    
    def is_administrator(self) -> bool:
        """Check if user is an administrator."""
        return self.user_type == "administrator"