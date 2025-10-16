from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from sqlalchemy import and_, or_, func
from decimal import Decimal
import json

from app.crud.base import CRUDBase
from app.models.product import Product, ProductStatus, ProductType
from app.schemas.product import ProductCreate, ProductUpdate, ProductSearch


class CRUDProduct(CRUDBase[Product, ProductCreate, ProductUpdate]):
    async def get_by_seller(
        self, 
        db: AsyncSession, 
        *, 
        seller_id: int, 
        skip: int = 0, 
        limit: int = 100
    ) -> List[Product]:
        """Получение продуктов по продавцу"""
        result = await db.execute(
            select(Product)
            .where(Product.seller_id == seller_id)
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_by_category(
        self, 
        db: AsyncSession, 
        *, 
        category_id: int, 
        skip: int = 0, 
        limit: int = 100
    ) -> List[Product]:
        """Получение продуктов по категории"""
        result = await db.execute(
            select(Product)
            .where(Product.category_id == category_id)
            .where(Product.status == ProductStatus.ACTIVE)
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_active_products(
        self, 
        db: AsyncSession, 
        *, 
        skip: int = 0, 
        limit: int = 100
    ) -> List[Product]:
        """Получение активных продуктов"""
        result = await db.execute(
            select(Product)
            .where(Product.status == ProductStatus.ACTIVE)
            .offset(skip)
            .limit(limit)
        )
        products = result.scalars().all()
        
        # Преобразование image_urls в формат списка
        for product in products:
            if hasattr(product, 'image_urls_list'):
                # Это будет обработано сериализацией Pydantic
                pass
                
        return products

    async def get_featured_products(
        self, 
        db: AsyncSession, 
        *, 
        skip: int = 0, 
        limit: int = 100
    ) -> List[Product]:
        """Получение избранных продуктов"""
        result = await db.execute(
            select(Product)
            .where(and_(
                Product.status == ProductStatus.ACTIVE,
                Product.is_featured == True
            ))
            .offset(skip)
            .limit(limit)
        )
        products = result.scalars().all()
        
        # Преобразование image_urls в формат списка
        for product in products:
            if hasattr(product, 'image_urls_list'):
                # Это будет обработано сериализацией Pydantic
                pass
                
        return products

    async def search_products(
        self, 
        db: AsyncSession, 
        *, 
        search_params: ProductSearch
    ) -> tuple[List[Product], int]:
        """Поиск продуктов с фильтрами"""
        query = select(Product)
        count_query = select(func.count(Product.id))
        
        # Построение фильтров
        filters = [Product.status == (search_params.status or ProductStatus.ACTIVE)]
        
        if search_params.query:
            search_filter = or_(
                Product.title.ilike(f"%{search_params.query}%"),
                Product.description.ilike(f"%{search_params.query}%"),
                Product.game_title.ilike(f"%{search_params.query}%")
            )
            filters.append(search_filter)
        
        if search_params.category_id:
            filters.append(Product.category_id == search_params.category_id)
        
        if search_params.product_type:
            filters.append(Product.product_type == search_params.product_type)
        
        if search_params.game_title:
            filters.append(Product.game_title.ilike(f"%{search_params.game_title}%"))
        
        if search_params.min_price:
            filters.append(Product.price >= search_params.min_price)
        
        if search_params.max_price:
            filters.append(Product.price <= search_params.max_price)
        
        if search_params.seller_id:
            filters.append(Product.seller_id == search_params.seller_id)
        
        if search_params.is_featured is not None:
            filters.append(Product.is_featured == search_params.is_featured)
        
        # Применение фильтров
        query = query.where(and_(*filters))
        count_query = count_query.where(and_(*filters))
        
        # Применение сортировки
        order_column = getattr(Product, search_params.sort_by, Product.created_at)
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
        
        products = result.scalars().all()
        total = count_result.scalar()
        
        # Преобразование image_urls в формат списка
        for product in products:
            if hasattr(product, 'image_urls_list'):
                # Это будет обработано сериализацией Pydantic
                pass
        
        return products, total

    async def get_by_game(
        self, 
        db: AsyncSession, 
        *, 
        game_title: str, 
        skip: int = 0, 
        limit: int = 100
    ) -> List[Product]:
        """Получение продуктов по названию игры"""
        result = await db.execute(
            select(Product)
            .where(and_(
                Product.game_title.ilike(f"%{game_title}%"),
                Product.status == ProductStatus.ACTIVE
            ))
            .offset(skip)
            .limit(limit)
        )
        products = result.scalars().all()
        
        # Преобразование image_urls в формат списка
        for product in products:
            if hasattr(product, 'image_urls_list'):
                # Это будет обработано сериализацией Pydantic
                pass
                
        return products

    async def update_status(
        self, 
        db: AsyncSession, 
        *, 
        product: Product, 
        status: ProductStatus
    ) -> Product:
        """Обновление статуса продукта"""
        product.status = status
        db.add(product)
        await db.commit()
        await db.refresh(product)
        return product

    async def get_with_relations(
        self, 
        db: AsyncSession, 
        *, 
        id: int
    ) -> Optional[Product]:
        """Получение продукта с отношениями продавца и категории"""
        try:
            result = await db.execute(
                select(Product)
                .options(
                    selectinload(Product.seller),
                    selectinload(Product.category)
                )
                .where(Product.id == id)
            )
            product = result.scalar_one_or_none()
            
            # Пусть модель Pydantic обработает преобразование image_urls
            # Обеспечение правильной обработки продавца и категории для сериализации
            if product:
                # Преобразование продавца в словарь, если он существует
                if product.seller:
                    try:
                        # Импорт здесь для избежания циклических импортов
                        from app.schemas.user import UserProfile
                        # Создание схемы UserProfile из объекта продавца
                        seller_profile = UserProfile.model_validate(product.seller)
                        product.seller = seller_profile.model_dump()
                    except Exception as e:
                        # Если преобразование не удалось, установить в None для избежания ошибок валидации
                        import logging
                        logging.error(f"Ошибка преобразования продавца в словарь: {e}")
                        product.seller = None
                
                # Преобразование категории в словарь, если она существует
                if product.category:
                    try:
                        # Импорт здесь для избежания циклических импортов
                        from app.schemas.category import Category as CategorySchema
                        # Создание схемы Category из объекта категории
                        category_schema = CategorySchema.model_validate(product.category)
                        product.category = category_schema.model_dump()
                    except Exception as e:
                        # Если преобразование не удалось, установить в None для избежания ошибок валидации
                        import logging
                        logging.error(f"Ошибка преобразования категории в словарь: {e}")
                        product.category = None
            
            return product
        except Exception as e:
            # Логирование ошибки для отладки
            import logging
            logging.error(f"Ошибка в get_with_relations: {e}")
            raise

    async def create(self, db: AsyncSession, *, obj_in: ProductCreate) -> Product:
        """Создание нового продукта с правильной обработкой image_urls"""
        obj_in_data = obj_in.dict()
        
        # Обработка преобразования image_urls
        if 'image_urls' in obj_in_data and obj_in_data['image_urls']:
            try:
                obj_in_data['image_urls'] = json.dumps(obj_in_data['image_urls'])
            except (TypeError, ValueError):
                obj_in_data['image_urls'] = None
        
        db_obj = self.model(**obj_in_data)
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def update(
        self,
        db: AsyncSession,
        *,
        db_obj: Product,
        obj_in: ProductUpdate
    ) -> Product:
        """Обновление существующего продукта с правильной обработкой image_urls"""
        update_data = obj_in.dict(exclude_unset=True)
        
        # Обработка преобразования image_urls
        if 'image_urls' in update_data:
            if update_data['image_urls'] is not None:
                try:
                    update_data['image_urls'] = json.dumps(update_data['image_urls'])
                except (TypeError, ValueError):
                    update_data['image_urls'] = None
            else:
                update_data['image_urls'] = None
        
        for field, value in update_data.items():
            setattr(db_obj, field, value)
        
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj


crud_product = CRUDProduct(Product)