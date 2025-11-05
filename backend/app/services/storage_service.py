"""
S3 storage service for file upload, download, and management.
"""

import boto3
import uuid
import mimetypes
from typing import Optional, BinaryIO
from botocore.exceptions import ClientError, NoCredentialsError
from fastapi import HTTPException, status, UploadFile
import logging

from ..core.config import settings

logger = logging.getLogger(__name__)


class S3Service:
    """AWS S3 service for file operations."""
    
    def __init__(self):
        """Initialize S3 client."""
        try:
            self.s3_client = boto3.client(
                's3',
                aws_access_key_id=settings.aws_access_key_id,
                aws_secret_access_key=settings.aws_secret_access_key,
                region_name=settings.aws_region
            )
            self.bucket_name = settings.s3_bucket_name
            
            # Test connection
            self._test_connection()
            
        except NoCredentialsError:
            logger.error("AWS credentials not found")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="AWS credentials not configured"
            )
        except Exception as e:
            logger.error(f"Failed to initialize S3 client: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to initialize storage service"
            )
    
    def _test_connection(self):
        """Test S3 connection and bucket access."""
        try:
            self.s3_client.head_bucket(Bucket=self.bucket_name)
        except ClientError as e:
            error_code = e.response['Error']['Code']
            if error_code == '404':
                logger.error(f"S3 bucket '{self.bucket_name}' not found")
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Storage bucket not found"
                )
            else:
                logger.error(f"S3 connection test failed: {e}")
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Storage service unavailable"
                )
    
    def _generate_file_key(self, user_id: str, original_filename: str) -> str:
        """
        Generate unique S3 key for file.
        
        Args:
            user_id: User ID
            original_filename: Original filename
            
        Returns:
            str: S3 object key
        """
        file_extension = original_filename.split('.')[-1].lower()
        unique_id = str(uuid.uuid4())
        return f"documents/{user_id}/{unique_id}.{file_extension}"
    
    def validate_file(self, file: UploadFile) -> bool:
        """
        Validate uploaded file.
        
        Args:
            file: Uploaded file
            
        Returns:
            bool: True if file is valid
            
        Raises:
            HTTPException: If file is invalid
        """
        # Check file size
        if file.size and file.size > settings.s3_upload_max_size:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"File size exceeds maximum limit of {settings.s3_upload_max_size // (1024*1024)}MB"
            )
        
        # Check file type
        if file.content_type not in settings.allowed_file_types:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File type '{file.content_type}' not allowed. Supported types: {', '.join(settings.allowed_file_types)}"
            )
        
        # Check file extension
        file_extension = f".{file.filename.split('.')[-1].lower()}"
        if file_extension not in settings.allowed_file_extensions:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File extension '{file_extension}' not allowed. Supported extensions: {', '.join(settings.allowed_file_extensions)}"
            )
        
        return True
    
    async def upload_file(
        self, 
        file: UploadFile, 
        user_id: str,
        metadata: Optional[dict] = None
    ) -> dict:
        """
        Upload file to S3.
        
        Args:
            file: File to upload
            user_id: User ID
            metadata: Additional metadata
            
        Returns:
            dict: Upload result with S3 key and metadata
        """
        try:
            # Validate file
            self.validate_file(file)
            
            # Generate S3 key
            s3_key = self._generate_file_key(user_id, file.filename)
            
            # Prepare metadata
            upload_metadata = {
                'original-filename': file.filename,
                'user-id': user_id,
                'content-type': file.content_type
            }
            
            if metadata:
                upload_metadata.update(metadata)
            
            # Read file content
            file_content = await file.read()
            
            # Upload to S3
            self.s3_client.put_object(
                Bucket=self.bucket_name,
                Key=s3_key,
                Body=file_content,
                ContentType=file.content_type,
                Metadata=upload_metadata,
                ServerSideEncryption='AES256'
            )
            
            logger.info(f"File uploaded successfully: {s3_key}")
            
            return {
                's3_key': s3_key,
                's3_bucket': self.bucket_name,
                'file_size': len(file_content),
                'content_type': file.content_type,
                'original_filename': file.filename
            }
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"File upload failed: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="File upload failed"
            )
    
    def delete_file(self, s3_key: str) -> bool:
        """
        Delete file from S3.
        
        Args:
            s3_key: S3 object key
            
        Returns:
            bool: True if deleted successfully
        """
        try:
            self.s3_client.delete_object(
                Bucket=self.bucket_name,
                Key=s3_key
            )
            
            logger.info(f"File deleted successfully: {s3_key}")
            return True
            
        except Exception as e:
            logger.error(f"File deletion failed: {e}")
            return False
    
    def generate_presigned_url(
        self, 
        s3_key: str, 
        expiration: int = 3600,
        method: str = 'get_object'
    ) -> str:
        """
        Generate presigned URL for file access.
        
        Args:
            s3_key: S3 object key
            expiration: URL expiration time in seconds
            method: S3 method (get_object, put_object)
            
        Returns:
            str: Presigned URL
        """
        try:
            url = self.s3_client.generate_presigned_url(
                method,
                Params={'Bucket': self.bucket_name, 'Key': s3_key},
                ExpiresIn=expiration
            )
            return url
            
        except Exception as e:
            logger.error(f"Presigned URL generation failed: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to generate file access URL"
            )
    
    def get_file_metadata(self, s3_key: str) -> dict:
        """
        Get file metadata from S3.
        
        Args:
            s3_key: S3 object key
            
        Returns:
            dict: File metadata
        """
        try:
            response = self.s3_client.head_object(
                Bucket=self.bucket_name,
                Key=s3_key
            )
            
            return {
                'content_length': response.get('ContentLength'),
                'content_type': response.get('ContentType'),
                'last_modified': response.get('LastModified'),
                'metadata': response.get('Metadata', {})
            }
            
        except ClientError as e:
            if e.response['Error']['Code'] == '404':
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="File not found"
                )
            else:
                logger.error(f"Failed to get file metadata: {e}")
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Failed to get file information"
                )
    
    def file_exists(self, s3_key: str) -> bool:
        """
        Check if file exists in S3.
        
        Args:
            s3_key: S3 object key
            
        Returns:
            bool: True if file exists
        """
        try:
            self.s3_client.head_object(
                Bucket=self.bucket_name,
                Key=s3_key
            )
            return True
        except ClientError:
            return False
    
    def list_user_files(self, user_id: str, max_keys: int = 1000) -> list:
        """
        List files for a specific user.
        
        Args:
            user_id: User ID
            max_keys: Maximum number of files to return
            
        Returns:
            list: List of file information
        """
        try:
            prefix = f"documents/{user_id}/"
            
            response = self.s3_client.list_objects_v2(
                Bucket=self.bucket_name,
                Prefix=prefix,
                MaxKeys=max_keys
            )
            
            files = []
            for obj in response.get('Contents', []):
                files.append({
                    'key': obj['Key'],
                    'size': obj['Size'],
                    'last_modified': obj['LastModified'],
                    'etag': obj['ETag']
                })
            
            return files
            
        except Exception as e:
            logger.error(f"Failed to list user files: {e}")
            return []


# Global S3 service instance
s3_service = S3Service()