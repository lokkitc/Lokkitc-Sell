from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from sqlalchemy import and_, func
from decimal import Decimal
import uuid

from app.crud.base import CRUDBase
from app.models.transaction import Transaction, TransactionType, TransactionStatus
from app.schemas.transaction import TransactionCreate, TransactionUpdate, TransactionSearch


class CRUDTransaction(CRUDBase[Transaction, TransactionCreate, TransactionUpdate]):
    async def create(self, db: AsyncSession, *, obj_in: TransactionCreate) -> Transaction:
        """Создание транзакции с автоматически сгенерированным ID транзакции"""
        transaction_id = f"TXN-{uuid.uuid4().hex[:12].upper()}"
        
        db_obj = Transaction(
            transaction_id=transaction_id,
            amount=obj_in.amount,
            currency=obj_in.currency,
            transaction_type=obj_in.transaction_type,
            description=obj_in.description,
            user_id=obj_in.user_id,
            order_id=obj_in.order_id,
            payment_method=obj_in.payment_method,
            transaction_metadata=str(obj_in.metadata) if obj_in.metadata else None,
        )
        
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def get_by_transaction_id(
        self, 
        db: AsyncSession, 
        *, 
        transaction_id: str
    ) -> Optional[Transaction]:
        """Получение транзакции по ID транзакции"""
        result = await db.execute(
            select(Transaction).where(Transaction.transaction_id == transaction_id)
        )
        return result.scalar_one_or_none()

    async def get_by_user(
        self, 
        db: AsyncSession, 
        *, 
        user_id: int, 
        skip: int = 0, 
        limit: int = 100
    ) -> List[Transaction]:
        """Получение транзакций по пользователю"""
        result = await db.execute(
            select(Transaction)
            .where(Transaction.user_id == user_id)
            .order_by(Transaction.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_by_order(
        self, 
        db: AsyncSession, 
        *, 
        order_id: int
    ) -> List[Transaction]:
        """Получение транзакций по заказу"""
        result = await db.execute(
            select(Transaction)
            .where(Transaction.order_id == order_id)
            .order_by(Transaction.created_at.desc())
        )
        return result.scalars().all()

    async def search_transactions(
        self, 
        db: AsyncSession, 
        *, 
        search_params: TransactionSearch
    ) -> tuple[List[Transaction], int]:
        """Поиск транзакций с фильтрами"""
        query = select(Transaction)
        count_query = select(func.count(Transaction.id))
        
        # Построение фильтров
        filters = []
        
        if search_params.transaction_type:
            filters.append(Transaction.transaction_type == search_params.transaction_type)
        
        if search_params.status:
            filters.append(Transaction.status == search_params.status)
        
        if search_params.user_id:
            filters.append(Transaction.user_id == search_params.user_id)
        
        if search_params.order_id:
            filters.append(Transaction.order_id == search_params.order_id)
        
        if search_params.payment_method:
            filters.append(Transaction.payment_method == search_params.payment_method)
        
        if search_params.date_from:
            filters.append(Transaction.created_at >= search_params.date_from)
        
        if search_params.date_to:
            filters.append(Transaction.created_at <= search_params.date_to)
        
        if search_params.min_amount:
            filters.append(Transaction.amount >= search_params.min_amount)
        
        if search_params.max_amount:
            filters.append(Transaction.amount <= search_params.max_amount)
        
        # Применение фильтров
        if filters:
            query = query.where(and_(*filters))
            count_query = count_query.where(and_(*filters))
        
        # Применение сортировки
        order_column = getattr(Transaction, search_params.sort_by, Transaction.created_at)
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
        
        transactions = result.scalars().all()
        total = count_result.scalar()
        
        return transactions, total

    async def update_status(
        self, 
        db: AsyncSession, 
        *, 
        transaction: Transaction, 
        status: TransactionStatus,
        external_transaction_id: Optional[str] = None
    ) -> Transaction:
        """Обновление статуса транзакции"""
        transaction.status = status
        if external_transaction_id:
            transaction.external_transaction_id = external_transaction_id
        
        # Установка processed_at при завершении транзакции
        if status in [TransactionStatus.COMPLETED, TransactionStatus.FAILED]:
            from datetime import datetime
            transaction.processed_at = datetime.utcnow()
        
        db.add(transaction)
        await db.commit()
        await db.refresh(transaction)
        return transaction

    async def get_pending_transactions(
        self, 
        db: AsyncSession, 
        *, 
        skip: int = 0, 
        limit: int = 100
    ) -> List[Transaction]:
        """Получение ожидающих транзакций"""
        result = await db.execute(
            select(Transaction)
            .where(Transaction.status == TransactionStatus.PENDING)
            .order_by(Transaction.created_at.asc())
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_user_balance(
        self, 
        db: AsyncSession, 
        *, 
        user_id: int
    ) -> Decimal:
        """Расчет баланса пользователя из транзакций"""
        # Сумма завершенных платежей (входящие)
        payments_result = await db.execute(
            select(func.coalesce(func.sum(Transaction.amount), 0))
            .where(and_(
                Transaction.user_id == user_id,
                Transaction.transaction_type == TransactionType.PAYMENT,
                Transaction.status == TransactionStatus.COMPLETED
            ))
        )
        payments = payments_result.scalar() or Decimal('0')
        
        # Сумма завершенных выводов и возвратов (исходящие)
        outgoing_result = await db.execute(
            select(func.coalesce(func.sum(Transaction.amount), 0))
            .where(and_(
                Transaction.user_id == user_id,
                Transaction.transaction_type.in_([
                    TransactionType.WITHDRAWAL, 
                    TransactionType.REFUND
                ]),
                Transaction.status == TransactionStatus.COMPLETED
            ))
        )
        outgoing = outgoing_result.scalar() or Decimal('0')
        
        return payments - outgoing

    async def get_transaction_stats(
        self, 
        db: AsyncSession, 
        *, 
        user_id: Optional[int] = None,
        transaction_type: Optional[TransactionType] = None
    ) -> dict:
        """Получение статистики транзакций"""
        query = select(
            func.count(Transaction.id).label('total_count'),
            func.sum(Transaction.amount).label('total_amount'),
            func.avg(Transaction.amount).label('avg_amount')
        ).where(Transaction.status == TransactionStatus.COMPLETED)
        
        if user_id:
            query = query.where(Transaction.user_id == user_id)
        
        if transaction_type:
            query = query.where(Transaction.transaction_type == transaction_type)
        
        result = await db.execute(query)
        row = result.first()
        
        return {
            "total_count": row[0] or 0,
            "total_amount": row[1] or Decimal('0'),
            "avg_amount": row[2] or Decimal('0')
        }

    async def get_transaction_counts_by_status(
        self, 
        db: AsyncSession, 
        *, 
        user_id: Optional[int] = None
    ) -> dict:
        """Получение количества транзакций по статусам"""
        query = select(
            Transaction.status,
            func.count(Transaction.id).label('count')
        ).group_by(Transaction.status)
        
        if user_id:
            query = query.where(Transaction.user_id == user_id)
        
        result = await db.execute(query)
        
        status_counts = {status.value: 0 for status in TransactionStatus}
        for row in result.fetchall():
            status_counts[row[0]] = row[1]
        
        return status_counts

    async def get_by_external_id(
        self, 
        db: AsyncSession, 
        *, 
        external_transaction_id: str
    ) -> Optional[Transaction]:
        """Получение транзакции по внешнему ID транзакции"""
        result = await db.execute(
            select(Transaction)
            .where(Transaction.external_transaction_id == external_transaction_id)
        )
        return result.scalar_one_or_none()


crud_transaction = CRUDTransaction(Transaction)