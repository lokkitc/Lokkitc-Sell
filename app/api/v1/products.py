from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db, get_current_user, get_current_seller
from app.crud.product import crud_product
from app.schemas.product import (
    Product, ProductCreate, ProductUpdate, ProductListItem, 
    ProductList, ProductSearch
)
from app.models.user import User
from app.models.product import ProductStatus
from app.utils.helpers import calculate_pagination

router = APIRouter()


@router.post("/", response_model=Product, status_code=status.HTTP_201_CREATED)
async def create_product(
    product_data: ProductCreate,
    current_user: User = Depends(get_current_seller),
    db: AsyncSession = Depends(get_db)
):
    """Создание нового продукта (только для продавцов)"""
    # Добавление seller_id к данным продукта
    product_dict = product_data.dict()
    product_dict["seller_id"] = current_user.id
    
    from app.schemas.product import ProductCreate as PC
    product_create = PC(**product_dict)
    
    product = await crud_product.create(db, obj_in=product_create)
    return product


@router.get("/{product_id}", response_model=Product)
async def get_product(
    product_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Получение продукта по ID"""
    product = await crud_product.get_with_relations(db, id=product_id)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Продукт не найден"
        )
    return product


@router.put("/{product_id}", response_model=Product)
async def update_product(
    product_id: int,
    product_update: ProductUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Обновление продукта"""
    product = await crud_product.get(db, id=product_id)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Продукт не найден"
        )
    
    # Проверка, является ли пользователь продавцом или администратором
    if product.seller_id != current_user.id and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Нет прав для обновления этого продукта"
        )
    
    updated_product = await crud_product.update(
        db, 
        db_obj=product, 
        obj_in=product_update
    )
    return updated_product


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_product(
    product_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Удаление продукта"""
    product = await crud_product.get(db, id=product_id)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Продукт не найден"
        )
    
    # Проверка, является ли пользователь продавцом или администратором
    if product.seller_id != current_user.id and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Нет прав для удаления этого продукта"
        )
    
    await crud_product.remove(db, id=product_id)


@router.post("/search", response_model=ProductList)
async def search_products(
    search_params: ProductSearch,
    db: AsyncSession = Depends(get_db)
):
    """Поиск продуктов с фильтрами"""
    products, total = await crud_product.search_products(
        db, 
        search_params=search_params
    )
    
    pagination = calculate_pagination(
        total=total,
        page=search_params.page,
        size=search_params.size
    )
    
    return {
        "products": products,
        "total": total,
        "page": search_params.page,
        "size": search_params.size,
        "pages": pagination["pages"],
        "filters": search_params.dict(exclude_unset=True)
    }


@router.get("/", response_model=List[ProductListItem])
async def get_products(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    """Получение всех активных продуктов"""
    products = await crud_product.get_active_products(
        db, 
        skip=skip, 
        limit=limit
    )
    return products


@router.get("/featured/", response_model=List[ProductListItem])
async def get_featured_products(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=50),
    db: AsyncSession = Depends(get_db)
):
    """Получение избранных продуктов"""
    products = await crud_product.get_featured_products(
        db, 
        skip=skip, 
        limit=limit
    )
    return products


@router.get("/seller/{seller_id}", response_model=List[ProductListItem])
async def get_seller_products(
    seller_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    """Получение продуктов по продавцу"""
    products = await crud_product.get_by_seller(
        db, 
        seller_id=seller_id, 
        skip=skip, 
        limit=limit
    )
    return products


@router.get("/category/{category_id}", response_model=List[ProductListItem])
async def get_products_by_category(
    category_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    """Получение продуктов по категории"""
    products = await crud_product.get_by_category(
        db, 
        category_id=category_id, 
        skip=skip, 
        limit=limit
    )
    return products


@router.get("/game/{game_title}", response_model=List[ProductListItem])
async def get_products_by_game(
    game_title: str,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    """Получение продуктов по названию игры"""
    products = await crud_product.get_by_game(
        db, 
        game_title=game_title, 
        skip=skip, 
        limit=limit
    )
    return products
