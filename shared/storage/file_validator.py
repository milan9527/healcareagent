"""
File validation service for secure file uploads.
"""

import os
import hashlib
from typing import Dict, Any, Optional, List, Tuple
from pathlib import Path
import logging

# Try to import magic, fall back to mock mode if not available
try:
    import magic
    HAS_MAGIC = True
except ImportError:
    HAS_MAGIC = False

logger = logging.getLogger(__name__)


class FileValidator:
    """Validates uploaded files for security and format compliance."""
    
    # Allowed file types and their MIME types
    ALLOWED_TYPES = {
        'PDF': ['application/pdf'],
        'JPG': ['image/jpeg'],
        'JPEG': ['image/jpeg'], 
        'PNG': ['image/png']
    }
    
    # Maximum file sizes (in bytes)
    MAX_FILE_SIZES = {
        'PDF': 50 * 1024 * 1024,  # 50MB for PDF files
        'JPG': 10 * 1024 * 1024,  # 10MB for images
        'JPEG': 10 * 1024 * 1024, # 10MB for images
        'PNG': 10 * 1024 * 1024   # 10MB for images
    }
    
    # Dangerous file signatures to block
    DANGEROUS_SIGNATURES = [
        b'\x4D\x5A',  # PE executable
        b'\x7F\x45\x4C\x46',  # ELF executable
        b'\xCA\xFE\xBA\xBE',  # Java class file
        b'\xFE\xED\xFA\xCE',  # Mach-O executable
        b'\xFE\xED\xFA\xCF',  # Mach-O executable
    ]
    
    def __init__(self):
        """Initialize file validator."""
        self.mock_mode = not HAS_MAGIC
        if self.mock_mode:
            logger.warning("python-magic not available. Using mock mode for file validation.")
    
    def _has_libmagic(self) -> bool:
        """Check if libmagic is available."""
        return HAS_MAGIC
    
    def validate_file(self, 
                     file_path: str, 
                     original_filename: str,
                     max_size_override: Optional[int] = None) -> Dict[str, Any]:
        """
        Validate uploaded file for security and format compliance.
        
        Args:
            file_path: Path to the uploaded file
            original_filename: Original filename from upload
            max_size_override: Override default max size limit
            
        Returns:
            Validation result dictionary with status and details
        """
        try:
            result = {
                'valid': False,
                'file_type': None,
                'file_size': 0,
                'mime_type': None,
                'security_checks': {
                    'extension_valid': False,
                    'mime_type_valid': False,
                    'size_valid': False,
                    'signature_safe': False,
                    'filename_safe': False
                },
                'errors': [],
                'warnings': []
            }
            
            # Check if file exists
            if not os.path.exists(file_path):
                result['errors'].append(f"File not found: {file_path}")
                return result
            
            # Get file size
            file_size = os.path.getsize(file_path)
            result['file_size'] = file_size
            
            # Validate filename
            filename_result = self._validate_filename(original_filename)
            result['security_checks']['filename_safe'] = filename_result['safe']
            if not filename_result['safe']:
                result['errors'].extend(filename_result['errors'])
            
            # Get file extension
            file_extension = Path(original_filename).suffix.upper().lstrip('.')
            if not file_extension:
                result['errors'].append("File has no extension")
                return result
            
            # Validate file extension
            if file_extension not in self.ALLOWED_TYPES:
                result['errors'].append(f"File type '{file_extension}' not allowed. Allowed types: {list(self.ALLOWED_TYPES.keys())}")
                return result
            
            result['file_type'] = file_extension
            result['security_checks']['extension_valid'] = True
            
            # Validate file size
            max_size = max_size_override or self.MAX_FILE_SIZES.get(file_extension, 10 * 1024 * 1024)
            if file_size > max_size:
                result['errors'].append(f"File size ({file_size} bytes) exceeds maximum allowed size ({max_size} bytes)")
                return result
            
            result['security_checks']['size_valid'] = True
            
            # Validate MIME type
            mime_result = self._validate_mime_type(file_path, file_extension)
            result['mime_type'] = mime_result['mime_type']
            result['security_checks']['mime_type_valid'] = mime_result['valid']
            if not mime_result['valid']:
                result['errors'].extend(mime_result['errors'])
            
            # Check file signature for security
            signature_result = self._check_file_signature(file_path)
            result['security_checks']['signature_safe'] = signature_result['safe']
            if not signature_result['safe']:
                result['errors'].extend(signature_result['errors'])
            
            # Overall validation result
            result['valid'] = all([
                result['security_checks']['extension_valid'],
                result['security_checks']['mime_type_valid'],
                result['security_checks']['size_valid'],
                result['security_checks']['signature_safe'],
                result['security_checks']['filename_safe']
            ])
            
            logger.info(f"File validation completed for {original_filename}: {'PASSED' if result['valid'] else 'FAILED'}")
            return result
            
        except Exception as e:
            logger.error(f"Error validating file {original_filename}: {str(e)}")
            return {
                'valid': False,
                'errors': [f"Validation error: {str(e)}"],
                'file_type': None,
                'file_size': 0,
                'mime_type': None,
                'security_checks': {},
                'warnings': []
            }
    
    def _validate_filename(self, filename: str) -> Dict[str, Any]:
        """Validate filename for security issues."""
        result = {'safe': True, 'errors': []}
        
        # Check for path traversal attempts
        if '..' in filename or '/' in filename or '\\' in filename:
            result['safe'] = False
            result['errors'].append("Filename contains path traversal characters")
        
        # Check for null bytes
        if '\x00' in filename:
            result['safe'] = False
            result['errors'].append("Filename contains null bytes")
        
        # Check filename length
        if len(filename) > 255:
            result['safe'] = False
            result['errors'].append("Filename too long (max 255 characters)")
        
        # Check for dangerous characters
        dangerous_chars = ['<', '>', ':', '"', '|', '?', '*']
        if any(char in filename for char in dangerous_chars):
            result['safe'] = False
            result['errors'].append("Filename contains dangerous characters")
        
        return result
    
    def _validate_mime_type(self, file_path: str, expected_type: str) -> Dict[str, Any]:
        """Validate file MIME type matches expected type."""
        result = {'valid': False, 'mime_type': None, 'errors': []}
        
        try:
            if self.mock_mode:
                # Mock MIME type validation
                mock_mime_types = {
                    'PDF': 'application/pdf',
                    'JPG': 'image/jpeg',
                    'JPEG': 'image/jpeg',
                    'PNG': 'image/png'
                }
                result['mime_type'] = mock_mime_types.get(expected_type, 'application/octet-stream')
                result['valid'] = expected_type in mock_mime_types
                logger.info(f"MOCK: MIME type validation for {expected_type}: {result['mime_type']}")
                return result
            
            # Use libmagic to detect MIME type
            mime = magic.Magic(mime=True)
            detected_mime = mime.from_file(file_path)
            result['mime_type'] = detected_mime
            
            # Check if detected MIME type matches expected
            allowed_mimes = self.ALLOWED_TYPES.get(expected_type, [])
            if detected_mime not in allowed_mimes:
                result['errors'].append(f"MIME type '{detected_mime}' does not match expected type '{expected_type}'. Expected: {allowed_mimes}")
                return result
            
            result['valid'] = True
            return result
            
        except Exception as e:
            result['errors'].append(f"MIME type validation error: {str(e)}")
            return result
    
    def _check_file_signature(self, file_path: str) -> Dict[str, Any]:
        """Check file signature for dangerous content."""
        result = {'safe': True, 'errors': []}
        
        try:
            with open(file_path, 'rb') as f:
                # Read first 16 bytes for signature check
                header = f.read(16)
                
                # Check against dangerous signatures
                for signature in self.DANGEROUS_SIGNATURES:
                    if header.startswith(signature):
                        result['safe'] = False
                        result['errors'].append("File contains dangerous executable signature")
                        break
                
                # Additional checks for specific file types
                if len(header) >= 4:
                    # Check for PDF signature
                    if header.startswith(b'%PDF'):
                        # Valid PDF signature
                        pass
                    elif header.startswith(b'\xFF\xD8\xFF'):
                        # Valid JPEG signature
                        pass
                    elif header.startswith(b'\x89PNG\r\n\x1a\n'):
                        # Valid PNG signature
                        pass
            
            return result
            
        except Exception as e:
            result['safe'] = False
            result['errors'].append(f"Signature check error: {str(e)}")
            return result
    
    def calculate_file_hash(self, file_path: str) -> str:
        """Calculate SHA-256 hash of file for integrity checking."""
        try:
            sha256_hash = hashlib.sha256()
            with open(file_path, 'rb') as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    sha256_hash.update(chunk)
            return sha256_hash.hexdigest()
        except Exception as e:
            logger.error(f"Error calculating file hash: {str(e)}")
            return ""
    
    def get_file_metadata(self, file_path: str, original_filename: str) -> Dict[str, Any]:
        """Get comprehensive file metadata."""
        try:
            stat = os.stat(file_path)
            return {
                'filename': original_filename,
                'size': stat.st_size,
                'created': stat.st_ctime,
                'modified': stat.st_mtime,
                'hash': self.calculate_file_hash(file_path),
                'extension': Path(original_filename).suffix.upper().lstrip('.'),
                'path': file_path
            }
        except Exception as e:
            logger.error(f"Error getting file metadata: {str(e)}")
            return {}