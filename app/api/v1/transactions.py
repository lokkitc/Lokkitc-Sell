from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, get_current_user
from app.crud.transaction import crud_transaction
from app.schemas.transaction import (
    Transaction, TransactionListItem, TransactionList, TransactionSearch,
    PaymentIntent, PaymentIntentResponse
)
from app.services.payment_service import payment_service
from app.models.user import User
from app.utils.helpers import calculate_pagination

router = APIRouter()


@router.post("/payment-intent", response_model=PaymentIntentResponse)
async def create_payment_intent(
    payment_data: PaymentIntent,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create payment intent for order"""
    return await payment_service.create_payment_intent(
        db,
        payment_data=payment_data,
        user_id=current_user.id
    )


@router.post("/confirm-payment/{payment_intent_id}")
async def confirm_payment(
    payment_intent_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Confirm payment"""
    return await payment_service.confirm_payment(
        db,
        payment_intent_id=payment_intent_id
    )


@router.get("/{transaction_id}", response_model=Transaction)
async def get_transaction(
    transaction_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get transaction by ID"""
    transaction = await crud_transaction.get_by_transaction_id(
        db, 
        transaction_id=transaction_id
    )
    
    if not transaction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transaction not found"
        )
    
    # Check if user owns this transaction or is admin
    if transaction.user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this transaction"
        )
    
    return transaction


@router.get("/my/", response_model=List[TransactionListItem])
async def get_my_transactions(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get current user's transactions"""
    transactions = await crud_transaction.get_by_user(
        db, 
        user_id=current_user.id, 
        skip=skip, 
        limit=limit
    )
    return transactions


@router.post("/search", response_model=TransactionList)
async def search_transactions(
    search_params: TransactionSearch,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Search transactions with filters"""
    # Non-admin users can only search their own transactions
    if current_user.role != "admin":
        search_params.user_id = current_user.id
    
    transactions, total = await crud_transaction.search_transactions(
        db, 
        search_params=search_params
    )
    
    pagination = calculate_pagination(
        total=total,
        page=search_params.page,
        size=search_params.size
    )
    
    return {
        "transactions": transactions,
        "total": total,
        "page": search_params.page,
        "size": search_params.size,
        "pages": pagination["pages"],
        "filters": search_params.dict(exclude_unset=True)
    }


@router.get("/balance/")
async def get_balance(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get user balance"""
    return await payment_service.get_user_balance(
        db,
        user_id=current_user.id
    )
