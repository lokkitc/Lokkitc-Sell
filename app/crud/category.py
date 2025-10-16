from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import and_, func
from slugify import slugify

from app.crud.base import CRUDBase
from app.models.category import Category
from app.schemas.category import CategoryCreate, CategoryUpdate


class CRUDCategory(CRUDBase[Category, CategoryCreate, CategoryUpdate]):
    async def create(self, db: AsyncSession, *, obj_in: CategoryCreate) -> Category:
        """Создание категории с автоматически сгенерированным slug"""
        if not hasattr(obj_in, 'slug') or not obj_in.slug:
            slug = slugify(obj_in.name)
        else:
            slug = obj_in.slug
        
        # Обеспечение уникальности slug
        counter = 1
        original_slug = slug
        while await self.get_by_slug(db, slug=slug):
            slug = f"{original_slug}-{counter}"
            counter += 1
        
        db_obj = Category(
            name=obj_in.name,
            slug=slug,
            description=obj_in.description,
            icon_url=obj_in.icon_url,
            parent_id=obj_in.parent_id,
            sort_order=obj_in.sort_order,
        )
        
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def get_by_slug(self, db: AsyncSession, *, slug: str) -> Optional[Category]:
        """Получение категории по slug"""
        result = await db.execute(
            select(Category).where(Category.slug == slug)
        )
        return result.scalar_one_or_none()

    async def get_active_categories(
        self, 
        db: AsyncSession, 
        *, 
        skip: int = 0, 
        limit: int = 100
    ) -> List[Category]:
        """Получение активных категорий"""
        result = await db.execute(
            select(Category)
            .where(Category.is_active == True)
            .order_by(Category.sort_order.asc(), Category.name.asc())
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_root_categories(
        self, 
        db: AsyncSession, 
        *, 
        skip: int = 0, 
        limit: int = 100
    ) -> List[Category]:
        """Получение корневых категорий (без родителя)"""
        result = await db.execute(
            select(Category)
            .where(and_(
                Category.parent_id.is_(None),
                Category.is_active == True
            ))
            .order_by(Category.sort_order.asc(), Category.name.asc())
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_children(
        self, 
        db: AsyncSession, 
        *, 
        parent_id: int, 
        skip: int = 0, 
        limit: int = 100
    ) -> List[Category]:
        """Получение дочерних категорий"""
        result = await db.execute(
            select(Category)
            .where(and_(
                Category.parent_id == parent_id,
                Category.is_active == True
            ))
            .order_by(Category.sort_order.asc(), Category.name.asc())
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_category_tree(
        self, 
        db: AsyncSession, 
        *, 
        parent_id: Optional[int] = None
    ) -> List[dict]:
        """Получение структуры дерева категорий"""
        # Получение категорий на этом уровне
        if parent_id is None:
            categories = await self.get_root_categories(db)
        else:
            categories = await self.get_children(db, parent_id=parent_id)
        
        tree = []
        for category in categories:
            # Рекурсивное получение дочерних элементов
            children = await self.get_category_tree(db, parent_id=category.id)
            
            # Получение количества продуктов для этой категории
            product_count = await self.get_product_count(db, category_id=category.id)
            
            tree.append({
                "id": category.id,
                "name": category.name,
                "slug": category.slug,
                "icon_url": category.icon_url,
                "product_count": product_count,
                "children": children
            })
        
        return tree

    async def get_product_count(
        self, 
        db: AsyncSession, 
        *, 
        category_id: int, 
        include_children: bool = True
    ) -> int:
        """Получение количества продуктов для категории"""
        from app.models.product import Product, ProductStatus
        
        if include_children:
            # Получение всех ID дочерних категорий
            category_ids = await self.get_descendant_ids(db, category_id=category_id)
            category_ids.append(category_id)
            
            result = await db.execute(
                select(func.count(Product.id))
                .where(and_(
                    Product.category_id.in_(category_ids),
                    Product.status == ProductStatus.ACTIVE
                ))
            )
        else:
            result = await db.execute(
                select(func.count(Product.id))
                .where(and_(
                    Product.category_id == category_id,
                    Product.status == ProductStatus.ACTIVE
                ))
            )
        
        return result.scalar() or 0

    async def get_descendant_ids(
        self, 
        db: AsyncSession, 
        *, 
        category_id: int
    ) -> List[int]:
        """Получение всех ID дочерних категорий"""
        children = await self.get_children(db, parent_id=category_id, limit=1000)
        descendant_ids = []
        
        for child in children:
            descendant_ids.append(child.id)
            # Рекурсивное получение дочерних элементов
            child_descendants = await self.get_descendant_ids(db, category_id=child.id)
            descendant_ids.extend(child_descendants)
        
        return descendant_ids

    async def get_path_to_root(
        self, 
        db: AsyncSession, 
        *, 
        category_id: int
    ) -> List[Category]:
        """Получение пути от категории к корню"""
        path = []
        current_id = category_id
        
        while current_id:
            category = await self.get(db, id=current_id)
            if not category:
                break
            
            path.insert(0, category)  # Вставка в начало для сохранения порядка
            current_id = category.parent_id
        
        return path

    async def move_category(
        self, 
        db: AsyncSession, 
        *, 
        category: Category, 
        new_parent_id: Optional[int] = None
    ) -> Category:
        """Перемещение категории к новому родителю"""
        # Предотвращение циклических ссылок
        if new_parent_id:
            descendant_ids = await self.get_descendant_ids(db, category_id=category.id)
            if new_parent_id in descendant_ids:
                raise ValueError("Невозможно переместить категорию в собственный дочерний элемент")
        
        category.parent_id = new_parent_id
        db.add(category)
        await db.commit()
        await db.refresh(category)
        return category

    async def search_categories(
        self, 
        db: AsyncSession, 
        *, 
        query: str, 
        skip: int = 0, 
        limit: int = 100
    ) -> List[Category]:
        """Поиск категорий по имени или описанию"""
        from sqlalchemy import or_
        
        result = await db.execute(
            select(Category)
            .where(and_(
                or_(
                    Category.name.ilike(f"%{query}%"),
                    Category.description.ilike(f"%{query}%")
                ),
                Category.is_active == True
            ))
            .order_by(Category.name.asc())
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()


# Create a function to generate slug if not using python-slugify
def simple_slugify(text: str) -> str:
    """Простая функция slugify, если python-slugify недоступен"""
    import re
    text = text.lower()
    text = re.sub(r'[^a-z0-9]+', '-', text)
    text = text.strip('-')
    return text


# Try to import slugify, fall back to simple version
try:
    from slugify import slugify
except ImportError:
    slugify = simple_slugify


crud_category = CRUDCategory(Category)