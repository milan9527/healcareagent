"""
RAG Document data model for the Smart Allergen Cartoonizer system.
"""

from datetime import datetime
from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field, validator
from .base import BaseEntity


class DocumentChunk(BaseModel):
    """Document chunk for vector storage."""
    
    chunk_id: str = Field(..., description="Unique chunk identifier")
    content: str = Field(..., description="Chunk text content")
    chunk_index: int = Field(..., description="Index of chunk within document")
    start_position: int = Field(..., description="Start position in original document")
    end_position: int = Field(..., description="End position in original document")
    
    # Vector embedding
    embedding: Optional[List[float]] = Field(None, description="Vector embedding for this chunk")
    embedding_model: Optional[str] = Field(None, description="Model used for embedding")
    
    class Config:
        json_schema_extra = {
            "example": {
                "chunk_id": "chunk_123456_001",
                "content": "Dust mite allergies are caused by proteins found in dust mite feces...",
                "chunk_index": 0,
                "start_position": 0,
                "end_position": 500,
                "embedding_model": "amazon.titan-embed-text-v1"
            }
        }


class DocumentVersion(BaseModel):
    """Document version information."""
    
    version_number: str = Field(..., description="Version number (e.g., 1.0, 1.1)")
    version_date: datetime = Field(default_factory=datetime.utcnow)
    change_summary: str = Field(..., description="Summary of changes in this version")
    uploaded_by: str = Field(..., description="User who uploaded this version")
    
    class Config:
        json_schema_extra = {
            "example": {
                "version_number": "1.1",
                "change_summary": "Updated treatment guidelines based on 2024 research",
                "uploaded_by": "admin_user_123"
            }
        }


class RAGDocument(BaseEntity):
    """RAG knowledge base document model."""
    
    document_id: str = Field(..., description="Unique document identifier")
    title: str = Field(..., description="Document title")
    content: str = Field(..., description="Full document content")
    
    # Document classification
    document_type: str = Field(..., description="Type of document (guideline, research, etc.)")
    category: str = Field(..., description="Document category (treatment, diagnosis, etc.)")
    tags: List[str] = Field(default_factory=list, description="Document tags for categorization")
    
    # Source information
    source_url: Optional[str] = Field(None, description="Original source URL")
    author: Optional[str] = Field(None, description="Document author")
    publication_date: Optional[datetime] = Field(None, description="Original publication date")
    
    # Upload information
    uploaded_by: str = Field(..., description="User who uploaded the document")
    upload_timestamp: datetime = Field(default_factory=datetime.utcnow)
    file_path: Optional[str] = Field(None, description="S3 path to original file")
    
    # Processing information
    is_processed: bool = Field(False, description="Whether document has been processed for RAG")
    processing_status: str = Field("pending", description="Processing status")
    chunks: List[DocumentChunk] = Field(default_factory=list, description="Document chunks")
    
    # Vector information
    total_chunks: int = Field(0, description="Total number of chunks")
    embedding_model: str = Field("amazon.titan-embed-text-v1", description="Embedding model used")
    
    # Version control
    current_version: str = Field("1.0", description="Current version number")
    versions: List[DocumentVersion] = Field(default_factory=list, description="Version history")
    
    # Usage statistics
    query_count: int = Field(0, description="Number of times document was queried")
    last_queried: Optional[datetime] = Field(None, description="Last query timestamp")
    
    # Quality metrics
    quality_score: Optional[float] = Field(None, description="Document quality score (0-1)")
    relevance_score: Optional[float] = Field(None, description="Relevance score for allergy domain")
    
    @validator('document_type')
    def validate_document_type(cls, v):
        """Validate document type."""
        allowed_types = [
            'clinical_guideline', 'research_paper', 'treatment_protocol',
            'diagnostic_criteria', 'patient_education', 'drug_information',
            'case_study', 'review_article', 'meta_analysis'
        ]
        if v not in allowed_types:
            raise ValueError(f'Document type must be one of: {allowed_types}')
        return v
    
    @validator('category')
    def validate_category(cls, v):
        """Validate document category."""
        allowed_categories = [
            'treatment', 'diagnosis', 'prevention', 'epidemiology',
            'pathophysiology', 'pharmacology', 'immunology', 'pediatric',
            'adult', 'environmental_control', 'immunotherapy'
        ]
        if v not in allowed_categories:
            raise ValueError(f'Category must be one of: {allowed_categories}')
        return v
    
    class Config:
        """Pydantic configuration."""
        json_schema_extra = {
            "example": {
                "document_id": "doc_123456",
                "title": "Clinical Guidelines for Dust Mite Allergy Management",
                "content": "This document provides comprehensive guidelines...",
                "document_type": "clinical_guideline",
                "category": "treatment",
                "tags": ["dust_mite", "allergy", "treatment", "guidelines"],
                "author": "American Academy of Allergy",
                "publication_date": "2024-01-15T00:00:00Z",
                "uploaded_by": "admin_user_123",
                "is_processed": True,
                "total_chunks": 25,
                "current_version": "1.0",
                "quality_score": 0.95,
                "relevance_score": 0.98
            }
        }
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return self.model_dump(mode='json', exclude_none=True)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "RAGDocument":
        """Create instance from dictionary."""
        return cls(**data)
    
    def add_version(self, version_number: str, change_summary: str, uploaded_by: str) -> None:
        """Add new version to document."""
        version = DocumentVersion(
            version_number=version_number,
            change_summary=change_summary,
            uploaded_by=uploaded_by
        )
        self.versions.append(version)
        self.current_version = version_number
        self.updated_at = datetime.utcnow()
    
    def increment_query_count(self) -> None:
        """Increment query count and update last queried timestamp."""
        self.query_count += 1
        self.last_queried = datetime.utcnow()
    
    def get_latest_version(self) -> Optional[DocumentVersion]:
        """Get the latest version information."""
        if not self.versions:
            return None
        return max(self.versions, key=lambda v: v.version_date)
    
    def is_recently_updated(self, days: int = 30) -> bool:
        """Check if document was updated recently."""
        if not self.updated_at:
            return False
        
        time_diff = datetime.utcnow() - self.updated_at
        return time_diff.days <= days
    
    def get_chunk_by_id(self, chunk_id: str) -> Optional[DocumentChunk]:
        """Get specific chunk by ID."""
        for chunk in self.chunks:
            if chunk.chunk_id == chunk_id:
                return chunk
        return None
    
    def get_processing_summary(self) -> Dict[str, Any]:
        """Get summary of document processing status."""
        return {
            "document_id": self.document_id,
            "title": self.title,
            "is_processed": self.is_processed,
            "processing_status": self.processing_status,
            "total_chunks": self.total_chunks,
            "embedding_model": self.embedding_model,
            "quality_score": self.quality_score,
            "query_count": self.query_count
        }