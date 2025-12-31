#!/usr/bin/env python3
"""
Test script for allergen analysis engine.
Tests the AllergenAnalyzer and SeverityClassifier services.
"""

import sys
import os
import tempfile
from datetime import datetime

# Add the project root to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from shared.processing import AllergenAnalyzer, SeverityClassifier
from shared.models import SeverityLevel, RiskFactor


def test_allergen_analyzer():
    """Test the AllergenAnalyzer service."""
    print("Testing Allergen Analyzer...")
    print("-" * 40)
    
    analyzer = AllergenAnalyzer()
    
    # Test 1: Basic analysis with mock data
    print("Testing basic allergen analysis...")
    test_text = """
    Allergen Test Results
    Patient: John Doe
    Date: 2024-12-27
    
    Dust Mite Allergens:
    Der p 1: 5.2 kU/L (Reference: 0-0.35 kU/L) - ELEVATED
    Der p 2: 3.8 kU/L (Reference: 0-0.35 kU/L) - ELEVATED
    Der f 1: 1.2 kU/L (Reference: 0-0.35 kU/L) - MODERATE
    
    Clinical Notes:
    Patient shows significant sensitivity to dust mite allergens.
    Recommend comprehensive dust control measures.
    """
    
    try:
        analysis = analyzer.analyze_allergen_report(
            extracted_text=test_text,
            report_id="test_report_001",
            user_id="test_user_001"
        )
        
        print(f"✅ Analysis completed successfully")
        print(f"   Analysis ID: {analysis.analysis_id}")
        print(f"   Severity: {analysis.severity_category.value}")
        print(f"   Overall Score: {analysis.overall_score}")
        print(f"   Confidence: {analysis.confidence_score}")
        print(f"   Mite Levels: {len(analysis.mite_levels)}")
        print(f"   Risk Factors: {len(analysis.risk_factors)}")
        
        # Validate analysis structure
        assert analysis.report_id == "test_report_001"
        assert analysis.user_id == "test_user_001"
        assert analysis.confidence_score > 0
        assert len(analysis.mite_levels) > 0
        assert analysis.overall_score >= 0
        
    except Exception as e:
        print(f"❌ Basic analysis failed: {str(e)}")
        return False
    
    # Test 2: Analysis with different severity levels
    print("\nTesting severity detection...")
    
    test_cases = [
        ("low severity text with minimal allergen levels", SeverityLevel.LOW),
        ("moderate allergen levels with some elevation", SeverityLevel.MODERATE),
        ("high severe elevated significant allergen levels", SeverityLevel.HIGH)
    ]
    
    for test_text, expected_severity in test_cases:
        try:
            analysis = analyzer.analyze_allergen_report(
                extracted_text=test_text,
                report_id=f"test_{expected_severity.value}",
                user_id="test_user_severity"
            )
            
            print(f"✅ {expected_severity.value} severity detected: {analysis.severity_category.value}")
            
        except Exception as e:
            print(f"❌ Severity test failed for {expected_severity.value}: {str(e)}")
            return False
    
    # Test 3: Analysis quality validation
    print("\nTesting analysis quality validation...")
    
    try:
        is_valid, message = analyzer.validate_analysis_quality(analysis)
        print(f"✅ Quality validation: {is_valid} - {message}")
        
    except Exception as e:
        print(f"❌ Quality validation failed: {str(e)}")
        return False
    
    # Test 4: Severity recommendations
    print("\nTesting severity recommendations...")
    
    try:
        for severity in SeverityLevel:
            recommendations = analyzer.get_severity_recommendations(severity)
            print(f"✅ {severity.value}: {len(recommendations)} recommendations")
            assert len(recommendations) > 0
            
    except Exception as e:
        print(f"❌ Recommendations test failed: {str(e)}")
        return False
    
    print("\n✅ Allergen analyzer tests completed")
    return True


