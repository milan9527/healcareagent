"""
Database schema creation for Smart Allergen Cartoonizer.
"""

import logging
from typing import Dict, Any
from .connection import DatabaseConnection

logger = logging.getLogger(__name__)


def create_all_tables(db: DatabaseConnection) -> bool:
    """
    Create all database tables and enable pgVector extension.
    
    Args:
        db: Database connection instance
        
    Returns:
        True if successful, False otherwise
    """
    try:
        logger.info("Creating database schema...")
        
        # Enable pgVector extension first
        if not db.enable_pgvector():
            logger.error("Failed to enable pgVector extension")
            return False
        
        # Create tables in dependency order
        tables = [
            create_users_table,
            create_allergen_reports_table,
            create_allergen_analyses_table,
            create_cartoon_profiles_table,
            create_treatment_solutions_table,
            create_recommendations_table,
            create_rag_documents_table,
            create_document_chunks_table,
            create_audit_logs_table
        ]
        
        for create_table_func in tables:
            if not create_table_func(db):
                logger.error(f"Failed to create table: {create_table_func.__name__}")
                return False
        
        # Create indexes
        if not create_indexes(db):
            logger.error("Failed to create indexes")
            return False
        
        logger.info("Database schema created successfully")
        return True
        
    except Exception as e:
        logger.error(f"Error creating database schema: {str(e)}")
        return False


def create_users_table(db: DatabaseConnection) -> bool:
    """Create users table."""
    sql = """
    CREATE TABLE IF NOT EXISTS users (
        user_id VARCHAR(255) PRIMARY KEY,
        email VARCHAR(255) UNIQUE NOT NULL,
        first_name VARCHAR(255),
        last_name VARCHAR(255),
        user_type VARCHAR(50) NOT NULL CHECK (user_type IN ('patient', 'administrator')),
        cognito_user_id VARCHAR(255) UNIQUE NOT NULL,
        privacy_settings JSONB DEFAULT '{}',
        profile_data JSONB DEFAULT '{}',
        last_login TIMESTAMP WITH TIME ZONE,
        email_verified BOOLEAN DEFAULT FALSE,
        is_active BOOLEAN DEFAULT TRUE,
        created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
        metadata JSONB DEFAULT '{}'
    );
    """
    
    try:
        db.execute_statement(sql)
        logger.info("Created users table")
        return True
    except Exception as e:
        logger.error(f"Error creating users table: {str(e)}")
        return False


def create_allergen_reports_table(db: DatabaseConnection) -> bool:
    """Create allergen_reports table."""
    sql = """
    CREATE TABLE IF NOT EXISTS allergen_reports (
        report_id VARCHAR(255) PRIMARY KEY,
        user_id VARCHAR(255) NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
        file_path VARCHAR(1000) NOT NULL,
        file_name VARCHAR(500) NOT NULL,
        file_type VARCHAR(10) NOT NULL CHECK (file_type IN ('PDF', 'JPG', 'JPEG', 'PNG')),
        file_size INTEGER NOT NULL,
        processing_status VARCHAR(50) DEFAULT 'pending' CHECK (processing_status IN ('pending', 'processing', 'completed', 'failed')),
        extracted_text TEXT,
        extracted_data JSONB DEFAULT '{}',
        ocr_confidence DECIMAL(3,2),
        ocr_method VARCHAR(100),
        upload_timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
        processing_started TIMESTAMP WITH TIME ZONE,
        processing_completed TIMESTAMP WITH TIME ZONE,
        error_message TEXT,
        retry_count INTEGER DEFAULT 0,
        analysis_id VARCHAR(255),
        created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
        metadata JSONB DEFAULT '{}'
    );
    """
    
    try:
        db.execute_statement(sql)
        logger.info("Created allergen_reports table")
        return True
    except Exception as e:
        logger.error(f"Error creating allergen_reports table: {str(e)}")
        return False


