"""
Text extraction service for PDF documents.
"""

import os
import logging
from typing import Dict, Any, Optional, List
from pathlib import Path

# Try to import PDF processing libraries
try:
    import PyPDF2
    HAS_PYPDF2 = True
except ImportError:
    HAS_PYPDF2 = False

try:
    import pdfplumber
    HAS_PDFPLUMBER = True
except ImportError:
    HAS_PDFPLUMBER = False

logger = logging.getLogger(__name__)


class TextExtractor:
    """Extract text from PDF documents using multiple methods."""
    
    def __init__(self):
        """Initialize text extractor."""
        self.mock_mode = not (HAS_PYPDF2 or HAS_PDFPLUMBER)
        if self.mock_mode:
            logger.warning("PDF processing libraries not available. Using mock mode for text extraction.")
    
    def extract_text_from_pdf(self, file_path: str) -> Dict[str, Any]:
        """
        Extract text from PDF file using multiple methods.
        
        Args:
            file_path: Path to PDF file
            
        Returns:
            Extraction result dictionary
        """
        try:
            if self.mock_mode:
                return self._mock_pdf_extraction(file_path)
            
            # Try pdfplumber first (better for complex layouts)
            if HAS_PDFPLUMBER:
                result = self._extract_with_pdfplumber(file_path)
                if result['success'] and result['text'].strip():
                    return result
            
            # Fallback to PyPDF2
            if HAS_PYPDF2:
                result = self._extract_with_pypdf2(file_path)
                if result['success']:
                    return result
            
            return {
                'success': False,
                'text': '',
                'method': 'none',
                'confidence': 0.0,
                'page_count': 0,
                'error': 'No PDF processing libraries available'
            }
            
        except Exception as e:
            logger.error(f"Error extracting text from PDF {file_path}: {str(e)}")
            return {
                'success': False,
                'text': '',
                'method': 'error',
                'confidence': 0.0,
                'page_count': 0,
                'error': str(e)
            }
    
    def _extract_with_pdfplumber(self, file_path: str) -> Dict[str, Any]:
        """Extract text using pdfplumber."""
        try:
            import pdfplumber
            
            text_content = []
            page_count = 0
            
            with pdfplumber.open(file_path) as pdf:
                page_count = len(pdf.pages)
                
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text_content.append(page_text)
            
            full_text = '\n\n'.join(text_content)
            
            # Calculate confidence based on text quality
            confidence = self._calculate_text_confidence(full_text)
            
            logger.info(f"Extracted {len(full_text)} characters from {page_count} pages using pdfplumber")
            
            return {
                'success': True,
                'text': full_text,
                'method': 'pdfplumber',
                'confidence': confidence,
                'page_count': page_count,
                'character_count': len(full_text),
                'word_count': len(full_text.split()) if full_text else 0
            }
            
        except Exception as e:
            logger.error(f"pdfplumber extraction failed: {str(e)}")
            return {
                'success': False,
                'text': '',
                'method': 'pdfplumber',
                'confidence': 0.0,
                'page_count': 0,
                'error': str(e)
            }
    
    def _extract_with_pypdf2(self, file_path: str) -> Dict[str, Any]:
        """Extract text using PyPDF2."""
        try:
            import PyPDF2
            
            text_content = []
            page_count = 0
            
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                page_count = len(pdf_reader.pages)
                
                for page in pdf_reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text_content.append(page_text)
            
            full_text = '\n\n'.join(text_content)
            
            # Calculate confidence based on text quality
            confidence = self._calculate_text_confidence(full_text)
            
            logger.info(f"Extracted {len(full_text)} characters from {page_count} pages using PyPDF2")
            
            return {
                'success': True,
                'text': full_text,
                'method': 'pypdf2',
                'confidence': confidence,
                'page_count': page_count,
                'character_count': len(full_text),
                'word_count': len(full_text.split()) if full_text else 0
            }
            
        except Exception as e:
            logger.error(f"PyPDF2 extraction failed: {str(e)}")
            return {
                'success': False,
                'text': '',
                'method': 'pypdf2',
                'confidence': 0.0,
                'page_count': 0,
                'error': str(e)
            }
    
    def _mock_pdf_extraction(self, file_path: str) -> Dict[str, Any]:
        """Mock PDF text extraction for local development."""
        logger.info(f"MOCK: Extracting text from PDF: {file_path}")
        
        # Generate mock allergen report text
        mock_text = """
ALLERGEN TEST REPORT

Patient: John Doe
Date: December 27, 2025
Test Type: Comprehensive Allergen Panel

DUST MITE ALLERGENS:
- Dermatophagoides pteronyssinus (Der p 1): 3.2 kU/L (Class 2 - Moderate)
- Dermatophagoides farinae (Der f 1): 4.8 kU/L (Class 3 - High)
- House dust mite mix: 5.1 kU/L (Class 3 - High)

INTERPRETATION:
The patient shows moderate to high sensitivity to dust mite allergens.
Dermatophagoides farinae shows the highest reactivity at 4.8 kU/L.
Environmental control measures are recommended.

RECOMMENDATIONS:
1. Use allergen-proof bedding covers
2. Maintain humidity below 50%
3. Regular vacuuming with HEPA filter
4. Consider immunotherapy consultation

Laboratory: AllergyCare Labs
Physician: Dr. Jane Smith, MD
        """.strip()
        
        return {
            'success': True,
            'text': mock_text,
            'method': 'mock',
            'confidence': 0.95,
            'page_count': 1,
            'character_count': len(mock_text),
            'word_count': len(mock_text.split())
        }
    
    def _calculate_text_confidence(self, text: str) -> float:
        """Calculate confidence score based on text quality."""
        if not text or not text.strip():
            return 0.0
        
        # Basic quality indicators
        has_letters = any(c.isalpha() for c in text)
        has_numbers = any(c.isdigit() for c in text)
        has_spaces = ' ' in text
        has_punctuation = any(c in '.,!?;:' for c in text)
        
        # Length-based confidence
        length_score = min(len(text) / 1000, 1.0)  # Max at 1000 chars
        
        # Content quality score
        quality_indicators = [has_letters, has_numbers, has_spaces, has_punctuation]
        quality_score = sum(quality_indicators) / len(quality_indicators)
        
        # Check for common allergen-related terms
        allergen_terms = [
            'allergen', 'allergy', 'dust', 'mite', 'dermatophagoides',
            'ige', 'ku/l', 'class', 'sensitivity', 'reaction'
        ]
        
        text_lower = text.lower()
        allergen_score = sum(1 for term in allergen_terms if term in text_lower) / len(allergen_terms)
        
        # Combined confidence score
        confidence = (length_score * 0.3 + quality_score * 0.4 + allergen_score * 0.3)
        
        return min(confidence, 1.0)
    
    def validate_pdf_content(self, text: str) -> Dict[str, Any]:
        """Validate extracted PDF content for allergen report characteristics."""
        validation_result = {
            'is_allergen_report': False,
            'confidence': 0.0,
            'indicators': [],
            'missing_elements': [],
            'warnings': []
        }
        
        if not text or not text.strip():
            validation_result['missing_elements'].append('No text content found')
            return validation_result
        
        text_lower = text.lower()
        
        # Check for allergen report indicators
        allergen_indicators = [
            ('allergen', 'Contains allergen terminology'),
            ('dust mite', 'References dust mites'),
            ('dermatophagoides', 'Contains scientific mite names'),
            ('ige', 'Contains IgE measurements'),
            ('ku/l', 'Contains allergen units'),
            ('class', 'Contains allergen classification'),
            ('sensitivity', 'References sensitivity levels'),
            ('test', 'Indicates medical testing')
        ]
        
        found_indicators = []
        for term, description in allergen_indicators:
            if term in text_lower:
                found_indicators.append(description)
                validation_result['indicators'].append(description)
        
        # Calculate confidence based on indicators found
        validation_result['confidence'] = len(found_indicators) / len(allergen_indicators)
        validation_result['is_allergen_report'] = validation_result['confidence'] >= 0.3
        
        # Check for missing critical elements
        critical_elements = [
            ('patient', 'Patient information'),
            ('date', 'Test date'),
            ('result', 'Test results'),
            ('value', 'Measurement values')
        ]
        
        for term, description in critical_elements:
            if term not in text_lower:
                validation_result['missing_elements'].append(description)
        
        # Add warnings for potential issues
        if len(text) < 100:
            validation_result['warnings'].append('Text content is very short')
        
        if not any(c.isdigit() for c in text):
            validation_result['warnings'].append('No numerical values found')
        
        logger.info(f"PDF validation: {validation_result['confidence']:.2f} confidence, "
                   f"{len(found_indicators)} indicators found")
        
        return validation_result