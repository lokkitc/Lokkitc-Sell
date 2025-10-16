from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status
from datetime import datetime, timedelta

from app.core.security import (
    create_access_token,
    create_refresh_token,
    verify_token,
    get_password_hash,
    verify_password,
    generate_password_reset_token,
    verify_password_reset_token
)
from app.crud.user import crud_user
from app.schemas.user import UserCreate
from app.schemas.auth import LoginRequest, RegisterRequest
from app.models.user import User, UserStatus


class AuthService:
    async def register_user(
        self, 
        db: AsyncSession, 
        *, 
        user_data: RegisterRequest
    ) -> dict:
        """Register a new user"""
        # Check if email already exists
        if await crud_user.email_exists(db, email=user_data.email):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        
        # Check if username already exists
        if await crud_user.username_exists(db, username=user_data.username):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username already taken"
            )
        
        # Create user
        user_create = UserCreate(
            email=user_data.email,
            username=user_data.username,
            password=user_data.password,
            first_name=user_data.first_name,
            last_name=user_data.last_name,
        )
        
        user = await crud_user.create(db, obj_in=user_create)
        
        # TODO: Send verification email
        
        return {
            "message": "User registered successfully. Please check your email for verification.",
            "user_id": user.id
        }
    
    async def login_user(
        self, 
        db: AsyncSession, 
        *, 
        login_data: LoginRequest
    ) -> dict:
        """Login user and return tokens"""
        # Authenticate user
        user = await crud_user.authenticate(
            db, email=login_data.email, password=login_data.password
        )
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password"
            )
        
        if not await crud_user.is_active(user):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User account is deactivated"
            )
        
        # Update last login
        user.last_login = datetime.utcnow()
        await crud_user.update(db, db_obj=user, obj_in={})
        
        # Create tokens
        access_token = create_access_token(subject=user.id)
        refresh_token = create_refresh_token(subject=user.id)
        
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "user": {
                "id": user.id,
                "email": user.email,
                "username": user.username,
                "role": user.role,
                "is_verified": user.is_verified
            }
        }
    
    async def refresh_access_token(
        self, 
        db: AsyncSession, 
        *, 
        refresh_token: str
    ) -> dict:
        """Refresh access token using refresh token"""
        user_id = verify_token(refresh_token, token_type="refresh")
        
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token"
            )
        
        user = await crud_user.get(db, id=int(user_id))
        if not user or not await crud_user.is_active(user):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found or inactive"
            )
        
        # Create new access token
        access_token = create_access_token(subject=user.id)
        
        return {
            "access_token": access_token,
            "token_type": "bearer"
        }
    
    async def get_current_user(
        self, 
        db: AsyncSession, 
        *, 
        token: str
    ) -> User:
        """Get current user from token"""
        user_id = verify_token(token)
        
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials"
            )
        
        user = await crud_user.get(db, id=int(user_id))
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found"
            )
        
        if not await crud_user.is_active(user):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User account is deactivated"
            )
        
        return user
    
    async def change_password(
        self, 
        db: AsyncSession, 
        *, 
        user: User, 
        current_password: str, 
        new_password: str
    ) -> dict:
        """Change user password"""
        # Verify current password
        if not verify_password(current_password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Incorrect current password"
            )
        
        # Update password
        await crud_user.update_password(db, user=user, new_password=new_password)
        
        return {"message": "Password changed successfully"}
    
    async def request_password_reset(
        self, 
        db: AsyncSession, 
        *, 
        email: str
    ) -> dict:
        """Request password reset"""
        user = await crud_user.get_by_email(db, email=email)
        
        if not user:
            # Don't reveal if email exists or not
            return {"message": "If the email exists, a reset link has been sent"}
        
        # Generate reset token
        reset_token = generate_password_reset_token(email)
        
        # TODO: Send reset email with token
        
        return {"message": "If the email exists, a reset link has been sent"}
    
    async def reset_password(
        self, 
        db: AsyncSession, 
        *, 
        token: str, 
        new_password: str
    ) -> dict:
        """Reset password with token"""
        email = verify_password_reset_token(token)
        
        if not email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid or expired reset token"
            )
        
        user = await crud_user.get_by_email(db, email=email)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        # Update password
        await crud_user.update_password(db, user=user, new_password=new_password)
        
        return {"message": "Password reset successfully"}
    
    async def verify_user_email(
        self, 
        db: AsyncSession, 
        *, 
        user_id: int
    ) -> dict:
        """Verify user email"""
        user = await crud_user.get(db, id=user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        await crud_user.verify_user(db, user=user)
        
        return {"message": "Email verified successfully"}


# Create service instance
auth_service = AuthService()