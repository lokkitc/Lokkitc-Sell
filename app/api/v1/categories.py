from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, get_current_admin
from app.crud.category import crud_category
from app.schemas.category import (
    Category, CategoryCreate, CategoryUpdate, 
    CategoryList, CategoryTree
)

router = APIRouter()


@router.post("/", response_model=Category, status_code=status.HTTP_201_CREATED)
async def create_category(
    category_data: CategoryCreate,
    db: AsyncSession = Depends(get_db),
    _=Depends(get_current_admin)
):
    """Create new category (admin only)"""
    category = await crud_category.create(db, obj_in=category_data)
    return category


@router.get("/{category_id}", response_model=Category)
async def get_category(
    category_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get category by ID"""
    category = await crud_category.get(db, id=category_id)
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )
    return category


@router.put("/{category_id}", response_model=Category)
async def update_category(
    category_id: int,
    category_update: CategoryUpdate,
    db: AsyncSession = Depends(get_db),
    _=Depends(get_current_admin)
):
    """Update category (admin only)"""
    category = await crud_category.get(db, id=category_id)
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )
    
    updated_category = await crud_category.update(
        db, 
        db_obj=category, 
        obj_in=category_update
    )
    return updated_category


@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_category(
    category_id: int,
    db: AsyncSession = Depends(get_db),
    _=Depends(get_current_admin)
):
    """Delete category (admin only)"""
    category = await crud_category.get(db, id=category_id)
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )
    
    await crud_category.remove(db, id=category_id)


@router.get("/", response_model=CategoryList)
async def get_categories(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    active_only: bool = Query(True),
    db: AsyncSession = Depends(get_db)
):
    """Get all categories"""
    if active_only:
        categories = await crud_category.get_active_categories(
            db, 
            skip=skip, 
            limit=limit
        )
    else:
        categories = await crud_category.get_multi(
            db, 
            skip=skip, 
            limit=limit
        )
    
    total = await crud_category.count(db)
    
    return {
        "categories": categories,
        "total": total
    }


@router.get("/tree/", response_model=CategoryTree)
async def get_category_tree(
    db: AsyncSession = Depends(get_db)
):
    """Get category tree structure"""
    tree = await crud_category.get_category_tree(db)
    return {"categories": tree}


@router.get("/slug/{slug}", response_model=Category)
async def get_category_by_slug(
    slug: str,
    db: AsyncSession = Depends(get_db)
):
    """Get category by slug"""
    category = await crud_category.get_by_slug(db, slug=slug)
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )
    return category
