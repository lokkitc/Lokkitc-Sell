from typing import Optional, List
from pydantic import BaseModel, Field
from datetime import datetime
from decimal import Decimal
from app.models.order import OrderStatus


# Base Order Schema
class OrderBase(BaseModel):
    quantity: int = Field(default=1, ge=1)
    notes: Optional[str] = None


# Order Create Schema
class OrderCreate(OrderBase):
    product_id: int


# Order Update Schema
class OrderUpdate(BaseModel):
    status: Optional[OrderStatus] = None
    delivery_info: Optional[str] = None
    notes: Optional[str] = None


# Order Response Schema
class Order(OrderBase):
    id: int
    order_number: str
    unit_price: Decimal
    total_amount: Decimal
    currency: str
    status: OrderStatus
    delivery_info: Optional[str] = None
    buyer_id: int
    seller_id: int
    product_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    # Nested relationships
    buyer: Optional[dict] = None  # UserProfile
    seller: Optional[dict] = None  # UserProfile
    product: Optional[dict] = None  # Product
    
    class Config:
        from_attributes = True


# Order List Item (Simplified)
class OrderListItem(BaseModel):
    id: int
    order_number: str
    total_amount: Decimal
    currency: str
    status: OrderStatus
    buyer_id: int
    seller_id: int
    product_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


# Order Search Schema
class OrderSearch(BaseModel):
    status: Optional[OrderStatus] = None
    buyer_id: Optional[int] = None
    seller_id: Optional[int] = None
    product_id: Optional[int] = None
    date_from: Optional[datetime] = None
    date_to: Optional[datetime] = None
    page: int = Field(default=1, ge=1)
    size: int = Field(default=20, ge=1, le=100)
    sort_by: str = Field(default="created_at")
    sort_order: str = Field(default="desc")


# Order List Response
class OrderList(BaseModel):
    orders: List[OrderListItem]
    total: int
    page: int
    size: int
    pages: int
    filters: dict


# Order Statistics
class OrderStats(BaseModel):
    total_orders: int
    pending_orders: int
    completed_orders: int
    cancelled_orders: int
    total_revenue: Decimal
    avg_order_value: Optional[Decimal] = None


# Order Status Update
class OrderStatusUpdate(BaseModel):
    status: OrderStatus
    delivery_info: Optional[str] = None
    notes: Optional[str] = None