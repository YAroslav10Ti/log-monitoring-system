import json
from fastapi import FastAPI, Response
from app.db import engine, SessionLocal, redis_client 
from app.models import Base, Log
from app.schemas import LogCreate

app = FastAPI()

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
    
    redis_client.flushdb() 
    
    return {"status": "ok"}

@app.get("/logs")
def get_logs(
    response: Response, 
    level: str = None,
    search: str = None,
    limit: int = 10,
    offset: int = 0
):
    cache_key = f"logs:{level}:{search}:{limit}:{offset}"
    
    cached_result = redis_client.get(cache_key)
    
    if cached_result:
        response.headers["X-Cache-Status"] = "HIT"
        return json.loads(cached_result)
    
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
    
    redis_client.setex(cache_key, 120, json.dumps(result))
    
    response.headers["X-Cache-Status"] = "MISS"
    return result