from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import and_, or_
from decimal import Decimal

from app.crud.base import CRUDBase
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate
from app.core.security import get_password_hash, verify_password


class CRUDUser(CRUDBase[User, UserCreate, UserUpdate]):
    async def get_by_email(self, db: AsyncSession, *, email: str) -> Optional[User]:
        """Получение пользователя по email"""
        result = await db.execute(select(User).where(User.email == email))
        return result.scalar_one_or_none()

    async def get_by_username(self, db: AsyncSession, *, username: str) -> Optional[User]:
        """Получение пользователя по имени пользователя"""
        result = await db.execute(select(User).where(User.username == username))
        return result.scalar_one_or_none()

    async def create(self, db: AsyncSession, *, obj_in: UserCreate) -> User:
        """Создание пользователя с хэшированным паролем"""
        db_obj = User(
            email=obj_in.email,
            username=obj_in.username,
            hashed_password=get_password_hash(obj_in.password),
            first_name=obj_in.first_name,
            last_name=obj_in.last_name,
            phone=obj_in.phone,
            bio=obj_in.bio,
            role=obj_in.role,
            balance=Decimal('0.00')  # Баланс по умолчанию 0
        )
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def authenticate(
        self, db: AsyncSession, *, email: str, password: str
    ) -> Optional[User]:
        """Аутентификация пользователя по email и паролю"""
        user = await self.get_by_email(db, email=email)
        if not user:
            return None
        if not verify_password(password, user.hashed_password):
            return None
        return user

    async def is_active(self, user: User) -> bool:
        """Проверка, активен ли пользователь"""
        return user.is_active

    async def is_verified(self, user: User) -> bool:
        """Проверка, подтвержден ли пользователь"""
        return user.is_verified

    async def update_password(
        self, db: AsyncSession, *, user: User, new_password: str
    ) -> User:
        """Обновление пароля пользователя"""
        user.hashed_password = get_password_hash(new_password)
        db.add(user)
        await db.commit()
        await db.refresh(user)
        return user

    async def verify_user(self, db: AsyncSession, *, user: User) -> User:
        """Пометка пользователя как подтвержденного"""
        user.is_verified = True
        db.add(user)
        await db.commit()
        await db.refresh(user)
        return user

    async def deactivate_user(self, db: AsyncSession, *, user: User) -> User:
        """Деактивация пользователя"""
        user.is_active = False
        db.add(user)
        await db.commit()
        await db.refresh(user)
        return user

    async def search_users(
        self,
        db: AsyncSession,
        *,
        query: str,
        skip: int = 0,
        limit: int = 100
    ) -> List[User]:
        """Поиск пользователей по имени пользователя, email или имени"""
        search_filter = or_(
            User.username.ilike(f"%{query}%"),
            User.email.ilike(f"%{query}%"),
            User.first_name.ilike(f"%{query}%"),
            User.last_name.ilike(f"%{query}%")
        )
        
        result = await db.execute(
            select(User)
            .where(search_filter)
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_sellers(self, db: AsyncSession, *, skip: int = 0, limit: int = 100) -> List[User]:
        """Получение всех продавцов"""
        result = await db.execute(
            select(User)
            .where(User.role == "seller")
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def email_exists(self, db: AsyncSession, *, email: str) -> bool:
        """Проверка существования email"""
        result = await db.execute(
            select(User.id).where(User.email == email)
        )
        return result.scalar() is not None

    async def username_exists(self, db: AsyncSession, *, username: str) -> bool:
        """Проверка существования имени пользователя"""
        result = await db.execute(
            select(User.id).where(User.username == username)
        )
        return result.scalar() is not None

    async def add_balance(self, db: AsyncSession, *, user_id: int, amount: Decimal) -> User:
        """Добавление баланса пользователю"""
        result = await db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        if not user:
            raise ValueError("Пользователь не найден")
        
        user.balance += amount
        db.add(user)
        await db.commit()
        await db.refresh(user)
        return user

    async def deduct_balance(self, db: AsyncSession, *, user_id: int, amount: Decimal) -> User:
        """Списание баланса у пользователя"""
        result = await db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        if not user:
            raise ValueError("Пользователь не найден")
        
        if user.balance < amount:
            raise ValueError("Недостаточно средств")
        
        user.balance -= amount
        db.add(user)
        await db.commit()
        await db.refresh(user)
        return user

    async def get_balance(self, db: AsyncSession, *, user_id: int) -> Decimal:
        """Получение баланса пользователя"""
        result = await db.execute(select(User.balance).where(User.id == user_id))
        balance = result.scalar_one_or_none()
        return balance if balance is not None else Decimal('0.00')


crud_user = CRUDUser(User)