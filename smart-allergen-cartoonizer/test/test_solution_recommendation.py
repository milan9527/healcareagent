#!/usr/bin/env python3
"""
Test suite for Solution Recommendation system.
Tests solution generation and personalization functionality.
"""

import sys
import os
from datetime import datetime

# Add the parent directory to the path to import shared modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from shared.processing import (
    SolutionRecommender, PersonalizationEngine, PersonalizationProfile,
    RAGQuerySystem, DocumentVectorizer
)
from shared.database import DatabaseConnection, DataAccessLayer
from shared.models import (
    UserProfile, AllergenAnalysis, MiteAllergenLevel, SeverityLevel,
    TreatmentSolution, Recommendation
)


def test_solution_recommender():
    """Test solution recommendation functionality."""
    print("Testing Solution Recommender...")
    print("----------------------------------------")
    
    # Initialize components
    db_connection = DatabaseConnection()
    data_access = DataAccessLayer(db_connection)
    vectorizer = DocumentVectorizer(data_access, mock_mode=True)
    rag_system = RAGQuerySystem(data_access, vectorizer)
    recommender = SolutionRecommender(rag_system, mock_mode=True)
    
    # Create test data
    user_profile = UserProfile(
        user_id="test_user_001",
        email="test@example.com",
        user_type="patient",
        cognito_user_id="test_cognito_001",
        profile_data={
            'age': 35,
            'medical_history': 'asthma, eczema',
            'preferences': {
                'treatment_type': 'comprehensive',
                'medication_preference': 'moderate',
                'lifestyle_changes': 'high'
            },
            'lifestyle': {
                'pet_ownership': True,
                'smoking_household': False
            }
        }
    )
    
    analysis = AllergenAnalysis(
        analysis_id="test_analysis_001",
        report_id="test_report_001",
        user_id="test_user_001",
        severity_level=SeverityLevel.HIGH,
        overall_score=8.5,
        confidence_score=0.95,
        mite_levels=[
            MiteAllergenLevel(
                allergen_name="Der p 1",
                value=4.2,
                unit="kU/L",
                reference_range="< 0.35",
                is_elevated=True
            ),
            MiteAllergenLevel(
                allergen_name="Der p 2",
                value=3.8,
                unit="kU/L",
                reference_range="< 0.35",
                is_elevated=True
            )
        ],
        severity_category=SeverityLevel.HIGH,
        analysis_method="llm_analysis",
        model_version="1.0"
    )
    
    # Test recommendation generation
    print("Testing recommendation generation...")
    solution = recommender.generate_recommendations(analysis, user_profile)
    
    assert isinstance(solution, TreatmentSolution), "Should return TreatmentSolution"
    assert solution.analysis_id == analysis.analysis_id, "Should link to analysis"
    assert solution.user_id == user_profile.user_id, "Should link to user"
    assert len(solution.recommendations) > 0, "Should generate recommendations"
    assert solution.confidence_score > 0, "Should have confidence score"
    print(f"✅ Generated {len(solution.recommendations)} recommendations with confidence {solution.confidence_score:.2f}")
    
    # Test recommendation categories
    print("Testing recommendation categories...")
    categories = [rec.category for rec in solution.recommendations]
    expected_categories = ['environmental_control', 'medication', 'lifestyle']
    
    assert any(cat in categories for cat in expected_categories), "Should include expected categories"
    print(f"✅ Recommendation categories: {set(categories)}")
    
    # Test personalization factors
    print("Testing personalization factors...")
    assert 'user_type' in solution.personalization_factors, "Should include user type"
    assert solution.personalization_factors['profile_completeness'], "Should detect complete profile"
    print("✅ Personalization factors extracted successfully")
    
    # Test evidence sources
    print("Testing evidence integration...")
    # Evidence sources come from RAG system
    assert isinstance(solution.rag_sources_used, list), "Should have evidence sources list"
    print("✅ Evidence sources integrated")
    
    print("✅ Solution recommender tests completed\n")
    return True


