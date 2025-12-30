"""
Allergen Report data model for the Smart Allergen Cartoonizer system.
"""

from datetime import datetime
from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field, validator
from .base import BaseEntity, ProcessingStatus


class AllergenReport(BaseEntity):
    """Allergen test report model."""
    
    report_id: str = Field(..., description="Unique report identifier")
    user_id: str = Field(..., description="User who uploaded the report")
    
    # File information
    file_path: str = Field(..., description="S3 path to the original file")
    file_name: str = Field(..., description="Original filename")
    file_type: str = Field(..., description="File type (PDF, JPG, PNG)")
    file_size: int = Field(..., description="File size in bytes")
    
    # Processing status
    processing_status: ProcessingStatus = Field(
        ProcessingStatus.PENDING,
        description="Current processing status"
    )
    
    # Extracted content
    extracted_text: Optional[str] = Field(None, description="Extracted text content")
    extracted_data: Dict[str, Any] = Field(
        default_factory=dict,
        description="Structured data extracted from report"
    )
    
    # OCR information
    ocr_confidence: Optional[float] = Field(None, description="OCR confidence score")
    ocr_method: Optional[str] = Field(None, description="OCR method used")
    
    # Processing timestamps
    upload_timestamp: datetime = Field(default_factory=datetime.utcnow)
    processing_started: Optional[datetime] = Field(None)
    processing_completed: Optional[datetime] = Field(None)
    
    # Error handling
    error_message: Optional[str] = Field(None, description="Error message if processing failed")
    retry_count: int = Field(0, description="Number of processing retries")
    
    # Analysis results reference
    analysis_id: Optional[str] = Field(None, description="Reference to analysis results")
    
    @validator('file_type')
    def validate_file_type(cls, v):
        """Validate file type."""
        allowed_types = ['PDF', 'JPG', 'JPEG', 'PNG']
        if v.upper() not in allowed_types:
            raise ValueError(f'File type must be one of: {allowed_types}')
        return v.upper()
    
    @validator('file_size')
    def validate_file_size(cls, v):
        """Validate file size (max 50MB)."""
        max_size = 50 * 1024 * 1024  # 50MB
        if v > max_size:
            raise ValueError(f'File size cannot exceed {max_size} bytes')
        return v
    
    class Config:
        """Pydantic configuration."""
        json_schema_extra = {
            "example": {
                "report_id": "report_123456",
                "user_id": "user_123456",
                "file_path": "s3://bucket/reports/user_123456/report_123456.pdf",
                "file_name": "allergy_test_results.pdf",
                "file_type": "PDF",
                "file_size": 1024000,
                "processing_status": "completed",
                "extracted_text": "Allergen Test Results...",
                "extracted_data": {
                    "test_date": "2024-01-15",
                    "lab_name": "Allergy Lab Inc",
                    "allergens": {
                        "dust_mite": "3.2 kU/L",
                        "cat_dander": "0.1 kU/L"
                    }
                },
                "ocr_confidence": 0.95
            }
        }
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return self.model_dump(mode='json', exclude_none=True)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "AllergenReport":
        """Create instance from dictionary."""
        return cls(**data)
    
    def is_processed(self) -> bool:
        """Check if report has been processed."""
        return self.processing_status == ProcessingStatus.COMPLETED
    
    def is_failed(self) -> bool:
        """Check if report processing failed."""
        return self.processing_status == ProcessingStatus.FAILED
    
    def get_processing_duration(self) -> Optional[float]:
        """Get processing duration in seconds."""
        if self.processing_started and self.processing_completed:
            return (self.processing_completed - self.processing_started).total_seconds()
        return None
    
    def extract_allergen_levels(self) -> Dict[str, str]:
        """Extract allergen levels from extracted data."""
        return self.extracted_data.get("allergens", {})