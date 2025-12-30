#!/usr/bin/env python3
"""
Test script for cartoon generation service.

This script tests the CartoonGenerator service that creates personalized
cartoon visualizations using Amazon Bedrock Nova Canvas.
"""

import sys
import os
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from shared.processing import CartoonGenerator
from shared.models import (
    AllergenAnalysis, MiteAllergenLevel, RiskFactor, 
    SeverityLevel, CartoonProfile
)
from datetime import datetime


def create_test_analysis(severity: SeverityLevel = SeverityLevel.MODERATE) -> AllergenAnalysis:
    """Create a test allergen analysis for cartoon generation."""
    
    # Severity-based scores
    score_map = {
        SeverityLevel.LOW: 2.0,
        SeverityLevel.MODERATE: 4.5,
        SeverityLevel.HIGH: 7.0,
        SeverityLevel.SEVERE: 9.0
    }
    
    score = score_map[severity]
    
    return AllergenAnalysis(
        analysis_id=f"test_analysis_{int(datetime.now().timestamp())}",
        report_id="test_report_001",
        user_id="test_user_123",
        mite_levels=[
            MiteAllergenLevel(
                allergen_name="Der p 1",
                value=score * 0.6,
                unit="kU/L",
                reference_range="0-0.35 kU/L",
                is_elevated=score > 1.0
            ),
            MiteAllergenLevel(
                allergen_name="Der p 2", 
                value=score * 0.4,
                unit="kU/L",
                reference_range="0-0.35 kU/L",
                is_elevated=score > 1.0
            ),
            MiteAllergenLevel(
                allergen_name="Der f 1",
                value=score * 0.3,
                unit="kU/L",
                reference_range="0-0.35 kU/L",
                is_elevated=score > 1.0
            )
        ],
        severity_category=severity,
        overall_score=score,
        risk_factors=[
            RiskFactor(
                factor_name="High dust mite exposure",
                severity_impact=severity.value,
                description=f"Patient shows {severity.value} level dust mite sensitivity"
            ),
            RiskFactor(
                factor_name="Environmental factors",
                severity_impact="moderate",
                description="Bedroom environment conducive to dust mites"
            )
        ],
        confidence_score=0.92,
        analysis_method="bedrock_nova_pro",
        model_version="nova-pro-1.0"
    )


def test_cartoon_generator_initialization():
    """Test CartoonGenerator initialization."""
    print("Testing CartoonGenerator initialization...")
    
    try:
        generator = CartoonGenerator()
        
        # Check basic attributes
        assert generator.region_name == "us-west-2"
        assert generator.model_id == "amazon.nova-canvas-v1:0"
        assert generator.s3_service is not None
        
        print("✅ CartoonGenerator initialization successful")
        return True
        
    except Exception as e:
        print(f"❌ CartoonGenerator initialization failed: {str(e)}")
        return False


def test_cartoon_prompt_generation():
    """Test cartoon prompt generation."""
    print("Testing cartoon prompt generation...")
    
    try:
        generator = CartoonGenerator()
        analysis = create_test_analysis(SeverityLevel.HIGH)
        
        # Test different styles
        styles = ["friendly", "educational", "medical"]
        
        for style in styles:
            prompt = generator._create_cartoon_prompt(analysis, style)
            
            # Validate prompt content
            assert len(prompt) > 100, f"Prompt too short for {style} style"
            assert "dust mite" in prompt.lower(), f"Missing dust mite reference in {style} prompt"
            assert analysis.severity_category.value.upper() in prompt, f"Missing severity in {style} prompt"
            assert style in prompt.lower(), f"Missing style reference in {style} prompt"
            
            # Check for allergen names
            for level in analysis.mite_levels[:2]:
                assert level.allergen_name in prompt, f"Missing allergen {level.allergen_name} in {style} prompt"
            
            print(f"  ✅ {style.title()} style prompt generated successfully")
        
        print("✅ Cartoon prompt generation successful")
        return True
        
    except Exception as e:
        print(f"❌ Cartoon prompt generation failed: {str(e)}")
        return False


