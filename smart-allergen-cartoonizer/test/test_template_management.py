#!/usr/bin/env python3
"""
Test script for template management service.

This script tests the TemplateManager service that handles pre-generated
cartoon templates for different severity levels and styles.
"""

import sys
import os
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from shared.processing import TemplateManager
from shared.models import SeverityLevel, CartoonProfile
from datetime import datetime


def test_template_manager_initialization():
    """Test TemplateManager initialization."""
    print("Testing TemplateManager initialization...")
    
    try:
        manager = TemplateManager()
        
        # Check basic attributes
        assert manager.cartoon_generator is not None
        assert manager.s3_service is not None
        assert isinstance(manager.template_cache, dict)
        assert isinstance(manager.template_metadata, dict)
        
        print("✅ TemplateManager initialization successful")
        return True
        
    except Exception as e:
        print(f"❌ TemplateManager initialization failed: {str(e)}")
        return False


def test_single_template_generation():
    """Test generating a single template by criteria."""
    print("Testing single template generation...")
    
    try:
        manager = TemplateManager()
        
        # Test different severity levels and styles
        test_cases = [
            (SeverityLevel.LOW, "friendly"),
            (SeverityLevel.MODERATE, "educational"),
            (SeverityLevel.HIGH, "medical"),
            (SeverityLevel.SEVERE, "friendly")
        ]
        
        for severity, style in test_cases:
            template = manager.get_template_by_criteria(severity, style)
            
            # Validate template
            assert template is not None, f"Template not generated for {severity.value}_{style}"
            assert isinstance(template, CartoonProfile)
            assert template.severity_level == severity
            assert template.is_template == True
            assert template.user_id == "system_templates"
            assert template.template_category == f"{severity.value}_severity"
            
            print(f"  ✅ Template generated for {severity.value} severity, {style} style")
        
        print("✅ Single template generation successful")
        return True
        
    except Exception as e:
        print(f"❌ Single template generation failed: {str(e)}")
        return False


def test_batch_template_generation():
    """Test generating all templates in batch."""
    print("Testing batch template generation...")
    
    try:
        manager = TemplateManager()
        
        # Generate all templates
        all_templates = manager.generate_all_templates()
        
        # Validate structure
        assert isinstance(all_templates, dict)
        expected_styles = ["friendly", "educational", "medical"]
        
        for style in expected_styles:
            assert style in all_templates, f"Missing style: {style}"
            templates = all_templates[style]
            assert isinstance(templates, list)
            assert len(templates) == 4, f"Expected 4 templates for {style}, got {len(templates)}"
            
            # Validate each template in the style
            severities_found = set()
            for template in templates:
                assert isinstance(template, CartoonProfile)
                assert template.is_template == True
                assert template.user_id == "system_templates"
                severities_found.add(template.severity_level)
            
            # Check all severities are covered
            expected_severities = {SeverityLevel.LOW, SeverityLevel.MODERATE, SeverityLevel.HIGH, SeverityLevel.SEVERE}
            assert severities_found == expected_severities, f"Missing severities for {style}"
            
            print(f"  ✅ Batch generation successful for {style} style: {len(templates)} templates")
        
        print("✅ Batch template generation successful")
        return True
        
    except Exception as e:
        print(f"❌ Batch template generation failed: {str(e)}")
        return False


def test_template_caching():
    """Test template caching functionality."""
    print("Testing template caching...")
    
    try:
        manager = TemplateManager()
        
        # Generate a template (should cache it)
        template1 = manager.get_template_by_criteria(SeverityLevel.MODERATE, "friendly")
        assert template1 is not None
        
        # Check cache
        cache_key = "moderate_friendly"
        assert cache_key in manager.template_cache
        cached_template = manager.template_cache[cache_key]
        assert cached_template.profile_id == template1.profile_id
        
        # Get same template again (should use cache)
        template2 = manager.get_template_by_criteria(SeverityLevel.MODERATE, "friendly", prefer_cached=True)
        assert template2 is not None
        assert template2.profile_id == template1.profile_id
        
        # Clear cache and test
        manager.clear_cache()
        assert len(manager.template_cache) == 0
        
        print("✅ Template caching successful")
        return True
        
    except Exception as e:
        print(f"❌ Template caching failed: {str(e)}")
        return False


def test_available_templates():
    """Test getting all available templates."""
    print("Testing available templates retrieval...")
    
    try:
        manager = TemplateManager()
        
        # Get available templates
        available = manager.get_available_templates()
        
        # Validate structure
        assert isinstance(available, dict)
        expected_styles = ["friendly", "educational", "medical"]
        expected_severities = ["low", "moderate", "high", "severe"]
        
        for style in expected_styles:
            assert style in available, f"Missing style: {style}"
            style_templates = available[style]
            
            for severity in expected_severities:
                assert severity in style_templates, f"Missing severity {severity} for {style}"
                template = style_templates[severity]
                assert isinstance(template, CartoonProfile)
                assert template.severity_level.value == severity
                
            print(f"  ✅ Available templates validated for {style} style")
        
        print("✅ Available templates retrieval successful")
        return True
        
    except Exception as e:
        print(f"❌ Available templates retrieval failed: {str(e)}")
        return False


