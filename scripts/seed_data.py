"""
Seed database with sample data
Run this script to populate database with test data
"""
import asyncio
import sys
from pathlib import Path
from decimal import Decimal

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from app.core.database import AsyncSessionLocal
from app.crud.user import crud_user
from app.crud.category import crud_category
from app.crud.product import crud_product
from app.schemas.user import UserCreate
from app.schemas.category import CategoryCreate
from app.schemas.product import ProductCreate
from app.models.user import UserRole
from app.models.product import ProductType


async def seed_data():
    """Seed database with sample data"""
    async with AsyncSessionLocal() as db:
        print("🌱 Seeding database...")
        
        # Create admin user
        admin_data = UserCreate(
            email="admin@lokkitc.com",
            username="admin",
            password="Admin123",  # Shorter password to avoid bcrypt 72-byte limit
            first_name="Admin",
            last_name="User",
            role=UserRole.ADMIN
        )
        admin = await crud_user.create(db, obj_in=admin_data)
        print(f"✅ Created admin user: {admin.username}")
        
        # Create seller users
        sellers_data = [
            {
                "email": "seller1@lokkitc.com",
                "username": "gameseller",
                "password": "Seller123",  # Shorter password
                "first_name": "Game",
                "last_name": "Seller",
                "role": UserRole.SELLER
            },
            {
                "email": "seller2@lokkitc.com",
                "username": "protrader",
                "password": "Seller123",  # Shorter password
                "first_name": "Pro",
                "last_name": "Trader",
                "role": UserRole.SELLER
            }
        ]
        
        sellers = []
        for seller_data in sellers_data:
            seller = await crud_user.create(
                db, 
                obj_in=UserCreate(**seller_data)
            )
            sellers.append(seller)
            print(f"✅ Created seller: {seller.username}")
        
        # Create buyer users
        buyer_data = UserCreate(
            email="buyer@lokkitc.com",
            username="gameplayer",
            password="Buyer123",  # Shorter password
            first_name="Game",
            last_name="Player",
            role=UserRole.BUYER
        )
        buyer = await crud_user.create(db, obj_in=buyer_data)
        print(f"✅ Created buyer: {buyer.username}")
        
        # Create categories
        categories_data = [
            {
                "name": "MMORPG",
                "slug": "mmorpg",
                "description": "Massively Multiplayer Online Role-Playing Games"
            },
            {
                "name": "FPS",
                "slug": "fps",
                "description": "First Person Shooter Games"
            },
            {
                "name": "MOBA",
                "slug": "moba",
                "description": "Multiplayer Online Battle Arena"
            },
            {
                "name": "Mobile Games",
                "slug": "mobile-games",
                "description": "Mobile Gaming"
            }
        ]
        
        categories = []
        for cat_data in categories_data:
            category = await crud_category.create(
                db,
                obj_in=CategoryCreate(**cat_data)
            )
            categories.append(category)
            print(f"✅ Created category: {category.name}")
        
        # Create sample products with actual image URLs
        products_data = [
            {
                "title": "World of Warcraft - Level 80 Character Account",
                "description": "Fully equipped level 80 character with epic gear and mounts",
                "price": Decimal("199.99"),
                "currency": "KZT",
                "product_type": ProductType.ACCOUNT,
                "game_title": "World of Warcraft",
                "server_region": "EU",
                "quantity": 1,
                "seller_id": sellers[0].id,
                "category_id": categories[0].id,
                "image_urls": ["https://images.unsplash.com/photo-1542751371-adc38448a05e?ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxwaG90by1wYWdlfHx8fGVufDB8fHx8fA%3D%3D&auto=format&fit=crop&w=500&q=80"]  # Actual image URL
            },
            {
                "title": "CS:GO - 10000 Coins",
                "description": "Fast delivery of 10000 CS:GO coins for your account",
                "price": Decimal("49.99"),
                "currency": "KZT",
                "product_type": ProductType.CURRENCY,
                "game_title": "Counter-Strike: Global Offensive",
                "server_region": "Global",
                "quantity": 50,
                "seller_id": sellers[0].id,
                "category_id": categories[1].id,
                "image_urls": ["https://images.unsplash.com/photo-1542751371-adc38448a05e?ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxwaG90by1wYWdlfHx8fGVufDB8fHx8fA%3D%3D&auto=format&fit=crop&w=500&q=80"]  # Actual image URL
            },
            {
                "title": "League of Legends - Diamond Account",
                "description": "Diamond rank account with 150+ champions",
                "price": Decimal("299.99"),
                "currency": "KZT",
                "product_type": ProductType.ACCOUNT,
                "game_title": "League of Legends",
                "server_region": "NA",
                "quantity": 3,
                "seller_id": sellers[1].id,
                "category_id": categories[2].id,
                "image_urls": ["https://images.unsplash.com/photo-1542751371-adc38448a05e?ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxwaG90by1wYWdlfHx8fGVufDB8fHx8fA%3D%3D&auto=format&fit=crop&w=500&q=80"]  # Actual image URL
            },
            {
                "title": "Genshin Impact - 5-Star Character Boost",
                "description": "Professional boost service to get your desired 5-star character",
                "price": Decimal("79.99"),
                "currency": "KZT",
                "product_type": ProductType.SERVICE,
                "game_title": "Genshin Impact",
                "server_region": "Asia",
                "quantity": 20,
                "seller_id": sellers[1].id,
                "category_id": categories[3].id,
                "image_urls": ["https://images.unsplash.com/photo-1542751371-adc38448a05e?ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxwaG90by1wYWdlfHx8fGVufDB8fHx8fA%3D%3D&auto=format&fit=crop&w=500&q=80"]  # Actual image URL
            },
            {
                "title": "Valorant - Radiant Account",
                "description": "Radiant rank account with premium skins",
                "price": Decimal("499.99"),
                "currency": "KZT",
                "product_type": ProductType.ACCOUNT,
                "game_title": "Valorant",
                "server_region": "NA",
                "quantity": 2,
                "seller_id": sellers[0].id,
                "category_id": categories[1].id,
                "is_featured": True,
                "image_urls": ["https://images.unsplash.com/photo-1542751371-adc38448a05e?ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxwaG90by1wYWdlfHx8fGVufDB8fHx8fA%3D%3D&auto=format&fit=crop&w=500&q=80"]  # Actual image URL
            }
        ]
        
        for prod_data in products_data:
            product = await crud_product.create(
                db,
                obj_in=ProductCreate(**prod_data)
            )
            print(f"✅ Created product: {product.title}")
        
        print("\n🎉 Database seeded successfully!")
        print(f"\n📊 Summary:")
        print(f"   - Users: {len(sellers) + 2} (1 admin, {len(sellers)} sellers, 1 buyer)")
        print(f"   - Categories: {len(categories)}")
        print(f"   - Products: {len(products_data)}")
        print(f"\n🔐 Login credentials:")
        print(f"   Admin: admin@lokkitc.com / Admin123")
        print(f"   Seller 1: seller1@lokkitc.com / Seller123")
        print(f"   Seller 2: seller2@lokkitc.com / Seller123")
        print(f"   Buyer: buyer@lokkitc.com / Buyer123")


if __name__ == "__main__":
    asyncio.run(seed_data())