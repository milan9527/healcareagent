"""
Data Access Layer for Smart Allergen Cartoonizer database operations.
"""

import json
import logging
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime
import uuid

from .connection import DatabaseConnection
from ..models import (
    UserProfile, AllergenReport, AllergenAnalysis, CartoonProfile,
    TreatmentSolution, RAGDocument, ProcessingStatus, SeverityLevel
)

logger = logging.getLogger(__name__)


class DataAccessLayer:
    """Data Access Layer for database operations."""
    
    def __init__(self, db_connection: DatabaseConnection):
        """Initialize with database connection."""
        self.db = db_connection
    
    # User operations
    def create_user(self, user: UserProfile) -> bool:
        """Create a new user."""
        try:
            sql = """
            INSERT INTO users (
                user_id, email, first_name, last_name, user_type, cognito_user_id,
                privacy_settings, profile_data, last_login, email_verified, is_active,
                created_at, updated_at, metadata
            ) VALUES (
                :user_id, :email, :first_name, :last_name, :user_type, :cognito_user_id,
                :privacy_settings::jsonb, :profile_data::jsonb, :last_login, :email_verified, :is_active,
                :created_at, :updated_at, :metadata::jsonb
            )
            """
            
            parameters = [
                {'name': 'user_id', 'value': {'stringValue': user.user_id}},
                {'name': 'email', 'value': {'stringValue': user.email}},
                {'name': 'first_name', 'value': {'stringValue': user.first_name or ''}},
                {'name': 'last_name', 'value': {'stringValue': user.last_name or ''}},
                {'name': 'user_type', 'value': {'stringValue': user.user_type}},
                {'name': 'cognito_user_id', 'value': {'stringValue': user.cognito_user_id}},
                {'name': 'privacy_settings', 'value': {'stringValue': json.dumps(user.privacy_settings)}},
                {'name': 'profile_data', 'value': {'stringValue': json.dumps(user.profile_data)}},
                {'name': 'last_login', 'value': {'stringValue': user.last_login.isoformat() if user.last_login else ''}},
                {'name': 'email_verified', 'value': {'booleanValue': user.email_verified}},
                {'name': 'is_active', 'value': {'booleanValue': user.is_active}},
                {'name': 'created_at', 'value': {'stringValue': user.created_at.isoformat()}},
                {'name': 'updated_at', 'value': {'stringValue': user.updated_at.isoformat() if user.updated_at else user.created_at.isoformat()}},
                {'name': 'metadata', 'value': {'stringValue': json.dumps(user.metadata)}}
            ]
            
            self.db.execute_statement(sql, parameters)
            logger.info(f"Created user: {user.user_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error creating user {user.user_id}: {str(e)}")
            return False
    
    def get_user_by_id(self, user_id: str) -> Optional[UserProfile]:
        """Get user by ID."""
        try:
            sql = "SELECT * FROM users WHERE user_id = :user_id"
            parameters = [{'name': 'user_id', 'value': {'stringValue': user_id}}]
            
            result = self.db.execute_statement(sql, parameters)
            
            if self.db.mock_mode:
                # Return mock user for testing
                return UserProfile(
                    user_id=user_id,
                    email="test@example.com",
                    user_type="patient",
                    cognito_user_id="mock_cognito_id"
                )
            
            if result.get('records'):
                record = result['records'][0]
                return self._record_to_user_profile(record)
            
            return None
            
        except Exception as e:
            logger.error(f"Error getting user {user_id}: {str(e)}")
            return None
    
    def get_user_by_email(self, email: str) -> Optional[UserProfile]:
        """Get user by email."""
        try:
            sql = "SELECT * FROM users WHERE email = :email"
            parameters = [{'name': 'email', 'value': {'stringValue': email}}]
            
            result = self.db.execute_statement(sql, parameters)
            
            if self.db.mock_mode:
                return UserProfile(
                    user_id="mock_user_id",
                    email=email,
                    user_type="patient",
                    cognito_user_id="mock_cognito_id"
                )
            
            if result.get('records'):
                record = result['records'][0]
                return self._record_to_user_profile(record)
            
            return None
            
        except Exception as e:
            logger.error(f"Error getting user by email {email}: {str(e)}")
            return None
    
    # Allergen Report operations
    def create_allergen_report(self, report: AllergenReport) -> bool:
        """Create a new allergen report."""
        try:
            sql = """
            INSERT INTO allergen_reports (
                report_id, user_id, file_path, file_name, file_type, file_size,
                processing_status, extracted_text, extracted_data, ocr_confidence,
                ocr_method, upload_timestamp, processing_started, processing_completed,
                error_message, retry_count, analysis_id, created_at, updated_at, metadata
            ) VALUES (
                :report_id, :user_id, :file_path, :file_name, :file_type, :file_size,
                :processing_status, :extracted_text, :extracted_data::jsonb, :ocr_confidence,
                :ocr_method, :upload_timestamp, :processing_started, :processing_completed,
                :error_message, :retry_count, :analysis_id, :created_at, :updated_at, :metadata::jsonb
            )
            """
            
            parameters = [
                {'name': 'report_id', 'value': {'stringValue': report.report_id}},
                {'name': 'user_id', 'value': {'stringValue': report.user_id}},
                {'name': 'file_path', 'value': {'stringValue': report.file_path}},
                {'name': 'file_name', 'value': {'stringValue': report.file_name}},
                {'name': 'file_type', 'value': {'stringValue': report.file_type}},
                {'name': 'file_size', 'value': {'longValue': report.file_size}},
                {'name': 'processing_status', 'value': {'stringValue': report.processing_status.value}},
                {'name': 'extracted_text', 'value': {'stringValue': report.extracted_text or ''}},
                {'name': 'extracted_data', 'value': {'stringValue': json.dumps(report.extracted_data)}},
                {'name': 'ocr_confidence', 'value': {'doubleValue': report.ocr_confidence or 0.0}},
                {'name': 'ocr_method', 'value': {'stringValue': report.ocr_method or ''}},
                {'name': 'upload_timestamp', 'value': {'stringValue': report.upload_timestamp.isoformat()}},
                {'name': 'processing_started', 'value': {'stringValue': report.processing_started.isoformat() if report.processing_started else ''}},
                {'name': 'processing_completed', 'value': {'stringValue': report.processing_completed.isoformat() if report.processing_completed else ''}},
                {'name': 'error_message', 'value': {'stringValue': report.error_message or ''}},
                {'name': 'retry_count', 'value': {'longValue': report.retry_count}},
                {'name': 'analysis_id', 'value': {'stringValue': report.analysis_id or ''}},
                {'name': 'created_at', 'value': {'stringValue': report.created_at.isoformat()}},
                {'name': 'updated_at', 'value': {'stringValue': report.updated_at.isoformat() if report.updated_at else report.created_at.isoformat()}},
                {'name': 'metadata', 'value': {'stringValue': json.dumps(report.metadata)}}
            ]
            
            self.db.execute_statement(sql, parameters)
            logger.info(f"Created allergen report: {report.report_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error creating allergen report {report.report_id}: {str(e)}")
            return False
    
    def get_reports_by_user(self, user_id: str) -> List[AllergenReport]:
        """Get all reports for a user."""
        try:
            sql = """
            SELECT * FROM allergen_reports 
            WHERE user_id = :user_id 
            ORDER BY upload_timestamp DESC
            """
            parameters = [{'name': 'user_id', 'value': {'stringValue': user_id}}]
            
            result = self.db.execute_statement(sql, parameters)
            
            if self.db.mock_mode:
                return []  # Return empty list for mock mode
            
            reports = []
            if result.get('records'):
                for record in result['records']:
                    report = self._record_to_allergen_report(record)
                    if report:
                        reports.append(report)
            
            return reports
            
        except Exception as e:
            logger.error(f"Error getting reports for user {user_id}: {str(e)}")
            return []
    
    # Vector search operations for RAG
    def search_similar_documents(self, query_embedding: List[float], limit: int = 5) -> List[Dict[str, Any]]:
        """Search for similar document chunks using vector similarity."""
        try:
            # Convert embedding to pgvector format
            embedding_str = '[' + ','.join(map(str, query_embedding)) + ']'
            
            sql = """
            SELECT 
                dc.chunk_id,
                dc.content,
                dc.document_id,
                rd.title,
                rd.category,
                (dc.embedding <=> :query_embedding::vector) as distance
            FROM document_chunks dc
            JOIN rag_documents rd ON dc.document_id = rd.document_id
            WHERE rd.is_processed = true
            ORDER BY dc.embedding <=> :query_embedding::vector
            LIMIT :limit
            """
            
            parameters = [
                {'name': 'query_embedding', 'value': {'stringValue': embedding_str}},
                {'name': 'limit', 'value': {'longValue': limit}}
            ]
            
            result = self.db.execute_statement(sql, parameters)
            
            if self.db.mock_mode:
                return [
                    {
                        'chunk_id': 'mock_chunk_1',
                        'content': 'Mock document content about dust mite allergies...',
                        'document_id': 'mock_doc_1',
                        'title': 'Mock Allergy Guidelines',
                        'category': 'treatment',
                        'distance': 0.1
                    }
                ]
            
            chunks = []
            if result.get('records'):
                for record in result['records']:
                    chunk_data = self._record_to_dict(record)
                    chunks.append(chunk_data)
            
            return chunks
            
        except Exception as e:
            logger.error(f"Error searching similar documents: {str(e)}")
            return []
    
    def store_document_chunk(self, chunk_id: str, document_id: str, content: str, 
                           chunk_index: int, start_pos: int, end_pos: int,
                           embedding: Optional[List[float]] = None) -> bool:
        """Store a document chunk with optional embedding."""
        try:
            embedding_str = None
            if embedding:
                embedding_str = '[' + ','.join(map(str, embedding)) + ']'
            
            sql = """
            INSERT INTO document_chunks (
                chunk_id, document_id, content, chunk_index, start_position, 
                end_position, embedding, created_at, updated_at
            ) VALUES (
                :chunk_id, :document_id, :content, :chunk_index, :start_position,
                :end_position, :embedding::vector, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP
            )
            """
            
            parameters = [
                {'name': 'chunk_id', 'value': {'stringValue': chunk_id}},
                {'name': 'document_id', 'value': {'stringValue': document_id}},
                {'name': 'content', 'value': {'stringValue': content}},
                {'name': 'chunk_index', 'value': {'longValue': chunk_index}},
                {'name': 'start_position', 'value': {'longValue': start_pos}},
                {'name': 'end_position', 'value': {'longValue': end_pos}},
                {'name': 'embedding', 'value': {'stringValue': embedding_str or 'NULL'}}
            ]
            
            self.db.execute_statement(sql, parameters)
            logger.info(f"Stored document chunk: {chunk_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error storing document chunk {chunk_id}: {str(e)}")
            return False
    
    # Audit logging
    def log_audit_event(self, user_id: Optional[str], action: str, resource_type: str,
                       resource_id: Optional[str] = None, details: Optional[Dict[str, Any]] = None,
                       ip_address: Optional[str] = None, user_agent: Optional[str] = None,
                       session_id: Optional[str] = None, success: bool = True,
                       error_message: Optional[str] = None) -> bool:
        """Log an audit event."""
        try:
            sql = """
            INSERT INTO audit_logs (
                user_id, action, resource_type, resource_id, details,
                ip_address, user_agent, session_id, success, error_message, timestamp
            ) VALUES (
                :user_id, :action, :resource_type, :resource_id, :details::jsonb,
                CASE WHEN :ip_address = '' THEN NULL ELSE :ip_address::inet END, 
                :user_agent, :session_id, :success, :error_message, CURRENT_TIMESTAMP
            )
            """
            
            parameters = [
                {'name': 'user_id', 'value': {'stringValue': user_id or ''}},
                {'name': 'action', 'value': {'stringValue': action}},
                {'name': 'resource_type', 'value': {'stringValue': resource_type}},
                {'name': 'resource_id', 'value': {'stringValue': resource_id or ''}},
                {'name': 'details', 'value': {'stringValue': json.dumps(details or {})}},
                {'name': 'ip_address', 'value': {'stringValue': ip_address or ''}},
                {'name': 'user_agent', 'value': {'stringValue': user_agent or ''}},
                {'name': 'session_id', 'value': {'stringValue': session_id or ''}},
                {'name': 'success', 'value': {'booleanValue': success}},
                {'name': 'error_message', 'value': {'stringValue': error_message or ''}}
            ]
            
            self.db.execute_statement(sql, parameters)
            return True
            
        except Exception as e:
            logger.error(f"Error logging audit event: {str(e)}")
            return False
    
    # Helper methods for record conversion
    def _record_to_user_profile(self, record: List[Dict[str, Any]]) -> Optional[UserProfile]:
        """Convert database record to UserProfile."""
        try:
            # This is a simplified conversion - in real implementation,
            # you'd parse the actual record structure from Aurora Data API
            data = self._record_to_dict(record)
            return UserProfile.from_dict(data)
        except Exception as e:
            logger.error(f"Error converting record to UserProfile: {str(e)}")
            return None
    
    def _record_to_allergen_report(self, record: List[Dict[str, Any]]) -> Optional[AllergenReport]:
        """Convert database record to AllergenReport."""
        try:
            data = self._record_to_dict(record)
            return AllergenReport.from_dict(data)
        except Exception as e:
            logger.error(f"Error converting record to AllergenReport: {str(e)}")
            return None
    
    def _record_to_dict(self, record: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Convert Aurora Data API record to dictionary."""
        # This is a simplified implementation
        # In real usage, you'd parse the actual Aurora Data API record format
        return {}
    
    # Sample data creation
    def create_sample_data(self) -> bool:
        """Create sample user and business data for testing."""
        try:
            logger.info("Creating sample data...")
            
            # Create sample users
            sample_users = [
                UserProfile(
                    user_id="sample_patient_001",
                    email="patient1@example.com",
                    first_name="John",
                    last_name="Doe",
                    user_type="patient",
                    cognito_user_id="cognito_patient_001",
                    email_verified=True
                ),
                UserProfile(
                    user_id="sample_admin_001",
                    email="admin1@example.com",
                    first_name="Dr. Jane",
                    last_name="Smith",
                    user_type="administrator",
                    cognito_user_id="cognito_admin_001",
                    email_verified=True
                )
            ]
            
            for user in sample_users:
                self.create_user(user)
            
            # Create sample allergen report
            sample_report = AllergenReport(
                report_id="sample_report_001",
                user_id="sample_patient_001",
                file_path="s3://sample-bucket/reports/sample_report_001.pdf",
                file_name="allergy_test_results.pdf",
                file_type="PDF",
                file_size=1024000,
                processing_status=ProcessingStatus.COMPLETED,
                extracted_text="Sample allergen test results showing dust mite levels...",
                extracted_data={
                    "test_date": "2024-01-15",
                    "lab_name": "Sample Allergy Lab",
                    "allergens": {
                        "dust_mite": "3.2 kU/L",
                        "cat_dander": "0.1 kU/L"
                    }
                },
                ocr_confidence=0.95
            )
            
            self.create_allergen_report(sample_report)
            
            logger.info("Sample data created successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error creating sample data: {str(e)}")
            return False