def test_template_statistics():
    """Test template statistics generation."""
    print("Testing template statistics...")
    
    try:
        manager = TemplateManager()
        
        # Generate some templates first
        manager.generate_all_templates()
        
        # Get statistics
        stats = manager.get_template_statistics()
        
        # Validate statistics structure
        assert isinstance(stats, dict)
        assert "cached_templates" in stats
        assert "styles" in stats
        assert "severities" in stats
        assert "total_templates" in stats
        assert "generation_info" in stats
        
        # Validate statistics content
        assert stats["total_templates"] > 0
        assert len(stats["styles"]) == 3  # friendly, educational, medical
        assert len(stats["severities"]) == 4  # low, moderate, high, severe
        
        # Check style counts
        for style, count in stats["styles"].items():
            assert count > 0, f"No templates found for {style}"
            assert count <= 4, f"Too many templates for {style}: {count}"
        
        # Check severity counts
        for severity, count in stats["severities"].items():
            assert count > 0, f"No templates found for {severity}"
            assert count <= 3, f"Too many templates for {severity}: {count}"
        
        print(f"  ✅ Statistics: {stats['total_templates']} total templates")
        print(f"  ✅ Cached: {stats['cached_templates']} templates")
        print(f"  ✅ Styles: {list(stats['styles'].keys())}")
        print(f"  ✅ Severities: {list(stats['severities'].keys())}")
        
        print("✅ Template statistics successful")
        return True
        
    except Exception as e:
        print(f"❌ Template statistics failed: {str(e)}")
        return False


def test_template_quality_validation():
    """Test template quality validation."""
    print("Testing template quality validation...")
    
    try:
        manager = TemplateManager()
        
        # Generate a valid template
        template = manager.get_template_by_criteria(SeverityLevel.LOW, "friendly")
        assert template is not None
        
        # Test valid template
        is_valid, message = manager.validate_template_quality(template)
        assert is_valid == True
        assert "validation passed" in message.lower()
        
        # Test invalid template (missing template flag)
        invalid_template = CartoonProfile(
            profile_id="invalid_test",
            user_id="wrong_user",  # Should be system_templates
            analysis_id="test_analysis",
            severity_level=SeverityLevel.LOW,
            image_url="http://example.com/image.png",
            image_path="path/to/image.png",
            thumbnail_url="http://example.com/thumb.png",
            generation_prompt="Test prompt",
            generation_model="test",
            generation_parameters={},
            visual_elements={},
            is_template=False,  # Should be True
            generation_duration=1.0
        )
        
        is_valid, message = manager.validate_template_quality(invalid_template)
        assert is_valid == False
        assert "template" in message.lower()
        
        print("✅ Template quality validation successful")
        return True
        
    except Exception as e:
        print(f"❌ Template quality validation failed: {str(e)}")
        return False


def test_template_refresh():
    """Test template refresh functionality."""
    print("Testing template refresh...")
    
    try:
        manager = TemplateManager()
        
        # Initial refresh
        success = manager.refresh_templates()
        assert success == True
        
        # Check that templates were generated
        stats = manager.get_template_statistics()
        initial_count = stats["total_templates"]
        assert initial_count > 0
        
        # Force refresh
        success = manager.refresh_templates(force_regenerate=True)
        assert success == True
        
        # Check that templates were regenerated
        stats = manager.get_template_statistics()
        refreshed_count = stats["total_templates"]
        assert refreshed_count > 0
        
        print(f"  ✅ Initial templates: {initial_count}")
        print(f"  ✅ Refreshed templates: {refreshed_count}")
        
        print("✅ Template refresh successful")
        return True
        
    except Exception as e:
        print(f"❌ Template refresh failed: {str(e)}")
        return False


def test_template_preloading():
    """Test template preloading functionality."""
    print("Testing template preloading...")
    
    try:
        manager = TemplateManager()
        
        # Clear cache first
        manager.clear_cache()
        assert len(manager.template_cache) == 0
        
        # Preload templates
        preloaded_count = manager.preload_templates()
        
        # Check that templates were preloaded
        assert preloaded_count > 0
        assert len(manager.template_cache) == preloaded_count
        
        # Test selective preloading
        manager.clear_cache()
        selective_count = manager.preload_templates(styles=["friendly"])
        
        assert selective_count > 0
        assert selective_count < preloaded_count  # Should be fewer than full preload
        
        print(f"  ✅ Full preload: {preloaded_count} templates")
        print(f"  ✅ Selective preload: {selective_count} templates")
        
        print("✅ Template preloading successful")
        return True
        
    except Exception as e:
        print(f"❌ Template preloading failed: {str(e)}")
        return False


def test_error_handling():
    """Test error handling in template management."""
    print("Testing error handling...")
    
    try:
        manager = TemplateManager()
        
        # Test with invalid severity (this should still work due to enum validation)
        template = manager.get_template_by_criteria(SeverityLevel.LOW, "invalid_style")
        assert template is not None  # Should generate with default handling
        
        # Test statistics with empty cache
        manager.clear_cache()
        stats = manager.get_template_statistics()
        assert isinstance(stats, dict)
        assert stats["cached_templates"] == 0
        
        print("✅ Error handling successful")
        return True
        
    except Exception as e:
        print(f"❌ Error handling failed: {str(e)}")
        return False


def run_all_tests():
    """Run all template management tests."""
    print("=" * 60)
    print("TEMPLATE MANAGEMENT SERVICE TESTS")
    print("=" * 60)
    
    tests = [
        test_template_manager_initialization,
        test_single_template_generation,
        test_batch_template_generation,
        test_template_caching,
        test_available_templates,
        test_template_statistics,
        test_template_quality_validation,
        test_template_refresh,
        test_template_preloading,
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
    print("TEMPLATE MANAGEMENT TEST SUMMARY")
    print("=" * 60)
    print(f"Total tests: {len(tests)}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    
    if failed == 0:
        print("\n🎉 ALL TEMPLATE MANAGEMENT TESTS PASSED!")
        return True
    else:
        print(f"\n💥 {failed} TEMPLATE MANAGEMENT TEST(S) FAILED!")
        return False


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)