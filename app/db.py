from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
import redis

# Твоя исходная строка подключения, которая уже работала
DATABASE_URL = "postgresql+psycopg://localhost/log_monitoring"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()

# --- НАСТРОЙКА REDIS ---
# Подключаемся к локальному серверу Redis (который ты уже запустил через brew)
redis_client = redis.Redis(
    host="localhost",
    port=6379,
    db=0,
    decode_responses=True  # Автоматически преобразует байты в строки Python
)