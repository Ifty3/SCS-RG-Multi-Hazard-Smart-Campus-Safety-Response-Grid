from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://postgres:postgres@localhost:5432/postgres")

# Async ইঞ্জিন তৈরি
engine = create_async_engine(DATABASE_URL, echo=True, future=True)

# Async সেশন তৈরির কারখানা
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)

async def get_db():
    """FastAPI ডিপেন্ডেন্সি হিসেবে ব্যবহারের জন্য"""
    async with AsyncSessionLocal() as session:
        yield session