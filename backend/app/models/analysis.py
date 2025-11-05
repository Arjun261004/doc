"""
Analysis model for AI-generated content and results.
"""

from sqlalchemy import Column, String, DateTime, ForeignKey, Text, Integer, Boolean
from sqlalchemy.dialects.postgresql import UUID, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid

from app.core.database import Base


class Analysis(Base):
    """Analysis model with flexible JSON content storage for different analysis types."""
    
    __tablename__ = "analyses"
    
    # Primary key
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    
    # Analysis type and status
    analysis_type = Column(String(50), nullable=False, index=True)  # summary, questions, videos, insights
    status = Column(String(50), default="pending", nullable=False)  # pending, processing, completed, failed
    
    # Analysis content (flexible JSON storage)
    content = Column(JSON, nullable=True)                           # Main analysis results
    metadata = Column(JSON, nullable=True)                          # Additional metadata
    
    # Analysis details
    title = Column(String(500), nullable=True)                      # Analysis title
    description = Column(Text, nullable=True)                       # Analysis description
    
    # Processing information
    processing_time_seconds = Column(Integer, nullable=True)        # Time taken to process
    error_message = Column(Text, nullable=True)                     # Error message if failed
    
    # Quality metrics
    confidence_score = Column(Integer, nullable=True)               # Confidence score (0-100)
    word_count = Column(Integer, nullable=True)                     # Word count of generated content
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    
    # Flags
    is_favorite = Column(Boolean, default=False, nullable=False)
    is_public = Column(Boolean, default=False, nullable=False)
    
    # Foreign key to document
    document_id = Column(UUID(as_uuid=True), ForeignKey("documents.id"), nullable=False, index=True)
    
    # Relationships
    document = relationship("Document", back_populates="analyses")
    
    def __repr__(self):
        return f"<Analysis(id={self.id}, type={self.analysis_type}, document_id={self.document_id})>"
    
    @property
    def is_completed(self):
        """Check if analysis is completed."""
        return self.status == "completed"
    
    @property
    def is_failed(self):
        """Check if analysis failed."""
        return self.status == "failed"
    
    def to_dict(self):
        """Convert analysis to dictionary."""
        return {
            "id": str(self.id),
            "analysis_type": self.analysis_type,
            "status": self.status,
            "content": self.content,
            "metadata": self.metadata,
            "title": self.title,
            "description": self.description,
            "processing_time_seconds": self.processing_time_seconds,
            "error_message": self.error_message,
            "confidence_score": self.confidence_score,
            "word_count": self.word_count,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "is_favorite": self.is_favorite,
            "is_public": self.is_public,
            "document_id": str(self.document_id),
            "is_completed": self.is_completed,
            "is_failed": self.is_failed
        }


# Analysis type constants
class AnalysisType:
    """Constants for analysis types."""
    SUMMARY = "summary"
    QUESTIONS = "questions"
    VIDEOS = "videos"
    INSIGHTS = "insights"
    KEYWORDS = "keywords"
    OUTLINE = "outline"


# Analysis status constants
class AnalysisStatus:
    """Constants for analysis status."""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"