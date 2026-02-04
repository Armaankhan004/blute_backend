from pydantic import BaseModel
from typing import Optional
from uuid import UUID
from datetime import datetime

class PartnerIDBase(BaseModel):
    platform: str
    partner_id_code: str
    id_photo_url: Optional[str] = None

class PartnerIDCreate(PartnerIDBase):
    pass

class PartnerIDResponse(PartnerIDBase):
    id: UUID
    user_id: UUID
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
