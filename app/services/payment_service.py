from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from decimal import Decimal
import uuid
from fastapi import HTTPException, status

from app.crud.user import crud_user
from app.crud.transaction import crud_transaction
from app.models.transaction import TransactionType, TransactionStatus
from app.core.exceptions import InsufficientFundsException


class PaymentService:
    """Payment service for handling transactions and payments"""
    
    async def process_payment(
        self, 
        db: AsyncSession, 
        *, 
        user_id: int, 
        amount: Decimal,
        payment_method: str = "stripe",
        payment_details: Optional[dict] = None
    ) -> dict:
        """Process payment for user"""
        # In a real implementation, this would integrate with a payment gateway
        # For now, we'll simulate a successful payment
        
        # Create payment transaction
        payment_data = {
            "amount": amount,
            "currency": "KZT",
            "transaction_type": TransactionType.PAYMENT,
            "description": f"Payment for ${amount}",
            "user_id": user_id,
            "payment_method": payment_method,
            "metadata": payment_details or {}
        }
        
        from app.schemas.transaction import TransactionCreate
        payment = await crud_transaction.create(
            db, obj_in=TransactionCreate(**payment_data)
        )
        
        # Update user balance
        updated_user = await crud_user.add_balance(db, user_id=user_id, amount=amount)
        
        return {
            "payment_id": f"pay_mock_{uuid.uuid4().hex[:8]}",
            "transaction_id": payment.transaction_id,
            "amount": amount,
            "status": "succeeded",
            "new_balance": updated_user.balance
        }
    
    async def process_refund(
        self, 
        db: AsyncSession, 
        *, 
        transaction_id: str,
        amount: Optional[Decimal] = None
    ) -> dict:
        """Process refund for a transaction"""
        # Get original transaction
        transaction = await crud_transaction.get_by_transaction_id(
            db, transaction_id=transaction_id
        )
        
        if not transaction:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Transaction not found"
            )
        
        # Use transaction amount if not specified
        refund_amount = amount or transaction.amount
        
        # Create refund transaction
        refund_data = {
            "amount": refund_amount,
            "currency": transaction.currency,
            "transaction_type": TransactionType.REFUND,
            "description": f"Refund for transaction {transaction_id}",
            "user_id": transaction.user_id,
            "external_transaction_id": transaction_id
        }
        
        from app.schemas.transaction import TransactionCreate
        refund = await crud_transaction.create(
            db, obj_in=TransactionCreate(**refund_data)
        )
        
        # Update user balance
        updated_user = await crud_user.add_balance(
            db, user_id=transaction.user_id, amount=refund_amount
        )
        
        return {
            "refund_id": f"re_mock_{uuid.uuid4().hex[:8]}",
            "status": "succeeded",
            "new_balance": updated_user.balance
        }
    
    async def get_user_balance(
        self, 
        db: AsyncSession, 
        *, 
        user_id: int
    ) -> dict:
        """Get user balance"""
        balance = await crud_user.get_balance(db, user_id=user_id)
        
        return {
            "user_id": user_id,
            "balance": balance,
            "currency": "KZT"
        }
    
    async def create_withdrawal(
        self, 
        db: AsyncSession, 
        *, 
        user_id: int, 
        amount: Decimal,
        payment_method: str,
        payment_details: dict
    ) -> dict:
        """Create withdrawal request"""
        # Check user balance
        current_balance = await crud_user.get_balance(db, user_id=user_id)
        
        if current_balance < amount:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Insufficient balance"
            )
        
        # Deduct balance
        updated_user = await crud_user.deduct_balance(db, user_id=user_id, amount=amount)
        
        # Create withdrawal transaction
        withdrawal_data = {
            "amount": amount,
            "currency": "KZT",
            "transaction_type": TransactionType.WITHDRAWAL,
            "description": f"Withdrawal to {payment_method}",
            "user_id": user_id,
            "payment_method": payment_method,
            "metadata": payment_details
        }
        
        from app.schemas.transaction import TransactionCreate
        withdrawal = await crud_transaction.create(
            db, obj_in=TransactionCreate(**withdrawal_data)
        )
        
        # In a real implementation, this would trigger the withdrawal process
        # For now, we'll mark it as pending
        
        return {
            "message": "Withdrawal request created",
            "transaction_id": withdrawal.transaction_id,
            "amount": amount,
            "status": "pending",
            "new_balance": updated_user.balance
        }


# Create service instance
payment_service = PaymentService()