def test_single_cartoon_generation():
    """Test generating a single cartoon."""
    print("Testing single cartoon generation...")
    
    try:
        generator = CartoonGenerator()
        analysis = create_test_analysis(SeverityLevel.MODERATE)
        
        # Generate cartoon
        cartoon = generator.generate_cartoon(
            analysis=analysis,
            user_id="test_user_123",
            style="friendly",
            size="1024x1024"
        )
        
        # Validate cartoon profile
        assert isinstance(cartoon, CartoonProfile)
        assert cartoon.user_id == "test_user_123"
        assert cartoon.analysis_id == analysis.analysis_id
        assert cartoon.severity_level == SeverityLevel.MODERATE
        assert cartoon.image_url is not None and len(cartoon.image_url) > 0
        assert cartoon.image_path is not None and len(cartoon.image_path) > 0
        assert cartoon.thumbnail_url is not None and len(cartoon.thumbnail_url) > 0
        assert cartoon.generation_prompt is not None and len(cartoon.generation_prompt) > 0
        assert cartoon.generation_model == generator.model_id
        assert not cartoon.is_template
        
        # Validate generation parameters
        params = cartoon.generation_parameters
        assert params["style"] == "friendly"
        assert params["size"] == "1024x1024"
        assert params["severity"] == "moderate"
        assert "overall_score" in params
        
        # Validate visual elements
        elements = cartoon.visual_elements
        assert "severity_color" in elements
        assert "allergen_count" in elements
        assert "primary_allergens" in elements
        assert elements["allergen_count"] == len(analysis.mite_levels)
        
        print("✅ Single cartoon generation successful")
        return True
        
    except Exception as e:
        print(f"❌ Single cartoon generation failed: {str(e)}")
        return False


def test_template_cartoon_generation():
    """Test generating template cartoons for all severity levels."""
    print("Testing template cartoon generation...")
    
    try:
        generator = CartoonGenerator()
        
        # Generate templates for all severity levels
        severity_levels = [SeverityLevel.LOW, SeverityLevel.MODERATE, SeverityLevel.HIGH, SeverityLevel.SEVERE]
        templates = generator.generate_template_cartoons(severity_levels, style="educational")
        
        # Validate templates
        assert len(templates) == len(severity_levels)
        
        for i, template in enumerate(templates):
            expected_severity = severity_levels[i]
            
            assert isinstance(template, CartoonProfile)
            assert template.severity_level == expected_severity
            assert template.is_template == True
            assert template.template_category == f"{expected_severity.value}_severity"
            assert template.user_id == "system_templates"
            assert "template" in template.analysis_id
            
            # Validate generation parameters
            params = template.generation_parameters
            assert params["style"] == "educational"
            assert params["severity"] == expected_severity.value
            
            print(f"  ✅ Template generated for {expected_severity.value} severity")
        
        print("✅ Template cartoon generation successful")
        return True
        
    except Exception as e:
        print(f"❌ Template cartoon generation failed: {str(e)}")
        return False


def test_cartoon_quality_validation():
    """Test cartoon quality validation."""
    print("Testing cartoon quality validation...")
    
    try:
        generator = CartoonGenerator()
        analysis = create_test_analysis(SeverityLevel.LOW)
        
        # Generate valid cartoon
        cartoon = generator.generate_cartoon(
            analysis=analysis,
            user_id="test_user_123",
            style="friendly"
        )
        
        # Test valid cartoon
        is_valid, message = generator.validate_cartoon_quality(cartoon)
        assert is_valid == True
        assert "validation passed" in message.lower()
        
        # Test invalid cartoon (missing image URL)
        invalid_cartoon = CartoonProfile(
            profile_id="invalid_test",
            user_id="test_user",
            analysis_id="test_analysis",
            severity_level=SeverityLevel.LOW,
            image_url="",  # Missing
            image_path="",  # Missing
            thumbnail_url="",
            generation_prompt="",  # Missing
            generation_model="test",
            generation_parameters={},
            visual_elements={},
            is_template=False,
            generation_duration=0.0  # Invalid
        )
        
        is_valid, message = generator.validate_cartoon_quality(invalid_cartoon)
        assert is_valid == False
        assert "missing image url" in message.lower()
        
        print("✅ Cartoon quality validation successful")
        return True
        
    except Exception as e:
        print(f"❌ Cartoon quality validation failed: {str(e)}")
        return False


