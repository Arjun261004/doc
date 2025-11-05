"""
AI analysis API endpoints.
"""

from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List

from ..core.database import get_db
from ..services.auth_service import get_current_active_user
from ..services.ai_service import AIAnalysisService
from ..services.document_service import DocumentService
from ..schemas.analysis import (
    AnalysisRequest,
    AnalysisResponse,
    AnalysisList,
    SummaryResponse,
    QuestionsResponse,
    VideosResponse,
    InsightsResponse,
    MessageResponse
)
from ..models.user import User
from ..models.analysis import AnalysisType

router = APIRouter()


@router.post("/create", response_model=AnalysisResponse)
async def create_analysis(
    analysis_request: AnalysisRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Create new analysis for document.
    
    Args:
        analysis_request: Analysis request data
        background_tasks: Background task handler
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        AnalysisResponse: Created analysis information
    """
    # Validate analysis type
    valid_types = [AnalysisType.SUMMARY, AnalysisType.QUESTIONS, AnalysisType.VIDEOS, AnalysisType.INSIGHTS]
    if analysis_request.analysis_type not in valid_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid analysis type. Must be one of: {', '.join(valid_types)}"
        )
    
    # Get document and verify ownership
    document_service = DocumentService(db)
    document = document_service.get_document_by_id(analysis_request.document_id, current_user)
    
    # Create analysis service
    ai_service = AIAnalysisService(db)
    
    # Create analysis (this will run in background for large documents)
    analysis = await ai_service.create_analysis(
        document=document,
        analysis_type=analysis_request.analysis_type,
        user=current_user
    )
    
    return AnalysisResponse.from_orm(analysis)


@router.post("/summarize", response_model=AnalysisResponse)
async def summarize_document(
    analysis_request: AnalysisRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Generate document summary.
    
    Args:
        analysis_request: Analysis request with document_id
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        AnalysisResponse: Summary analysis
    """
    # Get document and verify ownership
    document_service = DocumentService(db)
    document = document_service.get_document_by_id(analysis_request.document_id, current_user)
    
    # Create analysis service
    ai_service = AIAnalysisService(db)
    
    # Generate summary
    analysis = await ai_service.create_analysis(
        document=document,
        analysis_type=AnalysisType.SUMMARY,
        user=current_user
    )
    
    return AnalysisResponse.from_orm(analysis)


@router.post("/questions", response_model=AnalysisResponse)
async def generate_questions(
    analysis_request: AnalysisRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Generate study questions for document.
    
    Args:
        analysis_request: Analysis request with document_id
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        AnalysisResponse: Questions analysis
    """
    # Get document and verify ownership
    document_service = DocumentService(db)
    document = document_service.get_document_by_id(analysis_request.document_id, current_user)
    
    # Create analysis service
    ai_service = AIAnalysisService(db)
    
    # Generate questions
    analysis = await ai_service.create_analysis(
        document=document,
        analysis_type=AnalysisType.QUESTIONS,
        user=current_user
    )
    
    return AnalysisResponse.from_orm(analysis)


@router.post("/videos", response_model=AnalysisResponse)
async def suggest_videos(
    analysis_request: AnalysisRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Suggest related videos for document.
    
    Args:
        analysis_request: Analysis request with document_id
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        AnalysisResponse: Video suggestions analysis
    """
    # Get document and verify ownership
    document_service = DocumentService(db)
    document = document_service.get_document_by_id(analysis_request.document_id, current_user)
    
    # Create analysis service
    ai_service = AIAnalysisService(db)
    
    # Generate video suggestions
    analysis = await ai_service.create_analysis(
        document=document,
        analysis_type=AnalysisType.VIDEOS,
        user=current_user
    )
    
    return AnalysisResponse.from_orm(analysis)


@router.post("/insights", response_model=AnalysisResponse)
async def generate_insights(
    analysis_request: AnalysisRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Generate insights for document.
    
    Args:
        analysis_request: Analysis request with document_id
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        AnalysisResponse: Insights analysis
    """
    # Get document and verify ownership
    document_service = DocumentService(db)
    document = document_service.get_document_by_id(analysis_request.document_id, current_user)
    
    # Create analysis service
    ai_service = AIAnalysisService(db)
    
    # Generate insights
    analysis = await ai_service.create_analysis(
        document=document,
        analysis_type=AnalysisType.INSIGHTS,
        user=current_user
    )
    
    return AnalysisResponse.from_orm(analysis)


@router.get("/document/{document_id}", response_model=AnalysisList)
async def get_document_analyses(
    document_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get all analyses for a document.
    
    Args:
        document_id: Document ID
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        AnalysisList: List of document analyses
    """
    # Get document and verify ownership
    document_service = DocumentService(db)
    document = document_service.get_document_by_id(document_id, current_user)
    
    # Get analyses
    ai_service = AIAnalysisService(db)
    analyses = ai_service.get_document_analyses(document)
    
    return AnalysisList(
        analyses=[AnalysisResponse.from_orm(analysis) for analysis in analyses],
        total=len(analyses)
    )


@router.get("/{analysis_id}", response_model=AnalysisResponse)
async def get_analysis(
    analysis_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get analysis by ID.
    
    Args:
        analysis_id: Analysis ID
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        AnalysisResponse: Analysis information
    """
    ai_service = AIAnalysisService(db)
    analysis = ai_service.get_analysis_by_id(analysis_id, current_user)
    
    return AnalysisResponse.from_orm(analysis)


@router.delete("/{analysis_id}", response_model=MessageResponse)
async def delete_analysis(
    analysis_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Delete analysis.
    
    Args:
        analysis_id: Analysis ID
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        MessageResponse: Deletion confirmation
    """
    ai_service = AIAnalysisService(db)
    analysis = ai_service.get_analysis_by_id(analysis_id, current_user)
    
    # Delete analysis
    db.delete(analysis)
    db.commit()
    
    return MessageResponse(message="Analysis deleted successfully")


@router.get("/types/available")
async def get_available_analysis_types():
    """
    Get available analysis types.
    
    Returns:
        dict: Available analysis types and descriptions
    """
    return {
        "types": [
            {
                "type": AnalysisType.SUMMARY,
                "name": "Document Summary",
                "description": "Generate a concise summary of the document content"
            },
            {
                "type": AnalysisType.QUESTIONS,
                "name": "Study Questions",
                "description": "Generate study questions to test understanding"
            },
            {
                "type": AnalysisType.VIDEOS,
                "name": "Video Suggestions",
                "description": "Suggest related educational videos"
            },
            {
                "type": AnalysisType.INSIGHTS,
                "name": "Key Insights",
                "description": "Extract key insights and actionable takeaways"
            }
        ]
    }