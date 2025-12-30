"""
Data Desensitization Service for Smart Allergen Cartoonizer

This service provides PII detection, masking, and encryption capabilities
to ensure sensitive data is properly protected throughout the system.
"""

import re
import hashlib
import logging
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime
import json
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import base64
import os

logger = logging.getLogger(__name__)


class DataDesensitizer:
    """
    Service for detecting and masking PII in text and data structures.
    Provides encryption capabilities for sensitive data storage.
    """
    
    def __init__(self, encryption_key: Optional[str] = None):
        """
        Initialize the data desensitizer.
        
        Args:
            encryption_key: Optional encryption key. If not provided, generates one.
        """
        # PII detection patterns
        self.pii_patterns = {
            'email': re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'),
            'phone': re.compile(r'\b(?:\+?1[-.\s]?)?\(?([0-9]{3})\)?[-.\s]?([0-9]{3})[-.\s]?([0-9]{4})\b'),
            'ssn': re.compile(r'\b\d{3}-?\d{2}-?\d{4}\b'),
            'credit_card': re.compile(r'\b(?:\d{4}[-\s]?){3}\d{4}\b'),
            'date_of_birth': re.compile(r'\b(?:0[1-9]|1[0-2])[/-](?:0[1-9]|[12]\d|3[01])[/-](?:19|20)\d{2}\b'),
            'address': re.compile(r'\b\d+\s+[A-Za-z0-9\s,.-]+(?:Street|St|Avenue|Ave|Road|Rd|Boulevard|Blvd|Lane|Ln|Drive|Dr|Court|Ct|Place|Pl)\b', re.IGNORECASE),
            'name': re.compile(r'\b[A-Z][a-z]+\s+[A-Z][a-z]+\b')  # Simple name pattern
        }
        
        # Initialize encryption
        self._setup_encryption(encryption_key)
        
        logger.info("Data desensitizer initialized with PII detection and encryption capabilities")
    
    def _setup_encryption(self, encryption_key: Optional[str] = None) -> None:
        """Set up encryption capabilities."""
        try:
            if encryption_key:
                # Use provided key
                key = encryption_key.encode()
            else:
                # Generate key from environment or create new one
                password = os.environ.get('DESENSITIZER_PASSWORD', 'default_password_change_in_production').encode()
                salt = os.environ.get('DESENSITIZER_SALT', 'default_salt_change_in_production').encode()
                
                kdf = PBKDF2HMAC(
                    algorithm=hashes.SHA256(),
                    length=32,
                    salt=salt,
                    iterations=100000,
                )
                key = base64.urlsafe_b64encode(kdf.derive(password))
            
            self.cipher_suite = Fernet(key)
            logger.info("Encryption initialized successfully")
            
        except Exception as e:
            logger.error(f"Error setting up encryption: {str(e)}")
            # Fallback to basic encryption for development
            self.cipher_suite = Fernet(Fernet.generate_key())
    
    def detect_pii(self, text: str) -> Dict[str, List[Dict[str, Any]]]:
        """
        Detect PII in text content.
        
        Args:
            text: Text to analyze for PII
            
        Returns:
            Dictionary mapping PII types to detected instances
        """
        try:
            detected_pii = {}
            
            for pii_type, pattern in self.pii_patterns.items():
                matches = []
                for match in pattern.finditer(text):
                    matches.append({
                        'value': match.group(),
                        'start': match.start(),
                        'end': match.end(),
                        'confidence': self._calculate_confidence(pii_type, match.group())
                    })
                
                if matches:
                    detected_pii[pii_type] = matches
            
            logger.info(f"PII detection completed: {len(detected_pii)} types found")
            return detected_pii
            
        except Exception as e:
            logger.error(f"Error detecting PII: {str(e)}")
            return {}
    
    def _calculate_confidence(self, pii_type: str, value: str) -> float:
        """Calculate confidence score for PII detection."""
        # Simple confidence calculation based on pattern strength
        confidence_scores = {
            'email': 0.95 if '@' in value and '.' in value else 0.7,
            'phone': 0.9 if len(re.sub(r'[^\d]', '', value)) == 10 else 0.7,
            'ssn': 0.95 if len(re.sub(r'[^\d]', '', value)) == 9 else 0.8,
            'credit_card': 0.9,
            'date_of_birth': 0.8,
            'address': 0.7,
            'name': 0.6  # Names are harder to detect accurately
        }
        
        return confidence_scores.get(pii_type, 0.5)
    
    def mask_pii(self, text: str, mask_char: str = '*', preserve_format: bool = True) -> Tuple[str, Dict[str, Any]]:
        """
        Mask PII in text content.
        
        Args:
            text: Text to mask
            mask_char: Character to use for masking
            preserve_format: Whether to preserve original format
            
        Returns:
            Tuple of (masked_text, masking_report)
        """
        try:
            detected_pii = self.detect_pii(text)
            masked_text = text
            masking_report = {
                'original_length': len(text),
                'pii_detected': len(detected_pii),
                'masked_instances': 0,
                'masking_timestamp': datetime.utcnow().isoformat()
            }
            
            # Sort matches by position (reverse order to maintain positions)
            all_matches = []
            for pii_type, matches in detected_pii.items():
                for match in matches:
                    match['type'] = pii_type
                    all_matches.append(match)
            
            all_matches.sort(key=lambda x: x['start'], reverse=True)
            
            # Apply masking
            for match in all_matches:
                start, end = match['start'], match['end']
                original_value = match['value']
                
                if preserve_format:
                    masked_value = self._preserve_format_mask(original_value, mask_char)
                else:
                    masked_value = mask_char * len(original_value)
                
                masked_text = masked_text[:start] + masked_value + masked_text[end:]
                masking_report['masked_instances'] += 1
            
            masking_report['final_length'] = len(masked_text)
            
            logger.info(f"PII masking completed: {masking_report['masked_instances']} instances masked")
            return masked_text, masking_report
            
        except Exception as e:
            logger.error(f"Error masking PII: {str(e)}")
            return text, {'error': str(e)}
    
    def _preserve_format_mask(self, value: str, mask_char: str) -> str:
        """Mask value while preserving format characters."""
        masked = ""
        for char in value:
            if char.isalnum():
                masked += mask_char
            else:
                masked += char
        return masked
    
    def encrypt_sensitive_data(self, data: Any) -> str:
        """
        Encrypt sensitive data for storage.
        
        Args:
            data: Data to encrypt (will be JSON serialized)
            
        Returns:
            Encrypted data as base64 string
        """
        try:
            # Serialize data to JSON
            json_data = json.dumps(data, default=str)
            
            # Encrypt the data
            encrypted_data = self.cipher_suite.encrypt(json_data.encode())
            
            # Return as base64 string
            return base64.b64encode(encrypted_data).decode()
            
        except Exception as e:
            logger.error(f"Error encrypting data: {str(e)}")
            raise
    
    def decrypt_sensitive_data(self, encrypted_data: str) -> Any:
        """
        Decrypt sensitive data from storage.
        
        Args:
            encrypted_data: Base64 encoded encrypted data
            
        Returns:
            Decrypted and deserialized data
        """
        try:
            # Decode from base64
            encrypted_bytes = base64.b64decode(encrypted_data.encode())
            
            # Decrypt the data
            decrypted_bytes = self.cipher_suite.decrypt(encrypted_bytes)
            
            # Deserialize from JSON
            return json.loads(decrypted_bytes.decode())
            
        except Exception as e:
            logger.error(f"Error decrypting data: {str(e)}")
            raise
    
    def hash_identifier(self, identifier: str, salt: Optional[str] = None) -> str:
        """
        Create a secure hash of an identifier for anonymization.
        
        Args:
            identifier: Identifier to hash
            salt: Optional salt for hashing
            
        Returns:
            Hexadecimal hash string
        """
        try:
            if salt is None:
                salt = os.environ.get('HASH_SALT', 'default_salt_change_in_production')
            
            # Combine identifier with salt
            salted_identifier = f"{identifier}{salt}"
            
            # Create SHA-256 hash
            hash_object = hashlib.sha256(salted_identifier.encode())
            return hash_object.hexdigest()
            
        except Exception as e:
            logger.error(f"Error hashing identifier: {str(e)}")
            raise
    
    def desensitize_medical_data(self, medical_text: str) -> Dict[str, Any]:
        """
        Specialized desensitization for medical/allergen data.
        
        Args:
            medical_text: Medical text content
            
        Returns:
            Desensitization report with masked text and metadata
        """
        try:
            # Detect PII
            pii_detected = self.detect_pii(medical_text)
            
            # Mask PII while preserving medical information
            masked_text, masking_report = self.mask_pii(medical_text)
            
            # Additional medical-specific patterns
            medical_patterns = {
                'patient_id': re.compile(r'\b(?:Patient|ID|MRN)[\s:]+([A-Z0-9-]+)\b', re.IGNORECASE),
                'lab_values': re.compile(r'\b\d+\.?\d*\s*(?:kU/L|IU/mL|mg/dL|ng/mL)\b'),
                'dates': re.compile(r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b')
            }
            
            medical_data = {}
            for pattern_name, pattern in medical_patterns.items():
                matches = pattern.findall(masked_text)
                if matches:
                    medical_data[pattern_name] = matches
            
            return {
                'masked_text': masked_text,
                'pii_detected': pii_detected,
                'masking_report': masking_report,
                'medical_data_preserved': medical_data,
                'desensitization_timestamp': datetime.utcnow().isoformat(),
                'is_medical_content': len(medical_data) > 0
            }
            
        except Exception as e:
            logger.error(f"Error desensitizing medical data: {str(e)}")
            return {
                'error': str(e),
                'masked_text': medical_text,
                'desensitization_timestamp': datetime.utcnow().isoformat()
            }
    
    def create_secure_access_pattern(self, user_id: str, data_type: str, access_level: str) -> Dict[str, Any]:
        """
        Create secure data access patterns with proper authorization.
        
        Args:
            user_id: User requesting access
            data_type: Type of data being accessed
            access_level: Required access level
            
        Returns:
            Access pattern configuration
        """
        try:
            # Hash user ID for privacy
            hashed_user_id = self.hash_identifier(user_id)
            
            # Create access token
            access_token = self.hash_identifier(f"{user_id}{data_type}{datetime.utcnow().isoformat()}")
            
            access_pattern = {
                'hashed_user_id': hashed_user_id,
                'data_type': data_type,
                'access_level': access_level,
                'access_token': access_token,
                'created_at': datetime.utcnow().isoformat(),
                'expires_at': (datetime.utcnow().timestamp() + 3600),  # 1 hour expiry
                'permissions': self._get_permissions_for_level(access_level),
                'audit_required': True
            }
            
            logger.info(f"Secure access pattern created for user {hashed_user_id[:8]}...")
            return access_pattern
            
        except Exception as e:
            logger.error(f"Error creating secure access pattern: {str(e)}")
            raise
    
    def _get_permissions_for_level(self, access_level: str) -> List[str]:
        """Get permissions based on access level."""
        permission_levels = {
            'read': ['view_data'],
            'write': ['view_data', 'modify_data'],
            'admin': ['view_data', 'modify_data', 'delete_data', 'export_data'],
            'patient': ['view_data', 'view_own_data', 'modify_own_profile'],
            'healthcare_provider': ['view_data', 'view_patient_data', 'create_reports', 'modify_patient_data']
        }
        
        return permission_levels.get(access_level, ['view_data'])
    
    def validate_data_access(self, access_pattern: Dict[str, Any], requested_action: str) -> bool:
        """
        Validate if a data access request is authorized.
        
        Args:
            access_pattern: Access pattern from create_secure_access_pattern
            requested_action: Action being requested
            
        Returns:
            True if access is authorized
        """
        try:
            # Check if access token is expired
            if datetime.utcnow().timestamp() > access_pattern.get('expires_at', 0):
                logger.warning("Access token expired")
                return False
            
            # Check if action is permitted
            permissions = access_pattern.get('permissions', [])
            
            action_permission_map = {
                'read': 'view_data',
                'write': 'modify_data',
                'delete': 'delete_data',
                'export': 'export_data',
                'view_own': 'view_own_data',
                'modify_own': 'modify_own_profile'
            }
            
            required_permission = action_permission_map.get(requested_action)
            if required_permission and required_permission not in permissions:
                logger.warning(f"Insufficient permissions for action: {requested_action}")
                return False
            
            return True
            
        except Exception as e:
            logger.error(f"Error validating data access: {str(e)}")
            return False