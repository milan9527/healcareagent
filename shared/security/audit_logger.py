"""
Audit Logging System for Smart Allergen Cartoonizer

This service provides comprehensive audit trail functionality for compliance
and security monitoring. Tracks all data access, modifications, and system events.
"""

import logging
import json
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from enum import Enum
import hashlib
import os
from dataclasses import dataclass, asdict

logger = logging.getLogger(__name__)


class AuditEventType(Enum):
    """Types of audit events."""
    USER_LOGIN = "user_login"
    USER_LOGOUT = "user_logout"
    DATA_ACCESS = "data_access"
    DATA_MODIFICATION = "data_modification"
    DATA_DELETION = "data_deletion"
    FILE_UPLOAD = "file_upload"
    FILE_DOWNLOAD = "file_download"
    REPORT_GENERATION = "report_generation"
    SYSTEM_ERROR = "system_error"
    SECURITY_VIOLATION = "security_violation"
    ADMIN_ACTION = "admin_action"
    PII_ACCESS = "pii_access"
    ENCRYPTION_EVENT = "encryption_event"


class AuditSeverity(Enum):
    """Severity levels for audit events."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class AuditEvent:
    """Audit event data structure."""
    event_id: str
    event_type: AuditEventType
    severity: AuditSeverity
    timestamp: str
    user_id: Optional[str]
    session_id: Optional[str]
    ip_address: Optional[str]
    user_agent: Optional[str]
    resource_type: Optional[str]
    resource_id: Optional[str]
    action: str
    outcome: str  # success, failure, error
    details: Dict[str, Any]
    metadata: Dict[str, Any]


class AuditLogger:
    """
    Comprehensive audit logging system for security and compliance.
    """
    
    def __init__(self, storage_backend: str = "file", config: Optional[Dict[str, Any]] = None):
        """
        Initialize the audit logger.
        
        Args:
            storage_backend: Storage backend type (file, database, cloudwatch)
            config: Configuration options
        """
        self.storage_backend = storage_backend
        self.config = config or {}
        
        # Initialize storage
        self._setup_storage()
        
        # Event counters for monitoring
        self.event_counters = {event_type.value: 0 for event_type in AuditEventType}
        
        logger.info(f"Audit logger initialized with {storage_backend} backend")
    
    def _setup_storage(self) -> None:
        """Set up audit log storage backend."""
        try:
            if self.storage_backend == "file":
                self.log_directory = self.config.get('log_directory', 'logs/audit')
                os.makedirs(self.log_directory, exist_ok=True)
                
            elif self.storage_backend == "database":
                # Database storage would be implemented here
                logger.info("Database audit storage configured")
                
            elif self.storage_backend == "cloudwatch":
                # CloudWatch integration would be implemented here
                logger.info("CloudWatch audit storage configured")
                
            else:
                logger.warning(f"Unknown storage backend: {self.storage_backend}, using file storage")
                self.storage_backend = "file"
                self.log_directory = 'logs/audit'
                os.makedirs(self.log_directory, exist_ok=True)
                
        except Exception as e:
            logger.error(f"Error setting up audit storage: {str(e)}")
            # Fallback to basic file logging
            self.storage_backend = "file"
            self.log_directory = 'logs/audit'
            os.makedirs(self.log_directory, exist_ok=True)
    
    def log_event(self, 
                  event_type: AuditEventType,
                  action: str,
                  outcome: str = "success",
                  severity: AuditSeverity = AuditSeverity.MEDIUM,
                  user_id: Optional[str] = None,
                  session_id: Optional[str] = None,
                  ip_address: Optional[str] = None,
                  user_agent: Optional[str] = None,
                  resource_type: Optional[str] = None,
                  resource_id: Optional[str] = None,
                  details: Optional[Dict[str, Any]] = None,
                  metadata: Optional[Dict[str, Any]] = None) -> str:
        """
        Log an audit event.
        
        Args:
            event_type: Type of event
            action: Action performed
            outcome: Outcome of the action
            severity: Event severity
            user_id: User performing the action
            session_id: Session identifier
            ip_address: Client IP address
            user_agent: Client user agent
            resource_type: Type of resource accessed
            resource_id: Identifier of resource
            details: Additional event details
            metadata: Event metadata
            
        Returns:
            Event ID for tracking
        """
        try:
            # Generate unique event ID
            event_id = self._generate_event_id(event_type, user_id)
            
            # Create audit event
            audit_event = AuditEvent(
                event_id=event_id,
                event_type=event_type,
                severity=severity,
                timestamp=datetime.utcnow().isoformat(),
                user_id=self._hash_user_id(user_id) if user_id else None,
                session_id=session_id,
                ip_address=self._mask_ip_address(ip_address) if ip_address else None,
                user_agent=user_agent,
                resource_type=resource_type,
                resource_id=resource_id,
                action=action,
                outcome=outcome,
                details=details or {},
                metadata=metadata or {}
            )
            
            # Store the event
            self._store_event(audit_event)
            
            # Update counters
            self.event_counters[event_type.value] += 1
            
            # Log critical events immediately
            if severity == AuditSeverity.CRITICAL:
                logger.critical(f"CRITICAL AUDIT EVENT: {event_type.value} - {action} - {outcome}")
            
            return event_id
            
        except Exception as e:
            logger.error(f"Error logging audit event: {str(e)}")
            # Ensure audit failures don't break the system
            return f"error_{datetime.utcnow().timestamp()}"
    
    def _generate_event_id(self, event_type: AuditEventType, user_id: Optional[str]) -> str:
        """Generate unique event ID."""
        timestamp = datetime.utcnow().isoformat()
        unique_string = f"{event_type.value}_{user_id}_{timestamp}"
        return hashlib.sha256(unique_string.encode()).hexdigest()[:16]
    
    def _hash_user_id(self, user_id: str) -> str:
        """Hash user ID for privacy while maintaining auditability."""
        salt = os.environ.get('AUDIT_SALT', 'audit_salt_change_in_production')
        return hashlib.sha256(f"{user_id}{salt}".encode()).hexdigest()[:16]
    
    def _mask_ip_address(self, ip_address: str) -> str:
        """Mask IP address for privacy compliance."""
        # Mask last octet of IPv4 addresses
        if '.' in ip_address:
            parts = ip_address.split('.')
            if len(parts) == 4:
                return f"{parts[0]}.{parts[1]}.{parts[2]}.xxx"
        return "masked_ip"
    
    def _store_event(self, audit_event: AuditEvent) -> None:
        """Store audit event based on configured backend."""
        try:
            if self.storage_backend == "file":
                self._store_to_file(audit_event)
            elif self.storage_backend == "database":
                self._store_to_database(audit_event)
            elif self.storage_backend == "cloudwatch":
                self._store_to_cloudwatch(audit_event)
                
        except Exception as e:
            logger.error(f"Error storing audit event: {str(e)}")
            # Fallback to basic logging
            logger.info(f"AUDIT: {audit_event.event_type.value} - {audit_event.action} - {audit_event.outcome}")
    
    def _store_to_file(self, audit_event: AuditEvent) -> None:
        """Store audit event to file."""
        try:
            # Create daily log files
            date_str = datetime.utcnow().strftime('%Y-%m-%d')
            log_file = os.path.join(self.log_directory, f"audit_{date_str}.jsonl")
            
            # Convert to JSON
            event_json = json.dumps(asdict(audit_event), default=str)
            
            # Append to log file
            with open(log_file, 'a') as f:
                f.write(event_json + '\n')
                
        except Exception as e:
            logger.error(f"Error writing audit event to file: {str(e)}")
    
    def _store_to_database(self, audit_event: AuditEvent) -> None:
        """Store audit event to database."""
        # This would integrate with the database layer
        logger.info(f"MOCK: Storing audit event to database: {audit_event.event_id}")
    
    def _store_to_cloudwatch(self, audit_event: AuditEvent) -> None:
        """Store audit event to CloudWatch."""
        # This would integrate with AWS CloudWatch
        logger.info(f"MOCK: Storing audit event to CloudWatch: {audit_event.event_id}")
    
    def log_user_login(self, user_id: str, session_id: str, ip_address: str, 
                      user_agent: str, success: bool = True) -> str:
        """Log user login event."""
        return self.log_event(
            event_type=AuditEventType.USER_LOGIN,
            action="user_login",
            outcome="success" if success else "failure",
            severity=AuditSeverity.MEDIUM if success else AuditSeverity.HIGH,
            user_id=user_id,
            session_id=session_id,
            ip_address=ip_address,
            user_agent=user_agent,
            details={"login_successful": success}
        )
    
    def log_data_access(self, user_id: str, resource_type: str, resource_id: str,
                       action: str, session_id: Optional[str] = None) -> str:
        """Log data access event."""
        return self.log_event(
            event_type=AuditEventType.DATA_ACCESS,
            action=action,
            user_id=user_id,
            session_id=session_id,
            resource_type=resource_type,
            resource_id=resource_id,
            severity=AuditSeverity.MEDIUM,
            details={"access_type": action}
        )
    
    def log_file_upload(self, user_id: str, file_name: str, file_size: int,
                       file_type: str, session_id: Optional[str] = None) -> str:
        """Log file upload event."""
        return self.log_event(
            event_type=AuditEventType.FILE_UPLOAD,
            action="file_upload",
            user_id=user_id,
            session_id=session_id,
            resource_type="file",
            resource_id=file_name,
            severity=AuditSeverity.MEDIUM,
            details={
                "file_name": file_name,
                "file_size": file_size,
                "file_type": file_type
            }
        )
    
    def log_pii_access(self, user_id: str, pii_type: str, action: str,
                      resource_id: str, session_id: Optional[str] = None) -> str:
        """Log PII access event."""
        return self.log_event(
            event_type=AuditEventType.PII_ACCESS,
            action=action,
            user_id=user_id,
            session_id=session_id,
            resource_type="pii_data",
            resource_id=resource_id,
            severity=AuditSeverity.HIGH,
            details={
                "pii_type": pii_type,
                "access_action": action
            }
        )
    
    def log_security_violation(self, user_id: Optional[str], violation_type: str,
                             details: Dict[str, Any], ip_address: Optional[str] = None) -> str:
        """Log security violation event."""
        return self.log_event(
            event_type=AuditEventType.SECURITY_VIOLATION,
            action="security_violation",
            outcome="violation_detected",
            severity=AuditSeverity.CRITICAL,
            user_id=user_id,
            ip_address=ip_address,
            details={
                "violation_type": violation_type,
                **details
            }
        )
    
    def log_admin_action(self, admin_user_id: str, action: str, target_resource: str,
                        session_id: Optional[str] = None, details: Optional[Dict[str, Any]] = None) -> str:
        """Log administrative action."""
        return self.log_event(
            event_type=AuditEventType.ADMIN_ACTION,
            action=action,
            user_id=admin_user_id,
            session_id=session_id,
            resource_type="admin_resource",
            resource_id=target_resource,
            severity=AuditSeverity.HIGH,
            details=details or {}
        )
    
    def get_audit_trail(self, 
                       start_date: Optional[datetime] = None,
                       end_date: Optional[datetime] = None,
                       user_id: Optional[str] = None,
                       event_type: Optional[AuditEventType] = None,
                       severity: Optional[AuditSeverity] = None,
                       limit: int = 100) -> List[Dict[str, Any]]:
        """
        Retrieve audit trail based on filters.
        
        Args:
            start_date: Start date for filtering
            end_date: End date for filtering
            user_id: Filter by user ID
            event_type: Filter by event type
            severity: Filter by severity
            limit: Maximum number of events to return
            
        Returns:
            List of audit events
        """
        try:
            if self.storage_backend == "file":
                return self._get_audit_trail_from_files(
                    start_date, end_date, user_id, event_type, severity, limit
                )
            else:
                # For other backends, return mock data
                return self._get_mock_audit_trail(limit)
                
        except Exception as e:
            logger.error(f"Error retrieving audit trail: {str(e)}")
            return []
    
    def _get_audit_trail_from_files(self, 
                                   start_date: Optional[datetime],
                                   end_date: Optional[datetime],
                                   user_id: Optional[str],
                                   event_type: Optional[AuditEventType],
                                   severity: Optional[AuditSeverity],
                                   limit: int) -> List[Dict[str, Any]]:
        """Retrieve audit trail from file storage."""
        try:
            events = []
            
            # Determine date range
            if not start_date:
                start_date = datetime.utcnow() - timedelta(days=30)
            if not end_date:
                end_date = datetime.utcnow()
            
            # Hash user ID for comparison if provided
            hashed_user_id = self._hash_user_id(user_id) if user_id else None
            
            # Read log files in date range
            current_date = start_date.date()
            while current_date <= end_date.date():
                log_file = os.path.join(self.log_directory, f"audit_{current_date}.jsonl")
                
                if os.path.exists(log_file):
                    with open(log_file, 'r') as f:
                        for line in f:
                            try:
                                event = json.loads(line.strip())
                                
                                # Apply filters
                                if hashed_user_id and event.get('user_id') != hashed_user_id:
                                    continue
                                if event_type and event.get('event_type') != event_type.value:
                                    continue
                                if severity and event.get('severity') != severity.value:
                                    continue
                                
                                events.append(event)
                                
                                if len(events) >= limit:
                                    break
                                    
                            except json.JSONDecodeError:
                                continue
                
                current_date += timedelta(days=1)
                
                if len(events) >= limit:
                    break
            
            # Sort by timestamp (most recent first)
            events.sort(key=lambda x: x.get('timestamp', ''), reverse=True)
            
            return events[:limit]
            
        except Exception as e:
            logger.error(f"Error reading audit trail from files: {str(e)}")
            return []
    
    def _get_mock_audit_trail(self, limit: int) -> List[Dict[str, Any]]:
        """Return mock audit trail for non-file backends."""
        return [
            {
                "event_id": f"mock_event_{i}",
                "event_type": "data_access",
                "severity": "medium",
                "timestamp": datetime.utcnow().isoformat(),
                "action": "view_report",
                "outcome": "success"
            }
            for i in range(min(limit, 10))
        ]
    
    def get_audit_statistics(self, days: int = 30) -> Dict[str, Any]:
        """
        Get audit statistics for monitoring and reporting.
        
        Args:
            days: Number of days to analyze
            
        Returns:
            Statistics dictionary
        """
        try:
            end_date = datetime.utcnow()
            start_date = end_date - timedelta(days=days)
            
            # Get events for the period
            events = self.get_audit_trail(start_date=start_date, end_date=end_date, limit=10000)
            
            # Calculate statistics
            stats = {
                'total_events': len(events),
                'date_range': {
                    'start': start_date.isoformat(),
                    'end': end_date.isoformat(),
                    'days': days
                },
                'event_types': {},
                'severity_distribution': {},
                'outcome_distribution': {},
                'daily_counts': {},
                'security_events': 0,
                'failed_events': 0
            }
            
            # Analyze events
            for event in events:
                # Event types
                event_type = event.get('event_type', 'unknown')
                stats['event_types'][event_type] = stats['event_types'].get(event_type, 0) + 1
                
                # Severity distribution
                severity = event.get('severity', 'unknown')
                stats['severity_distribution'][severity] = stats['severity_distribution'].get(severity, 0) + 1
                
                # Outcome distribution
                outcome = event.get('outcome', 'unknown')
                stats['outcome_distribution'][outcome] = stats['outcome_distribution'].get(outcome, 0) + 1
                
                # Daily counts
                event_date = event.get('timestamp', '')[:10]  # YYYY-MM-DD
                stats['daily_counts'][event_date] = stats['daily_counts'].get(event_date, 0) + 1
                
                # Security events
                if event_type in ['security_violation', 'pii_access']:
                    stats['security_events'] += 1
                
                # Failed events
                if outcome in ['failure', 'error']:
                    stats['failed_events'] += 1
            
            return stats
            
        except Exception as e:
            logger.error(f"Error calculating audit statistics: {str(e)}")
            return {'error': str(e)}
    
    def cleanup_old_logs(self, retention_days: int = 90) -> Dict[str, Any]:
        """
        Clean up old audit logs based on retention policy.
        
        Args:
            retention_days: Number of days to retain logs
            
        Returns:
            Cleanup report
        """
        try:
            if self.storage_backend != "file":
                return {'message': 'Cleanup only supported for file storage'}
            
            cutoff_date = datetime.utcnow() - timedelta(days=retention_days)
            deleted_files = []
            total_size_deleted = 0
            
            # Find and delete old log files
            for filename in os.listdir(self.log_directory):
                if filename.startswith('audit_') and filename.endswith('.jsonl'):
                    try:
                        # Extract date from filename
                        date_str = filename[6:16]  # audit_YYYY-MM-DD.jsonl
                        file_date = datetime.strptime(date_str, '%Y-%m-%d')
                        
                        if file_date < cutoff_date:
                            file_path = os.path.join(self.log_directory, filename)
                            file_size = os.path.getsize(file_path)
                            os.remove(file_path)
                            
                            deleted_files.append(filename)
                            total_size_deleted += file_size
                            
                    except (ValueError, OSError) as e:
                        logger.warning(f"Error processing log file {filename}: {str(e)}")
            
            cleanup_report = {
                'retention_days': retention_days,
                'cutoff_date': cutoff_date.isoformat(),
                'deleted_files': len(deleted_files),
                'total_size_deleted': total_size_deleted,
                'cleanup_timestamp': datetime.utcnow().isoformat()
            }
            
            logger.info(f"Audit log cleanup completed: {len(deleted_files)} files deleted")
            return cleanup_report
            
        except Exception as e:
            logger.error(f"Error during audit log cleanup: {str(e)}")
            return {'error': str(e)}