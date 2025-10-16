#!/usr/bin/env python3
"""
Test script to verify image display functionality in the frontend
This script creates test products with various image configurations
"""

import os
import sys
import json
from pathlib import Path

# Add the app directory to the Python path
app_path = Path(__file__).parent.parent / "app"
sys.path.insert(0, str(app_path))

from app.models.product import Product
from app.schemas.product import ProductCreate
from app.core.database import SessionLocal
from app.crud.product import create_product
from app.crud.user import get_user_by_email
import json

def create_test_products():
    """Create test products with various image configurations"""
    db = SessionLocal()
    
    try:
        # Get test seller (assuming admin user exists)
        seller = get_user_by_email(db, "admin@example.com")
        if not seller:
            print("Admin user not found. Creating test products requires an existing seller.")
            return
            
        # Test 1: Product with single image URL (backward compatibility)
        product1_data = {
            "title": "Test Product with Single Image",
            "description": "A test product with a single image URL for backward compatibility",
            "price": 99.99,
            "currency": "KZT",
            "product_type": "item",
            "game_title": "Test Game",
            "quantity": 5,
            "seller_id": seller.id,
            "category_id": 1,
            "image_urls": ["https://placehold.co/600x400/0000ff/ffffff?text=Single+Image"]
        }
        
        product1 = ProductCreate(**product1_data)
        created_product1 = create_product(db, product1, seller.id)
        print(f"Created product with single image: {created_product1.id}")
        
        # Test 2: Product with multiple image URLs
        product2_data = {
            "title": "Test Product with Multiple Images",
            "description": "A test product with multiple image URLs",
            "price": 149.99,
            "currency": "KZT",
            "product_type": "account",
            "game_title": "Test Game 2",
            "quantity": 3,
            "seller_id": seller.id,
            "category_id": 1,
            "image_urls": [
                "https://placehold.co/600x400/ff0000/ffffff?text=Image+1",
                "https://placehold.co/600x400/00ff00/ffffff?text=Image+2",
                "https://placehold.co/600x400/0000ff/ffffff?text=Image+3"
            ]
        }
        
        product2 = ProductCreate(**product2_data)
        created_product2 = create_product(db, product2, seller.id)
        print(f"Created product with multiple images: {created_product2.id}")
        
        # Test 3: Product with invalid image URLs (to test error handling)
        product3_data = {
            "title": "Test Product with Invalid Images",
            "description": "A test product with invalid image URLs to test error handling",
            "price": 79.99,
            "currency": "KZT",
            "product_type": "currency",
            "game_title": "Test Game 3",
            "quantity": 10,
            "seller_id": seller.id,
            "category_id": 1,
            "image_urls": [
                "https://invalid-domain-12345.com/image1.jpg",
                "https://another-invalid-domain-67890.com/image2.png"
            ]
        }
        
        product3 = ProductCreate(**product3_data)
        created_product3 = create_product(db, product3, seller.id)
        print(f"Created product with invalid images: {created_product3.id}")
        
        # Test 4: Product with no images
        product4_data = {
            "title": "Test Product with No Images",
            "description": "A test product with no images",
            "price": 59.99,
            "currency": "KZT",
            "product_type": "service",
            "game_title": "Test Game 4",
            "quantity": 1,
            "seller_id": seller.id,
            "category_id": 1,
            "image_urls": []
        }
        
        product4 = ProductCreate(**product4_data)
        created_product4 = create_product(db, product4, seller.id)
        print(f"Created product with no images: {created_product4.id}")
        
        print("\nTest products created successfully!")
        print("You can now test the frontend image display with these products.")
        
    except Exception as e:
        print(f"Error creating test products: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    create_test_products()