def test_visual_elements_extraction():
    """Test visual elements extraction from analysis."""
    print("Testing visual elements extraction...")
    
    try:
        generator = CartoonGenerator()
        
        # Test different severity levels
        test_cases = [
            (SeverityLevel.LOW, "green", "low"),
            (SeverityLevel.MODERATE, "yellow", "medium"),
            (SeverityLevel.HIGH, "orange", "high"),
            (SeverityLevel.SEVERE, "red", "high")
        ]
        
        for severity, expected_color, expected_complexity in test_cases:
            analysis = create_test_analysis(severity)
            elements = generator._extract_visual_elements(analysis)
            
            # Validate elements
            assert elements["severity_color"] == expected_color, f"Wrong color for {severity.value}: got {elements['severity_color']}, expected {expected_color}"
            assert elements["allergen_count"] == len(analysis.mite_levels), f"Wrong allergen count for {severity.value}"
            assert elements["visual_complexity"] == expected_complexity, f"Wrong complexity for {severity.value}: got {elements['visual_complexity']}, expected {expected_complexity}"
            assert len(elements["primary_allergens"]) <= 3, f"Too many primary allergens for {severity.value}"
            assert elements["confidence_level"] == analysis.confidence_score, f"Wrong confidence level for {severity.value}"
            
            print(f"  ✅ Visual elements extracted for {severity.value} severity")
        
        print("✅ Visual elements extraction successful")
        return True
        
    except Exception as e:
        print(f"❌ Visual elements extraction failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_template_retrieval():
    """Test template retrieval by severity."""
    print("Testing template retrieval...")
    
    try:
        generator = CartoonGenerator()
        
        # Test template retrieval for each severity
        for severity in [SeverityLevel.LOW, SeverityLevel.MODERATE, SeverityLevel.HIGH, SeverityLevel.SEVERE]:
            template = generator.get_template_by_severity(severity)
            
            assert template is not None
            assert isinstance(template, CartoonProfile)
            assert template.severity_level == severity
            assert template.is_template == True
            assert template.template_category == f"{severity.value}_severity"
            
            print(f"  ✅ Template retrieved for {severity.value} severity")
        
        print("✅ Template retrieval successful")
        return True
        
    except Exception as e:
        print(f"❌ Template retrieval failed: {str(e)}")
        return False


def test_error_handling():
    """Test error handling in cartoon generation."""
    print("Testing error handling...")
    
    try:
        generator = CartoonGenerator()
        
        # Test with invalid analysis (this should still work in mock mode)
        analysis = create_test_analysis(SeverityLevel.LOW)
        
        # The generator should handle errors gracefully and return a valid CartoonProfile
        cartoon = generator.generate_cartoon(
            analysis=analysis,
            user_id="test_user_error",
            style="invalid_style"  # This should still work
        )
        
        # Should still return a valid cartoon profile
        assert isinstance(cartoon, CartoonProfile)
        assert cartoon.user_id == "test_user_error"
        
        print("✅ Error handling successful")
        return True
        
    except Exception as e:
        print(f"❌ Error handling failed: {str(e)}")
        return False


def run_all_tests():
    """Run all cartoon generation tests."""
    print("=" * 60)
    print("CARTOON GENERATION SERVICE TESTS")
    print("=" * 60)
    
    tests = [
        test_cartoon_generator_initialization,
        test_cartoon_prompt_generation,
        test_single_cartoon_generation,
        test_template_cartoon_generation,
        test_cartoon_quality_validation,
        test_visual_elements_extraction,
        test_template_retrieval,
        test_error_handling
    ]
    
    passed = 0
    failed = 0
    
    for test_func in tests:
        try:
            if test_func():
                passed += 1
            else:
                failed += 1
        except Exception as e:
            print(f"❌ Test {test_func.__name__} crashed: {str(e)}")
            failed += 1
        
        print()  # Add spacing between tests
    
    print("=" * 60)
    print("CARTOON GENERATION TEST SUMMARY")
    print("=" * 60)
    print(f"Total tests: {len(tests)}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    
    if failed == 0:
        print("\n🎉 ALL CARTOON GENERATION TESTS PASSED!")
        return True
    else:
        print(f"\n💥 {failed} CARTOON GENERATION TEST(S) FAILED!")
        return False


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)