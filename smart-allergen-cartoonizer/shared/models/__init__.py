"""
Shared data models for the Smart Allergen Cartoonizer system.
"""

from .base import BaseEntity, ProcessingStatus, SeverityLevel
from .user_profile import UserProfile
from .allergen_report import AllergenReport
from .allergen_analysis import AllergenAnalysis, MiteAllergenLevel, RiskFactor
from .cartoon_profile import CartoonProfile
from .treatment_solution import TreatmentSolution, Recommendation
from .rag_document import RAGDocument, DocumentChunk, DocumentVersion

__all__ = [
    # Base classes and enums
    "BaseEntity",
    "ProcessingStatus", 
    "SeverityLevel",
    
    # Main models
    "UserProfile",
    "AllergenReport", 
    "AllergenAnalysis",
    "CartoonProfile",
    "TreatmentSolution",
    "RAGDocument",
    
    # Sub-models
    "MiteAllergenLevel",
    "RiskFactor",
    "Recommendation",
    "DocumentChunk",
    "DocumentVersion"
]