"""
Pydantic schemas for document endpoints.
"""

from pydantic import BaseModel, validator
from typing import Optional, List
from datetime import datetime


class DocumentUpload(BaseModel):
    """Document upload request schema."""
    title: Optional[str] = None
    description: Optional[str] = None


class DocumentResponse(BaseModel):
    """Document response schema."""
    id: str
    filename: str
    original_filename: str
    file_size: int
    file_size_mb: float
    file_type: str
    file_extension: str
    processing_status: str
    processing_error: Optional[str]
    title: Optional[str]
    description: Optional[str]
    page_count: Optional[int]
    word_count: Optional[int]
    upload_date: datetime
    created_at: datetime
    updated_at: datetime
    last_accessed: Optional[datetime]
    is_public: bool
    is_favorite: bool
    owner_id: str
    analysis_count: int
    
    class Config:
        from_attributes = True


class DocumentUpdate(BaseModel):
    """Document update request schema."""
    title: Optional[str] = None
    description: Optional[str] = None
    is_favorite: Optional[bool] = None


class DocumentList(BaseModel):
    """Document list response schema."""
    documents: List[DocumentResponse]
    total: int
    skip: int
    limit: int


class DocumentStats(BaseModel):
    """Document statistics response schema."""
    total_documents: int
    total_size_bytes: int
    total_size_mb: float
    pdf_count: int
    ppt_count: int


class DocumentDownloadResponse(BaseModel):
    """Document download response schema."""
    download_url: str
    expires_in: int = 3600  # 1 hour


class MessageResponse(BaseModel):
    """Generic message response schema."""
    message: str