def test_personalization_engine():
    """Test personalization engine functionality."""
    print("Testing Personalization Engine...")
    print("----------------------------------------")
    
    engine = PersonalizationEngine()
    
    # Create test user profiles with different characteristics
    pediatric_user = UserProfile(
        user_id="pediatric_001",
        email="child@example.com",
        user_type="patient",
        cognito_user_id="pediatric_cognito_001",
        profile_data={
            'age': 8,
            'medical_history': {'asthma': True, 'eczema': True},
            'family_history': {'allergies': True}
        }
    )
    
    elderly_user = UserProfile(
        user_id="elderly_001",
        email="senior@example.com",
        user_type="patient",
        cognito_user_id="elderly_cognito_001",
        profile_data={
            'age': 72,
            'medical_history': 'hypertension, diabetes',
            'current_medications': ['beta blocker', 'metformin'],
            'preferences': {'lifestyle_changes': 'low'}
        }
    )
    
    analysis = AllergenAnalysis(
        analysis_id="test_analysis_002",
        report_id="test_report_002",
        user_id="pediatric_001",
        severity_category=SeverityLevel.MODERATE,
        overall_score=6.5,
        confidence_score=0.88,
        analysis_method="llm_analysis",
        model_version="1.0",
        mite_levels=[]
    )
    
    # Test personalization profile creation
    print("Testing personalization profile creation...")
    
    # Pediatric profile
    pediatric_profile = engine.create_personalization_profile(pediatric_user, analysis)
    assert pediatric_profile.age_group == 'pediatric', "Should identify pediatric age group"
    assert 'asthma' in pediatric_profile.risk_factors, "Should identify asthma risk factor"
    assert 'family_history' in pediatric_profile.risk_factors, "Should identify family history"
    print(f"✅ Pediatric profile: {pediatric_profile.age_group}, risk factors: {pediatric_profile.risk_factors}")
    
    # Elderly profile
    elderly_profile = engine.create_personalization_profile(elderly_user, analysis)
    assert elderly_profile.age_group == 'elderly', "Should identify elderly age group"
    assert 'beta_blocker_interaction' in elderly_profile.contraindications, "Should identify contraindications"
    print(f"✅ Elderly profile: {elderly_profile.age_group}, contraindications: {elderly_profile.contraindications}")
    
    # Test recommendation personalization
    print("Testing recommendation personalization...")
    
    # Create base recommendations
    base_recommendations = [
        Recommendation(
            recommendation_id="base_001",
            category="environmental_control",
            title="Use Allergen-Proof Bedding",
            description="Basic allergen-proof bedding recommendation. Standard implementation.",
            priority="high",
            evidence_level="strong",
            expected_timeline="immediate"
        ),
        Recommendation(
            recommendation_id="base_002",
            category="medication",
            title="Antihistamine Treatment",
            description="Standard antihistamine recommendation. Standard dosing.",
            priority="medium",
            evidence_level="strong",
            expected_timeline="immediate"
        )
    ]
    
    # Personalize for pediatric patient
    pediatric_personalized = engine.personalize_recommendations(
        base_recommendations, pediatric_profile, analysis
    )
    
    assert len(pediatric_personalized) >= len(base_recommendations), "Should maintain or add recommendations"
    
    # Check for pediatric-specific modifications
    medication_rec = next((r for r in pediatric_personalized if r.category == 'medication'), None)
    assert medication_rec is not None, "Should have medication recommendation"
    assert 'pediatric' in medication_rec.description.lower(), "Should add pediatric considerations"
    print("✅ Pediatric personalization successful")
    
    # Personalize for elderly patient
    elderly_personalized = engine.personalize_recommendations(
        base_recommendations, elderly_profile, analysis
    )
    
    medication_rec = next((r for r in elderly_personalized if r.category == 'medication'), None)
    assert medication_rec is not None, "Should have medication recommendation"
    assert 'elderly' in medication_rec.description.lower() or 'drug interaction' in medication_rec.description.lower(), "Should add elderly considerations"
    print("✅ Elderly personalization successful")
    
    # Test personalization insights
    print("Testing personalization insights...")
    insights = engine.get_personalization_insights(pediatric_profile)
    
    assert 'personalization_score' in insights, "Should provide personalization score"
    assert 'key_factors' in insights, "Should provide key factors"
    assert 'recommendations' in insights, "Should provide recommendations"
    print(f"✅ Personalization insights: score {insights['personalization_score']:.2f}")
    
    print("✅ Personalization engine tests completed\n")
    return True