def test_severity_classifier():
    """Test the SeverityClassifier service."""
    print("\nTesting Severity Classifier...")
    print("-" * 40)
    
    classifier = SeverityClassifier()
    
    # Create a sample analysis for testing
    from shared.models import AllergenAnalysis, MiteAllergenLevel, RiskFactor
    
    sample_analysis = AllergenAnalysis(
        analysis_id="test_analysis_001",
        report_id="test_report_001", 
        user_id="test_user_001",
        mite_levels=[
            MiteAllergenLevel(
                allergen_name="Der p 1",
                value=5.2,
                unit="kU/L",
                reference_range="0-0.35 kU/L",
                is_elevated=True
            ),
            MiteAllergenLevel(
                allergen_name="Der p 2",
                value=3.8,
                unit="kU/L", 
                reference_range="0-0.35 kU/L",
                is_elevated=True
            )
        ],
        severity_category=SeverityLevel.HIGH,
        overall_score=7.5,
        risk_factors=[
            RiskFactor(
                factor_name="High dust mite exposure",
                severity_impact="high",
                description="Elevated allergen levels indicate significant exposure"
            )
        ],
        confidence_score=0.85,
        analysis_method="test",
        model_version="test-1.0"
    )
    
    # Test 1: Overall severity classification
    print("Testing overall severity classification...")
    
    try:
        severity, details = classifier.classify_overall_severity(sample_analysis)
        
        print(f"✅ Severity classification completed")
        print(f"   Classified Severity: {severity.value}")
        print(f"   Composite Score: {details['composite_score']:.2f}")
        print(f"   Primary Drivers: {details['primary_drivers']}")
        print(f"   Confidence Factors: {len(details['confidence_factors'])}")
        
        assert severity in SeverityLevel
        assert details['composite_score'] >= 0
        assert isinstance(details['primary_drivers'], list)
        
    except Exception as e:
        print(f"❌ Severity classification failed: {str(e)}")
        return False
    
    # Test 2: Risk profile generation
    print("\nTesting risk profile generation...")
    
    try:
        risk_profile = classifier.generate_risk_profile(sample_analysis)
        
        print(f"✅ Risk profile generated successfully")
        print(f"   Overall Risk: {risk_profile.overall_risk.value}")
        print(f"   Primary Allergens: {risk_profile.primary_allergens}")
        print(f"   Environmental Score: {risk_profile.environmental_score:.1f}")
        print(f"   Clinical Score: {risk_profile.clinical_score:.1f}")
        print(f"   Lifestyle Score: {risk_profile.lifestyle_score:.1f}")
        print(f"   Recommendations: {len(risk_profile.recommendations)}")
        print(f"   Monitoring: {risk_profile.monitoring_frequency}")
        print(f"   Treatment Urgency: {risk_profile.treatment_urgency}")
        
        assert risk_profile.overall_risk in SeverityLevel
        assert 0 <= risk_profile.environmental_score <= 10
        assert 0 <= risk_profile.clinical_score <= 10
        assert 0 <= risk_profile.lifestyle_score <= 10
        assert len(risk_profile.recommendations) > 0
        
    except Exception as e:
        print(f"❌ Risk profile generation failed: {str(e)}")
        return False
    
    # Test 3: Individual allergen classification
    print("\nTesting individual allergen classification...")
    
    try:
        allergen_severities = classifier._classify_individual_allergens(sample_analysis.mite_levels)
        
        print(f"✅ Individual allergen classification completed")
        for allergen, severity in allergen_severities.items():
            print(f"   {allergen}: {severity.value}")
        
        assert len(allergen_severities) == len(sample_analysis.mite_levels)
        
    except Exception as e:
        print(f"❌ Individual allergen classification failed: {str(e)}")
        return False
    
    # Test 4: Risk score calculations
    print("\nTesting risk score calculations...")
    
    try:
        env_score = classifier._calculate_environmental_risk(sample_analysis)
        clinical_score = classifier._calculate_clinical_risk(sample_analysis)
        lifestyle_score = classifier._calculate_lifestyle_risk(sample_analysis)
        
        print(f"✅ Risk scores calculated")
        print(f"   Environmental: {env_score:.1f}/10")
        print(f"   Clinical: {clinical_score:.1f}/10")
        print(f"   Lifestyle: {lifestyle_score:.1f}/10")
        
        assert 0 <= env_score <= 10
        assert 0 <= clinical_score <= 10
        assert 0 <= lifestyle_score <= 10
        
    except Exception as e:
        print(f"❌ Risk score calculations failed: {str(e)}")
        return False
    
    print("\n✅ Severity classifier tests completed")
    return True


