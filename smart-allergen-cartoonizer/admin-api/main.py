"""
Smart Allergen Cartoonizer Admin API

FastAPI service for administrator dashboard functionality including
user statistics, RAG document management, and system monitoring.
"""

import os
import sys
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from fastapi import FastAPI, HTTPException, Depends, status, UploadFile, File, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import logging

# Add shared modules to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

# Import authentication components
from shared.auth import AuthMiddleware, get_current_user, TokenValidator

# Import database and processing components
from shared.database import DatabaseConnection, DataAccessLayer
from shared.processing import DocumentVectorizer, RAGQuerySystem
from shared.security import AuditLogger, DataDesensitizer
from shared.security.audit_logger import AuditEventType, AuditSeverity
from shared.models import UserProfile, AllergenReport, RAGDocument

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Smart Allergen Cartoonizer Admin API",
    description="Administrator API for managing users, documents, and system monitoring",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],  # Frontend URLs
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add authentication middleware (disabled for development)
# auth_middleware = AuthMiddleware(TokenValidator())
# app.middleware("http")(auth_middleware)

# Initialize services
db_connection = DatabaseConnection()
data_access = DataAccessLayer(db_connection)
document_vectorizer = DocumentVectorizer(data_access, mock_mode=True)
rag_system = RAGQuerySystem(data_access, document_vectorizer)
audit_logger = AuditLogger(storage_backend="file", config={"log_directory": "logs/admin_audit"})
data_desensitizer = DataDesensitizer()

# Pydantic models for request/response
class UserStatsResponse(BaseModel):
    total_users: int
    active_users: int
    patient_users: int
    admin_users: int
    reports_processed: int
    cartoons_generated: int
    solutions_provided: int
    last_updated: str

class UserListResponse(BaseModel):
    users: List[Dict[str, Any]]
    total: int
    page: int
    page_size: int

class InteractionResponse(BaseModel):
    interactions: List[Dict[str, Any]]
    total: int
    page: int
    page_size: int

class DocumentResponse(BaseModel):
    documents: List[Dict[str, Any]]
    total: int
    page: int
    page_size: int

class SystemHealthResponse(BaseModel):
    status: str
    services: Dict[str, str]
    database_status: str
    rag_status: str
    audit_status: str
    last_check: str

class DocumentUploadRequest(BaseModel):
    title: str
    category: str
    description: Optional[str] = None
    tags: Optional[List[str]] = None

class DocumentVersionResponse(BaseModel):
    versions: List[Dict[str, Any]]
    current_version: str
    total_versions: int

class SystemMetricsResponse(BaseModel):
    cpu_usage: float
    memory_usage: float
    disk_usage: float
    active_connections: int
    request_rate: float
    error_rate: float
    uptime_seconds: int
    last_updated: str

def require_admin_user() -> Dict[str, Any]:
    """Mock admin user for development."""
    return {
        'username': 'admin@example.com',
        'user_type': 'administrator',
        'groups': ['administrators'],
        'claims': {}
    }

@app.get("/")
async def root():
    """Root endpoint."""
    return {"message": "Smart Allergen Cartoonizer Admin API", "status": "running"}

@app.get("/health", response_model=SystemHealthResponse)
async def health_check():
    """Comprehensive health check endpoint."""
    try:
        # Check database connectivity
        db_status = "healthy" if db_connection.test_connection() else "unhealthy"
        
        # Check RAG system
        rag_status = "healthy"  # In mock mode, always healthy
        
        # Check audit system
        audit_status = "healthy"
        
        services_status = {
            "database": db_status,
            "rag_system": rag_status,
            "audit_logger": audit_status,
            "authentication": "healthy"
        }
        
        overall_status = "healthy" if all(s == "healthy" for s in services_status.values()) else "degraded"
        
        return SystemHealthResponse(
            status=overall_status,
            services=services_status,
            database_status=db_status,
            rag_status=rag_status,
            audit_status=audit_status,
            last_check=datetime.utcnow().isoformat()
        )
        
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        return SystemHealthResponse(
            status="unhealthy",
            services={"error": str(e)},
            database_status="unknown",
            rag_status="unknown",
            audit_status="unknown",
            last_check=datetime.utcnow().isoformat()
        )

