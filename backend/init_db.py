"""
Database initialization script for Railway deployment
"""
import asyncio
import logging
from database import DatabaseManager
from dotenv import load_dotenv

load_dotenv()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def initialize_database():
    """Initialize database tables for Railway PostgreSQL"""
    try:
        logger.info("🗄️ Initializing database...")
        db_manager = DatabaseManager()
        
        # Initialize connection and create tables
        await db_manager.initialize()
        logger.info("✅ Database initialized successfully!")
        
        # Close connection
        await db_manager.close()
        logger.info("🎉 Database setup complete!")
        
    except Exception as e:
        logger.error(f"❌ Database initialization failed: {e}")
        raise

if __name__ == "__main__":
    asyncio.run(initialize_database())