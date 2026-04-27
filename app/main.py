from fastapi import FastAPI
from fastapi.responses import FileResponse

from app.db import engine, SessionLocal
from app.models import Base, Log
from app.schemas import LogCreate

app = FastAPI()

# создаём таблицы в базе (если их ещё нет)
Base.metadata.create_all(bind=engine)


# главная страница (HTML)
@app.get("/")
def home():
    return FileResponse("index.html")


# создать лог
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

    return {"status": "ok"}


# получить логи (с фильтрацией)
@app.get("/logs")
def get_logs(
    level: str = None,
    search: str = None,
    limit: int = 10,
    offset: int = 0
):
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
            "timestamp": log.timestamp,
            "level": log.level,
            "source": log.source,
            "message": log.message
        })

    db.close()

    return result