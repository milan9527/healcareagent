"""
Model validation utilities for the Smart Allergen Cartoonizer system.
"""

from typing import Dict, Any, List, Optional
from datetime import datetime
import json

from .user_profile import UserProfile
from .allergen_report import AllergenReport
from .allergen_analysis import AllergenAnalysis, MiteAllergenLevel, RiskFactor
from .cartoon_profile import CartoonProfile
from .treatment_solution import TreatmentSolution, Recommendation
from .rag_document import RAGDocument, DocumentChunk, DocumentVersion
from .base import ProcessingStatus, SeverityLevel


class ModelValidator:
    """Utility class for validating data models."""
    
    @staticmethod
    def validate_user_profile(data: Dict[str, Any]) -> UserProfile:
        """Validate and create UserProfile instance."""
        try:
            return UserProfile(**data)
        except Exception as e:
            raise ValueError(f"Invalid UserProfile data: {str(e)}")
    
    @staticmethod
    def validate_allergen_report(data: Dict[str, Any]) -> AllergenReport:
        """Validate and create AllergenReport instance."""
        try:
            return AllergenReport(**data)
        except Exception as e:
            raise ValueError(f"Invalid AllergenReport data: {str(e)}")
    
    @staticmethod
    def validate_allergen_analysis(data: Dict[str, Any]) -> AllergenAnalysis:
        """Validate and create AllergenAnalysis instance."""
        try:
            return AllergenAnalysis(**data)
        except Exception as e:
            raise ValueError(f"Invalid AllergenAnalysis data: {str(e)}")
    
    @staticmethod
    def validate_cartoon_profile(data: Dict[str, Any]) -> CartoonProfile:
        """Validate and create CartoonProfile instance."""
        try:
            return CartoonProfile(**data)
        except Exception as e:
            raise ValueError(f"Invalid CartoonProfile data: {str(e)}")
    
    @staticmethod
    def validate_treatment_solution(data: Dict[str, Any]) -> TreatmentSolution:
        """Validate and create TreatmentSolution instance."""
        try:
            return TreatmentSolution(**data)
        except Exception as e:
            raise ValueError(f"Invalid TreatmentSolution data: {str(e)}")
    
    @staticmethod
    def validate_rag_document(data: Dict[str, Any]) -> RAGDocument:
        """Validate and create RAGDocument instance."""
        try:
            return RAGDocument(**data)
        except Exception as e:
            raise ValueError(f"Invalid RAGDocument data: {str(e)}")
    
    @staticmethod
    def create_sample_data() -> Dict[str, Any]:
        """Create sample data for all models for testing."""
        
        # Sample UserProfile
        user_profile = UserProfile(
            user_id="user_123456",
            email="patient@example.com",
            first_name="John",
            last_name="Doe",
            user_type="patient",
            cognito_user_id="cognito_abc123",
            email_verified=True
        )
        
        # Sample AllergenReport
        allergen_report = AllergenReport(
            report_id="report_123456",
            user_id="user_123456",
            file_path="s3://bucket/reports/user_123456/report_123456.pdf",
            file_name="allergy_test_results.pdf",
            file_type="PDF",
            file_size=1024000,
            processing_status=ProcessingStatus.COMPLETED,
            extracted_text="Allergen Test Results...",
            extracted_data={
                "test_date": "2024-01-15",
                "lab_name": "Allergy Lab Inc",
                "allergens": {
                    "dust_mite": "3.2 kU/L",
                    "cat_dander": "0.1 kU/L"
                }
            },
            ocr_confidence=0.95
        )
        
        # Sample MiteAllergenLevel
        mite_level = MiteAllergenLevel(
            allergen_name="Dermatophagoides pteronyssinus",
            value=3.2,
            unit="kU/L",
            reference_range="< 0.35",
            is_elevated=True
        )
        
        # Sample RiskFactor
        risk_factor = RiskFactor(
            factor_name="High dust mite exposure",
            description="Elevated levels indicate significant exposure to dust mites",
            severity_impact="high"
        )
        
        # Sample AllergenAnalysis
        allergen_analysis = AllergenAnalysis(
            analysis_id="analysis_123456",
            report_id="report_123456",
            user_id="user_123456",
            mite_levels=[mite_level],
            severity_category=SeverityLevel.MODERATE,
            overall_score=6.5,
            risk_factors=[risk_factor],
            confidence_score=0.92,
            analysis_method="llm_analysis",
            model_version="1.0"
        )
        
        # Sample CartoonProfile
        cartoon_profile = CartoonProfile(
            profile_id="cartoon_123456",
            user_id="user_123456",
            analysis_id="analysis_123456",
            severity_level=SeverityLevel.MODERATE,
            image_url="https://s3.amazonaws.com/bucket/cartoons/cartoon_123456.png",
            image_path="cartoons/user_123456/cartoon_123456.png",
            generation_prompt="Create a friendly cartoon showing moderate dust mite allergy symptoms"
        )
        
        # Sample Recommendation
        recommendation = Recommendation(
            recommendation_id="rec_123456",
            category="environmental_control",
            title="Use dust mite-proof bedding covers",
            description="Encase mattress, pillows, and box spring in allergen-proof covers",
            priority="high",
            evidence_level="strong",
            sources=["Clinical study on dust mite control", "Allergy guidelines 2024"],
            implementation_steps=[
                "Purchase allergen-proof covers",
                "Wash existing bedding in hot water",
                "Install covers on all bedding"
            ],
            expected_timeline="2-4 weeks for symptom improvement",
            cost_estimate="$100-200"
        )
        
        # Sample TreatmentSolution
        treatment_solution = TreatmentSolution(
            solution_id="solution_123456",
            user_id="user_123456",
            analysis_id="analysis_123456",
            recommendations=[recommendation],
            severity_level=SeverityLevel.MODERATE,
            personalization_factors={
                "age_range": "25-35",
                "living_situation": "apartment",
                "budget_range": "moderate"
            },
            generation_prompt="Generate personalized treatment recommendations",
            overall_evidence_quality="strong",
            confidence_score=0.89,
            rag_sources_used=["Allergy treatment guidelines", "Clinical studies database"]
        )
        
        # Sample DocumentChunk
        document_chunk = DocumentChunk(
            chunk_id="chunk_123456_001",
            content="Dust mite allergies are caused by proteins found in dust mite feces...",
            chunk_index=0,
            start_position=0,
            end_position=500,
            embedding_model="amazon.titan-embed-text-v1"
        )
        
        # Sample DocumentVersion
        document_version = DocumentVersion(
            version_number="1.1",
            change_summary="Updated treatment guidelines based on 2024 research",
            uploaded_by="admin_user_123"
        )
        
        # Sample RAGDocument
        rag_document = RAGDocument(
            document_id="doc_123456",
            title="Clinical Guidelines for Dust Mite Allergy Management",
            content="This document provides comprehensive guidelines...",
            document_type="clinical_guideline",
            category="treatment",
            tags=["dust_mite", "allergy", "treatment", "guidelines"],
            author="American Academy of Allergy",
            publication_date=datetime(2024, 1, 15),
            uploaded_by="admin_user_123",
            is_processed=True,
            chunks=[document_chunk],
            total_chunks=1,
            current_version="1.1",
            versions=[document_version],
            quality_score=0.95,
            relevance_score=0.98
        )
        
        return {
            "user_profile": user_profile,
            "allergen_report": allergen_report,
            "allergen_analysis": allergen_analysis,
            "cartoon_profile": cartoon_profile,
            "treatment_solution": treatment_solution,
            "rag_document": rag_document
        }
    
    @staticmethod
    def validate_all_models() -> bool:
        """Validate that all models can be created and serialized."""
        try:
            sample_data = ModelValidator.create_sample_data()
            
            # Test serialization and deserialization
            for model_name, model_instance in sample_data.items():
                # Test to_dict
                model_dict = model_instance.to_dict()
                
                # Test JSON serialization
                json_str = json.dumps(model_dict, default=str)
                
                # Test from_dict
                model_class = type(model_instance)
                recreated_instance = model_class.from_dict(model_dict)
                
                print(f"✅ {model_name}: Validation successful")
            
            return True
            
        except Exception as e:
            print(f"❌ Model validation failed: {str(e)}")
            return False


def run_validation():
    """Run model validation and print results."""
    print("Running Smart Allergen Cartoonizer model validation...")
    print("=" * 60)
    
    success = ModelValidator.validate_all_models()
    
    print("=" * 60)
    if success:
        print("🎉 All models validated successfully!")
    else:
        print("💥 Model validation failed!")
    
    return success


if __name__ == "__main__":
    run_validation()