from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import os

# Используйте синхронный драйвер
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:password@db:5432/newsbot")

engine = create_engine(DATABASE_URL, echo=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)