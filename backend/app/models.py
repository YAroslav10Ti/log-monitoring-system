from sqlalchemy import Column, Integer, String, DateTime
from app.db import Base


class Log(Base):
    __tablename__ = "logs"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, nullable=False)
    level = Column(String, nullable=False)
    source = Column(String, nullable=False)
    message = Column(String, nullable=False)