def test_integration():
    """Test integration between solution recommender and personalization engine."""
    print("Testing Solution Recommendation Integration...")
    print("----------------------------------------")
    
    # Initialize components
    db_connection = DatabaseConnection()
    data_access = DataAccessLayer(db_connection)
    vectorizer = DocumentVectorizer(data_access, mock_mode=True)
    rag_system = RAGQuerySystem(data_access, vectorizer)
    recommender = SolutionRecommender(rag_system, mock_mode=True)
    personalization_engine = PersonalizationEngine()
    
    # Create comprehensive test scenario
    user_profile = UserProfile(
        user_id="integration_user_001",
        email="integration@example.com",
        user_type="patient",
        cognito_user_id="integration_cognito_001",
        profile_data={
            'age': 28,
            'medical_history': {'asthma': True, 'eczema': False},
            'preferences': {
                'treatment_type': 'comprehensive',
                'medication_preference': 'high',
                'lifestyle_changes': 'moderate'
            },
            'lifestyle': {
                'pet_ownership': True,
                'urban_environment': True,
                'work_environment': 'office'
            },
            'treatment_history': ['antihistamines', 'environmental_control']
        }
    )
    
    analysis = AllergenAnalysis(
        analysis_id="integration_analysis_001",
        report_id="integration_report_001",
        user_id="integration_user_001",
        severity_category=SeverityLevel.HIGH,
        overall_score=8.2,
        confidence_score=0.92,
        analysis_method="llm_analysis",
        model_version="1.0",
        mite_levels=[
            MiteAllergenLevel(
                allergen_name="Der p 1",
                value=5.1,
                unit="kU/L",
                reference_range="< 0.35",
                is_elevated=True
            )
        ]
    )
    
    # Test complete workflow
    print("Testing complete recommendation workflow...")
    
    # 1. Generate base recommendations
    solution = recommender.generate_recommendations(analysis, user_profile)
    assert len(solution.recommendations) > 0, "Should generate base recommendations"
    print(f"✅ Generated {len(solution.recommendations)} base recommendations")
    
    # 2. Create personalization profile
    personalization_profile = personalization_engine.create_personalization_profile(user_profile, analysis)
    assert personalization_profile.personalization_score > 0.5, "Should have good personalization score"
    print(f"✅ Personalization profile created with score: {personalization_profile.personalization_score:.2f}")
    
    # 3. Apply personalization
    personalized_recommendations = personalization_engine.personalize_recommendations(
        solution.recommendations, personalization_profile, analysis
    )
    assert len(personalized_recommendations) >= len(solution.recommendations), "Should maintain or enhance recommendations"
    print(f"✅ Personalized to {len(personalized_recommendations)} recommendations")
    
    # 4. Verify personalization effects
    # Check for asthma-specific enhancements
    environmental_recs = [r for r in personalized_recommendations if r.category == 'environmental_control']
    assert len(environmental_recs) > 0, "Should have environmental recommendations for asthma"
    
    high_priority_recs = [r for r in personalized_recommendations if r.priority == 'high']
    assert len(high_priority_recs) > 0, "Should have high priority recommendations"
    print("✅ Personalization effects verified")
    
    # 5. Test recommendation quality
    categories = set(r.category for r in personalized_recommendations)
    expected_categories = {'environmental_control', 'medication'}
    assert expected_categories.issubset(categories), f"Should include expected categories: {expected_categories}"
    print(f"✅ Recommendation categories: {categories}")
    
    # 6. Test evidence integration
    assert solution.confidence_score > 0.7, "Should have high confidence with good personalization"
    print(f"✅ Solution confidence: {solution.confidence_score:.2f}")
    
    print("✅ Integration tests completed\n")
    return True


