"""
Database connection management for Aurora PostgreSQL with Data API.
"""

import os
import json
import logging
from typing import Dict, Any, List, Optional
import boto3
from botocore.exceptions import ClientError
from dotenv import load_dotenv

# Load environment variables from .env.aws
load_dotenv('.env.aws')

logger = logging.getLogger(__name__)


class DatabaseConnection:
    """Aurora PostgreSQL Serverless connection using Data API."""
    
    def __init__(self, 
                 cluster_arn: Optional[str] = None,
                 secret_arn: Optional[str] = None,
                 database_name: str = "smart_allergen_cartoonizer",
                 region: str = "us-west-2"):
        """
        Initialize database connection.
        
        Args:
            cluster_arn: Aurora cluster ARN (from environment if not provided)
            secret_arn: Secrets Manager secret ARN (from environment if not provided)
            database_name: Database name
            region: AWS region
        """
        self.cluster_arn = cluster_arn or os.getenv("DATABASE_CLUSTER_ARN")
        self.secret_arn = secret_arn or os.getenv("DATABASE_SECRET_ARN")
        self.database_name = database_name
        self.region = region
        
        if not self.cluster_arn or not self.secret_arn:
            logger.warning("Database ARNs not configured. Using mock mode for local development.")
            self.mock_mode = True
        else:
            self.mock_mode = False
        
        if not self.mock_mode:
            session = boto3.Session(profile_name='pdx', region_name=region)
            self.rds_client = session.client('rds-data')
        else:
            self.rds_client = None
    
    def execute_statement(self, 
                         sql: str, 
                         parameters: Optional[List[Dict[str, Any]]] = None) -> Dict[str, Any]:
        """
        Execute SQL statement using Data API.
        
        Args:
            sql: SQL statement to execute
            parameters: Optional parameters for the SQL statement
            
        Returns:
            Query result dictionary
        """
        if self.mock_mode:
            return self._mock_execute(sql, parameters)
        
        try:
            request_params = {
                'resourceArn': self.cluster_arn,
                'secretArn': self.secret_arn,
                'database': self.database_name,
                'sql': sql
            }
            
            if parameters:
                request_params['parameters'] = parameters
            
            response = self.rds_client.execute_statement(**request_params)
            
            logger.debug(f"Executed SQL: {sql}")
            return response
            
        except ClientError as e:
            logger.error(f"Database error executing SQL: {sql}, Error: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error executing SQL: {sql}, Error: {str(e)}")
            raise
    
    def execute_batch_statement(self, 
                               sql: str, 
                               parameter_sets: List[List[Dict[str, Any]]]) -> Dict[str, Any]:
        """
        Execute batch SQL statement using Data API.
        
        Args:
            sql: SQL statement to execute
            parameter_sets: List of parameter sets for batch execution
            
        Returns:
            Batch execution result dictionary
        """
        if self.mock_mode:
            return self._mock_batch_execute(sql, parameter_sets)
        
        try:
            response = self.rds_client.batch_execute_statement(
                resourceArn=self.cluster_arn,
                secretArn=self.secret_arn,
                database=self.database_name,
                sql=sql,
                parameterSets=parameter_sets
            )
            
            logger.debug(f"Executed batch SQL: {sql} with {len(parameter_sets)} parameter sets")
            return response
            
        except ClientError as e:
            logger.error(f"Database error executing batch SQL: {sql}, Error: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error executing batch SQL: {sql}, Error: {str(e)}")
            raise
    
    def begin_transaction(self) -> str:
        """Begin a database transaction."""
        if self.mock_mode:
            return "mock_transaction_id"
        
        try:
            response = self.rds_client.begin_transaction(
                resourceArn=self.cluster_arn,
                secretArn=self.secret_arn,
                database=self.database_name
            )
            
            transaction_id = response['transactionId']
            logger.debug(f"Started transaction: {transaction_id}")
            return transaction_id
            
        except ClientError as e:
            logger.error(f"Error starting transaction: {str(e)}")
            raise
    
    def commit_transaction(self, transaction_id: str) -> None:
        """Commit a database transaction."""
        if self.mock_mode:
            return
        
        try:
            self.rds_client.commit_transaction(
                resourceArn=self.cluster_arn,
                secretArn=self.secret_arn,
                transactionId=transaction_id
            )
            
            logger.debug(f"Committed transaction: {transaction_id}")
            
        except ClientError as e:
            logger.error(f"Error committing transaction {transaction_id}: {str(e)}")
            raise
    
    def rollback_transaction(self, transaction_id: str) -> None:
        """Rollback a database transaction."""
        if self.mock_mode:
            return
        
        try:
            self.rds_client.rollback_transaction(
                resourceArn=self.cluster_arn,
                secretArn=self.secret_arn,
                transactionId=transaction_id
            )
            
            logger.debug(f"Rolled back transaction: {transaction_id}")
            
        except ClientError as e:
            logger.error(f"Error rolling back transaction {transaction_id}: {str(e)}")
            raise
    
    def _mock_execute(self, sql: str, parameters: Optional[List[Dict[str, Any]]] = None) -> Dict[str, Any]:
        """Mock execution for local development."""
        logger.info(f"MOCK: Executing SQL: {sql}")
        if parameters:
            logger.info(f"MOCK: Parameters: {parameters}")
        
        # Return mock response structure
        return {
            'numberOfRecordsUpdated': 1,
            'records': [],
            'columnMetadata': []
        }
    
    def _mock_batch_execute(self, sql: str, parameter_sets: List[List[Dict[str, Any]]]) -> Dict[str, Any]:
        """Mock batch execution for local development."""
        logger.info(f"MOCK: Executing batch SQL: {sql}")
        logger.info(f"MOCK: Parameter sets count: {len(parameter_sets)}")
        
        return {
            'updateResults': [{'generatedFields': []} for _ in parameter_sets]
        }
    
    def test_connection(self) -> bool:
        """Test database connection."""
        try:
            result = self.execute_statement("SELECT 1 as test")
            logger.info("Database connection test successful")
            return True
        except Exception as e:
            logger.error(f"Database connection test failed: {str(e)}")
            return False
    
    def enable_pgvector(self) -> bool:
        """Enable pgVector extension."""
        try:
            # Check if extension exists
            check_sql = """
            SELECT EXISTS(
                SELECT 1 FROM pg_extension WHERE extname = 'vector'
            ) as extension_exists;
            """
            
            result = self.execute_statement(check_sql)
            
            if self.mock_mode:
                logger.info("MOCK: pgVector extension enabled")
                return True
            
            # Enable extension if not exists
            enable_sql = "CREATE EXTENSION IF NOT EXISTS vector;"
            self.execute_statement(enable_sql)
            
            logger.info("pgVector extension enabled successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to enable pgVector extension: {str(e)}")
            return False