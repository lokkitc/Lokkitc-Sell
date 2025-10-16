"""
Initialize database with tables
Run this script to create all database tables
"""
import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from app.core.database import async_engine, Base
from app.models import user, product  # Import all models


async def init_db():
    """Create all database tables"""
    async with async_engine.begin() as conn:
        # Drop all tables (use with caution!)
        # await conn.run_sync(Base.metadata.drop_all)
        
        # Create all tables
        await conn.run_sync(Base.metadata.create_all)
    
    print("✅ Database tables created successfully!")


if __name__ == "__main__":
    print("🚀 Initializing database...")
    asyncio.run(init_db())
