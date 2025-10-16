from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from decimal import Decimal

from app.api.deps import get_db, get_current_user, get_current_seller, get_current_admin
from app.crud.order import crud_order
from app.crud.product import crud_product
from app.crud.user import crud_user
from app.schemas.order import (
    Order, OrderCreate, OrderUpdate, OrderList, OrderSearch, 
    OrderStats, OrderStatusUpdate
)
from app.schemas.user import UserProfile
from app.models.user import User
from app.models.order import OrderStatus

router = APIRouter()


@router.post("/", response_model=Order, status_code=status.HTTP_201_CREATED)
async def create_order(
    *,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    order_in: OrderCreate
):
    """Создание нового заказа"""
    # Получение продукта для заказа
    product = await crud_product.get(db, id=order_in.product_id)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Продукт не найден"
        )
    
    # Проверка доступности продукта
    if product.status != "active":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Продукт недоступен"
        )
    
    if product.quantity < order_in.quantity:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Недостаточное количество продукта"
        )
    
    # Расчет общей суммы
    total_amount = product.price * order_in.quantity
    
    # Проверка баланса пользователя
    user_balance = await crud_user.get_balance(db, user_id=current_user.id)
    if user_balance < total_amount:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Недостаточно средств. Ваш баланс: ${user_balance}, Требуется: ${total_amount}"
        )
    
    # Списание средств у пользователя
    updated_user = await crud_user.deduct_balance(db, user_id=current_user.id, amount=total_amount)
    
    # Создание заказа
    order = await crud_order.create_with_product(
        db, obj_in=order_in, buyer_id=current_user.id, product=product
    )
    
    # Обновление статуса заказа на PAID, так как платеж обработан
    order = await crud_order.update_status(db, order=order, status=OrderStatus.PAID)
    
    return order


@router.get("/{id}", response_model=Order)
async def read_order(
    *,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    id: int
):
    """Получение заказа по ID"""
    order = await crud_order.get_with_relations(db, id=id)
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Заказ не найден"
        )
    
    # Проверка прав доступа
    if current_user.role not in ["admin"] and order.buyer_id != current_user.id and order.seller_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Недостаточно прав"
        )
    
    return order


@router.get("/", response_model=OrderList)
async def read_orders(
    *,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    skip: int = 0,
    limit: int = 100
):
    """Получение заказов пользователя"""
    if current_user.role == "admin":
        orders = await crud_order.get_multi(db, skip=skip, limit=limit)
        total = await crud_order.count(db)
    elif current_user.role == "seller":
        orders = await crud_order.get_by_seller(db, seller_id=current_user.id, skip=skip, limit=limit)
        total = len(await crud_order.get_by_seller(db, seller_id=current_user.id, skip=0, limit=10000))
    else:
        orders = await crud_order.get_by_buyer(db, buyer_id=current_user.id, skip=skip, limit=limit)
        total = len(await crud_order.get_by_buyer(db, buyer_id=current_user.id, skip=0, limit=10000))
    
    return OrderList(
        orders=orders,
        total=total,
        page=skip // limit + 1,
        size=min(limit, total),
        pages=(total + limit - 1) // limit,
        filters={}
    )


@router.put("/{id}", response_model=Order)
async def update_order(
    *,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    id: int,
    order_in: OrderUpdate
):
    """Обновление заказа"""
    order = await crud_order.get(db, id=id)
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Заказ не найден"
        )
    
    # Проверка прав доступа
    if current_user.role not in ["admin", "seller"] or (current_user.role == "seller" and order.seller_id != current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Недостаточно прав"
        )
    
    # Обновление заказа
    order = await crud_order.update(db, db_obj=order, obj_in=order_in)
    return order


@router.delete("/{id}", response_model=Order)
async def delete_order(
    *,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_admin),
    id: int
):
    """Удаление заказа (только для администраторов)"""
    order = await crud_order.get(db, id=id)
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Заказ не найден"
        )
    
    order = await crud_order.remove(db, id=id)
    return order


@router.get("/{id}/status", response_model=Order)
async def update_order_status(
    *,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    id: int,
    status_update: OrderStatusUpdate
):
    """Обновление статуса заказа"""
    order = await crud_order.get(db, id=id)
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Заказ не найден"
        )
    
    # Проверка прав доступа
    if current_user.role not in ["admin", "seller"] or (current_user.role == "seller" and order.seller_id != current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Недостаточно прав"
        )
    
    # Обновление статуса заказа
    order = await crud_order.update_status(
        db, 
        order=order, 
        status=status_update.status,
        delivery_info=status_update.delivery_info
    )
    
    return order


@router.get("/stats/", response_model=OrderStats)
async def get_order_stats(
    *,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Получение статистики заказов"""
    if current_user.role == "admin":
        stats = await crud_order.get_revenue_stats(db)
        order_counts = await crud_order.get_order_counts_by_status(db)
    elif current_user.role == "seller":
        stats = await crud_order.get_revenue_stats(db, seller_id=current_user.id)
        order_counts = await crud_order.get_order_counts_by_status(db, seller_id=current_user.id)
    else:
        stats = await crud_order.get_revenue_stats(db, buyer_id=current_user.id)
        order_counts = await crud_order.get_order_counts_by_status(db, buyer_id=current_user.id)
    
    # Сопоставление количества по статусам с ожидаемыми полями
    pending_orders = order_counts.get('pending', 0)
    completed_orders = order_counts.get('completed', 0)
    cancelled_orders = order_counts.get('cancelled', 0)
    
    return OrderStats(
        total_revenue=stats["total_revenue"],
        total_orders=stats["total_orders"],
        avg_order_value=stats["avg_order_value"],
        pending_orders=pending_orders,
        completed_orders=completed_orders,
        cancelled_orders=cancelled_orders
    )