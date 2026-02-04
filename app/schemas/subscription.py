from pydantic import BaseModel
from typing import Optional
from uuid import UUID
from datetime import datetime

class SubscriptionBase(BaseModel):
    user_id: UUID
    plan_id: Optional[UUID] = None
    start_date: datetime
    end_date: datetime
    status: str

class SubscriptionResponse(SubscriptionBase):
    id: UUID

    class Config:
        from_attributes = True

class SubscribeResponse(BaseModel):
    message: str
    coins_added: int
    subscription: SubscriptionResponse
