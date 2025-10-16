from typing import Optional, List
from pydantic import BaseModel, Field
from datetime import datetime
from decimal import Decimal
from app.models.transaction import TransactionType, TransactionStatus


# Base Transaction Schema
class TransactionBase(BaseModel):
    amount: Decimal = Field(..., gt=0, decimal_places=2)
    currency: str = Field(default="KZT", max_length=3)
    transaction_type: TransactionType
    description: Optional[str] = None


# Transaction Create Schema
class TransactionCreate(TransactionBase):
    user_id: int
    order_id: Optional[int] = None
    payment_method: Optional[str] = None
    metadata: Optional[dict] = None


# Transaction Update Schema
class TransactionUpdate(BaseModel):
    status: Optional[TransactionStatus] = None
    external_transaction_id: Optional[str] = None
    description: Optional[str] = None
    metadata: Optional[dict] = None


# Transaction Response Schema
class Transaction(TransactionBase):
    id: int
    transaction_id: str
    status: TransactionStatus
    payment_method: Optional[str] = None
    external_transaction_id: Optional[str] = None
    metadata: Optional[dict] = None
    user_id: int
    order_id: Optional[int] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    processed_at: Optional[datetime] = None
    
    # Nested relationships
    user: Optional[dict] = None  # UserProfile
    order: Optional[dict] = None  # Order
    
    class Config:
        from_attributes = True


# Transaction List Item (Simplified)
class TransactionListItem(BaseModel):
    id: int
    transaction_id: str
    amount: Decimal
    currency: str
    transaction_type: TransactionType
    status: TransactionStatus
    user_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


# Transaction Search Schema
class TransactionSearch(BaseModel):
    transaction_type: Optional[TransactionType] = None
    status: Optional[TransactionStatus] = None
    user_id: Optional[int] = None
    order_id: Optional[int] = None
    payment_method: Optional[str] = None
    date_from: Optional[datetime] = None
    date_to: Optional[datetime] = None
    min_amount: Optional[Decimal] = None
    max_amount: Optional[Decimal] = None
    page: int = Field(default=1, ge=1)
    size: int = Field(default=20, ge=1, le=100)
    sort_by: str = Field(default="created_at")
    sort_order: str = Field(default="desc")


# Transaction List Response
class TransactionList(BaseModel):
    transactions: List[TransactionListItem]
    total: int
    page: int
    size: int
    pages: int
    filters: dict


# Transaction Statistics
class TransactionStats(BaseModel):
    total_transactions: int
    pending_transactions: int
    completed_transactions: int
    failed_transactions: int
    total_volume: Decimal
    avg_transaction_amount: Optional[Decimal] = None


# Payment Intent Schema
class PaymentIntent(BaseModel):
    amount: Decimal
    currency: str = "KZT"
    order_id: int
    payment_method: str
    return_url: Optional[str] = None
    cancel_url: Optional[str] = None


# Payment Intent Response
class PaymentIntentResponse(BaseModel):
    payment_intent_id: str
    client_secret: Optional[str] = None
    payment_url: Optional[str] = None
    status: str