@app.get("/api/v1/stats/users", response_model=UserStatsResponse)
async def get_user_statistics(admin_user: Dict[str, Any] = Depends(require_admin_user)):
    """Get comprehensive user statistics and metrics."""
    try:
        # Log admin access
        audit_logger.log_admin_action(
            admin_user_id=admin_user['username'],
            action="view_user_statistics",
            target_resource="user_stats"
        )
        
        # Get user statistics (mock implementation for now)
        stats = {
            "total_users": 150,
            "active_users": 120,
            "patient_users": 140,
            "admin_users": 10,
            "reports_processed": 450,
            "cartoons_generated": 380,
            "solutions_provided": 420,
            "last_updated": datetime.utcnow().isoformat()
        }
        
        logger.info(f"Admin {admin_user['username']} accessed user statistics")
        return UserStatsResponse(**stats)
        
    except Exception as e:
        logger.error(f"Error getting user statistics: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to retrieve user statistics")

@app.get("/api/v1/users", response_model=UserListResponse)
async def get_users(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    user_type: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    admin_user: Dict[str, Any] = Depends(require_admin_user)
):
    """Get paginated list of users with filtering options."""
    try:
        # Log admin access
        audit_logger.log_admin_action(
            admin_user_id=admin_user['username'],
            action="view_user_list",
            target_resource="users",
            details={"page": page, "page_size": page_size, "filters": {"user_type": user_type, "search": search}}
        )
        
        # Mock user data (in real implementation, query database)
        mock_users = [
            {
                "user_id": f"user_{i}",
                "email": data_desensitizer.mask_pii(f"user{i}@example.com")[0],
                "user_type": "patient" if i % 10 != 0 else "administrator",
                "created_at": (datetime.utcnow() - timedelta(days=i)).isoformat(),
                "last_login": (datetime.utcnow() - timedelta(hours=i)).isoformat() if i % 3 == 0 else None,
                "is_active": i % 15 != 0,
                "reports_count": max(0, 5 - (i % 6)),
                "last_activity": (datetime.utcnow() - timedelta(hours=i % 24)).isoformat()
            }
            for i in range(1, 151)
        ]
        
        # Apply filters
        filtered_users = mock_users
        if user_type:
            filtered_users = [u for u in filtered_users if u["user_type"] == user_type]
        if search:
            filtered_users = [u for u in filtered_users if search.lower() in u["email"].lower()]
        
        # Apply pagination
        start_idx = (page - 1) * page_size
        end_idx = start_idx + page_size
        paginated_users = filtered_users[start_idx:end_idx]
        
        logger.info(f"Admin {admin_user['username']} accessed user list (page {page})")
        return UserListResponse(
            users=paginated_users,
            total=len(filtered_users),
            page=page,
            page_size=page_size
        )
        
    except Exception as e:
        logger.error(f"Error getting user list: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to retrieve user list")

