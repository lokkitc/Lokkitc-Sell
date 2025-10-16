from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from sqlalchemy import and_, func
from decimal import Decimal
import uuid

from app.crud.base import CRUDBase
from app.models.order import Order, OrderStatus
from app.schemas.order import OrderCreate, OrderUpdate, OrderSearch


class CRUDOrder(CRUDBase[Order, OrderCreate, OrderUpdate]):
    async def create_with_product(
        self, 
        db: AsyncSession, 
        *, 
        obj_in: OrderCreate, 
        buyer_id: int,
        product
    ) -> Order:
        """Создание заказа с информацией о продукте"""
        order_number = f"ORD-{uuid.uuid4().hex[:8].upper()}"
        
        total_amount = product.price * obj_in.quantity
        
        db_obj = Order(
            order_number=order_number,
            quantity=obj_in.quantity,
            unit_price=product.price,
            total_amount=total_amount,
            currency=product.currency,
            notes=obj_in.notes,
            buyer_id=buyer_id,
            seller_id=product.seller_id,
            product_id=obj_in.product_id,
        )
        
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def get_by_buyer(
        self, 
        db: AsyncSession, 
        *, 
        buyer_id: int, 
        skip: int = 0, 
        limit: int = 100
    ) -> List[Order]:
        """Получение заказов по покупателю"""
        result = await db.execute(
            select(Order)
            .where(Order.buyer_id == buyer_id)
            .order_by(Order.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_by_seller(
        self, 
        db: AsyncSession, 
        *, 
        seller_id: int, 
        skip: int = 0, 
        limit: int = 100
    ) -> List[Order]:
        """Получение заказов по продавцу"""
        result = await db.execute(
            select(Order)
            .where(Order.seller_id == seller_id)
            .order_by(Order.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_by_order_number(
        self, 
        db: AsyncSession, 
        *, 
        order_number: str
    ) -> Optional[Order]:
        """Получение заказа по номеру заказа"""
        result = await db.execute(
            select(Order).where(Order.order_number == order_number)
        )
        return result.scalar_one_or_none()

    async def search_orders(
        self, 
        db: AsyncSession, 
        *, 
        search_params: OrderSearch
    ) -> tuple[List[Order], int]:
        """Поиск заказов с фильтрами"""
        query = select(Order)
        count_query = select(func.count(Order.id))
        
        # Построение фильтров
        filters = []
        
        if search_params.status:
            filters.append(Order.status == search_params.status)
        
        if search_params.buyer_id:
            filters.append(Order.buyer_id == search_params.buyer_id)
        
        if search_params.seller_id:
            filters.append(Order.seller_id == search_params.seller_id)
        
        if search_params.product_id:
            filters.append(Order.product_id == search_params.product_id)
        
        if search_params.date_from:
            filters.append(Order.created_at >= search_params.date_from)
        
        if search_params.date_to:
            filters.append(Order.created_at <= search_params.date_to)
        
        # Применение фильтров
        if filters:
            query = query.where(and_(*filters))
            count_query = count_query.where(and_(*filters))
        
        # Применение сортировки
        order_column = getattr(Order, search_params.sort_by, Order.created_at)
        if search_params.sort_order.lower() == "desc":
            query = query.order_by(order_column.desc())
        else:
            query = query.order_by(order_column.asc())
        
        # Применение пагинации
        skip = (search_params.page - 1) * search_params.size
        query = query.offset(skip).limit(search_params.size)
        
        # Выполнение запросов
        result = await db.execute(query)
        count_result = await db.execute(count_query)
        
        orders = result.scalars().all()
        total = count_result.scalar()
        
        return orders, total

    async def update_status(
        self, 
        db: AsyncSession, 
        *, 
        order: Order, 
        status: OrderStatus,
        delivery_info: Optional[str] = None
    ) -> Order:
        """Обновление статуса заказа"""
        order.status = status
        if delivery_info:
            order.delivery_info = delivery_info
        
        # Установка completed_at при завершении заказа
        if status == OrderStatus.COMPLETED:
            from datetime import datetime
            order.completed_at = datetime.utcnow()
        
        db.add(order)
        await db.commit()
        await db.refresh(order)
        return order

    async def get_with_relations(
        self, 
        db: AsyncSession, 
        *, 
        id: int
    ) -> Optional[Order]:
        """Получение заказа с отношениями покупателя, продавца и продукта"""
        result = await db.execute(
            select(Order)
            .options(
                selectinload(Order.buyer),
                selectinload(Order.seller),
                selectinload(Order.product)
            )
            .where(Order.id == id)
        )
        return result.scalar_one_or_none()

    async def get_pending_orders(
        self, 
        db: AsyncSession, 
        *, 
        skip: int = 0, 
        limit: int = 100
    ) -> List[Order]:
        """Получение ожидающих заказов"""
        result = await db.execute(
            select(Order)
            .where(Order.status == OrderStatus.PENDING)
            .order_by(Order.created_at.asc())
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_revenue_stats(
        self, 
        db: AsyncSession, 
        *, 
        seller_id: Optional[int] = None,
        buyer_id: Optional[int] = None
    ) -> dict:
        """Получение статистики доходов"""
        query = select(
            func.count(Order.id).label('total_orders'),
            func.sum(Order.total_amount).label('total_revenue'),
            func.avg(Order.total_amount).label('avg_order_value')
        ).where(Order.status == OrderStatus.COMPLETED)
        
        if seller_id:
            query = query.where(Order.seller_id == seller_id)
        
        result = await db.execute(query)
        row = result.first()
        
        return {
            "total_orders": row[0] or 0,
            "total_revenue": row[1] or Decimal('0'),
            "avg_order_value": row[2] or Decimal('0')
        }

    async def get_order_counts_by_status(
        self, 
        db: AsyncSession, 
        *, 
        seller_id: Optional[int] = None,
        buyer_id: Optional[int] = None
    ) -> dict:
        """Получение количества заказов по статусам"""
        query = select(
            Order.status,
            func.count(Order.id).label('count')
        ).group_by(Order.status)
        
        if seller_id:
            query = query.where(Order.seller_id == seller_id)
        
        result = await db.execute(query)
        
        status_counts = {status.value: 0 for status in OrderStatus}
        for row in result.fetchall():
            status_counts[row[0]] = row[1]
        
        return status_counts


crud_order = CRUDOrder(Order)