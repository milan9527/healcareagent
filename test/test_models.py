"""
Test script to validate all data models.
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'shared'))

from datetime import datetime
import json

from models.user_profile import UserProfile
from models.allergen_report import AllergenReport
from models.allergen_analysis import AllergenAnalysis, MiteAllergenLevel, RiskFactor
from models.cartoon_profile import CartoonProfile
from models.treatment_solution import TreatmentSolution, Recommendation
from models.rag_document import RAGDocument, DocumentChunk, DocumentVersion
from models.base import ProcessingStatus, SeverityLevel


def test_models():
    """Test all data models."""
    print("Testing Smart Allergen Cartoonizer data models...")
    print("=" * 60)
    
    try:
        # Test UserProfile
        user_profile = UserProfile(
            user_id="user_123456",
            email="patient@example.com",
            first_name="John",
            last_name="Doe",
            user_type="patient",
            cognito_user_id="cognito_abc123",
            email_verified=True
        )
        print("✅ UserProfile: Created successfully")
        
        # Test AllergenReport
        allergen_report = AllergenReport(
            report_id="report_123456",
            user_id="user_123456",
            file_path="s3://bucket/reports/user_123456/report_123456.pdf",
            file_name="allergy_test_results.pdf",
            file_type="PDF",
            file_size=1024000,
            processing_status=ProcessingStatus.COMPLETED
        )
        print("✅ AllergenReport: Created successfully")
        
        # Test MiteAllergenLevel
        mite_level = MiteAllergenLevel(
            allergen_name="Dermatophagoides pteronyssinus",
            value=3.2,
            unit="kU/L",
            reference_range="< 0.35",
            is_elevated=True
        )
        print("✅ MiteAllergenLevel: Created successfully")
        
        # Test RiskFactor
        risk_factor = RiskFactor(
            factor_name="High dust mite exposure",
            description="Elevated levels indicate significant exposure to dust mites",
            severity_impact="high"
        )
        print("✅ RiskFactor: Created successfully")
        
        # Test AllergenAnalysis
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
        print("✅ AllergenAnalysis: Created successfully")
        
        # Test CartoonProfile
        cartoon_profile = CartoonProfile(
            profile_id="cartoon_123456",
            user_id="user_123456",
            analysis_id="analysis_123456",
            severity_level=SeverityLevel.MODERATE,
            image_url="https://s3.amazonaws.com/bucket/cartoons/cartoon_123456.png",
            image_path="cartoons/user_123456/cartoon_123456.png",
            generation_prompt="Create a friendly cartoon showing moderate dust mite allergy symptoms"
        )
        print("✅ CartoonProfile: Created successfully")
        
        # Test Recommendation
        recommendation = Recommendation(
            recommendation_id="rec_123456",
            category="environmental_control",
            title="Use dust mite-proof bedding covers",
            description="Encase mattress, pillows, and box spring in allergen-proof covers",
            priority="high",
            evidence_level="strong"
        )
        print("✅ Recommendation: Created successfully")
        
        # Test TreatmentSolution
        treatment_solution = TreatmentSolution(
            solution_id="solution_123456",
            user_id="user_123456",
            analysis_id="analysis_123456",
            recommendations=[recommendation],
            severity_level=SeverityLevel.MODERATE,
            generation_prompt="Generate personalized treatment recommendations",
            overall_evidence_quality="strong",
            confidence_score=0.89
        )
        print("✅ TreatmentSolution: Created successfully")
        
        # Test DocumentChunk
        document_chunk = DocumentChunk(
            chunk_id="chunk_123456_001",
            content="Dust mite allergies are caused by proteins found in dust mite feces...",
            chunk_index=0,
            start_position=0,
            end_position=500
        )
        print("✅ DocumentChunk: Created successfully")
        
        # Test DocumentVersion
        document_version = DocumentVersion(
            version_number="1.1",
            change_summary="Updated treatment guidelines based on 2024 research",
            uploaded_by="admin_user_123"
        )
        print("✅ DocumentVersion: Created successfully")
        
        # Test RAGDocument
        rag_document = RAGDocument(
            document_id="doc_123456",
            title="Clinical Guidelines for Dust Mite Allergy Management",
            content="This document provides comprehensive guidelines...",
            document_type="clinical_guideline",
            category="treatment",
            uploaded_by="admin_user_123"
        )
        print("✅ RAGDocument: Created successfully")
        
        # Test serialization
        models_to_test = [
            ("UserProfile", user_profile),
            ("AllergenReport", allergen_report),
            ("AllergenAnalysis", allergen_analysis),
            ("CartoonProfile", cartoon_profile),
            ("TreatmentSolution", treatment_solution),
            ("RAGDocument", rag_document)
        ]
        
        print("\nTesting serialization...")
        for model_name, model_instance in models_to_test:
            # Test to_dict
            model_dict = model_instance.to_dict()
            
            # Test JSON serialization
            json_str = json.dumps(model_dict, default=str)
            
            # Test from_dict
            model_class = type(model_instance)
            recreated_instance = model_class.from_dict(model_dict)
            
            print(f"✅ {model_name}: Serialization successful")
        
        print("=" * 60)
        print("🎉 All models validated successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Model validation failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    test_models()