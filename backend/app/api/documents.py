"""
Document management API endpoints.
"""

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form, Query
from sqlalchemy.orm import Session
from typing import Optional, List

from ..core.database import get_db
from ..services.auth_service import get_current_active_user
from ..services.document_service import DocumentService
from ..schemas.document import (
    DocumentResponse,
    DocumentUpdate,
    DocumentList,
    DocumentStats,
    DocumentDownloadResponse,
    MessageResponse
)
from ..models.user import User
from ..models.document import Document

router = APIRouter()


@router.post("/upload", response_model=DocumentResponse)
async def upload_document(
    file: UploadFile = File(...),
    title: Optional[str] = Form(None),
    description: Optional[str] = Form(None),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Upload a new document.
    
    Args:
        file: File to upload
        title: Optional document title
        description: Optional document description
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        DocumentResponse: Uploaded document information
    """
    document_service = DocumentService(db)
    
    document = await document_service.upload_document(
        file=file,
        user=current_user,
        title=title,
        description=description
    )
    
    return DocumentResponse.from_orm(document)


@router.get("/", response_model=DocumentList)
async def list_documents(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    search: Optional[str] = Query(None),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    List user's documents.
    
    Args:
        skip: Number of documents to skip
        limit: Maximum number of documents to return
        search: Optional search term
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        DocumentList: List of user's documents
    """
    document_service = DocumentService(db)
    
    documents = document_service.get_user_documents(
        user=current_user,
        skip=skip,
        limit=limit,
        search=search
    )
    
    # Get total count for pagination
    total_query = db.query(Document).filter(Document.owner_id == current_user.id)
    if search:
        search_term = f"%{search}%"
        total_query = total_query.filter(
            Document.title.ilike(search_term) |
            Document.original_filename.ilike(search_term) |
            Document.description.ilike(search_term)
        )
    total = total_query.count()
    
    return DocumentList(
        documents=[DocumentResponse.from_orm(doc) for doc in documents],
        total=total,
        skip=skip,
        limit=limit
    )


@router.get("/stats", response_model=DocumentStats)
async def get_document_stats(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get user's document statistics.
    
    Args:
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        DocumentStats: Document statistics
    """
    document_service = DocumentService(db)
    stats = document_service.get_user_document_stats(current_user)
    
    return DocumentStats(**stats)


@router.get("/{document_id}", response_model=DocumentResponse)
async def get_document(
    document_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get document by ID.
    
    Args:
        document_id: Document ID
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        DocumentResponse: Document information
    """
    document_service = DocumentService(db)
    document = document_service.get_document_by_id(document_id, current_user)
    
    return DocumentResponse.from_orm(document)


@router.put("/{document_id}", response_model=DocumentResponse)
async def update_document(
    document_id: str,
    document_update: DocumentUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Update document metadata.
    
    Args:
        document_id: Document ID
        document_update: Document update data
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        DocumentResponse: Updated document information
    """
    document_service = DocumentService(db)
    
    document = document_service.update_document(
        document_id=document_id,
        user=current_user,
        **document_update.dict(exclude_unset=True)
    )
    
    return DocumentResponse.from_orm(document)


@router.delete("/{document_id}", response_model=MessageResponse)
async def delete_document(
    document_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Delete document.
    
    Args:
        document_id: Document ID
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        MessageResponse: Deletion confirmation
    """
    document_service = DocumentService(db)
    document_service.delete_document(document_id, current_user)
    
    return MessageResponse(message="Document deleted successfully")


@router.get("/{document_id}/download", response_model=DocumentDownloadResponse)
async def get_download_url(
    document_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get document download URL.
    
    Args:
        document_id: Document ID
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        DocumentDownloadResponse: Download URL and expiration
    """
    document_service = DocumentService(db)
    download_url = document_service.get_document_download_url(document_id, current_user)
    
    return DocumentDownloadResponse(download_url=download_url)