def create_allergen_analyses_table(db: DatabaseConnection) -> bool:
    """Create allergen_analyses table."""
    sql = """
    CREATE TABLE IF NOT EXISTS allergen_analyses (
        analysis_id VARCHAR(255) PRIMARY KEY,
        report_id VARCHAR(255) NOT NULL REFERENCES allergen_reports(report_id) ON DELETE CASCADE,
        user_id VARCHAR(255) NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
        mite_levels JSONB DEFAULT '[]',
        severity_category VARCHAR(50) NOT NULL CHECK (severity_category IN ('low', 'moderate', 'high', 'severe')),
        overall_score DECIMAL(3,1) NOT NULL CHECK (overall_score >= 0 AND overall_score <= 10),
        risk_factors JSONB DEFAULT '[]',
        confidence_score DECIMAL(3,2) NOT NULL CHECK (confidence_score >= 0 AND confidence_score <= 1),
        analysis_method VARCHAR(100) NOT NULL,
        model_version VARCHAR(50) NOT NULL,
        analysis_timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
        llm_model VARCHAR(100) DEFAULT 'amazon.nova-pro-v1:0',
        prompt_version VARCHAR(50) DEFAULT '1.0',
        raw_analysis JSONB DEFAULT '{}',
        created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
        metadata JSONB DEFAULT '{}'
    );
    """
    
    try:
        db.execute_statement(sql)
        logger.info("Created allergen_analyses table")
        return True
    except Exception as e:
        logger.error(f"Error creating allergen_analyses table: {str(e)}")
        return False


def create_cartoon_profiles_table(db: DatabaseConnection) -> bool:
    """Create cartoon_profiles table."""
    sql = """
    CREATE TABLE IF NOT EXISTS cartoon_profiles (
        profile_id VARCHAR(255) PRIMARY KEY,
        user_id VARCHAR(255) NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
        analysis_id VARCHAR(255) NOT NULL REFERENCES allergen_analyses(analysis_id) ON DELETE CASCADE,
        severity_level VARCHAR(50) NOT NULL CHECK (severity_level IN ('low', 'moderate', 'high', 'severe')),
        image_url VARCHAR(1000) NOT NULL,
        image_path VARCHAR(1000) NOT NULL,
        thumbnail_url VARCHAR(1000),
        generation_prompt TEXT NOT NULL,
        generation_model VARCHAR(100) DEFAULT 'amazon.nova-canvas-v1:0',
        generation_parameters JSONB DEFAULT '{}',
        visual_elements JSONB DEFAULT '{}',
        is_template BOOLEAN DEFAULT FALSE,
        template_category VARCHAR(100),
        view_count INTEGER DEFAULT 0,
        last_viewed TIMESTAMP WITH TIME ZONE,
        generation_timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
        generation_duration DECIMAL(8,3),
        created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
        metadata JSONB DEFAULT '{}'
    );
    """
    
    try:
        db.execute_statement(sql)
        logger.info("Created cartoon_profiles table")
        return True
    except Exception as e:
        logger.error(f"Error creating cartoon_profiles table: {str(e)}")
        return False


def create_treatment_solutions_table(db: DatabaseConnection) -> bool:
    """Create treatment_solutions table."""
    sql = """
    CREATE TABLE IF NOT EXISTS treatment_solutions (
        solution_id VARCHAR(255) PRIMARY KEY,
        user_id VARCHAR(255) NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
        analysis_id VARCHAR(255) NOT NULL REFERENCES allergen_analyses(analysis_id) ON DELETE CASCADE,
        severity_level VARCHAR(50) NOT NULL CHECK (severity_level IN ('low', 'moderate', 'high', 'severe')),
        personalization_factors JSONB DEFAULT '{}',
        generation_model VARCHAR(100) DEFAULT 'amazon.nova-premium-v1:0',
        generation_prompt TEXT NOT NULL,
        rag_sources_used JSONB DEFAULT '[]',
        overall_evidence_quality VARCHAR(50) NOT NULL CHECK (overall_evidence_quality IN ('strong', 'moderate', 'weak')),
        confidence_score DECIMAL(3,2) NOT NULL CHECK (confidence_score >= 0 AND confidence_score <= 1),
        user_viewed BOOLEAN DEFAULT FALSE,
        user_rating DECIMAL(2,1) CHECK (user_rating >= 1 AND user_rating <= 5),
        user_feedback TEXT,
        follow_up_scheduled TIMESTAMP WITH TIME ZONE,
        follow_up_completed BOOLEAN DEFAULT FALSE,
        generation_timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
        last_updated TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
        created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
        metadata JSONB DEFAULT '{}'
    );
    """
    
    try:
        db.execute_statement(sql)
        logger.info("Created treatment_solutions table")
        return True
    except Exception as e:
        logger.error(f"Error creating treatment_solutions table: {str(e)}")
        return False