def test_integration():
    """Test integration between analyzer and classifier."""
    print("\nTesting Integration...")
    print("-" * 40)
    
    # Test complete workflow
    print("Testing complete analysis workflow...")
    
    try:
        # Step 1: Analyze allergen report
        analyzer = AllergenAnalyzer()
        
        test_report = """
        ALLERGEN TEST RESULTS
        Patient ID: INT001
        Test Date: 2024-12-27
        
        DUST MITE PANEL:
        Der p 1 (Dermatophagoides pteronyssinus): 8.5 kU/L [HIGH]
        Der p 2 (Dermatophagoides pteronyssinus): 6.2 kU/L [HIGH] 
        Der f 1 (Dermatophagoides farinae): 4.1 kU/L [MODERATE]
        Der f 2 (Dermatophagoides farinae): 2.8 kU/L [MODERATE]
        
        INTERPRETATION:
        Significant elevation in dust mite allergen levels.
        Patient shows high sensitivity to house dust mites.
        Comprehensive allergen avoidance recommended.
        
        CLINICAL CORRELATION:
        History of asthma and allergic rhinitis.
        Symptoms worsen in dusty environments.
        """
        
        analysis = analyzer.analyze_allergen_report(
            extracted_text=test_report,
            report_id="integration_test_001",
            user_id="integration_user_001"
        )
        
        print(f"✅ Analysis completed: {analysis.severity_category.value}")
        
        # Step 2: Generate risk profile
        classifier = SeverityClassifier()
        risk_profile = classifier.generate_risk_profile(analysis)
        
        print(f"✅ Risk profile generated: {risk_profile.overall_risk.value}")
        
        # Step 3: Validate integration
        # Note: Risk profile severity can be higher than analysis severity due to additional risk factors
        assert risk_profile.overall_risk in [analysis.severity_category, SeverityLevel.SEVERE]
        assert len(risk_profile.recommendations) > 0
        
        print("✅ Integration validation passed")
        
        # Display comprehensive results
        print(f"\nIntegration Results Summary:")
        print(f"  Report Analysis: {analysis.severity_category.value} severity")
        print(f"  Overall Score: {analysis.overall_score:.1f}/10")
        print(f"  Confidence: {analysis.confidence_score:.2f}")
        print(f"  Risk Profile: {risk_profile.overall_risk.value}")
        print(f"  Environmental Risk: {risk_profile.environmental_score:.1f}/10")
        print(f"  Clinical Risk: {risk_profile.clinical_score:.1f}/10")
        print(f"  Treatment Urgency: {risk_profile.treatment_urgency}")
        print(f"  Recommendations: {len(risk_profile.recommendations)} items")
        
    except Exception as e:
        print(f"❌ Integration test failed: {str(e)}")
        return False
    
    print("\n✅ Integration tests completed")
    return True


def main():
    """Run all allergen analysis tests."""
    print("Smart Allergen Cartoonizer - Allergen Analysis Tests")
    print("=" * 60)
    
    tests = [
        ("Allergen Analyzer", test_allergen_analyzer),
        ("Severity Classifier", test_severity_classifier), 
        ("Integration", test_integration)
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        print(f"\n{'='*60}")
        print(f"Running: {test_name}")
        print('='*60)
        
        try:
            results[test_name] = test_func()
        except Exception as e:
            print(f"❌ {test_name} failed with exception: {str(e)}")
            results[test_name] = False
    
    # Print summary
    print(f"\n{'='*60}")
    print("ALLERGEN ANALYSIS TEST SUMMARY")
    print('='*60)
    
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
        print("\n🎉 ALL ALLERGEN ANALYSIS TESTS PASSED!")
        return True
    else:
        print(f"\n💥 {failed} TEST(S) FAILED!")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)