"""
Document model for file metadata and S3 references.
"""

from sqlalchemy import Column, String, Integer, DateTime, ForeignKey, Text, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid

from app.core.database import Base


class Document(Base):
    """Document model with file metadata and S3 references."""
    
    __tablename__ = "documents"
    
    # Primary key
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    
    # File information
    filename = Column(String(255), nullable=False, index=True)  # Generated filename
    original_filename = Column(String(255), nullable=False)     # User's original filename
    file_size = Column(Integer, nullable=False)                 # File size in bytes
    file_type = Column(String(100), nullable=False)             # MIME type
    file_extension = Column(String(10), nullable=False)         # File extension (.pdf, .ppt, etc.)
    
    # S3 storage information
    s3_key = Column(String(500), nullable=False, unique=True)   # S3 object key
    s3_bucket = Column(String(255), nullable=False)             # S3 bucket name
    s3_url = Column(String(1000), nullable=True)                # Pre-signed URL (temporary)
    
    # Document processing status
    processing_status = Column(String(50), default="uploaded", nullable=False)  # uploaded, processing, completed, failed
    processing_error = Column(Text, nullable=True)              # Error message if processing failed
    
    # Document metadata
    title = Column(String(500), nullable=True)                  # Extracted or user-provided title
    description = Column(Text, nullable=True)                   # Document description
    page_count = Column(Integer, nullable=True)                 # Number of pages (for PDFs)
    word_count = Column(Integer, nullable=True)                 # Estimated word count
    
    # Timestamps
    upload_date = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    last_accessed = Column(DateTime(timezone=True), nullable=True)
    
    # Flags
    is_public = Column(Boolean, default=False, nullable=False)
    is_favorite = Column(Boolean, default=False, nullable=False)
    
    # Foreign key to user
    owner_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    
    # Relationships
    owner = relationship("User", back_populates="documents")
    analyses = relationship("Analysis", back_populates="document", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Document(id={self.id}, filename={self.filename}, owner_id={self.owner_id})>"
    
    @property
    def file_size_mb(self):
        """Get file size in megabytes."""
        return round(self.file_size / (1024 * 1024), 2) if self.file_size else 0
    
    @property
    def analysis_count(self):
        """Get the number of analyses for this document."""
        return len(self.analyses)
    
    def to_dict(self):
        """Convert document to dictionary."""
        return {
            "id": str(self.id),
            "filename": self.filename,
            "original_filename": self.original_filename,
            "file_size": self.file_size,
            "file_size_mb": self.file_size_mb,
            "file_type": self.file_type,
            "file_extension": self.file_extension,
            "s3_key": self.s3_key,
            "s3_bucket": self.s3_bucket,
            "processing_status": self.processing_status,
            "processing_error": self.processing_error,
            "title": self.title,
            "description": self.description,
            "page_count": self.page_count,
            "word_count": self.word_count,
            "upload_date": self.upload_date.isoformat() if self.upload_date else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "last_accessed": self.last_accessed.isoformat() if self.last_accessed else None,
            "is_public": self.is_public,
            "is_favorite": self.is_favorite,
            "owner_id": str(self.owner_id),
            "analysis_count": self.analysis_count
        }