"""
Authentication API endpoints.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..core.database import get_db
from ..services.auth_service import AuthService, TokenService, get_current_active_user
from ..schemas.auth import (
    UserLogin, 
    UserRegister, 
    TokenResponse, 
    RefreshTokenRequest, 
    AccessTokenResponse,
    ChangePasswordRequest,
    UpdateProfileRequest,
    UserResponse,
    MessageResponse
)
from ..models.user import User

router = APIRouter()


@router.post("/login", response_model=TokenResponse)
async def login(
    user_credentials: UserLogin,
    db: Session = Depends(get_db)
):
    """
    User login endpoint.
    
    Args:
        user_credentials: Login credentials
        db: Database session
        
    Returns:
        TokenResponse: Access and refresh tokens with user info
    """
    auth_service = AuthService(db)
    
    # Authenticate user
    user = auth_service.authenticate_user(
        email=user_credentials.email,
        password=user_credentials.password
    )
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Account is inactive"
        )
    
    # Create tokens
    tokens = TokenService.create_tokens(user)
    
    return TokenResponse(
        **tokens,
        user=UserResponse.from_orm(user)
    )


@router.post("/register", response_model=TokenResponse)
async def register(
    user_data: UserRegister,
    db: Session = Depends(get_db)
):
    """
    User registration endpoint.
    
    Args:
        user_data: Registration data
        db: Database session
        
    Returns:
        TokenResponse: Access and refresh tokens with user info
    """
    auth_service = AuthService(db)
    
    # Create new user
    user = auth_service.create_user(
        email=user_data.email,
        password=user_data.password,
        full_name=user_data.full_name
    )
    
    # Create tokens
    tokens = TokenService.create_tokens(user)
    
    return TokenResponse(
        **tokens,
        user=UserResponse.from_orm(user)
    )


@router.post("/refresh", response_model=AccessTokenResponse)
async def refresh_token(
    token_data: RefreshTokenRequest,
    db: Session = Depends(get_db)
):
    """
    Refresh access token endpoint.
    
    Args:
        token_data: Refresh token data
        db: Database session
        
    Returns:
        AccessTokenResponse: New access token
    """
    return TokenService.refresh_access_token(token_data.refresh_token, db)


@router.post("/logout", response_model=MessageResponse)
async def logout(current_user: User = Depends(get_current_active_user)):
    """
    User logout endpoint.
    
    Note: In a stateless JWT implementation, logout is handled client-side
    by removing the token. This endpoint exists for consistency and future
    token blacklisting implementation.
    
    Args:
        current_user: Current authenticated user
        
    Returns:
        MessageResponse: Logout confirmation
    """
    return MessageResponse(message="Successfully logged out")


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user: User = Depends(get_current_active_user)):
    """
    Get current user information.
    
    Args:
        current_user: Current authenticated user
        
    Returns:
        UserResponse: Current user information
    """
    return UserResponse.from_orm(current_user)


@router.put("/me", response_model=UserResponse)
async def update_profile(
    profile_data: UpdateProfileRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Update user profile.
    
    Args:
        profile_data: Profile update data
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        UserResponse: Updated user information
    """
    auth_service = AuthService(db)
    
    # Update profile
    updated_user = auth_service.update_user_profile(
        user_id=str(current_user.id),
        **profile_data.dict(exclude_unset=True)
    )
    
    return UserResponse.from_orm(updated_user)


@router.post("/change-password", response_model=MessageResponse)
async def change_password(
    password_data: ChangePasswordRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Change user password.
    
    Args:
        password_data: Password change data
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        MessageResponse: Password change confirmation
    """
    auth_service = AuthService(db)
    
    # Change password
    auth_service.change_password(
        user_id=str(current_user.id),
        current_password=password_data.current_password,
        new_password=password_data.new_password
    )
    
    return MessageResponse(message="Password changed successfully")


@router.delete("/deactivate", response_model=MessageResponse)
async def deactivate_account(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Deactivate user account.
    
    Args:
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        MessageResponse: Deactivation confirmation
    """
    auth_service = AuthService(db)
    
    # Deactivate account
    auth_service.deactivate_user(str(current_user.id))
    
    return MessageResponse(message="Account deactivated successfully")