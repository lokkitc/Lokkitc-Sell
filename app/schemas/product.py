from typing import Optional, List
from pydantic import BaseModel, Field, validator, model_validator
from datetime import datetime
from decimal import Decimal
from app.models.product import ProductStatus, ProductType


# Base Product Schema
class ProductBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    price: Decimal = Field(..., gt=0, decimal_places=2)
    currency: str = Field(default="KZT", max_length=3)
    product_type: ProductType
    game_title: str = Field(..., min_length=1, max_length=255)
    server_region: Optional[str] = Field(None, max_length=100)
    quantity: int = Field(default=1, ge=1)
    seller_id: int
    category_id: int


# Product Create Schema
class ProductCreate(ProductBase):
    image_urls: Optional[List[str]] = None
    
    @validator('image_urls')
    def validate_image_urls(cls, v):
        if v and len(v) > 10:
            raise ValueError('Maximum 10 images allowed')
        return v


# Product Update Schema
class ProductUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    price: Optional[Decimal] = Field(None, gt=0, decimal_places=2)
    currency: Optional[str] = Field(None, max_length=3)
    server_region: Optional[str] = Field(None, max_length=100)
    quantity: Optional[int] = Field(None, ge=1)
    status: Optional[ProductStatus] = None
    is_featured: Optional[bool] = None
    image_urls: Optional[List[str]] = None
    category_id: Optional[int] = None


# Product Response Schema
class Product(ProductBase):
    id: int
    status: ProductStatus
    is_featured: bool
    image_urls: Optional[List[str]] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    # Nested relationships
    seller: Optional[dict] = None  # UserProfile
    category: Optional[dict] = None  # Category
    
    class Config:
        from_attributes = True
    
    @model_validator(mode='before')
    @classmethod
    def convert_image_urls(cls, data):
        # Handle both model instances and dictionaries
        if hasattr(data, 'image_urls_list'):
            # For model instances, use the property
            data.image_urls = data.image_urls_list
        elif isinstance(data, dict) and 'image_urls' in data:
            # For dictionaries, handle JSON parsing
            if isinstance(data['image_urls'], str):
                try:
                    import json
                    data['image_urls'] = json.loads(data['image_urls'])
                except (json.JSONDecodeError, TypeError):
                    data['image_urls'] = []
            elif data['image_urls'] is None:
                data['image_urls'] = []
        return data
    
    @model_validator(mode='before')
    @classmethod
    def ensure_dict_fields(cls, data):
        # Ensure seller and category are dictionaries or None
        if isinstance(data, dict):
            if 'seller' in data and data['seller'] is not None and not isinstance(data['seller'], dict):
                data['seller'] = None
            if 'category' in data and data['category'] is not None and not isinstance(data['category'], dict):
                data['category'] = None
        return data


# Product List Item (Simplified)
class ProductListItem(BaseModel):
    id: int
    title: str
    price: Decimal
    currency: str
    product_type: ProductType
    game_title: str
    status: ProductStatus
    is_featured: bool
    image_urls: Optional[List[str]] = None
    seller_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True
    
    @model_validator(mode='before')
    @classmethod
    def convert_image_urls(cls, data):
        # Handle both model instances and dictionaries
        if hasattr(data, 'image_urls_list'):
            # For model instances, use the property
            data.image_urls = data.image_urls_list
        elif isinstance(data, dict) and 'image_urls' in data:
            # For dictionaries, handle JSON parsing
            if isinstance(data['image_urls'], str):
                try:
                    import json
                    data['image_urls'] = json.loads(data['image_urls'])
                except (json.JSONDecodeError, TypeError):
                    data['image_urls'] = []
            elif data['image_urls'] is None:
                data['image_urls'] = []
        return data
    
    @model_validator(mode='before')
    @classmethod
    def ensure_dict_fields(cls, data):
        # Ensure seller is a dictionary or None
        if isinstance(data, dict):
            if 'seller' in data and data['seller'] is not None and not isinstance(data['seller'], dict):
                data['seller'] = None
        return data


# Product Search Schema
class ProductSearch(BaseModel):
    query: Optional[str] = None
    category_id: Optional[int] = None
    product_type: Optional[ProductType] = None
    game_title: Optional[str] = None
    min_price: Optional[Decimal] = None
    max_price: Optional[Decimal] = None
    seller_id: Optional[int] = None
    status: Optional[ProductStatus] = ProductStatus.ACTIVE
    is_featured: Optional[bool] = None
    page: int = Field(default=1, ge=1)
    size: int = Field(default=20, ge=1, le=100)
    sort_by: str = Field(default="created_at")
    sort_order: str = Field(default="desc")


# Product List Response
class ProductList(BaseModel):
    products: List[ProductListItem]
    total: int
    page: int
    size: int
    pages: int
    filters: dict


# Product Statistics
class ProductStats(BaseModel):
    total_products: int
    active_products: int
    sold_products: int
    featured_products: int
    avg_price: Optional[Decimal] = None