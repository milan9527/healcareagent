"""
OCR service for extracting text from images using AWS Textract.
"""

import os
import boto3
import logging
from typing import Dict, Any, Optional, List
from botocore.exceptions import ClientError, NoCredentialsError
import json
import time

logger = logging.getLogger(__name__)


class OCRService:
    """OCR service using AWS Textract for image text extraction."""
    
    def __init__(self, region: str = "us-west-2"):
        """
        Initialize OCR service.
        
        Args:
            region: AWS region for Textract service
        """
        self.region = region
        
        # Check if we should use mock mode based on environment or credentials
        if os.getenv("USE_MOCK_OCR", "").lower() == "true":
            logger.info("Using mock mode for OCR (USE_MOCK_OCR=true)")
            self.mock_mode = True
            return
        
        try:
            self.textract_client = boto3.client('textract', region_name=region)
            self.mock_mode = False
            logger.info("Textract client initialized successfully")
        except NoCredentialsError:
            logger.warning("AWS credentials not found. Using mock mode for OCR.")
            self.mock_mode = True
        except Exception as e:
            logger.warning(f"Error initializing Textract client: {str(e)}. Using mock mode.")
            self.mock_mode = True
    
    def extract_text_from_image(self, file_path: str) -> Dict[str, Any]:
        """
        Extract text from image file using AWS Textract.
        
        Args:
            file_path: Path to image file
            
        Returns:
            OCR result dictionary
        """
        try:
            if self.mock_mode:
                return self._mock_image_ocr(file_path)
            
            # Read image file
            with open(file_path, 'rb') as image_file:
                image_bytes = image_file.read()
            
            # Call Textract detect_document_text
            response = self.textract_client.detect_document_text(
                Document={'Bytes': image_bytes}
            )
            
            # Extract text from response
            extracted_text = self._parse_textract_response(response)
            
            # Calculate confidence
            confidence = self._calculate_ocr_confidence(response)
            
            logger.info(f"OCR extracted {len(extracted_text)} characters with {confidence:.2f} confidence")
            
            return {
                'success': True,
                'text': extracted_text,
                'method': 'aws_textract',
                'confidence': confidence,
                'word_count': len(extracted_text.split()) if extracted_text else 0,
                'character_count': len(extracted_text),
                'blocks_detected': len(response.get('Blocks', [])),
                'raw_response': response
            }
            
        except ClientError as e:
            logger.error(f"Textract API error: {str(e)}")
            return {
                'success': False,
                'text': '',
                'method': 'aws_textract',
                'confidence': 0.0,
                'error': f"Textract error: {str(e)}"
            }
        except Exception as e:
            logger.error(f"OCR error for {file_path}: {str(e)}")
            return {
                'success': False,
                'text': '',
                'method': 'aws_textract',
                'confidence': 0.0,
                'error': str(e)
            }
    
    def extract_text_with_analysis(self, file_path: str) -> Dict[str, Any]:
        """
        Extract text with document analysis (tables, forms, etc.).
        
        Args:
            file_path: Path to image file
            
        Returns:
            Analysis result dictionary
        """
        try:
            if self.mock_mode:
                return self._mock_document_analysis(file_path)
            
            # Read image file
            with open(file_path, 'rb') as image_file:
                image_bytes = image_file.read()
            
            # Call Textract analyze_document
            response = self.textract_client.analyze_document(
                Document={'Bytes': image_bytes},
                FeatureTypes=['TABLES', 'FORMS']
            )
            
            # Parse comprehensive response
            result = self._parse_analysis_response(response)
            
            logger.info(f"Document analysis completed: {len(result['text'])} characters, "
                       f"{len(result['tables'])} tables, {len(result['forms'])} forms")
            
            return result
            
        except ClientError as e:
            logger.error(f"Textract analysis error: {str(e)}")
            return {
                'success': False,
                'text': '',
                'tables': [],
                'forms': [],
                'method': 'aws_textract_analysis',
                'confidence': 0.0,
                'error': f"Textract analysis error: {str(e)}"
            }
        except Exception as e:
            logger.error(f"Document analysis error for {file_path}: {str(e)}")
            return {
                'success': False,
                'text': '',
                'tables': [],
                'forms': [],
                'method': 'aws_textract_analysis',
                'confidence': 0.0,
                'error': str(e)
            }
    
    def _parse_textract_response(self, response: Dict[str, Any]) -> str:
        """Parse Textract response to extract text."""
        text_blocks = []
        
        for block in response.get('Blocks', []):
            if block['BlockType'] == 'LINE':
                text_blocks.append(block.get('Text', ''))
        
        return '\n'.join(text_blocks)
    
    def _parse_analysis_response(self, response: Dict[str, Any]) -> Dict[str, Any]:
        """Parse comprehensive Textract analysis response."""
        result = {
            'success': True,
            'text': '',
            'tables': [],
            'forms': [],
            'method': 'aws_textract_analysis',
            'confidence': 0.0,
            'blocks_detected': len(response.get('Blocks', []))
        }
        
        # Extract text
        text_blocks = []
        tables = []
        forms = []
        
        # Group blocks by type
        blocks_by_id = {block['Id']: block for block in response.get('Blocks', [])}
        
        for block in response.get('Blocks', []):
            block_type = block['BlockType']
            
            if block_type == 'LINE':
                text_blocks.append(block.get('Text', ''))
            
            elif block_type == 'TABLE':
                table_data = self._extract_table_data(block, blocks_by_id)
                if table_data:
                    tables.append(table_data)
            
            elif block_type == 'KEY_VALUE_SET':
                form_data = self._extract_form_data(block, blocks_by_id)
                if form_data:
                    forms.append(form_data)
        
        result['text'] = '\n'.join(text_blocks)
        result['tables'] = tables
        result['forms'] = forms
        result['confidence'] = self._calculate_ocr_confidence(response)
        
        return result
    
    def _extract_table_data(self, table_block: Dict[str, Any], blocks_by_id: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Extract table data from Textract response."""
        try:
            table_data = {
                'rows': [],
                'confidence': table_block.get('Confidence', 0.0)
            }
            
            # This is a simplified table extraction
            # In a full implementation, you'd parse the relationships between cells
            if 'Relationships' in table_block:
                for relationship in table_block['Relationships']:
                    if relationship['Type'] == 'CHILD':
                        # Extract cell data (simplified)
                        pass
            
            return table_data if table_data['rows'] else None
            
        except Exception as e:
            logger.error(f"Error extracting table data: {str(e)}")
            return None
    
    def _extract_form_data(self, form_block: Dict[str, Any], blocks_by_id: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Extract form data from Textract response."""
        try:
            if form_block.get('EntityTypes') and 'KEY' in form_block['EntityTypes']:
                # This is a key block
                key_text = self._get_text_from_block(form_block, blocks_by_id)
                return {
                    'type': 'key',
                    'text': key_text,
                    'confidence': form_block.get('Confidence', 0.0)
                }
            elif form_block.get('EntityTypes') and 'VALUE' in form_block['EntityTypes']:
                # This is a value block
                value_text = self._get_text_from_block(form_block, blocks_by_id)
                return {
                    'type': 'value',
                    'text': value_text,
                    'confidence': form_block.get('Confidence', 0.0)
                }
            
            return None
            
        except Exception as e:
            logger.error(f"Error extracting form data: {str(e)}")
            return None
    
    def _get_text_from_block(self, block: Dict[str, Any], blocks_by_id: Dict[str, Any]) -> str:
        """Get text content from a block using relationships."""
        text_parts = []
        
        if 'Relationships' in block:
            for relationship in block['Relationships']:
                if relationship['Type'] == 'CHILD':
                    for child_id in relationship['Ids']:
                        child_block = blocks_by_id.get(child_id)
                        if child_block and child_block['BlockType'] == 'WORD':
                            text_parts.append(child_block.get('Text', ''))
        
        return ' '.join(text_parts)
    
    def _calculate_ocr_confidence(self, response: Dict[str, Any]) -> float:
        """Calculate overall confidence from Textract response."""
        confidences = []
        
        for block in response.get('Blocks', []):
            if 'Confidence' in block:
                confidences.append(block['Confidence'])
        
        if not confidences:
            return 0.0
        
        # Return average confidence
        return sum(confidences) / len(confidences) / 100.0  # Convert to 0-1 scale
    
    def _mock_image_ocr(self, file_path: str) -> Dict[str, Any]:
        """Mock OCR for local development."""
        logger.info(f"MOCK: Performing OCR on image: {file_path}")
        
        # Generate mock allergen report text from image
        mock_text = """
ALLERGY TEST RESULTS

Patient ID: 12345
Test Date: 2025-12-27

DUST MITE PANEL:
Der p 1 (D. pteronyssinus): 4.2 kU/L - Class 3
Der f 1 (D. farinae): 3.8 kU/L - Class 2
House dust mite mix: 4.5 kU/L - Class 3

SEVERITY: MODERATE TO HIGH
Recommendation: Environmental controls needed
        """.strip()
        
        return {
            'success': True,
            'text': mock_text,
            'method': 'mock_ocr',
            'confidence': 0.92,
            'word_count': len(mock_text.split()),
            'character_count': len(mock_text),
            'blocks_detected': 15
        }
    
    def _mock_document_analysis(self, file_path: str) -> Dict[str, Any]:
        """Mock document analysis for local development."""
        logger.info(f"MOCK: Performing document analysis on: {file_path}")
        
        mock_text = """
COMPREHENSIVE ALLERGEN PANEL REPORT

Patient: Jane Smith
DOB: 1985-03-15
Test Date: 2025-12-27

DUST MITE ALLERGENS:
Dermatophagoides pteronyssinus: 5.2 kU/L (Class 3)
Dermatophagoides farinae: 4.1 kU/L (Class 3)
        """.strip()
        
        mock_tables = [
            {
                'rows': [
                    ['Allergen', 'Result', 'Class'],
                    ['Der p 1', '5.2 kU/L', 'Class 3'],
                    ['Der f 1', '4.1 kU/L', 'Class 3']
                ],
                'confidence': 0.95
            }
        ]
        
        mock_forms = [
            {'type': 'key', 'text': 'Patient Name', 'confidence': 0.98},
            {'type': 'value', 'text': 'Jane Smith', 'confidence': 0.96},
            {'type': 'key', 'text': 'Test Date', 'confidence': 0.97},
            {'type': 'value', 'text': '2025-12-27', 'confidence': 0.99}
        ]
        
        return {
            'success': True,
            'text': mock_text,
            'tables': mock_tables,
            'forms': mock_forms,
            'method': 'mock_analysis',
            'confidence': 0.94,
            'blocks_detected': 25
        }
    
    def validate_ocr_quality(self, ocr_result: Dict[str, Any]) -> Dict[str, Any]:
        """Validate OCR quality and provide recommendations."""
        validation = {
            'quality_score': 0.0,
            'issues': [],
            'recommendations': [],
            'is_acceptable': False
        }
        
        if not ocr_result.get('success'):
            validation['issues'].append('OCR processing failed')
            validation['recommendations'].append('Try different image or OCR method')
            return validation
        
        text = ocr_result.get('text', '')
        confidence = ocr_result.get('confidence', 0.0)
        
        # Check text length
        if len(text) < 50:
            validation['issues'].append('Very short text extracted')
            validation['recommendations'].append('Check image quality and resolution')
        
        # Check confidence
        if confidence < 0.7:
            validation['issues'].append('Low OCR confidence')
            validation['recommendations'].append('Improve image quality or lighting')
        
        # Check for allergen-related content
        allergen_terms = ['allergen', 'dust', 'mite', 'ige', 'ku/l', 'class']
        found_terms = sum(1 for term in allergen_terms if term.lower() in text.lower())
        
        if found_terms < 2:
            validation['issues'].append('Limited allergen-related content detected')
            validation['recommendations'].append('Verify this is an allergen test report')
        
        # Calculate quality score
        length_score = min(len(text) / 200, 1.0)
        confidence_score = confidence
        content_score = found_terms / len(allergen_terms)
        
        validation['quality_score'] = (length_score + confidence_score + content_score) / 3
        validation['is_acceptable'] = validation['quality_score'] >= 0.6
        
        if not validation['issues']:
            validation['recommendations'].append('OCR quality is good')
        
        return validation