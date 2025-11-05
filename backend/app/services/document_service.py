"""
Document management service for file operations and metadata handling.
"""

from typing import List, Optional
from sqlalchemy.orm import Session
from fastapi import HTTPException, status, UploadFile
import logging
from datetime import datetime

from ..models.document import Document
from ..models.user import User
from .storage_service import s3_service

logger = logging.getLogger(__name__)


class DocumentService:
    """Service for document management operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    async def upload_document(
        self, 
        file: UploadFile, 
        user: User,
        title: Optional[str] = None,
        description: Optional[str] = None
    ) -> Document:
        """
        Upload document and create database record.
        
        Args:
            file: Uploaded file
            user: User uploading the file
            title: Optional document title
            description: Optional document description
            
        Returns:
            Document: Created document record
        """
        try:
            # Upload file to S3
            upload_result = await s3_service.upload_file(
                file=file,
                user_id=str(user.id),
                metadata={
                    'title': title or file.filename,
                    'description': description or ''
                }
            )
            
            # Create document record
            document = Document(
                filename=upload_result['s3_key'].split('/')[-1],
                original_filename=file.filename,
                file_size=upload_result['file_size'],
                file_type=upload_result['content_type'],
                file_extension=f".{file.filename.split('.')[-1].lower()}",
                s3_key=upload_result['s3_key'],
                s3_bucket=upload_result['s3_bucket'],
                title=title or file.filename,
                description=description,
                processing_status="uploaded",
                owner_id=user.id
            )
            
            self.db.add(document)
            self.db.commit()
            self.db.refresh(document)
            
            logger.info(f"Document uploaded successfully: {document.id}")
            return document
            
        except HTTPException:
            raise
        except Exception as e:
            self.db.rollback()
            logger.error(f"Document upload failed: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Document upload failed"
            )
    
    def get_user_documents(
        self, 
        user: User, 
        skip: int = 0, 
        limit: int = 100,
        search: Optional[str] = None
    ) -> List[Document]:
        """
        Get documents for a user.
        
        Args:
            user: User to get documents for
            skip: Number of records to skip
            limit: Maximum number of records to return
            search: Optional search term
            
        Returns:
            List[Document]: User's documents
        """
        query = self.db.query(Document).filter(Document.owner_id == user.id)
        
        # Add search filter
        if search:
            search_term = f"%{search}%"
            query = query.filter(
                Document.title.ilike(search_term) |
                Document.original_filename.ilike(search_term) |
                Document.description.ilike(search_term)
            )
        
        # Order by upload date (newest first)
        query = query.order_by(Document.upload_date.desc())
        
        return query.offset(skip).limit(limit).all()
    
    def get_document_by_id(self, document_id: str, user: User) -> Document:
        """
        Get document by ID for a specific user.
        
        Args:
            document_id: Document ID
            user: User requesting the document
            
        Returns:
            Document: Document record
            
        Raises:
            HTTPException: If document not found or access denied
        """
        document = self.db.query(Document).filter(
            Document.id == document_id,
            Document.owner_id == user.id
        ).first()
        
        if not document:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Document not found"
            )
        
        # Update last accessed time
        document.last_accessed = datetime.utcnow()
        self.db.commit()
        
        return document
    
    def delete_document(self, document_id: str, user: User) -> bool:
        """
        Delete document and associated S3 file.
        
        Args:
            document_id: Document ID
            user: User requesting deletion
            
        Returns:
            bool: True if deleted successfully
        """
        try:
            # Get document
            document = self.get_document_by_id(document_id, user)
            
            # Delete from S3
            s3_service.delete_file(document.s3_key)
            
            # Delete from database
            self.db.delete(document)
            self.db.commit()
            
            logger.info(f"Document deleted successfully: {document_id}")
            return True
            
        except HTTPException:
            raise
        except Exception as e:
            self.db.rollback()
            logger.error(f"Document deletion failed: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Document deletion failed"
            )
    
    def update_document(
        self, 
        document_id: str, 
        user: User,
        title: Optional[str] = None,
        description: Optional[str] = None,
        is_favorite: Optional[bool] = None
    ) -> Document:
        """
        Update document metadata.
        
        Args:
            document_id: Document ID
            user: User requesting update
            title: New title
            description: New description
            is_favorite: Favorite status
            
        Returns:
            Document: Updated document
        """
        try:
            document = self.get_document_by_id(document_id, user)
            
            # Update fields
            if title is not None:
                document.title = title
            if description is not None:
                document.description = description
            if is_favorite is not None:
                document.is_favorite = is_favorite
            
            document.updated_at = datetime.utcnow()
            self.db.commit()
            self.db.refresh(document)
            
            return document
            
        except HTTPException:
            raise
        except Exception as e:
            self.db.rollback()
            logger.error(f"Document update failed: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Document update failed"
            )
    
    def get_document_download_url(self, document_id: str, user: User) -> str:
        """
        Get presigned download URL for document.
        
        Args:
            document_id: Document ID
            user: User requesting download
            
        Returns:
            str: Presigned download URL
        """
        document = self.get_document_by_id(document_id, user)
        
        # Generate presigned URL (valid for 1 hour)
        download_url = s3_service.generate_presigned_url(
            s3_key=document.s3_key,
            expiration=3600
        )
        
        return download_url
    
    def get_user_document_stats(self, user: User) -> dict:
        """
        Get document statistics for user.
        
        Args:
            user: User to get stats for
            
        Returns:
            dict: Document statistics
        """
        total_documents = self.db.query(Document).filter(
            Document.owner_id == user.id
        ).count()
        
        total_size = self.db.query(Document).filter(
            Document.owner_id == user.id
        ).with_entities(Document.file_size).all()
        
        total_size_bytes = sum(size[0] for size in total_size if size[0])
        
        # Get documents by type
        pdf_count = self.db.query(Document).filter(
            Document.owner_id == user.id,
            Document.file_extension == '.pdf'
        ).count()
        
        ppt_count = self.db.query(Document).filter(
            Document.owner_id == user.id,
            Document.file_extension.in_(['.ppt', '.pptx'])
        ).count()
        
        return {
            'total_documents': total_documents,
            'total_size_bytes': total_size_bytes,
            'total_size_mb': round(total_size_bytes / (1024 * 1024), 2),
            'pdf_count': pdf_count,
            'ppt_count': ppt_count
        }