from datetime import datetime
from pydantic import BaseModel, Field

class DatasetOut(BaseModel):
    id: int
    name: str
    rows: int
    columns: int
    created_at: datetime
    class Config:
        from_attributes = True

class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=1200)

class AskResponse(BaseModel):
    answer: str
    provider: str
