"""
Debug script to check image URL handling in the database and API
"""
import asyncio
import sys
import json
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from app.core.database import AsyncSessionLocal
from app.crud.product import crud_product
from app.schemas.product import Product as ProductSchema
from app.models.product import Product


async def debug_images():
    """Debug image URL handling"""
    async with AsyncSessionLocal() as db:
        print("🔍 Debugging image URL handling...")
        
        # Get all products
        result = await db.execute("SELECT * FROM products")
        product_rows = result.fetchall()
        
        print(f"\n📊 Found {len(product_rows)} products in database")
        
        for i, row in enumerate(product_rows):
            print(f"\n--- Product {i+1} (ID: {row.id}) ---")
            print(f"Title: {row.title}")
            print(f"Image URLs (raw): {row.image_urls}")
            
            # Check if image_urls is valid JSON
            if row.image_urls:
                try:
                    parsed = json.loads(row.image_urls)
                    print(f"Image URLs (parsed): {parsed}")
                    print(f"Type: {type(parsed)}")
                except json.JSONDecodeError as e:
                    print(f"❌ Invalid JSON in image_urls: {e}")
            else:
                print("⚠️  image_urls is NULL")
            
            # Get product through ORM
            product_orm = await db.get(Product, row.id)
            print(f"ORM image_urls_list: {product_orm.image_urls_list}")
            
            # Test Pydantic serialization
            try:
                product_schema = ProductSchema.model_validate(product_orm)
                print(f"Pydantic image_urls: {product_schema.image_urls}")
            except Exception as e:
                print(f"❌ Error in Pydantic validation: {e}")
        
        # Test API response simulation
        print("\n--- Testing API Response Simulation ---")
        try:
            products = await crud_product.get_active_products(db, skip=0, limit=5)
            print(f"Retrieved {len(products)} active products")
            
            for i, product in enumerate(products):
                print(f"\nProduct {i+1}: {product.title}")
                print(f"  ORM image_urls_list: {product.image_urls_list}")
        except Exception as e:
            print(f"❌ Error retrieving products: {e}")


if __name__ == "__main__":
    asyncio.run(debug_images())