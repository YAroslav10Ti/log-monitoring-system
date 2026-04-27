from pydantic import BaseModel
from datetime import datetime


class LogCreate(BaseModel):
    timestamp: datetime
    level: str
    source: str
    message: str