from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey, Enum, Numeric
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum
import json

from app.core.database import Base


class ProductStatus(str, enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    SOLD = "sold"
    DELETED = "deleted"


class ProductType(str, enum.Enum):
    ACCOUNT = "account"
    CURRENCY = "currency"
    ITEM = "item"
    SERVICE = "service"


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False, index=True)
    description = Column(Text)
    price = Column(Numeric(10, 2), nullable=False)
    currency = Column(String(3), default="KZT")
    
    # Детали продукта
    product_type = Column(Enum(ProductType), nullable=False)
    game_title = Column(String(255), nullable=False)
    server_region = Column(String(100))
    quantity = Column(Integer, default=1)
    
    # Статус и видимость
    status = Column(Enum(ProductStatus), default=ProductStatus.ACTIVE)
    is_featured = Column(Boolean, default=False)
    
    # Медиа
    image_urls = Column(Text)  # JSON массив URL изображений
    
    # Отношения
    seller_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=False)
    
    # Временные метки
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Отношения
    seller = relationship("User", back_populates="products")
    category = relationship("Category", back_populates="products")
    orders = relationship("Order", back_populates="product")
    
    @property
    def image_urls_list(self):
        """Преобразование image_urls из JSON строки в список"""
        if self.image_urls:
            try:
                return json.loads(self.image_urls)
            except (json.JSONDecodeError, TypeError):
                return []
        return []
    
    @image_urls_list.setter
    def image_urls_list(self, value):
        """Преобразование image_urls из списка в JSON строку"""
        if value:
            try:
                self.image_urls = json.dumps(value)
            except (TypeError, ValueError):
                self.image_urls = None
        else:
            self.image_urls = None
    
    def __repr__(self):
        return f"<Product(id={self.id}, title='{self.title}', price={self.price})>"