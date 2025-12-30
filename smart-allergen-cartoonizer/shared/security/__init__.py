"""
Security module for Smart Allergen Cartoonizer.

This module provides security services including:
- Data desensitization and PII detection
- Audit logging and compliance
- Encryption and secure data handling
"""

from .data_desensitizer import DataDesensitizer
from .audit_logger import AuditLogger

__all__ = [
    'DataDesensitizer',
    'AuditLogger'
]