def create_recommendations_table(db: DatabaseConnection) -> bool:
    """Create recommendations table."""
    sql = """
    CREATE TABLE IF NOT EXISTS recommendations (
        recommendation_id VARCHAR(255) PRIMARY KEY,
        solution_id VARCHAR(255) NOT NULL REFERENCES treatment_solutions(solution_id) ON DELETE CASCADE,
        category VARCHAR(100) NOT NULL,
        title VARCHAR(500) NOT NULL,
        description TEXT NOT NULL,
        priority VARCHAR(20) NOT NULL CHECK (priority IN ('high', 'medium', 'low')),
        evidence_level VARCHAR(20) NOT NULL CHECK (evidence_level IN ('strong', 'moderate', 'weak')),
        sources JSONB DEFAULT '[]',
        implementation_steps JSONB DEFAULT '[]',
        expected_timeline VARCHAR(200),
        cost_estimate VARCHAR(100),
        effectiveness_rating DECIMAL(3,1) CHECK (effectiveness_rating >= 0 AND effectiveness_rating <= 10),
        user_feedback TEXT,
        created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
    );
    """
    
    try:
        db.execute_statement(sql)
        logger.info("Created recommendations table")
        return True
    except Exception as e:
        logger.error(f"Error creating recommendations table: {str(e)}")
        return False


def create_rag_documents_table(db: DatabaseConnection) -> bool:
    """Create rag_documents table."""
    sql = """
    CREATE TABLE IF NOT EXISTS rag_documents (
        document_id VARCHAR(255) PRIMARY KEY,
        title VARCHAR(1000) NOT NULL,
        content TEXT NOT NULL,
        document_type VARCHAR(100) NOT NULL,
        category VARCHAR(100) NOT NULL,
        tags JSONB DEFAULT '[]',
        source_url VARCHAR(1000),
        author VARCHAR(500),
        publication_date TIMESTAMP WITH TIME ZONE,
        uploaded_by VARCHAR(255) NOT NULL REFERENCES users(user_id),
        upload_timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
        file_path VARCHAR(1000),
        is_processed BOOLEAN DEFAULT FALSE,
        processing_status VARCHAR(50) DEFAULT 'pending',
        total_chunks INTEGER DEFAULT 0,
        embedding_model VARCHAR(100) DEFAULT 'amazon.titan-embed-text-v1',
        current_version VARCHAR(50) DEFAULT '1.0',
        query_count INTEGER DEFAULT 0,
        last_queried TIMESTAMP WITH TIME ZONE,
        quality_score DECIMAL(3,2) CHECK (quality_score >= 0 AND quality_score <= 1),
        relevance_score DECIMAL(3,2) CHECK (relevance_score >= 0 AND relevance_score <= 1),
        created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
        metadata JSONB DEFAULT '{}'
    );
    """
    
    try:
        db.execute_statement(sql)
        logger.info("Created rag_documents table")
        return True
    except Exception as e:
        logger.error(f"Error creating rag_documents table: {str(e)}")
        return False


def create_document_chunks_table(db: DatabaseConnection) -> bool:
    """Create document_chunks table with pgVector support."""
    sql = """
    CREATE TABLE IF NOT EXISTS document_chunks (
        chunk_id VARCHAR(255) PRIMARY KEY,
        document_id VARCHAR(255) NOT NULL REFERENCES rag_documents(document_id) ON DELETE CASCADE,
        content TEXT NOT NULL,
        chunk_index INTEGER NOT NULL,
        start_position INTEGER NOT NULL,
        end_position INTEGER NOT NULL,
        embedding vector(1536),
        embedding_model VARCHAR(100) DEFAULT 'amazon.titan-embed-text-v1',
        created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
    );
    """
    
    try:
        db.execute_statement(sql)
        logger.info("Created document_chunks table with pgVector support")
        return True
    except Exception as e:
        logger.error(f"Error creating document_chunks table: {str(e)}")
        return False


def create_audit_logs_table(db: DatabaseConnection) -> bool:
    """Create audit_logs table for tracking all system operations."""
    sql = """
    CREATE TABLE IF NOT EXISTS audit_logs (
        log_id SERIAL PRIMARY KEY,
        user_id VARCHAR(255) REFERENCES users(user_id),
        action VARCHAR(100) NOT NULL,
        resource_type VARCHAR(100) NOT NULL,
        resource_id VARCHAR(255),
        details JSONB DEFAULT '{}',
        ip_address INET,
        user_agent TEXT,
        timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
        session_id VARCHAR(255),
        success BOOLEAN DEFAULT TRUE,
        error_message TEXT
    );
    """
    
    try:
        db.execute_statement(sql)
        logger.info("Created audit_logs table")
        return True
    except Exception as e:
        logger.error(f"Error creating audit_logs table: {str(e)}")
        return False