def test_error_handling():
    """Test error handling in solution recommendation system."""
    print("Testing Error Handling...")
    print("----------------------------------------")
    
    # Initialize components
    db_connection = DatabaseConnection()
    data_access = DataAccessLayer(db_connection)
    vectorizer = DocumentVectorizer(data_access, mock_mode=True)
    rag_system = RAGQuerySystem(data_access, vectorizer)
    recommender = SolutionRecommender(rag_system, mock_mode=True)
    personalization_engine = PersonalizationEngine()
    
    # Test with minimal user profile
    print("Testing minimal user profile handling...")
    minimal_user = UserProfile(
        user_id="minimal_user",
        email="minimal@example.com",
        user_type="patient",
        cognito_user_id="minimal_cognito"
    )
    
    minimal_analysis = AllergenAnalysis(
        analysis_id="minimal_analysis",
        report_id="minimal_report",
        user_id="minimal_user",
        severity_category=SeverityLevel.MODERATE,
        overall_score=5.0,
        confidence_score=0.7,
        analysis_method="llm_analysis",
        model_version="1.0",
        mite_levels=[]
    )
    
    # Should still generate recommendations
    solution = recommender.generate_recommendations(minimal_analysis, minimal_user)
    assert isinstance(solution, TreatmentSolution), "Should handle minimal profile"
    assert len(solution.recommendations) > 0, "Should generate fallback recommendations"
    print("✅ Minimal profile handled correctly")
    
    # Test personalization with minimal data
    print("Testing personalization with minimal data...")
    profile = personalization_engine.create_personalization_profile(minimal_user, minimal_analysis)
    assert profile.age_group == 'adult', "Should default to adult age group"
    assert profile.personalization_score >= 0.0, "Should have valid personalization score"
    print("✅ Minimal data personalization successful")
    
    # Test with invalid data
    print("Testing invalid data handling...")
    try:
        # Test with None values
        invalid_user = UserProfile(
            user_id="invalid_user",
            email="invalid@example.com",
            user_type="patient",
            cognito_user_id="invalid_cognito",
            profile_data={'age': 'invalid_age'}  # Invalid age
        )
        
        profile = personalization_engine.create_personalization_profile(invalid_user, minimal_analysis)
        assert profile.age_group == 'adult', "Should handle invalid age gracefully"
        print("✅ Invalid data handled gracefully")
        
    except Exception as e:
        print(f"❌ Error handling failed: {e}")
        return False
    
    print("✅ Error handling tests completed\n")
    return True


def main():
    """Run all solution recommendation tests."""
    print("Smart Allergen Cartoonizer - Solution Recommendation Tests")
    print("============================================================\n")
    
    tests = [
        ("Solution Recommender", test_solution_recommender),
        ("Personalization Engine", test_personalization_engine),
        ("Integration", test_integration),
        ("Error Handling", test_error_handling)
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        try:
            print(f"============================================================")
            print(f"Running: {test_name}")
            print("============================================================")
            success = test_func()
            results[test_name] = success
            
        except Exception as e:
            print(f"❌ {test_name} failed with error: {str(e)}")
            results[test_name] = False
    
    # Print summary
    print("============================================================")
    print("SOLUTION RECOMMENDATION TEST SUMMARY")
    print("============================================================")
    
    passed = 0
    failed = 0
    
    for test_name, success in results.items():
        status = "PASSED" if success else "FAILED"
        icon = "✅" if success else "❌"
        print(f"{icon} {test_name}: {status}")
        
        if success:
            passed += 1
        else:
            failed += 1
    
    print(f"\nTotal: {len(results)} tests")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    
    if failed == 0:
        print("\n🎉 ALL SOLUTION RECOMMENDATION TESTS PASSED!")
        return True
    else:
        print(f"\n💥 {failed} TEST(S) FAILED!")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)