@app.get("/api/v1/interactions", response_model=InteractionResponse)
async def get_user_interactions(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    user_id: Optional[str] = Query(None),
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    admin_user: Dict[str, Any] = Depends(require_admin_user)
):
    """Get user interaction history with filtering and pagination."""
    try:
        # Log admin access
        audit_logger.log_admin_action(
            admin_user_id=admin_user['username'],
            action="view_user_interactions",
            target_resource="interactions",
            details={"page": page, "user_id": user_id, "date_range": {"start": start_date, "end": end_date}}
        )
        
        # Mock interaction data
        mock_interactions = [
            {
                "interaction_id": f"int_{i}",
                "user_id": data_desensitizer.hash_identifier(f"user_{i % 50}"),
                "session_id": f"session_{i}",
                "interaction_type": ["file_upload", "analysis_request", "solution_view", "cartoon_generation"][i % 4],
                "timestamp": (datetime.utcnow() - timedelta(hours=i)).isoformat(),
                "duration_seconds": 30 + (i % 120),
                "outcome": "success" if i % 10 != 0 else "error",
                "details": {
                    "user_agent": "Mozilla/5.0...",
                    "ip_address": f"192.168.1.{i % 255}",
                    "file_type": "PDF" if i % 4 == 0 else None
                }
            }
            for i in range(1, 501)
        ]
        
        # Apply filters
        filtered_interactions = mock_interactions
        if user_id:
            hashed_user_id = data_desensitizer.hash_identifier(user_id)
            filtered_interactions = [i for i in filtered_interactions if i["user_id"] == hashed_user_id]
        
        # Apply date filters
        if start_date:
            start_dt = datetime.fromisoformat(start_date.replace('Z', '+00:00'))
            filtered_interactions = [i for i in filtered_interactions 
                                   if datetime.fromisoformat(i["timestamp"].replace('Z', '+00:00')) >= start_dt]
        
        if end_date:
            end_dt = datetime.fromisoformat(end_date.replace('Z', '+00:00'))
            filtered_interactions = [i for i in filtered_interactions 
                                   if datetime.fromisoformat(i["timestamp"].replace('Z', '+00:00')) <= end_dt]
        
        # Apply pagination
        start_idx = (page - 1) * page_size
        end_idx = start_idx + page_size
        paginated_interactions = filtered_interactions[start_idx:end_idx]
        
        logger.info(f"Admin {admin_user['username']} accessed interaction history")
        return InteractionResponse(
            interactions=paginated_interactions,
            total=len(filtered_interactions),
            page=page,
            page_size=page_size
        )
        
    except Exception as e:
        logger.error(f"Error getting user interactions: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to retrieve user interactions")

@app.get("/api/v1/documents", response_model=DocumentResponse)
async def get_rag_documents(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    category: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    admin_user: Dict[str, Any] = Depends(require_admin_user)
):
    """Get list of RAG knowledge base documents with filtering and pagination."""
    try:
        # Log admin access
        audit_logger.log_admin_action(
            admin_user_id=admin_user['username'],
            action="view_rag_documents",
            target_resource="rag_documents",
            details={"page": page, "category": category, "search": search}
        )
        
        # Mock document data
        categories = ["treatment_guidelines", "research_papers", "clinical_protocols", "patient_education"]
        mock_documents = [
            {
                "document_id": f"doc_{i}",
                "title": f"Document {i}: {'Treatment Guidelines' if i % 4 == 0 else 'Research Paper' if i % 4 == 1 else 'Clinical Protocol' if i % 4 == 2 else 'Patient Education'}",
                "category": categories[i % 4],
                "description": f"Description for document {i} covering important medical information",
                "file_size": 1024 * (50 + i % 500),
                "upload_date": (datetime.utcnow() - timedelta(days=i)).isoformat(),
                "uploaded_by": f"admin_{i % 5}",
                "version": f"1.{i % 10}",
                "is_processed": i % 8 != 0,
                "chunk_count": 10 + (i % 50),
                "tags": [f"tag_{i % 3}", f"category_{i % 5}"],
                "last_updated": (datetime.utcnow() - timedelta(hours=i % 48)).isoformat()
            }
            for i in range(1, 101)
        ]
        
        # Apply filters
        filtered_documents = mock_documents
        if category:
            filtered_documents = [d for d in filtered_documents if d["category"] == category]
        if search:
            filtered_documents = [d for d in filtered_documents 
                                if search.lower() in d["title"].lower() or search.lower() in d["description"].lower()]
        
        # Apply pagination
        start_idx = (page - 1) * page_size
        end_idx = start_idx + page_size
        paginated_documents = filtered_documents[start_idx:end_idx]
        
        logger.info(f"Admin {admin_user['username']} accessed RAG documents")
        return DocumentResponse(
            documents=paginated_documents,
            total=len(filtered_documents),
            page=page,
            page_size=page_size
        )
        
    except Exception as e:
        logger.error(f"Error getting RAG documents: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to retrieve RAG documents")

