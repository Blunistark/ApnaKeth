from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import MetaData
import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = f"postgresql+asyncpg://{os.getenv('TEMPORAL_DB_USER')}:{os.getenv('TEMPORAL_DB_PASSWORD')}@{os.getenv('TEMPORAL_DB_HOST')}:{os.getenv('TEMPORAL_DB_PORT')}/{os.getenv('TEMPORAL_DB_NAME')}"

metadata = MetaData()

engine = create_async_engine(DATABASE_URL, echo=True)

async_session = sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)