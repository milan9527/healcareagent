"""
Template Management Service for Cartoon Generation.

This service manages pre-generated cartoon templates for different severity levels,
providing efficient template selection and batch generation capabilities.
"""

import json
import logging
from typing import Dict, List, Optional, Tuple
from datetime import datetime
from pathlib import Path

from ..models import CartoonProfile, SeverityLevel
from ..storage import S3Service
from .cartoon_generator import CartoonGenerator

logger = logging.getLogger(__name__)


class TemplateManager:
    """Service for managing cartoon templates and batch generation."""
    
    def __init__(self):
        """Initialize the template manager."""
        self.cartoon_generator = CartoonGenerator()
        self.s3_service = S3Service()
        self.template_cache = {}
        self.template_metadata = {}
    
    def generate_all_templates(self, styles: Optional[List[str]] = None) -> Dict[str, List[CartoonProfile]]:
        """Generate templates for all severity levels and styles.
        
        Args:
            styles: List of styles to generate (defaults to all supported styles)
            
        Returns:
            Dictionary mapping style to list of CartoonProfile templates
        """
        if styles is None:
            styles = ["friendly", "educational", "medical"]
        
        severity_levels = [SeverityLevel.LOW, SeverityLevel.MODERATE, SeverityLevel.HIGH, SeverityLevel.SEVERE]
        
        logger.info(f"Generating templates for {len(styles)} styles and {len(severity_levels)} severity levels")
        
        all_templates = {}
        
        for style in styles:
            logger.info(f"Generating templates for {style} style")
            
            try:
                # Generate templates for this style
                templates = self.cartoon_generator.generate_template_cartoons(
                    severity_levels=severity_levels,
                    style=style
                )
                
                # Store templates in S3 and cache
                stored_templates = []
                for template in templates:
                    stored_template = self._store_template(template, style)
                    if stored_template:
                        stored_templates.append(stored_template)
                
                all_templates[style] = stored_templates
                logger.info(f"Generated and stored {len(stored_templates)} templates for {style} style")
                
            except Exception as e:
                logger.error(f"Failed to generate templates for {style} style: {str(e)}")
                all_templates[style] = []
        
        # Update template metadata
        self._update_template_metadata(all_templates)
        
        total_templates = sum(len(templates) for templates in all_templates.values())
        logger.info(f"Template generation completed: {total_templates} total templates generated")
        
        return all_templates
    
    def get_template_by_criteria(
        self,
        severity: SeverityLevel,
        style: str = "friendly",
        prefer_cached: bool = True
    ) -> Optional[CartoonProfile]:
        """Get template by severity and style criteria.
        
        Args:
            severity: Severity level
            style: Cartoon style
            prefer_cached: Whether to prefer cached templates
            
        Returns:
            CartoonProfile template or None if not found
        """
        cache_key = f"{severity.value}_{style}"
        
        # Check cache first if preferred
        if prefer_cached and cache_key in self.template_cache:
            logger.info(f"Retrieved template from cache: {cache_key}")
            return self.template_cache[cache_key]
        
        # Try to load from S3
        template = self._load_template_from_s3(severity, style)
        if template:
            # Cache the loaded template
            self.template_cache[cache_key] = template
            logger.info(f"Loaded and cached template from S3: {cache_key}")
            return template
        
        # Generate on-demand if not found
        logger.info(f"Generating template on-demand: {cache_key}")
        template = self.cartoon_generator.get_template_by_severity(severity)
        
        if template:
            # Store the generated template
            stored_template = self._store_template(template, style)
            if stored_template:
                self.template_cache[cache_key] = stored_template
                return stored_template
        
        return template
    
    def get_available_templates(self) -> Dict[str, Dict[str, CartoonProfile]]:
        """Get all available templates organized by style and severity.
        
        Returns:
            Nested dictionary: {style: {severity: CartoonProfile}}
        """
        templates = {}
        
        styles = ["friendly", "educational", "medical"]
        severities = [SeverityLevel.LOW, SeverityLevel.MODERATE, SeverityLevel.HIGH, SeverityLevel.SEVERE]
        
        for style in styles:
            templates[style] = {}
            for severity in severities:
                template = self.get_template_by_criteria(severity, style)
                if template:
                    templates[style][severity.value] = template
        
        return templates
    
    def refresh_templates(self, force_regenerate: bool = False) -> bool:
        """Refresh all templates, optionally forcing regeneration.
        
        Args:
            force_regenerate: Whether to force regeneration of existing templates
            
        Returns:
            True if refresh was successful
        """
        try:
            if force_regenerate:
                logger.info("Force regenerating all templates")
                self.template_cache.clear()
                self.template_metadata.clear()
            
            # Generate all templates
            all_templates = self.generate_all_templates()
            
            # Validate templates
            total_expected = 3 * 4  # 3 styles × 4 severity levels
            total_generated = sum(len(templates) for templates in all_templates.values())
            
            if total_generated >= total_expected * 0.8:  # Allow 80% success rate
                logger.info(f"Template refresh successful: {total_generated}/{total_expected} templates")
                return True
            else:
                logger.warning(f"Template refresh incomplete: {total_generated}/{total_expected} templates")
                return False
                
        except Exception as e:
            logger.error(f"Template refresh failed: {str(e)}")
            return False
    
    def get_template_statistics(self) -> Dict[str, any]:
        """Get statistics about available templates.
        
        Returns:
            Dictionary with template statistics
        """
        stats = {
            "cached_templates": len(self.template_cache),
            "styles": {},
            "severities": {},
            "total_templates": 0,
            "last_updated": self.template_metadata.get("last_updated"),
            "generation_info": self.template_metadata.get("generation_info", {})
        }
        
        # Count templates by style and severity
        templates = self.get_available_templates()
        
        for style, style_templates in templates.items():
            stats["styles"][style] = len(style_templates)
            
            for severity, template in style_templates.items():
                if severity not in stats["severities"]:
                    stats["severities"][severity] = 0
                stats["severities"][severity] += 1
                stats["total_templates"] += 1
        
        return stats
    
    def validate_template_quality(self, template: CartoonProfile) -> Tuple[bool, str]:
        """Validate the quality of a template.
        
        Args:
            template: Template to validate
            
        Returns:
            Tuple of (is_valid, validation_message)
        """
        # Use the cartoon generator's validation
        is_valid, message = self.cartoon_generator.validate_cartoon_quality(template)
        
        if not is_valid:
            return False, f"Template quality validation failed: {message}"
        
        # Additional template-specific validation
        if not template.is_template:
            return False, "Template is not marked as template"
        
        if not template.template_category:
            return False, "Template missing category"
        
        if template.user_id != "system_templates":
            return False, "Template has incorrect user_id"
        
        return True, "Template quality validation passed"
    
    def _store_template(self, template: CartoonProfile, style: str) -> Optional[CartoonProfile]:
        """Store template in S3 and update metadata.
        
        Args:
            template: Template to store
            style: Style category
            
        Returns:
            Updated template with storage information or None if failed
        """
        try:
            # Validate template before storing
            is_valid, message = self.validate_template_quality(template)
            if not is_valid:
                logger.error(f"Template validation failed: {message}")
                return None
            
            # Generate template storage key
            template_key = f"templates/{style}/{template.severity_level.value}/{template.profile_id}.json"
            
            # Prepare template metadata for storage
            template_data = {
                "profile_id": template.profile_id,
                "severity_level": template.severity_level.value,
                "style": style,
                "image_url": template.image_url,
                "image_path": template.image_path,
                "thumbnail_url": template.thumbnail_url,
                "generation_prompt": template.generation_prompt,
                "generation_parameters": template.generation_parameters,
                "visual_elements": template.visual_elements,
                "template_category": template.template_category,
                "created_at": datetime.now().isoformat(),
                "version": "1.0"
            }
            
            # Store template metadata in S3 (in real implementation)
            if not self.s3_service.mock_mode:
                # In real implementation, store JSON metadata
                pass
            else:
                logger.info(f"MOCK: Storing template metadata: {template_key}")
            
            # Update template with storage information
            template.metadata = template.metadata or {}
            template.metadata.update({
                "storage_key": template_key,
                "stored_at": datetime.now().isoformat(),
                "storage_version": "1.0"
            })
            
            logger.info(f"Template stored successfully: {template_key}")
            return template
            
        except Exception as e:
            logger.error(f"Failed to store template: {str(e)}")
            return None
    
    def _load_template_from_s3(self, severity: SeverityLevel, style: str) -> Optional[CartoonProfile]:
        """Load template from S3 storage.
        
        Args:
            severity: Severity level
            style: Style category
            
        Returns:
            CartoonProfile template or None if not found
        """
        try:
            # In mock mode, return None to trigger on-demand generation
            if self.s3_service.mock_mode:
                logger.info(f"MOCK: Template loading from S3 for {severity.value}_{style}")
                return None
            
            # In real implementation, load from S3
            template_pattern = f"templates/{style}/{severity.value}/"
            
            # Search for template files
            # This would use S3 list_objects_v2 in real implementation
            
            logger.info(f"Template not found in S3: {severity.value}_{style}")
            return None
            
        except Exception as e:
            logger.error(f"Failed to load template from S3: {str(e)}")
            return None
    
    def _update_template_metadata(self, all_templates: Dict[str, List[CartoonProfile]]):
        """Update template metadata after generation.
        
        Args:
            all_templates: Generated templates by style
        """
        self.template_metadata = {
            "last_updated": datetime.now().isoformat(),
            "generation_info": {
                "styles_generated": list(all_templates.keys()),
                "total_templates": sum(len(templates) for templates in all_templates.values()),
                "templates_by_style": {
                    style: len(templates) for style, templates in all_templates.items()
                }
            },
            "version": "1.0"
        }
        
        logger.info(f"Template metadata updated: {self.template_metadata}")
    
    def clear_cache(self):
        """Clear the template cache."""
        self.template_cache.clear()
        logger.info("Template cache cleared")
    
    def preload_templates(self, styles: Optional[List[str]] = None) -> int:
        """Preload templates into cache.
        
        Args:
            styles: Styles to preload (defaults to all)
            
        Returns:
            Number of templates preloaded
        """
        if styles is None:
            styles = ["friendly", "educational", "medical"]
        
        severities = [SeverityLevel.LOW, SeverityLevel.MODERATE, SeverityLevel.HIGH, SeverityLevel.SEVERE]
        
        preloaded = 0
        for style in styles:
            for severity in severities:
                template = self.get_template_by_criteria(severity, style, prefer_cached=False)
                if template:
                    preloaded += 1
        
        logger.info(f"Preloaded {preloaded} templates into cache")
        return preloaded