@app.post("/api/v1/documents")
async def upload_rag_document(
    file: UploadFile = File(...),
    title: str = Query(...),
    category: str = Query(...),
    description: Optional[str] = Query(None),
    tags: Optional[str] = Query(None),  # Comma-separated tags
    admin_user: Dict[str, Any] = Depends(require_admin_user)
):
    """Upload new document to RAG knowledge base."""
    try:
        # Log admin action
        audit_logger.log_admin_action(
            admin_user_id=admin_user['username'],
            action="upload_rag_document",
            target_resource="rag_documents",
            details={"title": title, "category": category, "filename": file.filename}
        )
        
        # Validate file
        if not file.filename.lower().endswith(('.pdf', '.txt', '.md', '.docx')):
            raise HTTPException(status_code=400, detail="Unsupported file type. Use PDF, TXT, MD, or DOCX.")
        
        # Read file content
        content = await file.read()
        
        # Process tags
        tag_list = [tag.strip() for tag in tags.split(',')] if tags else []
        
        # Create document record (mock implementation)
        document_data = {
            "document_id": f"doc_{datetime.utcnow().timestamp()}",
            "title": title,
            "category": category,
            "description": description or "",
            "filename": file.filename,
            "file_size": len(content),
            "content_type": file.content_type,
            "uploaded_by": admin_user['username'],
            "upload_date": datetime.utcnow().isoformat(),
            "tags": tag_list,
            "processing_status": "queued"
        }
        
        # In a real implementation, this would:
        # 1. Store file in S3
        # 2. Extract text content
        # 3. Chunk the document
        # 4. Generate embeddings
        # 5. Store in vector database
        
        logger.info(f"Admin {admin_user['username']} uploaded document: {title}")
        return {
            "message": "Document uploaded successfully",
            "document_id": document_data["document_id"],
            "status": "processing",
            "details": document_data
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error uploading document: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to upload document")

@app.delete("/api/v1/documents/{document_id}")
async def delete_rag_document(
    document_id: str,
    admin_user: Dict[str, Any] = Depends(require_admin_user)
):
    """Delete document from RAG knowledge base."""
    try:
        # Log admin action
        audit_logger.log_admin_action(
            admin_user_id=admin_user['username'],
            action="delete_rag_document",
            target_resource="rag_documents",
            details={"document_id": document_id}
        )
        
        # In a real implementation, this would:
        # 1. Remove document from S3
        # 2. Delete document chunks from vector database
        # 3. Remove document metadata from database
        # 4. Update any references
        
        logger.info(f"Admin {admin_user['username']} deleted document: {document_id}")
        return {
            "message": f"Document {document_id} deleted successfully",
            "document_id": document_id,
            "status": "deleted"
        }
        
    except Exception as e:
        logger.error(f"Error deleting document: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to delete document")

@app.get("/api/v1/audit/logs")
async def get_audit_logs(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    event_type: Optional[str] = Query(None),
    severity: Optional[str] = Query(None),
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    admin_user: Dict[str, Any] = Depends(require_admin_user)
):
    """Get audit logs with filtering and pagination."""
    try:
        # Log admin access to audit logs
        audit_logger.log_admin_action(
            admin_user_id=admin_user['username'],
            action="view_audit_logs",
            target_resource="audit_logs",
            details={"page": page, "filters": {"event_type": event_type, "severity": severity}}
        )
        
        # Parse date filters
        start_dt = datetime.fromisoformat(start_date) if start_date else None
        end_dt = datetime.fromisoformat(end_date) if end_date else None
        
        # Get audit trail
        audit_events = audit_logger.get_audit_trail(
            start_date=start_dt,
            end_date=end_dt,
            event_type=AuditEventType(event_type) if event_type else None,
            severity=AuditSeverity(severity) if severity else None,
            limit=page_size * 10  # Get more for filtering
        )
        
        # Apply pagination
        start_idx = (page - 1) * page_size
        end_idx = start_idx + page_size
        paginated_events = audit_events[start_idx:end_idx]
        
        logger.info(f"Admin {admin_user['username']} accessed audit logs")
        return {
            "audit_events": paginated_events,
            "total": len(audit_events),
            "page": page,
            "page_size": page_size
        }
        
    except Exception as e:
        logger.error(f"Error getting audit logs: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to retrieve audit logs")

@app.get("/api/v1/audit/statistics")
async def get_audit_statistics(
    days: int = Query(30, ge=1, le=365),
    admin_user: Dict[str, Any] = Depends(require_admin_user)
):
    """Get audit statistics for monitoring and reporting."""
    try:
        # Log admin access
        audit_logger.log_admin_action(
            admin_user_id=admin_user['username'],
            action="view_audit_statistics",
            target_resource="audit_stats",
            details={"days": days}
        )
        
        # Get audit statistics
        stats = audit_logger.get_audit_statistics(days=days)
        
        logger.info(f"Admin {admin_user['username']} accessed audit statistics")
        return stats
        
    except Exception as e:
        logger.error(f"Error getting audit statistics: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to retrieve audit statistics")

@app.get("/api/v1/system/metrics", response_model=SystemMetricsResponse)
async def get_system_metrics(admin_user: Dict[str, Any] = Depends(require_admin_user)):
    """Get comprehensive system performance metrics."""
    try:
        # Log admin access
        audit_logger.log_admin_action(
            admin_user_id=admin_user['username'],
            action="view_system_metrics",
            target_resource="system_metrics"
        )
        
        # Mock system metrics (in production, would collect real metrics)
        import psutil
        import time
        
        # Get system metrics
        cpu_percent = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        
        # Mock application-specific metrics
        metrics = SystemMetricsResponse(
            cpu_usage=cpu_percent,
            memory_usage=memory.percent,
            disk_usage=disk.percent,
            active_connections=25,  # Mock value
            request_rate=15.5,     # Mock requests per second
            error_rate=0.02,       # Mock error rate (2%)
            uptime_seconds=int(time.time() % 86400),  # Mock uptime
            last_updated=datetime.utcnow().isoformat()
        )
        
        logger.info(f"Admin {admin_user['username']} accessed system metrics")
        return metrics
        
    except ImportError:
        # Fallback if psutil is not available
        logger.warning("psutil not available, using mock metrics")
        return SystemMetricsResponse(
            cpu_usage=25.5,
            memory_usage=68.2,
            disk_usage=45.8,
            active_connections=25,
            request_rate=15.5,
            error_rate=0.02,
            uptime_seconds=3600,
            last_updated=datetime.utcnow().isoformat()
        )
    except Exception as e:
        logger.error(f"Error getting system metrics: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to retrieve system metrics")

@app.get("/api/v1/documents/{document_id}/versions", response_model=DocumentVersionResponse)
async def get_document_versions(
    document_id: str,
    admin_user: Dict[str, Any] = Depends(require_admin_user)
):
    """Get version history for a specific RAG document."""
    try:
        # Log admin access
        audit_logger.log_admin_action(
            admin_user_id=admin_user['username'],
            action="view_document_versions",
            target_resource="rag_documents",
            details={"document_id": document_id}
        )
        
        # Mock document version data
        versions = [
            {
                "version": "1.3",
                "created_at": (datetime.utcnow() - timedelta(hours=2)).isoformat(),
                "created_by": "admin_user1",
                "changes": "Updated treatment protocols section",
                "file_size": 2048576,
                "chunk_count": 45,
                "is_current": True,
                "download_url": f"/api/v1/documents/{document_id}/versions/1.3/download"
            },
            {
                "version": "1.2",
                "created_at": (datetime.utcnow() - timedelta(days=3)).isoformat(),
                "created_by": "admin_user2",
                "changes": "Added new allergen information",
                "file_size": 1987654,
                "chunk_count": 42,
                "is_current": False,
                "download_url": f"/api/v1/documents/{document_id}/versions/1.2/download"
            },
            {
                "version": "1.1",
                "created_at": (datetime.utcnow() - timedelta(days=7)).isoformat(),
                "created_by": "admin_user1",
                "changes": "Fixed formatting issues",
                "file_size": 1876543,
                "chunk_count": 40,
                "is_current": False,
                "download_url": f"/api/v1/documents/{document_id}/versions/1.1/download"
            },
            {
                "version": "1.0",
                "created_at": (datetime.utcnow() - timedelta(days=14)).isoformat(),
                "created_by": "admin_user1",
                "changes": "Initial version",
                "file_size": 1654321,
                "chunk_count": 38,
                "is_current": False,
                "download_url": f"/api/v1/documents/{document_id}/versions/1.0/download"
            }
        ]
        
        logger.info(f"Admin {admin_user['username']} accessed versions for document: {document_id}")
        return DocumentVersionResponse(
            versions=versions,
            current_version="1.3",
            total_versions=len(versions)
        )
        
    except Exception as e:
        logger.error(f"Error getting document versions: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to retrieve document versions")

@app.post("/api/v1/documents/{document_id}/versions")
async def create_document_version(
    document_id: str,
    file: UploadFile = File(...),
    changes: str = Query(..., description="Description of changes in this version"),
    admin_user: Dict[str, Any] = Depends(require_admin_user)
):
    """Create a new version of an existing RAG document."""
    try:
        # Log admin action
        audit_logger.log_admin_action(
            admin_user_id=admin_user['username'],
            action="create_document_version",
            target_resource="rag_documents",
            details={"document_id": document_id, "changes": changes, "filename": file.filename}
        )
        
        # Validate file
        if not file.filename.lower().endswith(('.pdf', '.txt', '.md', '.docx')):
            raise HTTPException(status_code=400, detail="Unsupported file type. Use PDF, TXT, MD, or DOCX.")
        
        # Read file content
        content = await file.read()
        
        # Create new version (mock implementation)
        new_version = "1.4"  # In real implementation, increment from current version
        version_data = {
            "document_id": document_id,
            "version": new_version,
            "created_at": datetime.utcnow().isoformat(),
            "created_by": admin_user['username'],
            "changes": changes,
            "filename": file.filename,
            "file_size": len(content),
            "content_type": file.content_type,
            "processing_status": "queued"
        }
        
        # In a real implementation, this would:
        # 1. Store new file version in S3
        # 2. Process and chunk the document
        # 3. Generate new embeddings
        # 4. Update vector database with new version
        # 5. Maintain version history
        
        logger.info(f"Admin {admin_user['username']} created version {new_version} for document: {document_id}")
        return {
            "message": f"Document version {new_version} created successfully",
            "document_id": document_id,
            "version": new_version,
            "status": "processing",
            "details": version_data
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating document version: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to create document version")

@app.delete("/api/v1/documents/{document_id}/versions/{version}")
async def delete_document_version(
    document_id: str,
    version: str,
    admin_user: Dict[str, Any] = Depends(require_admin_user)
):
    """Delete a specific version of a RAG document (cannot delete current version)."""
    try:
        # Log admin action
        audit_logger.log_admin_action(
            admin_user_id=admin_user['username'],
            action="delete_document_version",
            target_resource="rag_documents",
            details={"document_id": document_id, "version": version}
        )
        
        # Check if trying to delete current version
        if version == "1.3":  # Mock current version
            raise HTTPException(
                status_code=400, 
                detail="Cannot delete the current version. Create a new version first."
            )
        
        # In a real implementation, this would:
        # 1. Remove version files from S3
        # 2. Delete version chunks from vector database
        # 3. Update version history
        # 4. Clean up any references
        
        logger.info(f"Admin {admin_user['username']} deleted version {version} of document: {document_id}")
        return {
            "message": f"Document version {version} deleted successfully",
            "document_id": document_id,
            "version": version,
            "status": "deleted"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting document version: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to delete document version")

@app.get("/api/v1/users/{user_id}/interactions", response_model=InteractionResponse)
async def get_user_interaction_history(
    user_id: str,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    interaction_type: Optional[str] = Query(None),
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    admin_user: Dict[str, Any] = Depends(require_admin_user)
):
    """Get detailed interaction history for a specific user."""
    try:
        # Log admin access
        audit_logger.log_admin_action(
            admin_user_id=admin_user['username'],
            action="view_user_interaction_history",
            target_resource="user_interactions",
            details={"target_user_id": user_id, "page": page}
        )
        
        # Hash the user ID for privacy
        hashed_user_id = data_desensitizer.hash_identifier(user_id)
        
        # Mock detailed interaction data for specific user
        mock_interactions = [
            {
                "interaction_id": f"int_{user_id}_{i}",
                "user_id": hashed_user_id,
                "session_id": f"session_{user_id}_{i // 5}",
                "interaction_type": ["file_upload", "analysis_request", "solution_view", "cartoon_generation"][i % 4],
                "timestamp": (datetime.utcnow() - timedelta(hours=i)).isoformat(),
                "duration_seconds": 30 + (i % 120),
                "outcome": "success" if i % 10 != 0 else "error",
                "request_data": {
                    "file_type": "PDF" if i % 4 == 0 else None,
                    "file_size": 1024 * (50 + i) if i % 4 == 0 else None,
                    "analysis_type": "mite_allergen" if i % 4 == 1 else None
                },
                "response_data": {
                    "severity_level": ["low", "moderate", "high", "severe"][i % 4] if i % 4 == 1 else None,
                    "cartoon_generated": i % 4 == 3,
                    "solutions_count": (i % 5) + 1 if i % 4 == 2 else None
                },
                "error_details": f"Error processing request: timeout" if i % 10 == 0 else None,
                "user_agent": "Mozilla/5.0 (compatible; SmartAllergenApp/1.0)",
                "ip_address": data_desensitizer.mask_pii(f"192.168.1.{i % 255}")[0]
            }
            for i in range(1, 51)  # 50 interactions for this user
        ]
        
        # Apply filters
        filtered_interactions = mock_interactions
        if interaction_type:
            filtered_interactions = [i for i in filtered_interactions if i["interaction_type"] == interaction_type]
        
        # Apply date filters
        if start_date:
            start_dt = datetime.fromisoformat(start_date.replace('Z', '+00:00'))
            filtered_interactions = [i for i in filtered_interactions 
                                   if datetime.fromisoformat(i["timestamp"].replace('Z', '+00:00')) >= start_dt]
        
        if end_date:
            end_dt = datetime.fromisoformat(end_date.replace('Z', '+00:00'))
            filtered_interactions = [i for i in filtered_interactions 
                                   if datetime.fromisoformat(i["timestamp"].replace('Z', '+00:00')) <= end_dt]
        
        # Apply pagination
        start_idx = (page - 1) * page_size
        end_idx = start_idx + page_size
        paginated_interactions = filtered_interactions[start_idx:end_idx]
        
        logger.info(f"Admin {admin_user['username']} accessed interaction history for user: {user_id}")
        return InteractionResponse(
            interactions=paginated_interactions,
            total=len(filtered_interactions),
            page=page,
            page_size=page_size
        )
        
    except Exception as e:
        logger.error(f"Error getting user interaction history: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to retrieve user interaction history")

@app.post("/api/v1/system/maintenance")
async def perform_system_maintenance(
    action: str = Query(..., regex="^(cleanup_logs|refresh_cache|update_embeddings)$"),
    admin_user: Dict[str, Any] = Depends(require_admin_user)
):
    """Perform system maintenance operations."""
    try:
        # Log admin action
        audit_logger.log_admin_action(
            admin_user_id=admin_user['username'],
            action="system_maintenance",
            target_resource="system",
            details={"maintenance_action": action}
        )
        
        result = {"action": action, "status": "completed", "timestamp": datetime.utcnow().isoformat()}
        
        if action == "cleanup_logs":
            # Clean up old audit logs
            cleanup_result = audit_logger.cleanup_old_logs(retention_days=90)
            result["details"] = cleanup_result
            
        elif action == "refresh_cache":
            # Refresh system caches
            result["details"] = {"cache_refreshed": True, "items_cleared": 150}
            
        elif action == "update_embeddings":
            # Update document embeddings
            result["details"] = {"documents_processed": 25, "embeddings_updated": 1250}
        
        logger.info(f"Admin {admin_user['username']} performed maintenance: {action}")
        return result
        
    except Exception as e:
        logger.error(f"Error performing maintenance: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to perform maintenance operation")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)