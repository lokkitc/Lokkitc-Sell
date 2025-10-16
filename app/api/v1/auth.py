from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, get_current_user
from app.schemas.auth import (
    LoginRequest, LoginResponse, RegisterRequest, RegisterResponse,
    RefreshTokenRequest, RefreshTokenResponse, LogoutResponse
)
from app.schemas.user import PasswordChange, PasswordResetRequest, PasswordReset
from app.services.auth_service import auth_service
from app.models.user import User

router = APIRouter()


@router.post("/register", response_model=RegisterResponse, status_code=status.HTTP_201_CREATED)
async def register(
    user_data: RegisterRequest,
    db: AsyncSession = Depends(get_db)
):
    """Регистрация нового пользователя"""
    return await auth_service.register_user(db, user_data=user_data)


@router.post("/login", response_model=LoginResponse)
async def login(
    login_data: LoginRequest,
    db: AsyncSession = Depends(get_db)
):
    """Вход пользователя и получение токена доступа"""
    return await auth_service.login_user(db, login_data=login_data)


@router.post("/refresh", response_model=RefreshTokenResponse)
async def refresh_token(
    refresh_data: RefreshTokenRequest,
    db: AsyncSession = Depends(get_db)
):
    """Обновление токена доступа"""
    return await auth_service.refresh_access_token(
        db, 
        refresh_token=refresh_data.refresh_token
    )


@router.post("/logout", response_model=LogoutResponse)
async def logout(
    current_user: User = Depends(get_current_user)
):
    """Выход пользователя (клиент должен удалить токены)"""
    return {"message": "Успешный выход"}


@router.post("/change-password")
async def change_password(
    password_data: PasswordChange,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Изменение пароля пользователя"""
    return await auth_service.change_password(
        db,
        user=current_user,
        current_password=password_data.current_password,
        new_password=password_data.new_password
    )


@router.post("/forgot-password")
async def forgot_password(
    reset_data: PasswordResetRequest,
    db: AsyncSession = Depends(get_db)
):
    """Запрос сброса пароля"""
    return await auth_service.request_password_reset(
        db,
        email=reset_data.email
    )


@router.post("/reset-password")
async def reset_password(
    reset_data: PasswordReset,
    db: AsyncSession = Depends(get_db)
):
    """Сброс пароля с помощью токена"""
    return await auth_service.reset_password(
        db,
        token=reset_data.token,
        new_password=reset_data.new_password
    )


@router.get("/me")
async def get_current_user_info(
    current_user: User = Depends(get_current_user)
):
    """Получение информации о текущем пользователе"""
    return {
        "id": current_user.id,
        "email": current_user.email,
        "username": current_user.username,
        "first_name": current_user.first_name,
        "last_name": current_user.last_name,
        "role": current_user.role,
        "is_verified": current_user.is_verified,
        "is_active": current_user.is_active,
        "avatar_url": current_user.avatar_url,
        "created_at": current_user.created_at
    }
