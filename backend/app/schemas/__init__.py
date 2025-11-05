# Pydantic schemas for request/response models

from .auth import (
    UserLogin,
    UserRegister,
    UserResponse,
    TokenResponse,
    RefreshTokenRequest,
    AccessTokenResponse,
    ChangePasswordRequest,
    UpdateProfileRequest,
    MessageResponse
)

from .document import (
    DocumentUpload,
    DocumentResponse,
    DocumentUpdate,
    DocumentList,
    DocumentStats,
    DocumentDownloadResponse
)

from .analysis import (
    AnalysisRequest,
    AnalysisResponse,
    AnalysisList,
    SummaryResponse,
    QuestionsResponse,
    VideosResponse,
    InsightsResponse
)

__all__ = [
    # Auth schemas
    "UserLogin",
    "UserRegister", 
    "UserResponse",
    "TokenResponse",
    "RefreshTokenRequest",
    "AccessTokenResponse",
    "ChangePasswordRequest",
    "UpdateProfileRequest",
    
    # Document schemas
    "DocumentUpload",
    "DocumentResponse",
    "DocumentUpdate", 
    "DocumentList",
    "DocumentStats",
    "DocumentDownloadResponse",
    
    # Analysis schemas
    "AnalysisRequest",
    "AnalysisResponse",
    "AnalysisList",
    "SummaryResponse",
    "QuestionsResponse", 
    "VideosResponse",
    "InsightsResponse",
    
    # Common
    "MessageResponse"
]