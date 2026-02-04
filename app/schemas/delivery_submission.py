from pydantic import BaseModel
from typing import List
from uuid import UUID
from datetime import datetime, date

class DeliverySubmissionCreate(BaseModel):
    partner: str
    date: date
    delivery_count: int
    screenshot_paths: List[str]

class DeliverySubmissionResponse(BaseModel):
    id: UUID
    user_id: UUID
    partner: str
    date: date
    delivery_count: int
    screenshot_paths: List[str]
    coins_earned: int
    created_at: datetime
    
    class Config:
        from_attributes = True
