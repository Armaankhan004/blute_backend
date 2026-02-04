from pydantic import BaseModel
from typing import Optional
from uuid import UUID
from datetime import datetime

class AppConfigBase(BaseModel):
    key: str
    value: str
    description: Optional[str] = None
    value_type: str = 'string'  # 'string', 'integer', 'boolean', 'float'
    is_active: bool = True

class AppConfigCreate(AppConfigBase):
    pass

class AppConfigUpdate(BaseModel):
    value: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None

class AppConfigResponse(AppConfigBase):
    id: UUID
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True
