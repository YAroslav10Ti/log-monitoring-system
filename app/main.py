import json
from fastapi import FastAPI, Response
from app.db import engine, SessionLocal, redis_client # <-- Импортируем redis_client
from app.models import Base, Log
from app.schemas import LogCreate

app = FastAPI()

# Создаём таблицы в базе (если их ещё нет)
Base.metadata.create_all(bind=engine)

@app.get("/")
def home():
    return {"message": "Log Monitoring System is running"}

@app.post("/logs")
def create_log(log: LogCreate):
    db = SessionLocal()
    db_log = Log(
        timestamp=log.timestamp,
        level=log.level,
        source=log.source,
        message=log.message
    )
    db.add(db_log)
    db.commit()
    db.close()
    
    # Очищаем кэш при добавлении нового лога, чтобы следующие запросы получили актуальные данные
    redis_client.flushdb() 
    
    return {"status": "ok"}

@app.get("/logs")
def get_logs(
    response: Response, # Добавляем Response, чтобы вернуть заголовок о статусе кэша
    level: str = None,
    search: str = None,
    limit: int = 10,
    offset: int = 0
):
    # 1. Формируем уникальный ключ кэша на основе параметров запроса
    # Например: "logs:ERROR:fail:10:0"
    cache_key = f"logs:{level}:{search}:{limit}:{offset}"
    
    # 2. Проверяем, есть ли данные в Redis
    cached_result = redis_client.get(cache_key)
    
    if cached_result:
        # Если есть, отдаем их и ставим заголовок, что это из кэша (для демонстрации)
        response.headers["X-Cache-Status"] = "HIT"
        return json.loads(cached_result)
    
    # 3. Если в кэше нет (CACHE MISS), делаем запрос к PostgreSQL
    db = SessionLocal()
    query = db.query(Log)
    
    if level:
        query = query.filter(Log.level == level)
    if search:
        query = query.filter(Log.message.ilike(f"%{search}%"))
        
    logs = (
        query
        .order_by(Log.timestamp.desc())
        .limit(limit)
        .offset(offset)
        .all()
    )
    
    result = []
    for log in logs:
        result.append({
            "id": log.id,
            "timestamp": log.timestamp.isoformat() if log.timestamp else None,
            "level": log.level,
            "source": log.source,
            "message": log.message
        })
    db.close()
    
    # 4. Сохраняем результат в Redis на 120 секунд (2 минуты)
    # setex = SET с EXpiration (временем жизни)
    redis_client.setex(cache_key, 120, json.dumps(result))
    
    response.headers["X-Cache-Status"] = "MISS"
    return result