def create_indexes(db: DatabaseConnection) -> bool:
    """Create database indexes for performance."""
    indexes = [
        # User indexes
        "CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);",
        "CREATE INDEX IF NOT EXISTS idx_users_cognito_id ON users(cognito_user_id);",
        "CREATE INDEX IF NOT EXISTS idx_users_type ON users(user_type);",
        
        # Report indexes
        "CREATE INDEX IF NOT EXISTS idx_reports_user_id ON allergen_reports(user_id);",
        "CREATE INDEX IF NOT EXISTS idx_reports_status ON allergen_reports(processing_status);",
        "CREATE INDEX IF NOT EXISTS idx_reports_upload_time ON allergen_reports(upload_timestamp);",
        
        # Analysis indexes
        "CREATE INDEX IF NOT EXISTS idx_analyses_user_id ON allergen_analyses(user_id);",
        "CREATE INDEX IF NOT EXISTS idx_analyses_report_id ON allergen_analyses(report_id);",
        "CREATE INDEX IF NOT EXISTS idx_analyses_severity ON allergen_analyses(severity_category);",
        
        # Cartoon indexes
        "CREATE INDEX IF NOT EXISTS idx_cartoons_user_id ON cartoon_profiles(user_id);",
        "CREATE INDEX IF NOT EXISTS idx_cartoons_analysis_id ON cartoon_profiles(analysis_id);",
        "CREATE INDEX IF NOT EXISTS idx_cartoons_severity ON cartoon_profiles(severity_level);",
        
        # Solution indexes
        "CREATE INDEX IF NOT EXISTS idx_solutions_user_id ON treatment_solutions(user_id);",
        "CREATE INDEX IF NOT EXISTS idx_solutions_analysis_id ON treatment_solutions(analysis_id);",
        
        # RAG document indexes
        "CREATE INDEX IF NOT EXISTS idx_rag_docs_type ON rag_documents(document_type);",
        "CREATE INDEX IF NOT EXISTS idx_rag_docs_category ON rag_documents(category);",
        "CREATE INDEX IF NOT EXISTS idx_rag_docs_processed ON rag_documents(is_processed);",
        
        # Vector similarity index for document chunks
        "CREATE INDEX IF NOT EXISTS idx_chunks_embedding ON document_chunks USING ivfflat (embedding vector_cosine_ops) WITH (lists = 100);",
        
        # Audit log indexes
        "CREATE INDEX IF NOT EXISTS idx_audit_user_id ON audit_logs(user_id);",
        "CREATE INDEX IF NOT EXISTS idx_audit_action ON audit_logs(action);",
        "CREATE INDEX IF NOT EXISTS idx_audit_timestamp ON audit_logs(timestamp);",
        "CREATE INDEX IF NOT EXISTS idx_audit_resource ON audit_logs(resource_type, resource_id);"
    ]
    
    try:
        for index_sql in indexes:
            db.execute_statement(index_sql)
        
        logger.info("Created all database indexes")
        return True
        
    except Exception as e:
        logger.error(f"Error creating indexes: {str(e)}")
        return False


def drop_all_tables(db: DatabaseConnection) -> bool:
    """
    Drop all database tables (for testing/cleanup).
    
    Args:
        db: Database connection instance
        
    Returns:
        True if successful, False otherwise
    """
    try:
        logger.warning("Dropping all database tables...")
        
        # Drop tables in reverse dependency order
        tables = [
            "audit_logs",
            "document_chunks", 
            "recommendations",
            "rag_documents",
            "treatment_solutions",
            "cartoon_profiles",
            "allergen_analyses",
            "allergen_reports",
            "users"
        ]
        
        for table in tables:
            sql = f"DROP TABLE IF EXISTS {table} CASCADE;"
            db.execute_statement(sql)
            logger.info(f"Dropped table: {table}")
        
        logger.warning("All database tables dropped")
        return True
        
    except Exception as e:
        logger.error(f"Error dropping database tables: {str(e)}")
        return False