from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from decimal import Decimal

from app.api.deps import get_db, get_current_user, get_current_admin
from app.crud.user import crud_user
from app.crud.transaction import crud_transaction
from app.schemas.user import User, UserUpdate, UserProfile
from app.schemas.transaction import TransactionCreate
from app.models.user import User as UserModel
from app.models.transaction import TransactionType, TransactionStatus

router = APIRouter()


@router.get("/me", response_model=User)
async def get_current_user_profile(
    current_user: UserModel = Depends(get_current_user)
):
    """Get current user profile"""
    return current_user


@router.put("/me", response_model=User)
async def update_current_user(
    user_update: UserUpdate,
    current_user: UserModel = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update current user profile"""
    updated_user = await crud_user.update(
        db, 
        db_obj=current_user, 
        obj_in=user_update
    )
    return updated_user


@router.get("/me/balance")
async def get_current_user_balance(
    current_user: UserModel = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get current user balance"""
    balance = await crud_user.get_balance(db, user_id=current_user.id)
    return {
        "user_id": current_user.id,
        "balance": balance,
        "currency": "KZT"
    }


@router.post("/me/balance/add")
async def add_balance(
    amount: Decimal,
    current_user: UserModel = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Add funds to user balance"""
    if amount <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Amount must be positive"
        )
    
    # Update user balance
    updated_user = await crud_user.add_balance(db, user_id=current_user.id, amount=amount)
    
    # Create transaction record
    transaction_data = {
        "amount": amount,
        "currency": "KZT",
        "transaction_type": TransactionType.PAYMENT,
        "status": TransactionStatus.COMPLETED,
        "description": f"Balance top-up: ${amount}",
        "user_id": current_user.id
    }
    
    transaction = await crud_transaction.create(
        db, 
        obj_in=TransactionCreate(**transaction_data)
    )
    
    return {
        "message": "Balance added successfully",
        "new_balance": updated_user.balance,
        "transaction_id": transaction.transaction_id
    }


@router.post("/me/balance/deduct")
async def deduct_balance(
    amount: Decimal,
    current_user: UserModel = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Deduct funds from user balance"""
    if amount <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Amount must be positive"
        )
    
    try:
        # Update user balance
        updated_user = await crud_user.deduct_balance(db, user_id=current_user.id, amount=amount)
        
        # Create transaction record
        transaction_data = {
            "amount": amount,
            "currency": "KZT",
            "transaction_type": TransactionType.WITHDRAWAL,
            "status": TransactionStatus.COMPLETED,
            "description": f"Balance deduction: ${amount}",
            "user_id": current_user.id
        }
        
        transaction = await crud_transaction.create(
            db, 
            obj_in=TransactionCreate(**transaction_data)
        )
        
        return {
            "message": "Balance deducted successfully",
            "new_balance": updated_user.balance,
            "transaction_id": transaction.transaction_id
        }
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/{user_id}", response_model=UserProfile)
async def get_user_by_id(
    user_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get user public profile by ID"""
    user = await crud_user.get(db, id=user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return user


@router.get("/", response_model=List[UserProfile])
async def get_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    _: UserModel = Depends(get_current_admin)
):
    """Get all users (admin only)"""
    users = await crud_user.get_multi(db, skip=skip, limit=limit)
    return users


@router.get("/search/", response_model=List[UserProfile])
async def search_users(
    q: str = Query(..., min_length=2),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    """Search users by username, email, or name"""
    users = await crud_user.search_users(db, query=q, skip=skip, limit=limit)
    return users