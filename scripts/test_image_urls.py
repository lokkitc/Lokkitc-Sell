"""
Test script to check image URL serialization
"""
import asyncio
import sys
from pathlib import Path
from decimal import Decimal

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from app.core.database import AsyncSessionLocal
from app.crud.product import crud_product
from app.schemas.product import ProductListItem
from app.models.product import Product


async def test_image_urls():
    """Test image URL serialization"""
    async with AsyncSessionLocal() as db:
        # Get a product
        result = await db.execute("SELECT * FROM products LIMIT 1")
        product_row = result.fetchone()
        
        if product_row:
            print("Database row:", dict(product_row))
            
            # Get product through ORM
            product_orm = await db.get(Product, product_row.id)
            print("ORM object:", product_orm)
            print("image_urls attribute:", getattr(product_orm, 'image_urls', 'NOT FOUND'))
            print("image_urls_list property:", product_orm.image_urls_list if hasattr(product_orm, 'image_urls_list') else 'NOT FOUND')
            
            # Test Pydantic serialization
            product_schema = ProductListItem.model_validate(product_orm)
            print("Pydantic model:", product_schema)
            print("image_urls in schema:", product_schema.image_urls)
        else:
            print("No products found in database")


if __name__ == "__main__":
    asyncio.run(test_image_urls())