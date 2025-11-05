"""
Pydantic schemas for analysis endpoints.
"""

from pydantic import BaseModel
from typing import Optional, Dict, Any, List
from datetime import datetime


class AnalysisRequest(BaseModel):
    """Analysis request schema."""
    document_id: str
    analysis_type: str  # summary, questions, videos, insights


class AnalysisResponse(BaseModel):
    """Analysis response schema."""
    id: str
    analysis_type: str
    status: str
    content: Optional[Dict[str, Any]]
    metadata: Optional[Dict[str, Any]]
    title: Optional[str]
    description: Optional[str]
    processing_time_seconds: Optional[int]
    error_message: Optional[str]
    confidence_score: Optional[int]
    word_count: Optional[int]
    created_at: datetime
    updated_at: datetime
    completed_at: Optional[datetime]
    is_favorite: bool
    is_public: bool
    document_id: str
    is_completed: bool
    is_failed: bool
    
    class Config:
        from_attributes = True


class AnalysisList(BaseModel):
    """Analysis list response schema."""
    analyses: List[AnalysisResponse]
    total: int


class SummaryResponse(BaseModel):
    """Document summary response schema."""
    summary: str
    key_points: List[str]
    word_count: int
    estimated_reading_time: int


class QuestionsResponse(BaseModel):
    """Study questions response schema."""
    questions: List[str]
    total_questions: int
    difficulty_levels: List[str]
    question_types: List[str]


class VideosResponse(BaseModel):
    """Video suggestions response schema."""
    videos: List[Dict[str, str]]
    total_suggestions: int
    platforms: List[str]
    categories: List[str]


class InsightsResponse(BaseModel):
    """Document insights response schema."""
    insights: str
    themes: List[str]
    applications: List[str]
    complexity_level: str


class MessageResponse(BaseModel):
    """Generic message response schema."""
    message: str