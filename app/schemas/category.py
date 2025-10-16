from typing import Optional, List
from pydantic import BaseModel, Field
from datetime import datetime


# Base Category Schema
class CategoryBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None
    icon_url: Optional[str] = None
    parent_id: Optional[int] = None
    sort_order: int = Field(default=0)


# Category Create Schema
class CategoryCreate(CategoryBase):
    slug: str = Field(..., min_length=1, max_length=100)


# Category Update Schema
class CategoryUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = None
    icon_url: Optional[str] = None
    parent_id: Optional[int] = None
    is_active: Optional[bool] = None
    sort_order: Optional[int] = None


# Category Response Schema
class Category(CategoryBase):
    id: int
    slug: str
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    # Nested relationships
    parent: Optional['Category'] = None
    children: Optional[List['Category']] = None
    
    class Config:
        from_attributes = True


# Update forward references
Category.model_rebuild()


# Category Tree Item
class CategoryTreeItem(BaseModel):
    id: int
    name: str
    slug: str
    icon_url: Optional[str] = None
    children: List['CategoryTreeItem'] = []
    product_count: int = 0
    
    class Config:
        from_attributes = True


# Update forward references
CategoryTreeItem.model_rebuild()


# Category List Response
class CategoryList(BaseModel):
    categories: List[Category]
    total: int


# Category Tree Response
class CategoryTree(BaseModel):
    categories: List[CategoryTreeItem]


# Category Statistics
class CategoryStats(BaseModel):
    total_categories: int
    active_categories: int
    categories_with_products: int