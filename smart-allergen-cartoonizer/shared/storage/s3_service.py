"""
S3 file storage service with encryption and security features.
"""

import os
import uuid
import boto3
import logging
from typing import Dict, Any, Optional, List
from botocore.exceptions import ClientError, NoCredentialsError
from datetime import datetime, timedelta
from pathlib import Path

from .file_validator import FileValidator

logger = logging.getLogger(__name__)


class S3Service:
    """S3 service for secure file upload and management."""
    
    def __init__(self, 
                 bucket_name: Optional[str] = None,
                 region: str = "us-west-2",
                 kms_key_id: Optional[str] = None):
        """
        Initialize S3 service.
        
        Args:
            bucket_name: S3 bucket name (from environment if not provided)
            region: AWS region
            kms_key_id: KMS key ID for encryption (from environment if not provided)
        """
        self.bucket_name = bucket_name or os.getenv("S3_BUCKET_NAME")
        self.region = region
        self.kms_key_id = kms_key_id or os.getenv("KMS_KEY_ID")
        
        if not self.bucket_name:
            logger.warning("S3 bucket name not configured. Using mock mode for local development.")
            self.mock_mode = True
        else:
            self.mock_mode = False
        
        if not self.mock_mode:
            try:
                session = boto3.Session(profile_name='pdx', region_name=region)
                self.s3_client = session.client('s3')
                self.s3_resource = session.resource('s3')
            except NoCredentialsError:
                logger.warning("AWS credentials not found. Using mock mode.")
                self.mock_mode = True
        
        self.file_validator = FileValidator()
    
    def upload_file(self, 
                   file_path: str, 
                   original_filename: str,
                   user_id: str,
                   file_type: str = "allergen_report",
                   metadata: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
        """
        Upload file to S3 with encryption and validation.
        
        Args:
            file_path: Local path to file to upload
            original_filename: Original filename from user
            user_id: User ID for organizing files
            file_type: Type of file (allergen_report, cartoon, etc.)
            metadata: Additional metadata to store with file
            
        Returns:
            Upload result dictionary
        """
        try:
            # Validate file first
            validation_result = self.file_validator.validate_file(file_path, original_filename)
            if not validation_result['valid']:
                logger.error(f"File validation failed: {validation_result}")
                return {
                    'success': False,
                    'error': 'File validation failed',
                    'validation_errors': validation_result['errors'],
                    'validation_result': validation_result,
                    'file_url': None,
                    'file_key': None
                }
            
            # Generate unique file key
            file_extension = Path(original_filename).suffix.lower()
            unique_filename = f"{uuid.uuid4()}{file_extension}"
            file_key = f"{file_type}/{user_id}/{datetime.now().strftime('%Y/%m/%d')}/{unique_filename}"
            
            # Prepare metadata
            upload_metadata = {
                'original-filename': original_filename,
                'user-id': user_id,
                'file-type': file_type,
                'upload-timestamp': datetime.utcnow().isoformat(),
                'file-hash': self.file_validator.calculate_file_hash(file_path),
                'file-size': str(validation_result['file_size']),
                'mime-type': validation_result['mime_type'] or 'application/octet-stream'
            }
            
            if metadata:
                upload_metadata.update(metadata)
            
            if self.mock_mode:
                return self._mock_upload(file_key, file_path, upload_metadata)
            
            # Upload to S3 with encryption
            extra_args = {
                'Metadata': upload_metadata,
                'ServerSideEncryption': 'aws:kms' if self.kms_key_id else 'AES256',
                'ContentType': validation_result['mime_type'] or 'application/octet-stream'
            }
            
            if self.kms_key_id:
                extra_args['SSEKMSKeyId'] = self.kms_key_id
            
            self.s3_client.upload_file(
                file_path,
                self.bucket_name,
                file_key,
                ExtraArgs=extra_args
            )
            
            # Generate file URL
            file_url = f"https://{self.bucket_name}.s3.{self.region}.amazonaws.com/{file_key}"
            
            logger.info(f"File uploaded successfully: {file_key}")
            
            return {
                'success': True,
                'file_url': file_url,
                'file_key': file_key,
                'file_size': validation_result['file_size'],
                'file_type': validation_result['file_type'],
                'mime_type': validation_result['mime_type'],
                'upload_timestamp': upload_metadata['upload-timestamp'],
                'file_hash': upload_metadata['file-hash']
            }
            
        except ClientError as e:
            logger.error(f"S3 upload error: {str(e)}")
            return {
                'success': False,
                'error': f"S3 upload failed: {str(e)}",
                'file_url': None,
                'file_key': None
            }
        except Exception as e:
            logger.error(f"Upload error: {str(e)}")
            return {
                'success': False,
                'error': f"Upload failed: {str(e)}",
                'file_url': None,
                'file_key': None
            }
    
    def _mock_upload(self, file_key: str, file_path: str, metadata: Dict[str, str]) -> Dict[str, Any]:
        """Mock upload for local development."""
        logger.info(f"MOCK: Uploading file to S3: {file_key}")
        logger.info(f"MOCK: File path: {file_path}")
        logger.info(f"MOCK: Metadata: {metadata}")
        
        file_size = os.path.getsize(file_path) if os.path.exists(file_path) else 1024
        
        return {
            'success': True,
            'file_url': f"https://mock-bucket.s3.us-west-2.amazonaws.com/{file_key}",
            'file_key': file_key,
            'file_size': file_size,
            'file_type': metadata.get('file-type', 'unknown'),
            'mime_type': metadata.get('mime-type', 'application/octet-stream'),
            'upload_timestamp': metadata.get('upload-timestamp'),
            'file_hash': metadata.get('file-hash', 'mock_hash_123')
        }
    
    def generate_presigned_url(self, 
                              file_key: str, 
                              expiration: int = 3600,
                              http_method: str = 'GET') -> Optional[str]:
        """
        Generate presigned URL for secure file access.
        
        Args:
            file_key: S3 object key
            expiration: URL expiration time in seconds
            http_method: HTTP method (GET, PUT, etc.)
            
        Returns:
            Presigned URL or None if error
        """
        if self.mock_mode:
            logger.info(f"MOCK: Generating presigned URL for {file_key}")
            return f"https://mock-bucket.s3.us-west-2.amazonaws.com/{file_key}?presigned=true"
        
        try:
            response = self.s3_client.generate_presigned_url(
                http_method.lower() + '_object',
                Params={'Bucket': self.bucket_name, 'Key': file_key},
                ExpiresIn=expiration
            )
            return response
        except ClientError as e:
            logger.error(f"Error generating presigned URL: {str(e)}")
            return None
    
    def delete_file(self, file_key: str) -> bool:
        """
        Delete file from S3.
        
        Args:
            file_key: S3 object key to delete
            
        Returns:
            True if successful, False otherwise
        """
        if self.mock_mode:
            logger.info(f"MOCK: Deleting file from S3: {file_key}")
            return True
        
        try:
            self.s3_client.delete_object(Bucket=self.bucket_name, Key=file_key)
            logger.info(f"File deleted successfully: {file_key}")
            return True
        except ClientError as e:
            logger.error(f"Error deleting file {file_key}: {str(e)}")
            return False
    
    def get_file_metadata(self, file_key: str) -> Optional[Dict[str, Any]]:
        """
        Get file metadata from S3.
        
        Args:
            file_key: S3 object key
            
        Returns:
            File metadata dictionary or None if error
        """
        if self.mock_mode:
            logger.info(f"MOCK: Getting file metadata for {file_key}")
            return {
                'file_key': file_key,
                'size': 1024,
                'last_modified': datetime.utcnow().isoformat(),
                'content_type': 'application/octet-stream',
                'metadata': {
                    'original-filename': 'mock_file.pdf',
                    'user-id': 'mock_user',
                    'file-type': 'allergen_report'
                }
            }
        
        try:
            response = self.s3_client.head_object(Bucket=self.bucket_name, Key=file_key)
            return {
                'file_key': file_key,
                'size': response['ContentLength'],
                'last_modified': response['LastModified'].isoformat(),
                'content_type': response['ContentType'],
                'metadata': response.get('Metadata', {}),
                'encryption': response.get('ServerSideEncryption'),
                'etag': response.get('ETag', '').strip('"')
            }
        except ClientError as e:
            logger.error(f"Error getting file metadata {file_key}: {str(e)}")
            return None
    
    def list_user_files(self, 
                       user_id: str, 
                       file_type: Optional[str] = None,
                       limit: int = 100) -> List[Dict[str, Any]]:
        """
        List files for a specific user.
        
        Args:
            user_id: User ID to filter files
            file_type: Optional file type filter
            limit: Maximum number of files to return
            
        Returns:
            List of file metadata dictionaries
        """
        if self.mock_mode:
            logger.info(f"MOCK: Listing files for user {user_id}, type: {file_type}")
            return [
                {
                    'file_key': f"allergen_report/{user_id}/2025/12/27/mock_file_1.pdf",
                    'size': 1024,
                    'last_modified': datetime.utcnow().isoformat(),
                    'content_type': 'application/pdf'
                },
                {
                    'file_key': f"cartoon/{user_id}/2025/12/27/mock_cartoon_1.png",
                    'size': 2048,
                    'last_modified': datetime.utcnow().isoformat(),
                    'content_type': 'image/png'
                }
            ]
        
        try:
            prefix = f"{file_type}/{user_id}/" if file_type else f"*/{user_id}/"
            
            response = self.s3_client.list_objects_v2(
                Bucket=self.bucket_name,
                Prefix=prefix,
                MaxKeys=limit
            )
            
            files = []
            for obj in response.get('Contents', []):
                files.append({
                    'file_key': obj['Key'],
                    'size': obj['Size'],
                    'last_modified': obj['LastModified'].isoformat(),
                    'etag': obj.get('ETag', '').strip('"')
                })
            
            return files
            
        except ClientError as e:
            logger.error(f"Error listing files for user {user_id}: {str(e)}")
            return []
    
    def copy_file(self, source_key: str, dest_key: str) -> bool:
        """
        Copy file within S3 bucket.
        
        Args:
            source_key: Source S3 object key
            dest_key: Destination S3 object key
            
        Returns:
            True if successful, False otherwise
        """
        if self.mock_mode:
            logger.info(f"MOCK: Copying file from {source_key} to {dest_key}")
            return True
        
        try:
            copy_source = {'Bucket': self.bucket_name, 'Key': source_key}
            self.s3_client.copy_object(
                CopySource=copy_source,
                Bucket=self.bucket_name,
                Key=dest_key
            )
            logger.info(f"File copied successfully: {source_key} -> {dest_key}")
            return True
        except ClientError as e:
            logger.error(f"Error copying file: {str(e)}")
            return False
    
    def upload_file_data(self,
                        file_data: bytes,
                        filename: str,
                        user_id: str,
                        file_type: str = "generated_content",
                        metadata: Optional[Dict[str, str]] = None) -> str:
        """
        Upload file data directly to S3 (for generated content like cartoons).
        
        Args:
            file_data: File content as bytes
            filename: Filename to use
            user_id: User ID for organizing files
            file_type: Type of file (cartoon, thumbnail, etc.)
            metadata: Additional metadata to store with file
            
        Returns:
            S3 object key for the uploaded file
        """
        try:
            # Generate file key
            file_key = f"{file_type}/{user_id}/{datetime.now().strftime('%Y/%m/%d')}/{filename}"
            
            # Prepare metadata
            upload_metadata = {
                'filename': filename,
                'user-id': user_id,
                'file-type': file_type,
                'upload-timestamp': datetime.utcnow().isoformat(),
                'file-size': str(len(file_data)),
                'content-source': 'generated'
            }
            
            if metadata:
                upload_metadata.update(metadata)
            
            if self.mock_mode:
                logger.info(f"MOCK: Uploading file data to S3: {file_key}")
                logger.info(f"MOCK: File size: {len(file_data)} bytes")
                logger.info(f"MOCK: Metadata: {upload_metadata}")
                return file_key
            
            # Upload to S3 with encryption
            extra_args = {
                'Metadata': upload_metadata,
                'ServerSideEncryption': 'aws:kms' if self.kms_key_id else 'AES256',
                'ContentType': upload_metadata.get('content_type', 'application/octet-stream')
            }
            
            if self.kms_key_id:
                extra_args['SSEKMSKeyId'] = self.kms_key_id
            
            # Upload bytes data
            self.s3_client.put_object(
                Bucket=self.bucket_name,
                Key=file_key,
                Body=file_data,
                **extra_args
            )
            
            logger.info(f"File data uploaded successfully: {file_key}")
            return file_key
            
        except ClientError as e:
            logger.error(f"S3 upload error for file data: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Upload error for file data: {str(e)}")
            raise

    def get_bucket_info(self) -> Dict[str, Any]:
        """Get S3 bucket information."""
        if self.mock_mode:
            return {
                'bucket_name': 'mock-bucket',
                'region': self.region,
                'encryption': 'mock-encryption',
                'mock_mode': True
            }
        
        try:
            # Get bucket location
            location = self.s3_client.get_bucket_location(Bucket=self.bucket_name)
            
            # Get bucket encryption
            try:
                encryption = self.s3_client.get_bucket_encryption(Bucket=self.bucket_name)
                encryption_config = encryption.get('ServerSideEncryptionConfiguration', {})
            except ClientError:
                encryption_config = {}
            
            return {
                'bucket_name': self.bucket_name,
                'region': location.get('LocationConstraint', 'us-east-1'),
                'encryption': encryption_config,
                'mock_mode': False
            }
            
        except ClientError as e:
            logger.error(f"Error getting bucket info: {str(e)}")
            return {
                'bucket_name': self.bucket_name,
                'error': str(e),
                'mock_mode': False
            }