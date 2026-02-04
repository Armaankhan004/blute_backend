from pydantic import BaseModel, ConfigDict
from typing import List, Optional, Any
from datetime import datetime
from uuid import UUID

class GigBase(BaseModel):
    platform: str
    title: str
    description: Optional[str] = None
    earnings: Optional[str] = None
    location: Optional[str] = None
    requirements: Optional[Any] = None
    start_time: datetime
    end_time: datetime
    total_slots: int
    is_active: bool = True

class GigCreate(GigBase):
    pass

class GigUpdate(GigBase):
    pass

class GigResponse(GigBase):
    id: UUID
    booked_slots: int
    is_booked_by_current_user: bool = False
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)

class GigBookingCreate(BaseModel):
    gig_id: UUID

class GigBookingResponse(BaseModel):
    id: UUID
    user_id: UUID
    gig_id: UUID
    slot: Optional[str] = None
    status: str
    created_at: datetime
    gig: Optional[GigResponse] = None

    model_config = ConfigDict(from_attributes=True)
